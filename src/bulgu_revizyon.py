"""Append-only corrections for independently displayed dossier findings."""
from contextlib import closing
from datetime import datetime, timezone
from pathlib import Path

from dosyalar import HEADINGS

TABLE = 'finding_revision'
SCHEMA = '''previous_finding_id TEXT PRIMARY KEY NOT NULL REFERENCES finding(id),
    replacement_finding_id TEXT UNIQUE NOT NULL REFERENCES finding(id),
    changed_at TEXT NOT NULL, reason TEXT NOT NULL'''

STRUCTURED = (
    'dossier_field', 'dossier_event', 'version_context', 'version_relation',
    'comparison_field', 'comparison_synthesis_evidence', 'comparison_review_finding',
    'action', 'match', 'practice_statement', 'practice_contribution', 'practice_relation',
    'practice_dispute', 'practice_position_change',
)


def revision_date(value):
    date = datetime.fromisoformat(value)
    if date.tzinfo is None or date > datetime.now(timezone.utc):
        raise ValueError('Düzeltme için geçerli ve saat dilimli bir tarih gerekli')
    return date


def validate_history(data):
    rows = data.get(TABLE, [])
    if not rows:
        return
    findings = {row['id']: row for row in data['finding']}
    sourced = {row['finding_id'] for row in data['finding_evidence']}
    reviewed = {row['subject_id'] for row in data['review']
                if row['kind'] == 'finding' and row['result'] == 'reviewed'
                and row['reviewer_kind'] in ('agent', 'human') and row['reason'] and row['reviewed_at']}
    structured = {value for table in STRUCTURED for row in data.get(table, [])
                  for key, value in row.items() if key.endswith('finding_id') and value}
    # Corrections to structured findings must use their own existing lineage.
    structured_pairs = {findings[fid]['pair_id'] for fid in structured if fid in findings}
    eligible = findings.keys() & sourced & reviewed
    outgoing, incoming = {}, {}
    for row in rows:
        before, after = row['previous_finding_id'], row['replacement_finding_id']
        timestamp = revision_date(row['changed_at'])
        if (before == after or before in outgoing or after in incoming or
                not {before, after} <= eligible or not row['reason'].strip()):
            raise ValueError('Düzeltme için iki farklı, kaynaklı ve incelenmiş bulgu gerekli')
        old, new = findings[before], findings[after]
        keys = ('party_id','heading','pair_id','provenance','epistemic_type')
        if (any(old[key] != new[key] for key in keys) or old['text'] == new['text'] or
                old['pair_id'] in structured_pairs or old['epistemic_type'] == 'registry' or old['heading'] not in HEADINGS):
            raise ValueError('Düzeltme aynı bağımsız bulguyu ve metin kökenini izlemeli')
        outgoing[before] = incoming[after] = timestamp
    if any(outgoing[key] <= incoming[key] for key in outgoing.keys() & incoming.keys()):
        raise ValueError('Düzeltme geçmişi artan tarihlerle ilerlemeli')


def validate_descent(base, candidate):
    old_rows = base.get(TABLE, [])
    if not candidate.get(TABLE) and not old_rows:
        return
    new_rows = {row['previous_finding_id']: row for row in candidate.get(TABLE, [])}
    if any(new_rows.get(row['previous_finding_id']) != row for row in old_rows):
        raise ValueError('Önceki düzeltme kayıtları değiştirilemez')
    known = {row['id'] for row in base['finding']}
    ids = known & {fid for row in new_rows.values() for key, fid in row.items() if key.endswith('finding_id')}
    passage_ids = {row['passage_id'] for row in base['finding_evidence'] if row['finding_id'] in ids}
    version_ids = {row['version_id'] for row in base['passage'] if row['id'] in passage_ids}
    document_ids = {row['document_id'] for row in base['document_version'] if row['id'] in version_ids}
    for name, key, selection in (
        ('finding','id',ids), ('finding_evidence','finding_id',ids),
        ('passage','id',passage_ids), ('document_version','id',version_ids), ('document','id',document_ids),
    ):
        previous = {frozenset(row.items()) for row in base[name] if row[key] in selection}
        current = {frozenset(row.items()) for row in candidate[name] if row[key] in selection}
        if previous != current:
            raise ValueError('Düzeltme geçmişindeki bulgu ve kaynak bağları değiştirilemez')


def revise(work, request):
    import arsiv

    fields = {'previous_finding_id', 'replacement_finding_id', 'changed_at', 'reason', 'text', 'passage_ids'}
    if not isinstance(request, dict) or request.keys() != fields:
        raise ValueError('Düzeltme alanları eksik veya geçersiz')
    if any(not isinstance(request[key], str) or not request[key].strip() for key in fields - {'passage_ids'}):
        raise ValueError('Düzeltme kimlikleri, gerekçe ve metin gerekli')
    passages = request['passage_ids']
    if (not isinstance(passages, list) or not passages or
            any(not isinstance(pid, str) or not pid.strip() for pid in passages) or len(set(passages)) != len(passages)):
        raise ValueError('Düzeltmenin kaynak pasajları gerekli')
    revision_date(request['changed_at'])
    arsiv.assert_lock(work)
    link = {key: request[key] for key in ('previous_finding_id','replacement_finding_id','changed_at','reason')}
    with closing(arsiv.connect(Path(work) / 'records.sqlite3')) as db, db:
        db.execute('BEGIN IMMEDIATE')
        db.execute(f'CREATE TABLE IF NOT EXISTS {TABLE} ({SCHEMA})')
        old = db.execute('SELECT * FROM finding WHERE id=?', (link['previous_finding_id'],)).fetchone()
        if old is None:
            raise ValueError('Önceki bulgu bulunamadı')
        new = dict(old, id=link['replacement_finding_id'], text=request['text'])
        existing = db.execute(f'SELECT * FROM {TABLE} WHERE previous_finding_id=?', (old['id'],)).fetchone()
        if existing:
            stored = db.execute('SELECT * FROM finding WHERE id=?', (new['id'],)).fetchone()
            stored_passages = {row[0] for row in db.execute('SELECT passage_id FROM finding_evidence WHERE finding_id=?', (new['id'],))}
            if dict(existing) == link and stored and dict(stored) == new and stored_passages == set(passages):
                return new['id']
            raise ValueError('Bulgunun yayıma hazırlanmış bir düzeltmesi var')
        columns = ('id','party_id','heading','pair_id','text','provenance','epistemic_type')
        db.execute('INSERT INTO finding VALUES (?,?,?,?,?,?,?)', [new[key] for key in columns])
        exact_quote = False
        for pid in passages:
            row = db.execute('SELECT * FROM passage WHERE id=?', (pid,)).fetchone()
            if row is None:
                raise ValueError('Düzeltme pasajı bulunamadı')
            arsiv.validate_evidence(db, new, dict(row))
            exact_quote |= row['exact'] == new['text']
            db.execute('INSERT INTO finding_evidence VALUES (?,?,?)', (new['id'], pid, 'support'))
        if new['provenance'] == 'quote' and not exact_quote:
            raise ValueError('Düzeltilen alıntının kendi tam pasajı gerekli')
        db.execute('INSERT INTO review VALUES (?,?,?,?,?,?,?)',
                   (new['id']+'-review', 'finding', new['id'], 'agent', link['changed_at'], 'reviewed', link['reason']))
        db.execute(f'INSERT INTO {TABLE} VALUES (?,?,?,?)', tuple(link.values()))
        existing_tables = {row[0] for row in db.execute("SELECT name FROM sqlite_master WHERE type='table'")}
        tables = (TABLE, 'finding', 'finding_evidence', 'review', *STRUCTURED)
        validate_history({name:[dict(row) for row in db.execute(f'SELECT * FROM {name}')]
                          for name in tables if name in existing_tables})
    return new['id']

import copy
from contextlib import closing
from datetime import datetime, timedelta, timezone
from pathlib import Path
import tempfile
import unittest

import arsiv
import bulgu_revizyon
from arsiv_gorunum import build_view
from fixture_data import copy_fixture


class FindingRevision(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        old = arsiv.DATA
        self.addCleanup(setattr, arsiv, 'DATA', old)
        root = Path(self.tmp.name)
        arsiv.DATA = root / 'data'
        copy_fixture(old, arsiv.DATA)
        self.work = arsiv.open_workspace(root)
        self.now = datetime.now(timezone.utc)
        for version in ('v1', 'v2'):
            self.add_source(version)
        self.add_finding()

    def add_source(self, version):
        url = 'https://example.org/' + version
        raw = f'<p>Arşiv belgesi {version}.</p>'.encode()
        digest = arsiv.hashlib.sha256(raw).hexdigest()
        folder = arsiv.DATA / 'objects' / digest
        folder.mkdir()
        (folder/'original.html.bin').write_bytes(raw)
        (folder/'readable.html').write_bytes(arsiv.readable_bytes(raw, 'html'))
        stamp = self.now.isoformat()
        if version == 'v1':
            arsiv.record(self.work, 'document', dict(id='revision-source',party_id='yeni-parti',
                                                      title='Düzeltme kaynağı',source_kind='official'))
        arsiv.record(self.work,'document_version',dict(id=version,document_id='revision-source',
            original_url=url,final_url=url,document_date='2026-11-08',date_precision='day',
            accessed_at=stamp,verified_at=stamp,mime='text/html',sha256=digest,
            original_path=f'objects/{digest}/original.html.bin',readable_path=f'objects/{digest}/readable.html'))
        arsiv.record(self.work,'source_attribution',dict(version_id=version,kind='official',
                    publisher='Test yayıncısı',author=None,social_handle=None,published_at='2026-11-08',
                    date_precision='day',public_url=url,basis='Yayın ve arşiv kopyası incelendi.'))
        arsiv.record(self.work,'archive_view',dict(version_id=version,**build_view(raw,url,arsiv.DATA,fetch_assets=False)))
        arsiv.record(self.work,'passage',dict(id='passage-'+version,version_id=version,
                                              exact=f'Arşiv belgesi {version}.',section='Test'))

    def add_finding(self):
        arsiv.record(self.work,'finding',dict(id='original-summary',party_id='yeni-parti',
            heading='Kuruluş',pair_id='revision-pair',text='Önceki özet.',provenance='summary',epistemic_type='fact'))
        arsiv.record(self.work,'finding_evidence',dict(finding_id='original-summary',passage_id='passage-v1',role='support'))
        arsiv.record(self.work,'review',dict(id='original-review',kind='finding',subject_id='original-summary',
            reviewer_kind='agent',reviewed_at=self.now.isoformat(),result='reviewed',reason='Kaynağa bakıldı.'))

    def request(self, **changes):
        return dict(dict(previous_finding_id='original-summary',replacement_finding_id='corrected-summary',
                         changed_at=self.now.isoformat(),reason='İkinci sürümden doğrulandı.',
                         text='Güncel özet.',passage_ids=['passage-v2']), **changes)

    def test_new_document_versions_and_correction_round_trip(self):
        request = self.request()
        self.assertEqual(bulgu_revizyon.revise(self.work, request), 'corrected-summary')
        self.assertEqual(bulgu_revizyon.revise(self.work, request), 'corrected-summary')
        data=arsiv.export_db(self.work/'records.sqlite3','fixture')
        self.assertEqual({row['id'] for row in data['document_version'] if row['document_id']=='revision-source'}, {'v1','v2'})
        self.assertEqual(len(data['finding_revision']),1)
        report=arsiv.render_comparison_snapshot(data,arsiv.render_report)
        self.assertLess(report.index('Güncel özet.'),report.index('Düzeltme geçmişi'))
        self.assertLess(report.index('Düzeltme geçmişi'),report.index('Önceki özet.'))
        self.assertIn('href="#finding-original-summary"',report)
        self.assertEqual(report.count('id="finding-original-summary"'),1)
        self.assertIn('href="#source-passage-v1"',report)
        self.assertIn('href="#source-passage-v2"',report)
        with self.assertRaises(ValueError):
            bulgu_revizyon.validate_descent(data,{key:value for key,value in data.items() if key!='finding_revision'})
        changed=copy.deepcopy(data)
        next(p for p in changed['passage'] if p['id']=='passage-v1')['exact']='Değiştirildi.'
        with self.assertRaises(ValueError):
            bulgu_revizyon.validate_descent(data,changed)

    def test_invalid_inputs_rollback_and_existing_branch_is_retained(self):
        with self.assertRaises(ValueError):
            bulgu_revizyon.revise(self.work,self.request(passage_ids=['missing']))
        with self.assertRaises(ValueError):
            bulgu_revizyon.revise(self.work,self.request(changed_at=(self.now+timedelta(days=1)).isoformat()))
        with closing(arsiv.connect_readonly(self.work/'records.sqlite3')) as db:
            self.assertIsNone(db.execute("SELECT 1 FROM finding WHERE id='corrected-summary'").fetchone())
        bulgu_revizyon.revise(self.work,self.request())
        with self.assertRaises(ValueError):
            bulgu_revizyon.revise(self.work,self.request(replacement_finding_id='fork'))

    def test_shortened_quote_requires_its_own_exact_passage(self):
        with closing(arsiv.connect(self.work/'records.sqlite3')) as db, db:
            db.execute("UPDATE finding SET provenance='quote', text=? WHERE id='original-summary'",
                       ('Arşiv belgesi v1.',))
        with self.assertRaisesRegex(ValueError,'tam pasajı gerekli'):
            bulgu_revizyon.revise(self.work,self.request(text='Arşiv belgesi'))
        self.assertEqual(bulgu_revizyon.revise(self.work,self.request(text='Arşiv belgesi v2.')),
                         'corrected-summary')

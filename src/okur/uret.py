"""Build the public reading guide for an existing, versioned research report."""
import argparse
from collections import defaultdict
from hashlib import file_digest
from html import escape
import json
from pathlib import Path
import re
import shutil
import sqlite3
from urllib.parse import quote

ASSETS = Path(__file__).parent
DOMAINS = {"charter": "Tüzük", "program": "Program"}
ROLES = {**DOMAINS, "supplement": "Ek belge", "historical": "Tarihsel belge"}
FIELDS = {"charter_answer": "Tüzük hükmü", "principle": "İlke", "instrument": "Önerilen araç", "target": "Hedef"}
SECTIONS = {"kurulus": "Kuruluş", "tuzuk": "Tüzük", "program": "Program", "soylem-uygulama": "Söylem ve uygulama", "finansman": "Mali kayıtlar"}
MONTHS = "Ocak Şubat Mart Nisan Mayıs Haziran Temmuz Ağustos Eylül Ekim Kasım Aralık".split()


def proper(value):
    if value == "İYİ PARTİ":
        return "İYİ Parti"
    if not value.isupper():
        return value
    words = value.translate(str.maketrans("Iİ", "ıi")).lower().split()
    return " ".join(w[:1].replace("i", "İ").upper() + w[1:] if w != "ve" else w for w in words)


def e(value):
    return escape(str(value), quote=True)


def link(url, label, cls=""):
    return f'<a class="{e(cls)}" href="{e(url)}">{e(label)}</a>'


def iso_label(value):
    day, month, year = value.split(".")
    return f"{int(day)} {MONTHS[int(month)-1]} {year}"


def page(title, body, root, report, selected):
    def nav(path, label, active):
        current = ' aria-current="page"' if active else ''
        return f'<a href="{root}{path}"{current}>{label}</a>'
    return f'''<!doctype html>
<html lang="tr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(title)} · Siyasi Parti Arşivi</title><link rel="stylesheet" href="{root}okur.css"><script defer src="{root}okur.js"></script></head>
<body><a class="skip" href="#icerik">İçeriğe geç</a>
<header><div class="mast shell"><a class="brand" href="{root}"><span class="book" aria-hidden="true"></span>Siyasi Parti Arşivi</a>
<nav aria-label="Ana gezinme">{nav("", "Parti kartları", selected=="parties")}{nav("karsilastirma/", "Karşılaştır", selected=="topics")}</nav>
{link(root+report,"Tam rapor","full")}</div></header>
<main id="icerik" tabindex="-1" class="shell">{body}</main>
<footer><div class="shell foot"><span>Siyasi Parti Arşivi</span><nav aria-label="Diğer kaynaklar">
{link(root+report,"Tam rapor")}{link(root+"../finansman/","Kesin hesaplar")}{link(root+"../arsiv/","Veri arşivi")}</nav></div></footer></body></html>'''


def hero(title, description, side=""):
    return f'<div class="hero"><div><h1>{e(title)}</h1><p>{e(description)}</p></div>{side}</div>'


def search(label, placeholder):
    return f'<label class="search js" hidden>{label}<input type="search" id="ara" placeholder="{e(placeholder)}" autocomplete="off"></label>'


def card_highlights(db, parties):
    highlights = json.loads((ASSETS / "kart-ozetleri.json").read_text())
    for party in parties:
        for item in highlights.get(party["id"], []):
            owner = db.execute("""SELECT d.party_id FROM passage p
                JOIN document_version v ON v.id=p.version_id
                JOIN document d ON d.id=v.document_id WHERE p.id=?""", (item["passage"],)).fetchone()
            if owner is None or owner["party_id"] != party["id"]:
                raise ValueError(f'Kartın kaynak pasajı partiyle eşleşmiyor: {item["passage"]}')
    return highlights


def party_card(party, fields, highlights, report):
    pid = party["id"]
    name = proper(party["legal_name"])
    short = fields.get("abbreviation", {}).get("value")
    # Only display an abbreviation when it adds information to the legal name.
    abbreviation = f'<span class="abbr">{e(short)}</span>' if short and proper(short) != name else ""
    target = report + "#party-" + pid
    facts = []
    for key, label in (("foundation_date", "Sicildeki kuruluş"), ("chairperson", "Arşivdeki başkanlık kaydı")):
        item = fields.get(key)
        if item and item["value"]:
            value = iso_label(item["value"]) if key == "foundation_date" and re.fullmatch(r"\d{2}\.\d{2}\.\d{4}", item["value"]) else proper(item["value"])
            fact = link(report + "#finding-" + quote(item["finding_id"]), value, "fact-value")
        else:
            fact = link(target + "-kurulus", item["status"] if item and item["status"] else "Kartta kayıt yok", "muted")
        facts.append(f"<dt>{label}</dt><dd>{fact}</dd>")
    points = []
    for item in highlights:
        citation = link(report + "#source-" + quote(item["passage"]), item["source"], "evidence-link")
        points.append(f'<li><p class="finding" data-provenance="summary">{e(item["text"])}</p>{citation}</li>')
    lead = '<ul class="highlights">' + "".join(points) + '</ul>' if points else ""
    sections = " ".join(link(target + "-" + key, label) for key, label in SECTIONS.items() if key != "kurulus")
    if pid == "dem":
        sections += " " + link("dem-belgeleri.html", "HDP programı ve DEM belgeleri")
    return f'''<article class="party tile" data-search="{e(name+" "+(short or ""))}">
<div class="party-head">{abbreviation}<h3>{link(target,name)}</h3></div>{lead}
<details class="identity"><summary>Kuruluş ve başkanlık</summary><dl>{"".join(facts)}</dl></details>
<div class="sections">{sections}</div><div class="card-foot">{link(target,"Dosyayı aç →","action")}{link("karsilastirma/?parti="+pid,"Karşılaştır","compare-link")}</div></article>'''


def home(parties, fields, highlights, topics, report, edition):
    examples = ("demokrasi-katilim", "asgari-ucret", "genel-baskan-secimi")
    shortcuts = "".join(link("karsilastirma/" + key + ".html", topics[key]["label"]) for key in examples if key in topics)
    side = f'<aside class="feature"><h2>{link("karsilastirma/","Konuya göre karşılaştır →")}</h2><p>Tüzük ve programlarda aynı konuya verilen yanıtları birlikte okuyun.</p><div class="chips">{shortcuts}</div></aside>'
    intro = hero("Parti kartları", "Partilerin hangi politikaları savunduğunu ve nasıl örgütlendiğini okuyun. Karttaki belge bağlantısı, özeti destekleyen pasaja götürür.", side)
    if edition:
        intro = intro.replace("</h1>", f'</h1><span class="edition">{e(edition)}</span>', 1)
    toolbar = f'<div class="tools"><h2>Araştırmadaki partiler <small>{len(parties)}</small></h2>{search("Parti ara","Örn. TİP, Saadet")}</div>'
    cards = "".join(party_card(p, fields[p["id"]], highlights.get(p["id"], []), report) for p in parties)
    return page("Parti kartları", intro + toolbar + f'<div class="cards">{cards}</div><p class="status" role="status" id="durum"></p>', "./", report, "parties")


def party_filter(parties):
    choices = "".join(f'<label><input type="checkbox" name="parti" value="{p["id"]}">{e(proper(p["legal_name"]))}</label>' for p in parties)
    return f'<fieldset class="choose js" hidden><legend>Gösterilecek partiler</legend><div class="choices">{choices}</div><button type="button" id="sifirla">Tümünü göster</button></fieldset>'


def topic_index(topics, parties, report):
    intro = hero("Konu karşılaştırması", "Bir konu açın, ardından birlikte okumak istediğiniz partileri seçin. Her bulgudan rapordaki dayanaklarına ulaşabilirsiniz.")
    filters = '<label class="js" hidden>Belge türü<select id="tur"><option value="">Tümü</option><option value="charter">Tüzük</option><option value="program">Program</option></select></label>'
    picker = '<details class="picker js" hidden><summary>Karşılaştırılacak partiler <span id="secili">Tümü</span></summary>' + party_filter(parties) + '</details>'
    body = [intro, picker, '<div class="tools"><h2>Konular <small>'+str(len(topics))+'</small></h2><div class="controls">'+search("Konu ara","Örn. asgari ücret, eğitim")+filters+'</div></div><p class="status" role="status" id="durum"></p><ul class="topic-list">']
    for key, topic in topics.items():
        body.append(f'<li data-domain="{topic["domain"]}" data-search="{e(topic["label"]+" "+topic["definition"])}"><a data-topic href="{key}.html"><span class="kind">{DOMAINS[topic["domain"]]}</span><strong>{e(topic["label"])}</strong><span aria-hidden="true">→</span></a></li>')
    return page("Konu karşılaştırması", "".join(body) + "</ul>", "../", report, "topics")


def row_summary(row, summaries, report):
    role = ROLES[row["source_role"]]
    if row["alternative_group"]:
        role += " · Alternatif nüsha"
    body = [f'<p class="source-type">{e(role)}</p>']
    if row["title"] and (row["source_role"] in ("historical", "supplement") or row["alternative_group"]):
        body.append(f'<p class="muted">{e(row["title"])}</p>')
    if row["state"] == "evidence":
        entries = summaries[row["id"]]
        if not entries:
            raise ValueError("Özeti eksik kayıt: " + row["id"])
        for i, (field, condition, summary) in enumerate(entries):
            if i == 1:
                body.append(f'<details><summary>Diğer bulgular ({len(entries)-1})</summary>')
            context = " · " + e(condition) if condition else ""
            body.append(f'<p class="field">{FIELDS[field]}{context}</p><p class="finding">{e(summary)}</p>')
        if len(entries) > 1:
            body.append('</details>')
    elif row["state"] == "document_missing":
        body.append(f'<p class="gap">{e(row["status"])} · {e(row["reason"])}</p>')
    elif row["state"] == "no_explicit_statement":
        body.append('<p class="gap">İncelenen kapsamda açık ifade bulunmadı.</p>')
    elif row["state"] == "not_researched":
        body.append('<p class="gap">Henüz incelenmedi.</p>')
    else:
        raise ValueError(row["state"])
    body.append(link("../"+report+"#comparison-"+quote(row["id"]), "Kaynak ve inceleme kaydı →", "record-link"))
    return '<div class="record">' + "".join(body) + '</div>'


def comparison(topic, parties, grouped, summaries, report):
    cards = []
    for p in parties:
        pid = p["id"]
        name = proper(p["legal_name"])
        rows = grouped.get((topic["topic_id"], pid), [])
        entries = [row_summary(row, summaries, report) for row in rows]
        first = entries[0] if entries else '<p>Bu konu için karşılaştırma kaydı bulunmuyor.</p>'
        more = f'<details class="more"><summary>Diğer belge ve kayıtlar ({len(entries)-1})</summary>{"".join(entries[1:])}</details>' if len(entries)>1 else ""
        context = ""
        if pid == "dem" and topic["domain"] == "program":
            context = link("../dem-belgeleri.html", "HDP programı ve DEM belgeleri", "record-link")
            if topic["topic_id"] == "asgari-ucret":
                context += link("../dem-belgeleri.html#asgari-ucret", "2026 asgari ücret önerisi · Basın açıklaması", "record-link")
        cards.append(f'<article class="tile result" data-party="{pid}"><h2>{link("../"+report+"#party-"+pid,name)}</h2>{first}{context}{more}</article>')
    select = party_filter(parties)
    back = '<a class="back" data-index href="./">← Tüm konular</a>'
    body = back+f'<div class="topic-title"><p class="kind">{DOMAINS[topic["domain"]]}</p><h1>{e(topic["label"])}</h1><p>{e(topic["definition"])}</p></div>'+select+'<p class="status" role="status" id="durum"></p><div class="cards results">'+ "".join(cards)+'</div>'
    return page(topic["label"], body, "../", report, "topics")


def build(release_dir, site, edition):
    manifest = json.loads((release_dir / "manifest.json").read_text())
    release = manifest["release_id"]
    if not re.fullmatch(r"[a-f0-9]{32}", release):
        raise ValueError("Geçersiz sürüm kimliği")
    db_path = release_dir / "records.sqlite3"
    with db_path.open("rb") as raw:
        if file_digest(raw, "sha256").hexdigest() != manifest["files"]["records.sqlite3"]:
            raise ValueError("Veritabanı özeti manifestle eşleşmiyor")
    report = f"releases/{release}/index.html"
    with sqlite3.connect(db_path.resolve().as_uri()+"?immutable=1", uri=True) as db:
        db.row_factory = sqlite3.Row
        parties = list(db.execute("SELECT p.* FROM scope_party s JOIN party p ON p.id=s.party_id ORDER BY s.approved_order"))
        highlights = card_highlights(db, parties)
        fields = defaultdict(dict)
        for r in db.execute("SELECT f.*,m.status FROM dossier_field f LEFT JOIN missing m ON m.id=f.missing_id"):
            fields[r["party_id"]][r["field"]] = dict(r)
        version = manifest["comparison_taxonomy_version"]
        topics = {}
        for r in db.execute("""SELECT c.*,t.label FROM comparison_topic c JOIN topic t
              ON t.id=c.topic_id AND t.taxonomy_version=c.taxonomy_version
              WHERE c.taxonomy_version=? ORDER BY t.label""", (version,)):
            if not re.fullmatch(r"[a-z0-9-]+", r["topic_id"]):
                raise ValueError(r["topic_id"])
            topics[r["topic_id"]] = r
        grouped = defaultdict(list)
        for r in db.execute("""SELECT r.*, d.title, m.status, m.reason FROM comparison_row r
              LEFT JOIN document_version v ON v.id=r.version_id LEFT JOIN document d ON d.id=v.document_id
              LEFT JOIN missing m ON m.id=r.missing_id WHERE r.taxonomy_version=?
              ORDER BY r.state='document_missing', r.state!='evidence',
                       r.source_role IN ('historical','supplement'), r.id""", (version,)):
            grouped[r["topic_id"], r["party_id"]].append(r)
        summaries = defaultdict(list)
        for row_id, field, condition, text in db.execute("""SELECT DISTINCT c.row_id,c.field,c.condition_key,f.text
              FROM comparison_field c JOIN finding f ON f.id=c.summary_finding_id
              JOIN comparison_row r ON r.id=c.row_id WHERE r.taxonomy_version=?
              ORDER BY c.row_id, CASE c.field WHEN 'principle' THEN 0 WHEN 'target' THEN 1 ELSE 2 END,c.id""", (version,)):
            summaries[row_id].append((field, condition, text))
    dest = site / "karsilastirma"
    dest.mkdir(parents=True, exist_ok=True)
    (site/"index.html").write_text(home(parties, fields, highlights, topics, report, edition))
    if any(p["id"] == "dem" for p in parties):
        context = (ASSETS / "dem-belgeleri.html").read_text()
        (site / "dem-belgeleri.html").write_text(page("HDP programı ve DEM Parti belgeleri", context, "./", report, ""))
    (dest/"index.html").write_text(topic_index(topics, parties, report))
    for key, topic in topics.items():
        (dest/(key+".html")).write_text(comparison(topic, parties, grouped, summaries, report))
    for name in ("okur.css","okur.js","dosya.js"):
        shutil.copyfile(ASSETS/name, site/name)
    target = site/report
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(ASSETS/"rapor.html", target)
    shutil.copyfile(ASSETS/"giris.html", site.parent/"index.html")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("release_dir", type=Path)
    parser.add_argument("site", type=Path, help="GitHub Pages arastirma dizini")
    parser.add_argument("--yayin", help="Kartların veri sürümü ve yayın tarihi", default="")
    args = parser.parse_args()
    build(args.release_dir, args.site, args.yayin)

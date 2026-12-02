"""Indexable calendar pages: /calendar/ (months), /calendar/YYYY-MM/ and /calendar/YYYY-MM-DD/, 2026-2028.

Calendar facts (feast ranks, fasting, period) come from tools/calendar_2026_2028_stil_nou.json (computed
locally, no external source). The day's commemorations come from the app's Synaxarion.kt (names only; no
prayers or saints' lives). Churches that keep their hram on a fixed date come from places.db.

    python tools/build_calendar_pages.py <places.db> <Hramuri.kt> <Synaxarion.kt>

Run after tools/build_pages.py (it keeps the /calendar/ lines of sitemap.xml).
"""
import html
import json
import re
import shutil
import sys
from datetime import date, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import sqlite3

import build_pages as bp

e = html.escape
SITE, ROOT, PLAY = bp.SITE, bp.ROOT, bp.PLAY
OUT = ROOT / "calendar"
DAYS = {"luni", "marți", "miercuri", "joi", "vineri", "sâmbătă", "duminică"}
RANK = {"imparateasca": "Praznic împărătesc", "cruce_rosie": "Cruce roșie", "cruce_neagra": "Cruce neagră",
        "cruce_albastra": "Cruce albastră"}
MAX_CHURCHES = 40


def load_synaxarion(path):
    """The Kotlin lists, month by month: 12 lists of day strings."""
    src = Path(path).read_text(encoding="utf-8")
    body = src.split("private val DAYS", 1)[1]
    months = re.split(r"//\s*(?:Ianuarie|Februarie|Martie|Aprilie|Mai|Iunie|Iulie|August|Septembrie|Octombrie|Noiembrie|Decembrie)\s*\n", body)[1:]
    out = [re.findall(r'^\s*"(.*)",?\s*$', m, re.M) for m in months]
    assert len(out) == 12 and all(28 <= len(m) <= 31 for m in out), [len(m) for m in out]
    return out


def shell(title, desc, path, crumbs, body):
    up = "../" * (path.count("/") + 1)
    trail = " › ".join(f'<a href="{h}">{e(t)}</a>' for t, h in crumbs)
    return f"""<!doctype html>
<html lang="ro">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{SITE}/{path}/">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<link rel="stylesheet" href="{up}assets/place.css">
</head>
<body>
<main>
<article class="card">
<div class="kicker">{trail}</div>
{body}
<a class="button primary" href="{PLAY}">Calendarul ortodox în aplicația Biserici și Mănăstiri (gratuită)</a>
<p class="note">În aplicație: sfântul zilei, zilele de nume, notificarea de seară și harta bisericilor din jurul tău.</p>
</article>
<footer>
<p>Calendar calculat pentru stilul nou; regulile de dezlegare sunt simplificate, verifică și calendarul oficial al Patriarhiei Române. Date despre biserici: © <a href="https://www.openstreetmap.org/copyright">OpenStreetMap contributors</a> (ODbL), Wikidata.</p>
<p><a href="{up}calendar/">Calendar</a> · <a href="{up}lacasuri/">Biserici și mănăstiri</a> · <a href="{up}privacy/">Confidențialitate</a></p>
</footer>
</main>
</body>
</html>
"""


def pretty(d):
    return f"{d.day} {bp.MONTHS[d.month - 1]} {d.year}"


def main():
    db, kotlin, syn = sys.argv[1:4]
    days = json.load(open(ROOT / "tools/calendar_2026_2028_stil_nou.json", encoding="utf-8"))["zile"]
    synax = load_synaxarion(syn)
    patterns = bp.load_hramuri(kotlin)
    con = sqlite3.connect(db)
    con.row_factory = sqlite3.Row
    by_when = {}
    for p in con.execute("select * from places where parent_id is null"):
        for _, when in bp.detect(patterns, p["dedication"], p["name"]):
            by_when.setdefault(when, []).append(p)
    if OUT.exists():
        shutil.rmtree(OUT)
    urls = [f"{SITE}/calendar/"]
    months = {}
    for z in days:
        d = date.fromisoformat(z["data"])
        months.setdefault((d.year, d.month), []).append((d, z))
    for (y, m), items in months.items():
        mkey = f"{y}-{m:02d}"
        rows = []
        for d, z in items:
            saints = synax[d.month - 1][d.day - 1].split("; ")
            path = f"calendar/{d.isoformat()}"
            feasts = [f for f in z["sarbatori"]]
            names = [f["nume"] for f in feasts] or saints[:1]
            title_name = names[0]
            red = " · zi roșie" if z["zi_rosie"] else ""
            rows.append(f'<li><a href="../{d.isoformat()}/">{d.day} {bp.MONTHS[m - 1]}, {z["zi_saptamana"]}</a>'
                        f' <span class=muted>· {e(title_name)}{red}</span></li>')
            facts = []
            if feasts:
                facts.append(("Sărbătoare", "<br>".join(f'{e(f["nume"])} <span class=muted>· {RANK.get(f["rang"], "")}</span>'.replace(' <span class=muted>· </span>', '') for f in feasts)))
            facts.append(("Sfinții zilei", "<br>".join(e(s) for s in saints)))
            if z.get("perioada_eticheta"):
                facts.append(("Perioada", e(z["perioada_eticheta"])))
            if z.get("post_eticheta"):
                facts.append(("Post", e(z["post_eticheta"])))
            when = f"{d.day} {bp.MONTHS[m - 1]}"
            ch = sorted(by_when.get(when, []), key=lambda p: bp.fold(p["name"] or ""))
            church_html = ""
            if ch:
                lis = "".join(f'<li><a href="../../b/{bp.slug(p["id"])}/">{e(p["name"] or bp.KIND[p["type"]])}</a>'
                              f' <span class=muted>· {e(bp.place_of(p))}</span></li>' for p in ch[:MAX_CHURCHES])
                more = f"<p class=muted>și încă {len(ch) - MAX_CHURCHES} în aplicație</p>" if len(ch) > MAX_CHURCHES else ""
                church_html = f"<h2>Biserici care își prăznuiesc astăzi hramul</h2><ul class=list>{lis}</ul>{more}"
            fx = "\n".join(f"<div class=row><div class=label>{k}</div><div>{v}</div></div>" for k, v in facts)
            prev, nxt = d - timedelta(days=1), d + timedelta(days=1)
            nav = "<p class=muted>"
            if prev.isoformat() in {x["data"] for x in days[:0]} or True:
                pass
            nav += (f'<a href="../{prev.isoformat()}/">← {prev.day} {bp.MONTHS[prev.month - 1]}</a> · '
                    f'<a href="../{nxt.isoformat()}/">{nxt.day} {bp.MONTHS[nxt.month - 1]} →</a></p>')
            title = f"Calendar ortodox {pretty(d)}: {title_name}"
            desc = f"{z['zi_saptamana'].capitalize()}, {pretty(d)}: {'; '.join(saints[:2])}." + (f" {z['post_eticheta']}." if z.get("post_eticheta") else "")
            dd = ROOT / path
            dd.mkdir(parents=True, exist_ok=True)
            (dd / "index.html").write_text(shell(
                title + " · Biserici și Mănăstiri", desc, path,
                [("Calendar", "../"), (f"{bp.MONTHS[m - 1].capitalize()} {y}", f"../{mkey}/")],
                f"<h1>{z['zi_saptamana'].capitalize()}, {pretty(d)}</h1><p class=local>{e(title_name)}</p>"
                f'<div class="facts">{fx}</div>{church_html}{nav}'), encoding="utf-8")
            urls.append(f"{SITE}/{path}/")
        path = f"calendar/{mkey}"
        (ROOT / path).mkdir(parents=True, exist_ok=True)
        (ROOT / path / "index.html").write_text(shell(
            f"Calendar ortodox {bp.MONTHS[m - 1]} {y} · Biserici și Mănăstiri",
            f"Calendarul ortodox pe {bp.MONTHS[m - 1]} {y}: sfântul zilei, sărbători și posturi, zi cu zi.", path,
            [("Calendar", "../")], f"<h1>Calendar ortodox, {bp.MONTHS[m - 1]} {y}</h1><ul class=list>{''.join(rows)}</ul>"), encoding="utf-8")
        urls.append(f"{SITE}/{path}/")
    idx = "".join(f'<li><a href="{y}-{m:02d}/">{bp.MONTHS[m - 1].capitalize()} {y}</a></li>' for (y, m) in months)
    (OUT).mkdir(exist_ok=True)
    (OUT / "index.html").write_text(shell(
        "Calendar ortodox 2026–2028 · Biserici și Mănăstiri",
        "Calendarul ortodox (stil nou) pe zile: sfântul zilei, sărbători, posturi și bisericile care își prăznuiesc hramul.",
        "calendar", [("Biserici și Mănăstiri", "../")], f"<h1>Calendar ortodox 2026–2028</h1><ul class=list>{idx}</ul>"), encoding="utf-8")
    # Keep sitemap.xml in sync: drop old calendar entries, add the new ones.
    sm = ROOT / "sitemap.xml"
    lines = [l for l in sm.read_text(encoding="utf-8").splitlines() if "/calendar/" not in l and l != "</urlset>"]
    lines += [f"<url><loc>{u}</loc></url>" for u in urls] + ["</urlset>"]
    sm.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"{len(urls)} calendar pages")


if __name__ == "__main__":
    main()

"""The page with numbers and thanks, and the feed. Standard library only, called by build.py."""
from __future__ import annotations

import html
import json
import re
import urllib.parse
from collections import Counter
from pathlib import Path

PEOPLE = json.loads((Path(__file__).resolve().parent.parent / "people.json").read_text(encoding="utf-8"))   # old names from Discord
MONTHS, FEED = 12, 50
esc = lambda s: html.escape(str(s), quote=True)


def solved_on(r: dict) -> str:
    return "" if r["light"] != "solved" else r["closed"] or next((h["date"] for h in reversed(r["history"]) if h["status"] == r["status"]), "")


def months(rows: list[dict]) -> list[tuple[str, int, int]]:
    """The last months without a gap: month, reported, solved."""
    new, done = (Counter(d[:7] for r in rows if (d := day(r))) for day in (lambda r: r["created"], solved_on))
    if not new and not done:
        return []
    (y, m), out = map(int, max([*new, *done]).split("-")), []
    first = min([*new, *done])
    while len(out) < MONTHS and f"{y}-{m:02}" >= first:
        k = f"{y}-{m:02}"
        out.append((k, new[k], done[k]))
        y, m = (y, m - 1) if m > 1 else (y - 1, 12)
    return out[::-1]


def thanks(rows: list[dict]) -> list[tuple[str, int, int]]:
    """Name, reports, tests. Rejected reports and duplicates do not count, nor do the bots."""
    who = lambda n: PEOPLE.get(n, n)
    wrote = Counter(who(r["reporter"]) for r in rows if r["kind"] != "test plan" and r["light"] not in ("rejected", "duplicate"))
    tested = Counter(who(a["by"]) for r in rows for a in r["again"]) + Counter(who(x["by"]) for r in rows for p in r["points"] for x in p["results"])
    names = [n for n in {*wrote, *tested} if n and not n.endswith("[bot]")]
    return sorted(((n, wrote[n], tested[n]) for n in names), key=lambda x: (-x[1] - x[2], x[0].casefold()))


def page(rows: list[dict], T) -> str:
    rows = [r for r in rows if r["kind"] != "test plan"] + [r for r in rows if r["kind"] == "test plan"]
    count = Counter(r["light"] for r in rows if r["kind"] != "test plan")
    people, by_month = thanks(rows), months([r for r in rows if r["kind"] != "test plan"])
    tile = lambda n, label: f'<div class="tile"><span>{T(label)}</span><b>{n}</b></div>'
    out = ('<div class="tiles">' + tile(sum(count.values()), "Reports") + tile(sum(count[x] for x in ("new", "seen", "question", "in progress", "partly fixed", "tester fixed")), "Still open")
           + tile(count["solved"], "Solved") + tile(len(people), "People who helped") + "</div>")
    if by_month:
        top = max(max(a, b) for _, a, b in by_month)
        col = lambda n, kind: f'<i class="{kind}" style="height:{100 * n / top:.1f}%"></i>'
        bars = "".join(f'<div class="month" tabindex="0"><div class="cols">{col(a, "in")}{col(b, "done")}</div><span>{k}</span><div class="tip"><b>{k}</b><br>{T("Reported")}: {a}<br>{T("Solved")}: {b}</div></div>' for k, a, b in by_month)
        table = "".join(f"<tr><td>{k}</td><td>{a}</td><td>{b}</td></tr>" for k, a, b in by_month)
        out += (f'<section><h2>{T("Reported and solved per month")}</h2><p class="key"><i class="in"></i>{T("Reported")} <i class="done"></i>{T("Solved")}</p><div class="chart"><span class="max">{top}</span>{bars}</div>'
                f'<details><summary>{T("As a table")}</summary><table><tr><th>{T("Month")}</th><th>{T("Reported")}</th><th>{T("Solved")}</th></tr>{table}</table></details></section>')
    tags = Counter(t for r in rows for t in r["tags"] if t != "Bug").most_common()
    if tags:
        out += f'<section><h2>{T("What the reports are about")}</h2><div class="bars">' + "".join(
            f'<a href="index.html#{esc(urllib.parse.urlencode({"tag": t}))}"><span>{esc(t)}</span><span class="track"><i style="width:{100 * n / tags[0][1]:.1f}%"></i><b>{n}</b></span></a>' for t, n in tags) + "</div></section>"
    if people:
        out += (f'<section id="thanks"><h2>💛 {T("Thank you!")}</h2><p>{T("Every report and every test makes the mod better.")}</p><div class="wide"><table><tr><th>{T("Name")}</th><th>{T("Reports")}</th><th>{T("Tests")}</th></tr>'
                + "".join(f"<tr><td>{esc(n)}</td><td>{a}</td><td>{b}</td></tr>" for n, a, b in people)
                + f'</table></div><p class="mut">{T("Tests are answers with <b>works now</b> or <b>still there</b> and points of test plans. Rejected and duplicate reports do not count.")}</p></section>')
    return f'<h1>{T("Numbers and thanks")}</h1>{out if rows else "<p>" + T("Nothing yet.") + "</p>"}'


def feed(rows: list[dict], home: str) -> str:
    """Atom: new reports and solved ones, newest first."""
    clean = lambda s: html.escape(re.sub(r"[^\t\n\r\x20-\ud7ff\ue000-\ufffd\U00010000-\U0010ffff]", "", " ".join(str(s).split())))
    news = [(r["created"], 0, r) for r in rows] + [(d, 1, r) for r in rows if (d := solved_on(r))]
    news.sort(key=lambda x: (x[0], x[2]["number"], x[1]), reverse=True)
    out = ""
    for day, done, r in news[:FEED]:
        url, what = f'{home}report/{r["number"]}.html', "Solved" if done else {"bug": "New bug", "suggestion": "New suggestion", "test plan": "New test plan"}[r["kind"]]
        text = (f'In version {r["fixed_in"]}. ' if done and r["fixed_in"] else "") + (r["summary"] or r["idea"])[:400]
        out += (f'<entry><id>{url}#{"solved-" + day if done else "new"}</id><title>{what}: {clean(r["title"])} (#{r["number"]})</title><link href="{url}"/><updated>{day}T00:00:00Z</updated>'
                f'<author><name>{clean(r["reporter"]) or "unknown"}</name></author><summary>{clean(text)}</summary></entry>\n')
    return (f'<?xml version="1.0" encoding="utf-8"?>\n<feed xmlns="http://www.w3.org/2005/Atom"><id>{home}</id><title>STNH Reports</title><link href="{home}"/><link rel="self" href="{home}feed.xml"/>'
            f'<updated>{news[0][0] if news else "2026-12-26"}T00:00:00Z</updated>\n{out}</feed>\n')


CSS = """.foot{max-width:1120px;margin:auto;padding:0 16px 32px;display:flex;flex-wrap:wrap;gap:6px 18px;color:var(--mut)}
.tiles{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:12px;margin:14px 0}.tile{background:var(--card);border:1px solid var(--line);border-radius:10px;box-shadow:var(--sh);padding:12px 18px}.tile span{color:var(--mut)}.tile b{display:block;font-size:2rem;line-height:1.2}
:root{--in:#257de0;--done:#008a17}:root[data-theme=dark]{--in:#338ced;--done:#0aac23}@media(prefers-color-scheme:dark){:root:not([data-theme=light]){--in:#338ced;--done:#0aac23}}
.key{margin:0 0 8px}.key i{display:inline-block;width:12px;height:12px;border-radius:3px;margin:0 6px 0 0}.key i.done{margin-left:14px}i.in,.bars i{background:var(--in)}i.done{background:var(--done)}
.chart{position:relative;display:flex;border-top:1px dashed var(--line);margin:18px 0 10px}.chart .max{position:absolute;top:-1.5em;right:0;color:var(--mut);font-size:.85rem}.month{position:relative;flex:1 1 0;max-width:110px;min-width:0;text-align:center;font-size:.8rem;color:var(--mut)}.month:hover,.month:focus{background:var(--soft)}
.cols{height:180px;display:flex;align-items:flex-end;justify-content:center;gap:2px;border-bottom:1px solid var(--mut)}.cols i{width:min(24px,40%);border-radius:4px 4px 0 0}.month>span{display:block;padding-top:4px;overflow-wrap:anywhere}
.tip{display:none;position:absolute;z-index:5;bottom:100%;left:0;background:var(--card);color:var(--fg);border:1px solid var(--line);border-radius:8px;box-shadow:0 4px 14px #0004;padding:6px 12px;white-space:nowrap;text-align:left;font-size:.88rem}.month:hover .tip,.month:focus .tip{display:block}.month:nth-last-child(-n+3):not(:nth-child(-n+3)) .tip{left:auto;right:0}
.bars a{display:grid;grid-template-columns:minmax(110px,190px) 1fr;gap:12px;align-items:center;padding:4px 0;color:inherit;text-decoration:none}.bars a:hover{background:var(--soft)}.track{display:flex;align-items:center;gap:8px;padding-right:44px}.bars i{height:18px;border-radius:0 4px 4px 0;flex:none}
table{border-collapse:collapse}td,th{padding:6px 24px 6px 0;text-align:left;border-bottom:1px solid var(--line)}td:first-child{overflow-wrap:anywhere}td:not(:first-child),th:not(:first-child){text-align:right;font-variant-numeric:tabular-nums}@media(max-width:600px){.bars a{grid-template-columns:130px 1fr}}"""

"""Builds the overview page from the issues of this repository. Python standard library only."""
from __future__ import annotations

import argparse
import hashlib
import html
import json
import os
import re
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

import argus
import dev
import form
import howto
import plan
import plans
import stats

ROOT = Path(__file__).resolve().parent.parent
# Changes with every change of the design, the scripts or the languages. Otherwise browsers show a new page with the old files for a while
NOW = hashlib.sha256(b"".join(f.read_bytes() for d, kind in (("tools", "*.py"), ("tools", "*.js"), ("lang", "*.json")) for f in sorted((ROOT / d).glob(kind)))).hexdigest()[:10]
CHANGES = json.loads((ROOT / "changes.json").read_text(encoding="utf-8"))        # what is new on this site, newest first. In English and German
LABELS = json.loads((ROOT / "labels.json").read_text(encoding="utf-8"))          # the only list of status, traffic light and tags
STATUS = {x["name"][8:]: x for x in LABELS if x["name"].startswith("status: ")}
AI = {x["name"][4:]: x for x in LABELS if x["name"].startswith("ai: ")}                     # triage.py sets it from the text, the team takes it away
FOUND = ("I saw it in the game", "I found it in the files or in a log", "An AI or a tool told me. I have not checked it")      # answers to “Found by” in form.py
SEVERITY = {x["name"][10:]: x for x in LABELS if x["name"].startswith("severity: ")}      # only the team sets it, most reports have none
TAGS = [x["name"][5:] for x in LABELS if x["name"].startswith("tag: ")]
LIGHTS = {x["light"]: x["color"] for x in STATUS.values()}
SYMBOL = {"new": "●", "seen": "◉", "question": "?", "in progress": "→", "partly fixed": "◐", "tester fixed": "✓?", "solved": "✓", "rejected": "✗", "duplicate": "="}
DONE = [s for s, x in STATUS.items() if x["light"] in ("solved", "rejected", "duplicate")]      # a closed issue has one of these
OLD_STATUS = {w[8:]: s for s, x in STATUS.items() for w in x["was"]}
LANGUAGES = ("de", "fr", "fi", "es", "it", "pt", "pl", "ru", "cy")      # order in the menu, English is first. The others follow
EDITION = ("release", "beta")
OLD_AREA = {"events / code": "Event", "ships / graphics": "3D (Models)"} | {w[6:]: x["name"][5:] for x in LABELS for w in x.get("was", []) if w.startswith("area: ")}
IMAGE = re.compile(r'!\[[^\]]*\]\((https://[^)\s]+)\)|<img[^>]*?src="(https://[^"]+)"[^>]*>')
LINK = re.compile(r"\[([^\]\n]+)\]\((https://github\.com/(?:user-attachments/files/|[\w.\-]+/[\w.\-]+/(?:blob|files)/)[\w./%\-]+)\)")
DATE = re.compile(r"\d{4}-\d\d-\d\d\Z")
EVENT_ID = re.compile(r"(?<![\w./])[A-Za-z]\w*_\w+\.\d+\b(?!\.\w)")
KEY = re.compile(r"(?<![\w./])(?!(?:has|is|any|every|random)_)[A-Za-z]+(?:_[A-Za-z0-9]+){2,}\b(?!\.(?:txt|yml|gui|gfx|csv|dds|log|md)\b|/)", re.I)
COMMON = 3                                                   # a key in more reports than this says nothing about a report
SIMILAR, REMINDER, CRASH = "<!-- similar -->", "<!-- reminder -->", "<!-- crash -->"  # mark the comments of the bot, see triage.py and remind.py
KINDS = {"suggestion": "[Suggestion]", "test plan": "[Test plan]"}      # everything else is a bug report
AGAIN = re.compile(r"^[ \t]*\**(works now|still there)\b\**[ \t.:,!-]*(?:in[ \t]+)?`?([0-9a-f]{6,12}\b)?", re.I | re.M)
TO_TEST = ("fixed in dev", "pending beta testing", "fixed")
PARTLY = "partly fixed"                                     # the same, if a comment says “works now” and “still there”
TESTER = "tester says fixed"                                # set by triage.py after a “works now”, the report stays open
NOTE = re.compile(r"https://github\.com/[\w.-]+/[\w.-]+/issues/\d+#issuecomment-\d+")
DISCORD = re.compile(r"https://discord\.com/channels/[\d/]+\Z")
SAFE_IMAGE = re.compile(r"https://(?:github\.com/user-attachments/|user-images\.githubusercontent\.com/|raw\.githubusercontent\.com/)[\w./%\-?=&]+\Z")


def fetch_pages(url: str, token: str) -> list[dict]:
    out, page = [], 1
    while True:
        req = urllib.request.Request(f"{url}{'&' if '?' in url else '?'}per_page=100&page={page}",
                                     headers={"Accept": "application/vnd.github+json", **({"Authorization": f"Bearer {token}"} if token else {})})
        with urllib.request.urlopen(req, timeout=60) as r:
            got = json.load(r)
        out += got
        if len(got) < 100:
            return out
        page += 1


def fetch(repo: str, token: str, notes: bool = False) -> list[dict]:
    """All reports. notes: with their comments and their history."""
    api = f"https://api.github.com/repos/{repo}/issues"
    out = [i for i in fetch_pages(f"{api}?state=all", token) if "pull_request" not in i]
    if notes:
        by = {}
        for c in fetch_pages(f"{api}/comments?sort=created&direction=asc", token):
            by.setdefault(c["issue_url"].rsplit("/", 1)[1], []).append(c)
        for i in out:
            i["notes"] = by.get(str(i["number"]), [])
        past = {}
        for e in fetch_pages(f"{api}/events", token):
            if e.get("event") == "labeled" and e.get("issue"):
                past.setdefault(e["issue"]["number"], []).append(e)
        for i in out:
            i["events"] = past.get(i["number"], [])
    return out


def sections(body: str) -> dict[str, str]:
    """GitHub writes a form as '### Label' followed by the answer."""
    parts = re.split(r"^### +(.+?)\s*$", re.sub(r"<!--.*?-->", "", (body or "").replace("\r\n", "\n"), flags=re.S), flags=re.M)
    out = {k.strip().lower(): v.strip() for k, v in zip(parts[1::2], parts[2::2])}
    if parts[0].strip():
        out.setdefault("summary", parts[0].strip())
    return {k: v for k, v in out.items() if v and v not in ("_No response_", "None")}      # GitHub writes both for an empty field


def label(issue: dict, kind: str) -> str:
    return next((x["name"].split(":", 1)[1].strip() for x in issue.get("labels", []) if x["name"].startswith(kind + ":")), "")


def status_name(s: str) -> str:
    """Our name for a status, also from the name in Discord or in the tool. Empty = unknown."""
    s = " ".join(s.split()).casefold()
    return OLD_STATUS.get(s) or next((n for n, x in STATUS.items() if s and s in (n, x["show"].casefold(), x["tool"].casefold())), "")


def tags_in(body: str) -> list[str]:
    """Tags in the text of a report: from the form, or from a line “Tags: Bug, Event”. Unknown ones are left out."""
    s = sections(body)
    line = re.search(r"^\**Tags:\**[ \t]*(.+)$", body or "", flags=re.M | re.I)
    want = [t.strip().casefold() for t in (s.get("tags") or (line[1] if line else "")).split(",")]
    area = s.get("area", "").lower()
    return [t for t in TAGS if t.casefold() in want] or ([OLD_AREA[area]] if area in OLD_AREA else [])


def kind_of(issue: dict) -> str:
    """“bug”, or one of KINDS from the label or the title."""
    own = label(issue, "kind")
    return own if own in KINDS else next((k for k, start in KINDS.items() if issue["title"].lower().startswith(start.lower())), "bug")


FIELDS = (("summary", "Summary"), ("problem", "Problem"), ("now", "Now"), ("idea", "Suggestion"), ("why", "Why"), ("cause", "Cause"), ("fix", "Suggested fix"), ("images", "Screenshots"))
FACTS = (("found", "Found by"), ("where", "What / Where"), ("mode", "Game mode"), ("os", "OS"), ("store", "Store"), ("gpu", "Graphics card"), ("ram", "RAM"), ("map", "Map"), ("settings", "Game settings"), ("empire", "Empire"), ("year", "Year"), ("recent_action", "Recent action"), ("recent_event", "Recent event"),
         ("save", "Save game"), ("save_start", "Mod version at the start of the save game"))


def names_in(text: str) -> set[str]:
    """Event IDs and keys in a text, to find reports about the same thing."""
    return {m.lower() for m in EVENT_ID.findall(text) + KEY.findall(text)}


def history(issue: dict) -> list[dict]:
    """When the status changed, oldest first."""
    out = []
    for e in sorted(issue.get("events", []), key=lambda e: e["created_at"]):
        name = e["label"]["name"]
        status = status_name(name[8:]) if name.startswith("status: ") else ""
        if status and (not out or out[-1]["status"] != status):
            out.append({"date": e["created_at"][:10], "at": e["created_at"], "status": status})
    return out


def retests(issue: dict, way: list[dict]) -> list[dict]:
    """Comments that start a line with “works now” or “still there”. The last word of a person counts, and only what was written after the last fix."""
    # A “still there” sets the status back from TESTER to “pending beta testing”. That is no new fix, so the answers before it still count
    since = max((h["at"] for before, h in zip([{"status": ""}, *way], way) if h["status"] in TO_TEST and (before["status"], h["status"]) != (TESTER, "pending beta testing")), default="")
    out = {}
    for c in issue.get("notes", []):
        found = AGAIN.findall(c.get("body") or "")
        if found and c["created_at"] >= since:
            who = (c.get("user") or {}).get("login", "")
            out[who] = {"by": who, "works": found[-1][0].lower() == "works now", "version": found[-1][1], "date": c["created_at"][:10]}
    return list(out.values())


def report(issue: dict) -> dict:
    s = sections(issue.get("body") or "")
    status, closed = status_name(label(issue, "status")), issue["state"] == "closed"
    if not status or (status not in DONE and closed):
        status = {"not_planned": "rejected", "duplicate": "duplicate"}.get(issue.get("state_reason") or "", "fixed") if closed else "open"
    login = (issue.get("user") or {}).get("login", "")
    bot = login == "github-actions[bot]"                     # only imported reports may name another reporter
    version = s.get("mod version", "")
    listed = re.match(r"(.+?) \((release|beta)\)\Z", version)
    version = listed[1] if listed else version
    edition = (label(issue, "edition") or (listed[2] if listed else s.get("edition", ""))).lower()   # the version knows better than the old field "Edition"
    edition = "release" if edition == "public" else edition
    pick = lambda value, other: s.get(other, "") if value.lower() in ("", "other") else value
    kind, way = kind_of(issue), history(issue)
    return {"number": issue["number"], "title": re.sub(r"^\[(?:Bug|Suggestion|Test plan)\]", "", issue["title"], flags=re.I).strip(), "kind": kind,
            "status": status, "light": STATUS[status]["light"], "severity": rank if (rank := label(issue, "severity")) in SEVERITY and kind == "bug" else "", "ai": mark if (mark := label(issue, "ai")) in AI else "", "tags": [t for t in [x["name"][5:] for x in issue.get("labels", []) if x["name"].startswith("tag: ")] or tags_in(issue.get("body") or "") if (kind, t) != ("suggestion", "Bug")],
            "edition": edition if edition in EDITION else "", "mod_version": pick(version, "other mod version")[:60], "game_version": pick(s.get("stellaris version", ""), "other stellaris version")[:30],
            "fixed_in": s.get("fixed in", "")[:60] if status in (*TO_TEST, PARTLY, TESTER) else "", "closed": (issue.get("closed_at") or "")[:10] if closed else "",
            "reporter": s["reported by"][:60] if bot and s.get("reported by") else login, "bot": bot, "at": [issue["created_at"], issue["updated_at"]], "created": s["reported on"] if bot and DATE.match(s.get("reported on", "")) else issue["created_at"][:10], "updated": issue["updated_at"][:10],
            "comments": issue.get("comments", 0), "too": (issue.get("reactions") or {}).get("+1", 0), "history": way, "again": retests(issue, way) if kind == "bug" else [], "points": plans.read(s.get("points", ""), issue.get("notes", [])) if kind == "test plan" else [], "url": issue["html_url"],
            "discord": s.get("discord", "") if DISCORD.match(s.get("discord", "")) else "",
            **{k: s.get(n.lower(), "") for k, n in FIELDS + FACTS},
            "files": [{"name": m[1], "url": m[2]} for m in LINK.finditer(s.get("attachments", ""))],
            "last_note": next((u for c in reversed(issue.get("notes", [])) if NOTE.fullmatch(u := c.get("html_url") or "")), ""),       # the comment field stands right below it
            "notes": [{"by": (c.get("user") or {}).get("login", ""), "team": c.get("author_association") in ("OWNER", "MEMBER", "COLLABORATOR"), "date": c["created_at"][:10], "text": c.get("body") or ""} for c in issue.get("notes", []) if not (c.get("body") or "").startswith((SIMILAR, REMINDER, CRASH, plans.CHANGED))]}


def connect(rows: list[dict], versions: dict):
    """Adds what a report alone does not know: related reports, and whether there is a newer version."""
    where = {}
    for r in rows:
        for n in names_in(" ".join(r[k] for k in ("title", "summary", "problem", "cause", "idea", "where", "recent_event")) + " " + " ".join(p["title"] + " " + p["steps"] for p in r["points"])):
            where.setdefault(n, []).append(r["number"])
    for r in rows:
        r["related"] = sorted({x for there in where.values() if r["number"] in there and len(there) <= COMMON for x in there} - {r["number"]})
        r["old_version"] = r["kind"] == "bug" and r["light"] in ("new", "seen") and r["mod_version"] in versions.get(r["edition"], [])[1:]


def similar(rows: list[dict], r: dict) -> list[dict]:
    """Reports that name the same event or key in the title or summary. Stricter than related, because the tester gets a comment."""
    main = lambda x: names_in(" ".join((x["title"], x["summary"], x["idea"], x["where"])))
    return [x for x in rows if x["number"] != r["number"] and main(x) & main(r)][:5]


def pictures(s: str) -> list[str]:
    """Only pictures from GitHub."""
    return [u for m in IMAGE.finditer(s) if SAFE_IMAGE.match(u := m[1] or m[2])]


def first_picture(r: dict) -> str:
    return next(iter(pictures("\n".join(r[k] for k in ("images", "problem", "summary", "now", "idea")))), "")


def text(s: str) -> str:
    """User text as HTML: everything escaped, only code, bold, line breaks and GitHub images survive."""
    out = ""
    for n, part in enumerate(re.split(r"^```[^\n]*\n(.*?)\n?^```[ \t]*$", IMAGE.sub("", s).strip(), flags=re.M | re.S)):
        part = html.escape(part)
        if n % 2:
            out += f"<pre>{part}</pre>"
        elif part.strip():
            part = re.sub(r"\*\*([^*\n]+)\*\*", r"<b>\1</b>", re.sub(r"`([^`\n]+)`", r"<code>\1</code>", part.strip("\n")))
            out += f'<div class="text">{part}</div>'
    return out + "".join(f'<a href="{html.escape(u)}"><img loading="lazy" alt="Screenshot" src="{html.escape(u)}"></a>' for u in pictures(s))


CSS = """:root{color-scheme:light dark;--bg:#eef1f6;--fg:#1a1f29;--mut:#566172;--card:#fff;--line:#d6dce6;--acc:#0b5cad;--soft:#f3f6fa;--sh:0 1px 2px #1a1f2914,0 4px 14px #1a1f290d}
:root[data-theme=dark]{color-scheme:dark;--bg:#0b0f18;--fg:#e6eaf2;--mut:#9ba7b8;--card:#141a26;--line:#28324a;--acc:#86bdff;--soft:#1b2333;--sh:none}:root[data-theme=light]{color-scheme:light}
@media(prefers-color-scheme:dark){:root:not([data-theme=light]){--bg:#0b0f18;--fg:#e6eaf2;--mut:#9ba7b8;--card:#141a26;--line:#28324a;--acc:#86bdff;--soft:#1b2333;--sh:none}}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--fg);font:16px/1.55 system-ui,sans-serif}main{max-width:1120px;margin:auto;padding:20px 16px 48px}a{color:var(--acc)}:focus-visible{outline:3px solid var(--acc);outline-offset:2px}
.top{color:#fff;background:radial-gradient(circle at 60% 16%,#fff 0.6px,#0000 1.4px),radial-gradient(circle at 87% 89%,#ffe9c4 0.6px,#0000 1.4px),radial-gradient(circle at 11% 15%,#ffe9c4 0.6px,#0000 1.4px),radial-gradient(circle at 49% 95%,#ffe9c4 0.6px,#0000 1.4px),radial-gradient(circle at 55% 10%,#fff 0.6px,#0000 1.4px),radial-gradient(circle at 15% 9%,#ffe9c4 0.6px,#0000 1.4px),radial-gradient(circle at 50% 8%,#ffe9c4 0.6px,#0000 1.4px),radial-gradient(circle at 29% 85%,#fff 0.6px,#0000 1.4px),radial-gradient(circle at 51% 13%,#fff 0.6px,#0000 1.4px),radial-gradient(circle at 91% 5%,#cfe0ff 0.6px,#0000 1.4px),radial-gradient(circle at 63% 9%,#cfe0ff 0.6px,#0000 1.4px),radial-gradient(circle at 95% 8%,#fff 0.6px,#0000 1.4px),radial-gradient(circle at 98% 87%,#fff 0.6px,#0000 1.4px),radial-gradient(circle at 11% 9%,#ffe9c4 0.6px,#0000 1.4px),radial-gradient(circle at 11% 20%,#cfe0ff 0.6px,#0000 1.4px),radial-gradient(circle at 9% 17%,#ffe9c4 0.6px,#0000 1.4px),radial-gradient(circle at 75% 9%,#fff 0.6px,#0000 1.4px),radial-gradient(circle at 35% 95%,#ffe9c4 0.6px,#0000 1.4px),radial-gradient(circle at 74% 85%,#fff 1px,#0000 1.8px),radial-gradient(circle at 21% 95%,#ffe9c4 1px,#0000 1.8px),radial-gradient(circle at 67% 7%,#ffe9c4 1px,#0000 1.8px),radial-gradient(circle at 47% 87%,#fff 1px,#0000 1.8px),radial-gradient(circle at 74% 90%,#fff 1px,#0000 1.8px),radial-gradient(circle at 56% 8%,#cfe0ff 1px,#0000 1.8px),radial-gradient(circle at 35% 85%,#ffe9c4 1px,#0000 1.8px),radial-gradient(circle at 37% 8%,#fff 1px,#0000 1.8px),radial-gradient(circle at 49% 91%,#ffe9c4 1.4px,#0000 2.2px),radial-gradient(circle at 32% 7%,#fff 1.4px,#0000 2.2px),radial-gradient(circle at 98% 92%,#ffe9c4 1.4px,#0000 2.2px),radial-gradient(ellipse at 80% 130%,#2c4f9e,#0000 60%),linear-gradient(120deg,#0a1128,#14224a)}
.top>div{max-width:1120px;margin:auto;padding:22px 16px;display:flex;flex-wrap:wrap;align-items:center;gap:8px 12px}.top a{color:#fff}.top .home{font-size:1.45rem;font-weight:700;text-decoration:none}.top .home small{display:block;font-size:.88rem;font-weight:400;color:#c3cfea}
.top .home{margin-right:auto}.top nav{flex-basis:100%;margin-left:-8px;display:flex;flex-wrap:wrap;gap:6px 12px;align-items:center}#lang{position:relative}#lang img{width:24px;max-width:none;height:16px;border-radius:2px;margin:0;box-shadow:0 0 0 1px #0003;flex:none}#lang summary,#lang button{display:flex;align-items:center;gap:8px;cursor:pointer;white-space:nowrap}#lang summary{list-style:none;padding:7px 12px;border:1px solid #ffffff55;border-radius:8px;background:#24356b}#lang summary::-webkit-details-marker{display:none}#lang summary:after{content:"▾"}
#lang div{position:absolute;width:max-content;z-index:9;top:calc(100% + 4px);left:0;padding:4px;border:1px solid #ffffff55;border-radius:8px;background:#24356b;box-shadow:0 6px 20px #0007}#lang button{width:100%;border:0;background:none;padding:8px 12px;font-weight:400}#lang button:hover,#lang button[aria-current]{background:#ffffff2e}
.top nav>a{padding:5px 8px;border-radius:8px}.top nav>a:hover{background:#ffffff1f}.top nav>a[aria-current]{background:#fff;color:#14224a;font-weight:700;text-decoration:none}.top nav>a[aria-current]:hover{background:#fff}
.top button{font:inherit;color:#fff;background:#ffffff1f;border:1px solid #ffffff55;border-radius:8px;padding:7px 12px;cursor:pointer}.top button:hover{background:#ffffff33}.top .go{background:#ffb454;color:#1a1f29;font-weight:700;text-decoration:none;padding:8px 16px;border-radius:8px}.top .go:hover{background:#ffc577}
h1{margin:12px 0 8px;font-size:1.55rem;line-height:1.3;overflow-wrap:anywhere}h2{font-size:1.05rem;margin:0 0 6px}.mut{color:var(--mut)}.bar{display:flex;flex-wrap:wrap;gap:8px;margin:14px 0}
input,select{font:inherit;padding:8px 10px;border:1px solid var(--line);border-radius:8px;background:var(--card);color:var(--fg);max-width:100%}#find{flex:1 1 260px}.bad{border-color:#d1242f}label.rx{display:flex;align-items:center;gap:6px;white-space:nowrap}
.item{display:grid;grid-template-columns:1fr auto;gap:2px 16px;background:var(--card);border:1px solid var(--line);border-left:6px solid var(--light);border-radius:10px;box-shadow:var(--sh);padding:12px 16px;margin:10px 0;text-decoration:none;color:inherit}.item:hover{border-color:var(--acc);border-left-color:var(--light)}
.item b.t{overflow-wrap:anywhere;font-size:1.04rem}.item .side{grid-row:1/3;grid-column:2;text-align:right;white-space:nowrap;color:var(--mut);font-size:.9rem}.item .say{grid-column:1;color:var(--mut);overflow:hidden;display:-webkit-box;-webkit-line-clamp:1;-webkit-box-orient:vertical;overflow-wrap:anywhere}.item .meta{grid-column:1/3;margin-top:4px}.item.pic{grid-template-columns:1fr auto 104px}.item .thumb{grid-row:1/4;grid-column:3;align-self:center;width:104px;height:72px;object-fit:cover;margin:0;background:var(--soft)}
#list.rank{counter-reset:r}.fresh{background:var(--acc);color:var(--card);border-radius:6px;padding:1px 7px;font-size:.8rem;font-weight:700}
html:not([lang=de]) .only-de,html[lang=de] .only-en{display:none}
.rank .item:not([hidden]) b.t:before{counter-increment:r;content:counter(r) ". ";color:var(--mut)}
.tag{display:inline-block;border:1px solid var(--line);background:var(--soft);border-radius:99px;padding:0 9px;font-size:.85rem;margin:2px 6px 2px 0;white-space:nowrap}.warn{border-style:dashed;border-color:var(--mut)}
.ai{border-left:6px solid #d4a72c}.s-high{border:2px solid var(--fg);font-weight:700}.s-medium{border-color:var(--fg)}.light{background:var(--light);border-color:var(--light);color:#fff;font-weight:600}.l-new{--light:#b34700}.l-seen{--light:#f2c200}.l-question{--light:#1f3fa8}.l-in-progress{--light:#7cc8f5}.l-partly-fixed{--light:#8822ff}.l-tester-fixed{--light:#a6e3a1}.l-solved{--light:#1a7f37}.l-rejected{--light:#8c1c3a}.l-duplicate{--light:#6b747d}
.light.l-seen,.light.l-in-progress,.light.l-tester-fixed{color:#1b1f24}.lights{display:flex;flex-wrap:wrap;gap:8px;margin:6px 0 0}.lights button{font:inherit;font-weight:600;padding:6px 14px;border:0;border-radius:99px;cursor:pointer}.lights button[aria-pressed=true]{outline:3px solid var(--acc);outline-offset:2px}.lights button.none{opacity:.5}
.line{display:flex;flex-wrap:wrap;align-items:center;gap:8px}.line p{margin:0 auto 0 0}.plain{font:inherit;background:none;border:0;color:var(--acc);text-decoration:underline;cursor:pointer;padding:8px 0}
section{background:var(--card);border:1px solid var(--line);border-radius:10px;box-shadow:var(--sh);padding:14px 18px;margin:14px 0}dl{display:grid;grid-template-columns:max-content 1fr;gap:2px 16px;margin:0}dt{color:var(--mut)}dd{margin:0;overflow-wrap:anywhere}
ol.way{list-style:none;display:flex;flex-wrap:wrap;gap:6px;margin:0;padding:0}ol.way li:not(:last-child):after{content:"→";margin:0 4px;color:var(--mut)}.note{border-top:1px solid var(--line);padding:8px 0}.note:first-of-type{border:0}.point{border-top:1px solid var(--line);padding:10px 0}.point:first-of-type{border:0}.point p{margin:4px 0}ul.short{margin:4px 0;padding-left:20px}#done h2{margin-top:18px}.wrap{white-space:pre-wrap;overflow-wrap:anywhere}summary{cursor:pointer}.big{font:inherit;border:0;cursor:pointer;display:inline-block;background:#ffb54d;color:#1b1f24;font-weight:600;padding:8px 16px;border-radius:8px;text-decoration:none}
.big-picture{border:0;padding:0;margin:auto;background:none;max-width:100vw;max-height:100vh;cursor:zoom-out}.big-picture::backdrop{background:#000c}.big-picture img{display:block;max-width:96vw;max-height:94vh;margin:0;border-radius:8px}.big-picture button{position:absolute;right:8px;top:8px;width:44px;height:44px;border-radius:50%;border:1px solid #fff;background:#000b;color:#fff;font-size:18px;cursor:pointer}
.text{white-space:pre-wrap;overflow-wrap:anywhere}code{background:var(--soft);padding:1px 4px;border-radius:4px}pre{background:var(--soft);padding:10px;border-radius:6px;overflow-x:auto;font-size:.88rem}img{max-width:100%;border-radius:6px;margin-top:8px}[hidden]{display:none!important}
@media(max-height:560px){#lang div{max-height:55vh;overflow-y:auto;scrollbar-gutter:stable}}
@media(max-width:600px){.tag{white-space:normal}.mut{overflow-wrap:anywhere}dl{grid-template-columns:1fr}dd{margin-bottom:6px}select{flex:1 1 40%}.item.pic{grid-template-columns:1fr auto 72px}.item .thumb{width:72px;height:54px;grid-row:1/3}.item.pic .meta{grid-column:1/4}}"""


# The calm look: the same reports, but only a stripe of colour instead of filled labels, and one line less per report. Everyone chooses for themselves
CALM_CSS = """.item .lamp{display:none}:root[data-look=calm] .light{background:var(--soft);color:var(--fg);border:1px solid var(--line);border-left:10px solid var(--light)}
@media(min-width:601px){:root[data-look=calm] .item,:root[data-look=calm] .item.pic{grid-template-columns:16rem minmax(0,1fr) auto;align-items:center}:root[data-look=calm] .item .lamp{display:block;grid-column:1;grid-row:1/3}:root[data-look=calm] .item .lamp .tag{white-space:normal;margin:0}:root[data-look=calm] .item b.t{grid-column:2}:root[data-look=calm] .item .side{grid-column:3;grid-row:1/3}:root[data-look=calm] .item .meta{grid-column:2;margin:0}:root[data-look=calm] .item .meta .light{display:none}}
:root[data-look=calm] .item{border-left:1px solid var(--line);box-shadow:none;padding:10px 12px;margin:8px 0}:root[data-look=calm] .item:hover{border-color:var(--acc)}:root[data-look=calm] .item .say,:root[data-look=calm] .item .thumb{display:none}
:root[data-look=calm] .item .meta{font-size:.88rem;color:var(--mut)}:root[data-look=calm] .item .meta .tag:not(.light,.warn,.s-high){border:0;background:none;padding:0;margin:0;font-size:inherit}:root[data-look=calm] .item .meta .tag:not(.light,.warn,.s-high):after{content:" · ";white-space:pre}:root[data-look=calm] .item .meta b{font-weight:inherit}"""


# Before the page is drawn, otherwise a dark page flashes white. Without a choice the browser decides
THEME = """const R=document.documentElement,M=matchMedia("(prefers-color-scheme:dark)"),dark=()=>R.dataset.theme?R.dataset.theme==="dark":M.matches;try{const t=localStorage.getItem("theme");if(t==="dark"||t==="light")R.dataset.theme=t;if(localStorage.getItem("look")==="calm")R.dataset.look="calm"}catch{}
addEventListener("DOMContentLoaded",()=>{const b=document.getElementById("theme"),show=()=>{b.textContent=dark()?"☀ "+tr("Light"):"☾ "+tr("Dark")};b.addEventListener("click",()=>{R.dataset.theme=dark()?"light":"dark";try{localStorage.setItem("theme",R.dataset.theme)}catch{}show()});M.addEventListener("change",show);addEventListener("spoken",show);b.hidden=false;show()})"""


# A language with "_egg" is a joke: it knows few words, the rest stays English. It gets into the menu once somebody has typed its word into the search.
# English is in the page. lang.js holds the other languages, the script puts them in. Only our own words are marked with T, never the text of a user
LANG_SCRIPT = """const LG=window.STNH_LANG||{},pick=x=>x&&(x==="en"||LG[x])?x:"";let lang="en";try{lang=pick(localStorage.getItem("lang"))||(navigator.languages||[navigator.language]).map(x=>pick(x.slice(0,2).toLowerCase())).find(Boolean)||"en"}catch{}
const tr=s=>(LG[lang]||{})[s]||s;function speak(){document.documentElement.lang=lang==="vul"?"en":lang;for(const e of document.querySelectorAll("[data-t]"))e.innerHTML=tr(e.dataset.t);for(const e of document.querySelectorAll("[data-tt]"))e.title=tr(e.dataset.tt);for(const e of document.querySelectorAll("[data-tp]"))e.placeholder=tr(e.dataset.tp);
dispatchEvent(new Event("spoken"))}
addEventListener("DOMContentLoaded",()=>{const s=document.getElementById("lang"),up=s.dataset.up,b=s.querySelector("summary"),found=()=>{try{return(localStorage.getItem("eggs")||"").split(" ")}catch{return[]}},show=x=>`<img src="${up}flags/${x}.svg" alt="">${x==="en"?"English":LG[x]._name}`;
const set=()=>{const eggs=[lang,...found()];s.querySelector("div").innerHTML=["en",...Object.keys(LG).filter(x=>!LG[x]._egg),...Object.keys(LG).filter(x=>LG[x]._egg&&eggs.includes(x))].map(x=>`<button type="button" lang="${x}">${show(x)}</button>`).join("");b.innerHTML=show(lang);for(const o of s.querySelectorAll("button"))o.lang===lang?o.setAttribute("aria-current","true"):o.removeAttribute("aria-current")};
const choose=x=>{lang=x;try{localStorage.setItem("lang",x)}catch{}set();speak()};
const f=document.getElementById("find"),egg=()=>{const t=f.value.toLowerCase().replace(/[^a-z]/g,"");return t&&Object.keys(LG).find(x=>LG[x]._egg&&LG[x]._egg.split(" ").includes(t))};let wait;
if(f)f.addEventListener("input",()=>{clearTimeout(wait);if(egg())wait=setTimeout(()=>{const x=egg();if(!x)return;try{localStorage.setItem("eggs",[...new Set([...found(),x])].join(" ").trim())}catch{}f.value="";f.dispatchEvent(new Event("input"));choose(x)},700)});
s.addEventListener("toggle",()=>{const d=s.querySelector("div");d.style.left=0;d.style.left=Math.min(0,document.documentElement.clientWidth-8-d.getBoundingClientRect().right)+"px"});s.addEventListener("click",e=>{const o=e.target.closest("button");if(!o)return;s.open=false;choose(o.lang);b.focus()});document.addEventListener("click",e=>{if(!s.contains(e.target))s.open=false});
s.addEventListener("keydown",e=>{if(e.key==="Escape"&&s.open){s.open=false;b.focus()}});set();s.hidden=false;speak()})"""

# A click on a picture shows it big on the same page. Escape, the cross or a click anywhere closes it. With Ctrl, or without the script, the picture opens as before
ZOOM = """addEventListener("click",e=>{const a=e.target.closest&&e.target.closest("a"),i=a&&a.querySelector(":scope>img");if(!i||a.getAttribute("href")!==i.getAttribute("src")||e.ctrlKey||e.metaKey||e.shiftKey||!window.HTMLDialogElement)return;e.preventDefault();
const d=document.createElement("dialog"),b=document.createElement("button"),p=new Image();d.className="big-picture";b.type="button";b.textContent="✕";b.title=tr("Close the picture");b.setAttribute("aria-label",b.title);p.src=a.href;p.alt=i.alt;d.append(b,p);
d.addEventListener("click",()=>d.close());d.addEventListener("close",()=>{d.remove();a.focus()});document.body.append(d);d.showModal()})"""


def T(s: str, tag: str = "span") -> str:
    """Our own text that has a translation in lang/."""
    return f'<{tag} data-t="{html.escape(s, quote=True)}">{s}</{tag}>'


def T_title(s: str) -> str:
    return f'title="{html.escape(s, quote=True)}" data-tt="{html.escape(s, quote=True)}"'


def lines() -> list[tuple[str, str, str]]:
    return [(x["show"], css(x["light"]), x["description"]) for x in STATUS.values()]


def ai_in(body: str) -> str:
    """Does the report say itself that it is unchecked? The tool A.R.G.U.S. writes the two sentences, the form the answer to “Found by”."""
    s = sections(body or "")
    if s.get("found by") == FOUND[2] or s.get("summary", "").startswith("Unconfirmed suspicion:"):
        return "unchecked"
    return "cause" if s.get("cause", "").startswith("Assumption by an AI, not verified") else ""


def ranks() -> list[tuple[str, str]]:
    return [(x["show"], x["description"]) for x in SEVERITY.values()] + [("None", "Takes the severity away again.")]


def shell(title: str, body: str, repo: str, up: str = "", path: str = "", about: str = "Bugs and suggestions for Star Trek New Horizons", image: str = "", color: str = "#14224a") -> str:
    """The rest is for the preview when somebody shares the link: path of the page, text, picture, colour of the stripe on Discord."""
    here = site(repo)
    card = {"og:type": "website", "og:site_name": "STNH Reports", "og:title": title, "og:description": about, "og:url": here + path, "og:image": image or here + "preview.jpg"}
    head = "".join(f'<meta property="{k}" content="{html.escape(v, quote=True)}">' for k, v in card.items()) + f'<meta name="description" content="{html.escape(about, quote=True)}"><meta name="twitter:card" content="summary_large_image"><meta name="theme-color" content="{color}">'
    gh = f"https://github.com/{html.escape(repo, quote=True)}"
    return (f'<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{html.escape(title)}</title>{head}<link rel="icon" href="{up}icon.svg" type="image/svg+xml"><script src="{up}lang.js?v={NOW}"></script><script>{LANG_SCRIPT};{ZOOM};{THEME}</script>'
            f'<link rel="stylesheet" href="{up}style.css?v={NOW}"><link rel="alternate" type="application/atom+xml" title="STNH Reports" href="{up}feed.xml"></head><body><header class="top"><div><a class="home" href="{up}index.html">STNH Reports{T("Bugs and suggestions for Star Trek New Horizons", "small")}</a>'
            f'{dev.quick(T, T_title, lines(), ranks(), up)}<a class="go" href="{up}new.html">{T("New report")}</a>'
            f'<nav><a href="{up}index.html">{T("All reports")}</a><a href="{up}index.html#kind=suggestion">{T("Suggestions")}</a><a href="{up}index.html#kind=test+plan">{T("Test plans")}</a><a href="{up}index.html#kind=bug&amp;sort=urgent">{T("Most urgent bugs")}</a><a href="{up}versions.html"{" aria-current=" + chr(34) + "page" + chr(34) if path == "versions.html" else ""}>{T("Versions")}</a><a href="{up}howto.html"{" aria-current=" + chr(34) + "page" + chr(34) if path == "howto.html" else ""}>{T("How to report")}</a><details id="lang" data-up="{up}" hidden><summary aria-label="Language"></summary><div></div></details><button type="button" id="theme" aria-label="Light or dark" hidden></button></nav></div></header><main>{body}</main><footer class="foot"><a href="{up}stats.html">{T("Numbers and thanks")}</a><a href="{up}developers.html#comments">{T("What you can write in a comment")}</a><a href="{up}files.html">{T("Files for your report")}</a><a href="{up}argus.html">A.R.G.U.S.</a><a href="{up}developers.html">{T("For developers")}</a><a href="{up}feed.xml" {T_title("Put this address into a feed reader. It tells you about new and solved reports.")}>{T("Subscribe (feed)")}</a><a href="{up}changes.html">{T("Version")} {CHANGES[0]["version"]}</a></footer></body></html>')


css = lambda light: light.replace(" ", "-")


def pill(r: dict) -> str:
    """Traffic light, always with the word."""
    show, light = STATUS[r["status"]]["show"], r["light"]
    when = " ".join(x for x in (r["closed"] if r["status"] == "fixed" else "", f'in {r["fixed_in"]}' if r["fixed_in"] else "") if x)
    return f'<span class="tag light l-{css(light)}" {T_title(STATUS[r["status"]]["description"])}>{SYMBOL[light]} {html.escape(" · ".join(x for x in (show, when) if x))}</span>'


def tags(r: dict) -> str:
    small = lambda s: f'<span class="tag">{html.escape(s)}</span>'
    game = f' · Stellaris {html.escape(r["game_version"])}' if r["game_version"] else ""
    good, bad = (sum(a["works"] is x for a in r["again"]) for x in (True, False))
    done = sum(plans.tested(p) for p in r["points"])
    rank = SEVERITY.get(r["severity"])
    return (pill(r) + (f'<span class="tag s-{r["severity"]}" {T_title(rank["description"])}>{T("Severity")}: {rank["show"]}</span>' if rank else "") + (f'<span class="tag warn" {T_title(AI[r["ai"]]["description"])}>{AI[r["ai"]]["show"]}</span>' if r["ai"] else "") + (f'<span class="tag"><b>{T(r["kind"].capitalize())}</b></span>' if r["kind"] in KINDS else "") + (small(f"✓ works now: {good}") if good else "") + (small(f"✗ still there: {bad}") if bad else "")
            + (f'<span class="tag">{done}/{len(r["points"])} {T("points tested")}</span>' if r["points"] else "") + "".join(small(t) for t in r["tags"]) + (small(r["edition"]) if r["edition"] else f'<span class="tag">{T("edition unknown")}</span>')
            + ('' + f'<span class="tag warn" {T_title("There is a newer version. Does it still happen?")}>{T("older version")}</span>' if r.get("old_version") else "")
            + f'<span class="mut">#{r["number"]} · {html.escape(r["mod_version"]) or T("version unknown")}{game} · {html.escape(r["reporter"])} · {r["created"]}</span>')


SCRIPT = r"""const q=i=>document.getElementById(i),S=["status","severity","ai","tag","kind","edition","version","stellaris","reporter","sort"],L=document.querySelectorAll(".lights button"),I=[...document.querySelectorAll(".item")];let light="";
// New for you: what came after the last visit. A visit ends half an hour after the last look, so the marks do not vanish on the way back from a report
let base="";const built=q("list").dataset.built;try{const o=JSON.parse(localStorage.getItem("visit")||"{}"),now=Date.now();base=!o.at?built:now-o.at>18e5?o.seen:o.base;localStorage.setItem("visit",JSON.stringify({base,seen:built,at:now}))}catch{}
let news=0;for(const e of I){const[made,last]=e.dataset.at.split(" "),x=!base?"":made>base?"New":last>base?"Changed":"";e.dataset.news=x;if(x){news++;const b=document.createElement("span");b.className="fresh";b.dataset.t=b.textContent=x;e.querySelector(".t").prepend(b," ")}}
q("news").lastElementChild.textContent=news;if(news)q("news").hidden=false;
// Reports nobody works on yet stand above those in progress. 0 = solved, rejected, or a test plan
const urgent=e=>{const d=e.dataset,open=["new","seen","question"].includes(d.light);if(d.kind==="test plan"||!open&&!["in progress","partly fixed"].includes(d.light))return 0;return(open?d.ai==="unchecked"?500:1000:1)+({high:20,medium:6}[d.severity]||0)+(d.tag.split("|").includes("Crash")?10:0)+3*d.too+5*d.still+Math.min(5,d.comments)+Math.min(8,Math.max(0,Math.floor((Date.now()-Date.parse(d.created))/6048e5)))};
function f(){const t=q("find").value,r=q("rx").checked;let test,bad=false;if(r){try{const x=new RegExp(t,"i");test=s=>x.test(s)}catch{bad=true;test=()=>true}}else{const w=t.toLowerCase().split(/\s+/).filter(Boolean);test=s=>w.every(x=>s.toLowerCase().includes(x))}
const k=q("sort").value,hot=k==="urgent";let n=0;const c={};for(const e of I){const d=e.dataset,base=test(d.find)&&S.every(s=>s==="sort"||!q(s).value||(s==="tag"?d.tag.split("|").includes(q(s).value):d[s]===q(s).value))&&(!q("old").checked||d.old==="1")&&(!q("fresh").checked||d.news)&&(!hot||urgent(e));if(base)c[d.light]=(c[d.light]||0)+1;const ok=base&&(!light||d.light===light);e.hidden=!ok;n+=ok}
for(const b of L){const x=c[b.dataset.light]||0;b.setAttribute("aria-pressed",b.dataset.light===light);b.classList.toggle("none",!x);b.lastElementChild.textContent=x}
const v=e=>k==="number"?0:hot?urgent(e):k==="updated"?Date.parse(e.dataset.updated):+e.dataset[k];q("list").append(...[...I].sort((a,b)=>v(b)-v(a)||b.dataset.number-a.dataset.number));
const on={suggestion:1,"test plan":2}[q("kind").value]||(hot?3:0);document.querySelectorAll(".top nav>a").forEach((a,i)=>i===on?a.setAttribute("aria-current","page"):a.removeAttribute("aria-current"));
q("list").classList.toggle("rank",hot);q("why").hidden=!hot;q("find").classList.toggle("bad",bad);q("count").textContent=(bad?tr("This pattern is not valid.")+" ":"")+tr("Reports")+": "+n;
const h=new URLSearchParams();if(t)h.set("find",t);if(r)h.set("rx",1);if(q("old").checked)h.set("old",1);if(q("fresh").checked)h.set("fresh",1);if(light)h.set("light",light);for(const s of S)if(q(s).value&&q(s).value!=="number")h.set(s,q(s).value);q("reset").hidden=!h.size;try{history.replaceState(null,"",h.size?"#"+h:location.pathname+location.search)}catch{}}
function load(){const h=new URLSearchParams(location.hash.slice(1));q("find").value=h.get("find")||"";q("rx").checked=h.has("rx");q("old").checked=h.has("old");q("fresh").checked=h.has("fresh");if(h.has("fresh"))q("news").hidden=false;light=[...L].some(b=>b.dataset.light===h.get("light"))?h.get("light"):"";for(const s of S){q(s).value=h.get(s)||(s==="sort"?"number":"");if(q(s).selectedIndex<0)q(s).selectedIndex=0}f()}
for(const i of ["find","rx","old","fresh",...S])q(i).addEventListener("input",f);for(const b of L)b.addEventListener("click",()=>{light=light===b.dataset.light?"":b.dataset.light;f()});q("reset").addEventListener("click",()=>{location.hash="";load()});addEventListener("hashchange",load);addEventListener("spoken",f);
// Kept in this browser like light and dark, and not part of the link
q("look").value=R.dataset.look||"";q("look").addEventListener("input",e=>{const x=e.target.value;if(x)R.dataset.look=x;else delete R.dataset.look;try{x?localStorage.setItem("look",x):localStorage.removeItem("look")}catch{}});load()"""


def index(rows: list[dict], repo: str, built: str = "") -> str:
    esc = lambda s: html.escape(s, quote=True)
    choice = lambda name, values, own=False: f'<select id="{name}" aria-label="{name}">{T("All: " + {"stellaris": "Stellaris", "ai": "AI"}.get(name, name), "option").replace("<option", '<option value=""', 1)}' + "".join(f'<option value="{esc(v)}"{" data-t=" + chr(34) + esc(t) + chr(34) if own else ""}>{esc(t)}</option>' for v, t in values) + "</select>"
    same = lambda values: [(v, v) for v in values]
    uniq = lambda k: same(sorted({r[k] for r in rows if r[k]}))
    lights = "".join(f'<button type="button" class="light l-{css(x)}" data-light="{x}" aria-pressed="false">{SYMBOL[x]} {T(x.capitalize())} <span>{sum(r["light"] == x for r in rows)}</span></button>' for x in LIGHTS)
    find = lambda r: " ".join([r["title"], *(r[k] for k in ("summary", "cause", "idea", "where", "recent_event", "empire", "fixed_in")), *r["tags"], f'#{r["number"]}'])
    count = lambda n, sign, word: f'<span {T_title(word)}>{sign} {n}</span>' if n else ""
    shot = lambda r: f'<img class="thumb" loading="lazy" alt="" src="{esc(first_picture(r))}">' if first_picture(r) else ""
    items = "".join(f'<a class="item{" pic" if shot(r) else ""} l-{css(r["light"])}" href="report/{r["number"]}.html" data-light="{r["light"]}" data-status="{r["status"]}" data-severity="{r["severity"]}" data-ai="{r["ai"]}" data-tag="{esc("|".join(r["tags"]))}" data-kind="{r["kind"]}" data-edition="{r["edition"]}" '
                    f'data-version="{esc(r["mod_version"])}" data-stellaris="{esc(r["game_version"])}" data-reporter="{esc(r["reporter"])}" data-old="{"1" if r.get("old_version") else ""}" data-number="{r["number"]}" data-created="{r["created"]}" data-at="{" ".join(r["at"])}" data-still="{sum(a["works"] is False for a in r["again"])}" data-updated="{r["updated"]}" data-too="{r["too"]}" data-comments="{r["comments"]}" '
                    f'data-find="{esc(find(r))}"><span class="lamp">{pill(r)}</span><b class="t">{esc(r["title"])}</b><span class="side">{" ".join(x for x in (count(r["too"], "👍", "People who have this too"), count(r["comments"], "💬", "Notes")) if x)}</span>'
                    f'<span class="say">{esc(" ".join((r["summary"] or r["idea"]).split())[:240])}</span><span class="meta">{tags(r)}</span>{shot(r)}</a>' for r in rows)
    return shell("STNH Reports", f'''<div class="lights" role="group" aria-label="Traffic light">{lights}</div>
<div class="bar"><input id="find" type="search" placeholder="Words from title, event ID, key …" data-tp="Words from title, event ID, key …" aria-label="Search"><label class="rx" title="e.g. STH_(borg|undine)\\.\\d+"><input id="rx" type="checkbox">RegEx</label>
{choice("status", [(n, x["show"]) for n, x in STATUS.items()])}{choice("severity", [(n, x["show"]) for n, x in SEVERITY.items()])}{choice("ai", [(n, x["show"]) for n, x in AI.items()])}{choice("tag", same(TAGS))}{choice("kind", [("bug", "Bug reports"), ("suggestion", "Suggestions"), ("test plan", "Test plans")], True)}{choice("edition", same(EDITION))}{choice("version", uniq("mod_version"))}{choice("stellaris", uniq("game_version"))}{choice("reporter", uniq("reporter"))}
<label class="rx" {T_title("There is a newer version. Does it still happen?")}><input id="old" type="checkbox">{T("Please check again")}</label>
<label class="rx" id="news" {T_title("New or changed since your last visit")} hidden><input id="fresh" type="checkbox">{T("New for you")} <b></b></label></div>
<div class="line"><p class="mut" id="count" aria-live="polite">Reports: {len(rows)}</p><button class="plain" id="reset" type="button" hidden>{T("Reset filters")}</button><select id="look" aria-label="Look" {T_title("How the list looks. Only you see this choice.")}>{T("Look: colourful", "option").replace("<option", '<option value=""', 1)}{T("Look: calm", "option").replace("<option", '<option value="calm"', 1)}</select><select id="sort" aria-label="Sort">{"".join(T(t, "option").replace("<option", f'<option value="{v}"', 1) for v, t in (("number", "Newest first"), ("updated", "Last changed"), ("too", "Most 👍"), ("comments", "Most notes"), ("urgent", "Most urgent")))}</select></div>
<p class="mut" id="why" hidden>{T("Only open reports. Severity, crashes, 👍, <b>still there</b>, notes and age count. Reports that are already in progress stand at the end.")} {T("Open reports from an AI that nobody has checked stand below the others.")}</p>
<div id="list" data-built="{built}">{items}</div><script>{SCRIPT}</script>''', repo)


def howto_page(rows: list[dict], repo: str) -> str:
    def status(show: str) -> tuple[str, str]:
        name, x = next((n, x) for n, x in STATUS.items() if x["show"] == show)
        there = [r for r in rows if r["status"] == name and r["kind"] == "bug"]
        example = f'<a href="report/{there[0]["number"]}.html">#{there[0]["number"]} {html.escape(there[0]["title"])}</a> · <a href="index.html#status={name.replace(" ", "+")}">{T("Show all")}</a>' if there else f'<span class="mut">{T("No report has this status right now.")}</span>'
        return f'<span class="tag light l-{css(x["light"])}">{SYMBOL[x["light"]]} {html.escape(show)}</span>', example
    return shell("How to report · STNH Reports", howto.page(ROOT, list(LANGUAGES), site(repo), status), repo, path="howto.html", about="How to report a bug, and what the colours mean")


def link(r: dict, up: str = "") -> str:
    return f'<li><a href="{up}report/{r["number"]}.html">#{r["number"]} {html.escape(r["title"])}</a> {pill(r)}</li>'


COPY = """for(const b of document.querySelectorAll(".copy"))b.addEventListener("click",async()=>{const p=b.previousElementSibling;try{await navigator.clipboard.writeText(p.textContent);b.innerHTML=tr("Copied")}catch{getSelection().selectAllChildren(p);b.innerHTML=tr("Marked, now press Ctrl + C")}})"""


def site(repo: str) -> str:
    owner, name = repo.split("/")
    return f"https://{owner.lower()}.github.io/{name}/"


def announce(head: str, solved: list[dict], repo: str) -> str:
    """What was solved, as a message for Discord. Titles are user text: no formatting and nobody is called with @."""
    line = lambda r: "- " + re.sub(r"([\\\\*_`~|<>\[\]])", r"\\\1", " ".join(r["title"].split())).replace("@", "@\u200b") + f' (#{r["number"]})'
    parts = ((head, [r for r in solved if r["status"] == "fixed"]), ("Please test", [r for r in solved if r["status"] != "fixed"]))
    return "\n\n".join([f"**{h}**\n" + "\n".join(map(line, rs)) for h, rs in parts if rs] + [f"All reports: <{site(repo)}versions.html>"])


def versions_page(rows: list[dict], versions: dict, repo: str) -> str:
    """What was solved and what was reported, version by version."""
    out = ""

    def section(name: str, solved: list[dict], new: str = "", head: str = "") -> str:
        message = announce(head, solved, repo) if solved else ""
        return (f"<section><h2>{name}</h2>" + (f'<p>{T("Solved or ready to test:")}</p><ul class="short">{"".join(map(link, solved))}</ul><details><summary>{T("Text for Discord")}</summary><pre class="wrap">{html.escape(message)}</pre>'
                f'<button type="button" class="copy big" data-t="Copy">Copy</button>{" " + T("Discord takes 2000 characters per message, please send it in parts.") if len(message) > 2000 else ""}</details>' if solved else "") + new + "</section>")
    for e in reversed(EDITION):
        known = versions.get(e, [])
        more = dict.fromkeys(r["fixed_in"] for r in rows if r["edition"] == e and r["fixed_in"] and r["fixed_in"] not in known)
        for v in [*more, *known]:
            solved, new = ([r for r in rows if r["edition"] == e and r[k] == v] for k in ("fixed_in", "mod_version"))
            if solved or new:
                out += section(f'{html.escape(v)} <span class="tag">{e}</span>', solved, (f'<p><a href="index.html#{html.escape(urllib.parse.urlencode({"version": v, "edition": e}), quote=True)}">{T("Reported in this version")}: {len(new)}</a></p>' if new else ""), f"Fixed in {v} ({e})")
    if rest := [r for r in rows if r["light"] == "solved" and not (r["fixed_in"] and r["edition"])]:
        out += section(T("Solved, version not given"), rest, head="Fixed")
    return shell("Versions · STNH Reports", f'<h1>{T("Versions")}</h1><p class="mut">{T("What was solved and what was reported, version by version.")}</p>{out or "<p>" + T("Nothing yet.") + "</p>"}<script>{COPY}</script>', repo, path="versions.html", about="What was solved and what was reported, version by version.")


def changes_page(repo: str) -> str:
    """The history of this site. Every language but German reads the English text."""
    points = lambda c, lang: f'<ul class="short only-{lang}" lang="{lang}">{"".join(f"<li>{html.escape(x)}</li>" for x in c[lang])}</ul>'
    out = "".join(f'<section><h2>{T("Version")} {html.escape(c["version"])} <span class="mut">{html.escape(c["date"])}</span></h2>{points(c, "en")}{points(c, "de")}</section>' for c in CHANGES)
    return shell("What is new here · STNH Reports", f'<h1>{T("What is new here")}</h1><p class="mut">{T("The history of this site. The versions of the mod are under")} <a href="versions.html">{T("Versions")}</a>.</p>{out}'
                 f'<p><a href="https://github.com/{html.escape(repo, quote=True)}/commits/main">{T("Every single change on GitHub")}</a></p>', repo, path="changes.html", about="What is new on this site, version by version")


def files_page(repo: str) -> str:
    """Takes names out of save games, logs and crash folders, see files.js."""
    return shell("Files for your report · STNH Reports", f'''<h1>{T("Files for your report")}</h1><p>{T("Save games, logs and crash folders can contain names. This page takes them out and packs everything into one .zip.")}</p>
<p><b>{T("Everything happens in your browser. The files are not sent anywhere, and the originals stay as they are.")}</b></p>
<section><h2>1. {T("Choose your files")}</h2><p><b>{T("Save games and logs")}</b><br><span class="mut">Documents/Paradox Interactive/Stellaris/save games · …/logs/error.log, game.log</span><br><input type="file" id="files" accept=".sav,.log,.txt,.yml,.csv" multiple></p>
<p><b>{T("Crash folder")}</b><br><span class="mut">Documents/Paradox Interactive/Stellaris/crashes/stellaris_…</span><br><input type="file" id="folder" webkitdirectory></p><p id="state" role="status" data-t=""></p><ul class="short" id="list"></ul>
<div id="done" hidden><h2>2. {T("Download the new file")}</h2><p><a class="big" id="get"></a></p><h2>3. {T("Drag it into your report")}</h2><p>{T("Use the field <b>Attachments</b>, or a note if the report is already there.")}</p></div></section>
<p class="mut">{T("In the report everybody can download the file. The page finds user names in paths, mail addresses, Steam numbers and the names of the players. Names that you typed yourself, for example for your empire, stay in it.")}</p>
<p class="mut">{T("For developers: unpack the .zip and put the .sav into a folder in <b>save games</b>.")}</p><script src="files.js?v={NOW}"></script>''', repo, path="files.html", about="Takes names out of save games, logs and crash folders, in your browser.")


def page(r: dict, repo: str = "owner/stnh-reports", by: dict | None = None) -> str:
    discord = f' · <a href="{html.escape(r["discord"], quote=True)}">Discord</a>' if r["discord"] else ""
    esc = lambda s: html.escape(s, quote=True)
    facts = "".join(f"<dt>{T(h)}</dt><dd>{esc(r[k])}</dd>" for k, h in FACTS if r[k])
    body = (f"<section><dl>{facts}</dl></section>" if facts else "") + "".join(f"<section><h2>{T(h)}</h2>{t}</section>" for k, h in FIELDS if (t := text(r[k])))
    if r["ai"]:
        body = f'<section class="ai"><b>{AI[r["ai"]]["show"]}</b><p>{T(AI[r["ai"]]["description"])}</p></section>' + body
    if len(r["history"]) > 1:
        way = "".join(f'<li><span class="tag light l-{css(STATUS[h["status"]]["light"])}">{html.escape(STATUS[h["status"]]["show"])}</span><span class="mut">{h["date"]}</span></li>' for h in r["history"])
        body = f'<section><h2>{T("History")}</h2><ol class="way">{way}</ol></section>' + body
    if r["points"]:
        body += plans.show(r, T)
    if r["again"]:
        rows = "".join(f'<li>{"✓ works now" if a["works"] else "✗ still there"}: <b>{esc(a["by"])}</b> <span class="mut">{a["date"]}{" in " + a["version"] if a["version"] else ""}</span></li>' for a in r["again"])
        body += f'<section><h2>{T("Tested again")}</h2><ul class="short">{rows}</ul></section>'
    if r["files"]:
        body += f"<section><h2>{T('Attachments')}</h2>" + "<br>".join(f'<a href="{html.escape(f["url"], quote=True)}">{html.escape(f["name"])}</a>' for f in r["files"]) + "</section>"
    if near := [by[n] for n in r.get("related", []) if by and n in by]:
        body += f'<section><h2>{T("Related reports")}</h2><p class="mut">{T("They name the same event or key.")}</p><ul class="short">{"".join(link(x, "../") for x in near)}</ul></section>'
    notes = "".join(f'<div class="note"><b>{esc(n["by"])}</b>{" <span class=tag>Team</span>" if n["team"] else ""} <span class="mut">{n["date"]}</span>{text(n["text"])}</div>' for n in r["notes"])
    ask = {"bug": "Do you have this too? Give it a 👍 there.", "suggestion": "Do you like it? Give it a 👍 there."}.get(r["kind"], "")
    body += (f'<section><h2>{T("Notes")}</h2>{notes or "<p class=mut>" + T("None yet.") + "</p>"}<p><a href="{esc(r["url"])}">{T("Write a note on GitHub")}</a>. {T(ask) if ask else ""}{f" 👍 {r['too']}" if r["too"] else ""}</p>'
             + (f'<p>{T("Tested again? Write <b>works now</b> or <b>still there</b>, with the version if you like.")}</p>' if r["kind"] == "bug" else "") + f'<p><a href="../developers.html#comments">{T("What you can write in a comment")}</a></p></section>')
    body += dev.take(r, T)
    status = STATUS[r["status"]]
    about = " · ".join(x for x in (status["show"], ", ".join(r["tags"]), " ".join((r["mod_version"], r["edition"])).strip()) if x) + "\n" + " ".join(IMAGE.sub("", r["summary"] or r["idea"]).split())[:240]
    return shell(f'#{r["number"]} {r["title"]}', f'<p><a href="../index.html">← {T("All reports")}</a></p><h1>{html.escape(r["title"])}</h1><p>{tags(r)}</p>{dev.choose(r, T, T_title, lines(), ranks(), r["last_note"] or r["url"]) if r["kind"] != "test plan" else ""}{body}'
                 f'<p><a href="{html.escape(r["url"], quote=True)}">{T("Open on GitHub")}</a> {discord}</p>', repo, "../", f'report/{r["number"]}.html', about, first_picture(r), "#" + status["color"])


def build(issues: list[dict], repo: str, out: Path, versions: dict | None = None, built: str = "") -> list[dict]:
    """built: the time when the reports were read, as GitHub writes it."""
    rows = sorted((report(i) for i in issues), key=lambda r: -r["number"])
    versions = json.loads((ROOT / "versions.json").read_text(encoding="utf-8")) if versions is None else versions
    connect(rows, versions)
    by = {r["number"]: r for r in rows}
    (out / "report").mkdir(parents=True, exist_ok=True)
    words = {f.stem: json.loads(f.read_text(encoding="utf-8")) for f in sorted((ROOT / "lang").glob("*.json"), key=lambda f: (LANGUAGES.index(f.stem) if f.stem in LANGUAGES else 99, f.stem))}
    (out / "lang.js").write_text(f"window.STNH_LANG={json.dumps(words, ensure_ascii=False)}\n", encoding="utf-8")
    (out / "flags").mkdir(exist_ok=True)
    for f in (ROOT / "lang").glob("*.svg"):
        (out / "flags" / f.name).write_bytes(f.read_bytes())
    (out / "style.css").write_text("\n".join((CSS, CALM_CSS, stats.CSS, form.CSS, argus.CSS, dev.CSS, dev.QUICK_CSS, dev.SET_CSS, plan.CSS, howto.CSS)), encoding="utf-8")
    (out / "index.html").write_text(index(rows, repo, built), encoding="utf-8")
    (out / "files.html").write_text(files_page(repo), encoding="utf-8")
    (out / "files.js").write_text((ROOT / "tools/files.js").read_text(encoding="utf-8"), encoding="utf-8")
    for f in (ROOT / "assets").iterdir():
        (out / f.name).write_bytes(f.read_bytes())
    offered = [f"{v} ({e})" for e in EDITION for v in versions.get(e, [])[:10]] + [f"other ({e})" for e in EDITION]
    (out / "new.html").write_text(shell("New report · STNH Reports", form.page(versions, repo, T, TAGS, ROOT, offered, FOUND, NOW), repo, path="new.html", about="Report a bug or make a suggestion"), encoding="utf-8")
    (out / "new.js").write_text((ROOT / "tools/new.js").read_text(encoding="utf-8"), encoding="utf-8")
    beta = [x for x in offered if x.endswith("(beta)") and not x.startswith("other")]
    (out / "plan.html").write_text(shell("New test plan · STNH Reports", plan.page(repo, T, beta + [x for x in offered if x.endswith("(release)") and not x.startswith("other")], NOW), repo, path="plan.html", about="Collect points for the testers"), encoding="utf-8")
    (out / "plan.js").write_text((ROOT / "tools/plan.js").read_text(encoding="utf-8"), encoding="utf-8")
    (out / "developers.html").write_text(shell("For developers · STNH Reports", dev.page(repo, T, lines(), ranks(), (versions.get("beta") or ["7e555e79"])[0]), repo, path="developers.html", about="How to find reports, take them along and answer them"), encoding="utf-8")
    (out / "howto.html").write_text(howto_page(rows, repo), encoding="utf-8")
    (out / "changes.html").write_text(changes_page(repo), encoding="utf-8")
    (out / "argus.html").write_text(shell("A.R.G.U.S. · STNH Reports", argus.page(T), repo, path="argus.html", about="How to report a bug straight from the tool A.R.G.U.S.", image=site(repo) + "argus.png"), encoding="utf-8")
    (out / "stats.html").write_text(shell("Numbers and thanks · STNH Reports", stats.page(rows, T), repo, path="stats.html", about="Numbers and thanks"), encoding="utf-8")
    (out / "feed.xml").write_text(stats.feed(rows, site(repo)), encoding="utf-8")
    (out / "versions.html").write_text(versions_page(rows, versions, repo), encoding="utf-8")
    (out / "index.json").write_text(json.dumps(rows, ensure_ascii=False, indent=1), encoding="utf-8")
    (out / "llms.txt").write_text("# STNH Reports\n\nBug reports for Star Trek New Horizons, written by testers. Full data: index.json\n\n"
                                  + "".join(f'- #{r["number"]} [{r["light"]}: {STATUS[r["status"]]["show"]}] {" ".join(r["title"].split())} ({r["kind"]}, {", ".join(r["tags"]) or "no tags"}, {r["edition"] or "edition unknown"}, {r["mod_version"]}): report/{r["number"]}.html\n' for r in rows), encoding="utf-8")
    for r in rows:
        if r["points"]:
            (out / "report" / f'{r["number"]}.txt').write_text(plans.as_list(r), encoding="utf-8")
        (out / "report" / f'{r["number"]}.md').write_text(dev.as_markdown(r, STATUS[r["status"]]["show"], site(repo), FIELDS, FACTS), encoding="utf-8")
        (out / "report" / f'{r["number"]}.html').write_text(page(r, repo, by), encoding="utf-8")
    return rows


if __name__ == "__main__":
    a = argparse.ArgumentParser()
    a.add_argument("--repo", default="owner/stnh-reports")
    a.add_argument("--sample")
    a.add_argument("--out", default="site")
    a = a.parse_args()
    built = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    data = json.loads(Path(a.sample).read_text(encoding="utf-8")) if a.sample else fetch(a.repo, os.environ.get("GITHUB_TOKEN", ""), notes=True)
    print(len(build(data, a.repo, Path(a.out), built=built)), "reports")

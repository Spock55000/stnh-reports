"""Test plans: a list of points from the developers, results from the testers as comments. Standard library only.

  read      points of a plan, the same text list as in the test plan of the STNH tool:
                - [ ] 1.2 Trade
                    What to do, as many lines as you like
                    Expected: what should happen
                    Wrong: what would be a bug
                    Empire: Undine
            and what the comments say about them, one line each:
                1.2 ok                      also “1.2 bug no trade route #45” and “1.2 skip”. A date and “Mod 7e555e79” may follow
                Taking: 1.2, 1.4            I test these. Nobody is locked out, two results do no harm
                Giving back: 1.4            only for oneself
                Close: 1.4 / Reopen: 1.4    only from the team, for everybody
            Lines in quotes and code blocks do not count. A result ends the taking. It never changes the status of a report
  changed   points that ask for something else after the plan was edited. triage.py then writes a comment, and older results are marked as old
  show      the plan on the page of the report
  as_list   the plan as a text file for the STNH tool, with its (German) keywords
"""
from __future__ import annotations

import html
import re
from difflib import SequenceMatcher

POINT = re.compile(r"\s*[-*•]?\s*\[[ xX]\]\s*(.*)")
NUMBER = re.compile(r"((?:[A-Za-z]{1,2})?\d+(?:\.\d+)*[a-z]?)[.):]?\s+(.+)")
KEYS = {"expected": "expect", "erwartet": "expect", "richtig": "expect", "wrong": "wrong", "falsch": "wrong", "fehler": "wrong", "empire": "empire", "reich": "empire"}
KEY = re.compile(rf"({'|'.join(KEYS)})(?: wäre)?\s*:\s*(.*)", re.I)
RESULT = re.compile(r"^[ \t]*[-*]?[ \t]*\**((?:[A-Za-z]{1,2})?\d+(?:\.\d+)*[a-z]?)[.):]*\**[ \t]*[:-]?[ \t]*\**(ok|bug|skip)\b\**[ \t]*[:,.-]*[ \t]*(.*)$", re.I)
POOL = re.compile(r"^[ \t]*[-*]?[ \t]*\**(taking|giving back|close|reopen|changed)\**[ \t]*:\**[ \t]*(\S.*)$", re.I)
CODE = re.compile(r"^[ \t]*(```|~~~).*?(?:^[ \t]*\1[ \t]*$|\Z)", re.M | re.S)
MOD, REPORT, DAY = re.compile(r"\bmod[ \t:]+`?([0-9a-f]{6,12})\b", re.I), re.compile(r"(?<![\w/&])#(\d{1,6})\b"), re.compile(r"\b(20\d\d-[01]\d-[0-3]\d)\b")
CHANGED = "<!-- plan -->"                                    # marks the comment of triage.py
TEAM = ("OWNER", "MEMBER", "COLLABORATOR")
QUIET = 14                                                   # days without a word, then a point is free again
SCRIPT = f"""for(const e of document.querySelectorAll(".quiet"))e.hidden=Date.now()-Date.parse(e.dataset.last)<{QUIET}*864e5"""      # in the browser, the page is only built after a change
SAYS = {"ok": "✓ ok", "bug": "✗ bug", "skip": "– not testable"}


def read(text: str, comments: list[dict] = ()) -> list[dict]:
    points, now, key = [], None, "steps"
    for raw in re.sub(r"^```.*$", "", text, flags=re.M).replace("\t", "    ").splitlines():
        line = raw.strip()
        if m := POINT.fullmatch(raw):
            n = NUMBER.fullmatch(m[1].strip())
            now, key = {"no": n[1] if n else "", "title": n[2].strip() if n else m[1].strip(), "empire": "", "steps": "", "expect": "", "wrong": "", "takers": [], "results": [], "closed": ""}, "steps"
            points.append(now)
        elif now and line:
            if k := KEY.fullmatch(line):
                key, line = KEYS[k[1].lower()], k[2]
            now[key] = f"{now[key]}\n{line}".strip()
            key = "steps" if key == "empire" else key
        elif not line:
            key = "steps"
    used = {p["no"].lower() for p in points}
    for n, p in enumerate(points, 1):                        # without a number nobody could answer
        while not p["no"]:
            p["no"], n = ("", n + 1) if str(n) in used else (str(n), n)
        used.add(p["no"].lower())
    listen({p["no"].lower(): p for p in points}, comments)
    return points


def listen(by: dict[str, dict], comments: list[dict]):
    """Comments, oldest first. The last word of a person counts. Somebody may also add lines to an old comment, that sends no mail: a date in the line tells when."""
    last, changed = {}, []
    for c in comments:
        user, body, made = c.get("user") or {}, (c.get("body") or "").replace("\r\n", "\n"), c["created_at"]
        who, bot, edited = user.get("login", ""), user.get("type") == "Bot" or user.get("login") == "github-actions[bot]", max(c.get("updated_at") or "", made)
        if bot and not body.startswith(CHANGED):
            continue
        last[who] = max(last.get(who, ""), edited)
        for line in CODE.sub("", body).split("\n"):
            day = DAY.search(line)
            at = min(f"{day[1]}T23:59:59Z", edited) if day and made[:10] <= day[1] <= edited[:10] else made
            if m := RESULT.match(line):
                if not bot and (p := by.get(m[1].lower())):
                    note, mod, report = m[3].strip()[:300], MOD.search(m[3]), REPORT.search(m[3])
                    p["takers"] = [t for t in p["takers"] if t["by"] != who]
                    p["results"] = [r for r in p["results"] if r["by"] != who] + [{"by": who, "state": m[2].lower(), "note": note, "date": at[:10], "mod": mod[1].lower() if mod else "", "report": int(report[1]) if report else 0, "old": False, "at": at}]
                continue
            if not (m := POOL.match(line)):
                continue
            what, there = m[1].lower(), [by[n] for x in re.split(r"[\s,;]+", m[2]) if (n := x.strip("*`.").lower()) in by]
            if bot != (what == "changed") or what in ("close", "reopen") and c.get("author_association") not in TEAM:
                continue
            for p in there:
                if what == "changed":
                    changed.append((p, made))
                elif what in ("close", "reopen"):
                    p["closed"] = at[:10] if what == "close" else ""
                else:
                    old = next((t for t in p["takers"] if t["by"] == who), None)
                    if what == "giving back":
                        p["takers"] = [t for t in p["takers"] if t is not old]
                    elif not old:
                        p["takers"].append({"by": who, "since": at[:10]})
    for p, when in changed:
        for r in p["results"]:
            r["old"] = r["old"] or r["at"] < when
    for p in by.values():
        for t in p["takers"]:
            t["last"] = last[t["by"]][:10]                   # any comment here is a sign of life
        for r in p["results"]:
            del r["at"]


def changed(before: str, after: str) -> list[str]:
    """Numbers that had another title before. A corrected spelling is no other point."""
    flat = lambda s: re.sub(r"[\W_]+", " ", s).strip().lower()
    old = {p["no"].lower(): flat(p["title"]) for p in read(before)}
    return [p["no"] for p in read(after) if (t := old.get(p["no"].lower())) is not None and SequenceMatcher(None, t, flat(p["title"])).ratio() < 0.6]


def tested(p: dict) -> bool:
    return bool(p["closed"]) or any(not r["old"] for r in p["results"])


def show(r: dict, T) -> str:
    """T: marks our own words for the translation, see build.py."""
    esc = lambda s: html.escape(s, quote=True)
    out = ""
    for p in r["points"]:
        parts = "".join(f'<p class="text">{f"<b>{T(name)}:</b> " if name else ""}{esc(p[k])}</p>' for k, name in (("empire", "Empire"), ("steps", ""), ("expect", "Expected"), ("wrong", "Wrong")) if p[k])
        results = "".join(f'<li>{SAYS[x["state"]]}: <b>{esc(x["by"])}</b> <span class="mut">{x["date"]}</span> {esc(x["note"])}{" · " + T("for an older wording of this point") if x["old"] else ""}</li>' for x in p["results"])
        now = "".join(f'<li>{T("Being tested by")}: <b>{esc(t["by"])}</b> <span class="mut">{t["since"]}</span><span class="quiet" data-last="{t["last"]}" hidden> · {T("quiet for 14 days, free again")}</span></li>' for t in p["takers"])
        closed = f'<li>{T("Closed by the team")} <span class="mut">{p["closed"]}</span></li>' if p["closed"] else ""
        out += f'<div class="point"><b>{esc(p["no"])} {esc(p["title"])}</b>{parts}' + (f'<ul class="short">{closed}{now}{results}</ul>' if closed + now + results else f'<p class="mut">{T("Not tested yet.")}</p>') + "</div>"
    first = esc(r["points"][0]["no"])
    add = f'<p><a class="ask" href="../plan.html#into={r["number"]}">＋ {T("Add points")}</a></p>' if r["status"] == "open" else ""
    return (f'<section><h2>{T("Points")}</h2>{out}{add}</section><section><h2>{T("Take a point")}</h2><p>{T("Tell the others what you are testing. Write a note on GitHub:")} <code>Taking: {first}</code> · <code>Giving back: {first}</code></p>'
            f'<p class="mut">{T("Nobody is locked out, two results do no harm. After 14 quiet days a point is free again.")}</p></section><section><h2>{T("Send your result")}</h2><p>{T("Write a note on GitHub, one line per point:")} <code>{first} ok</code> · <code>{first} bug what happened</code> · <code>{first} skip</code>.</p>'
            f'<p><a href="{r["number"]}.txt" download="test-plan-{r["number"]}.txt">{T("Text file for the test plan in the STNH tool")}</a></p></section><script>{SCRIPT}</script>')


def as_list(r: dict) -> str:
    out = [f'{r["title"]}:', ""]
    for p in r["points"]:
        out.append(f'[ ] {p["no"]} {p["title"]}')
        for k, name in (("empire", "Reich"), ("steps", ""), ("expect", "Richtig"), ("wrong", "Fehler")):
            lines = p[k].splitlines()
            out += [f"    {name + ': ' if name and not n else ''}{x}" for n, x in enumerate(lines)]
        out.append("")
    return "\n".join(out)

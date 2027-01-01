"""Keeps the labels of a report in order. Started by .github/workflows/triage.yml after every change. Standard library only.

  Testers cannot set labels. So the tags are in the text of the report, and this turns them into labels.
  The status only counts when it comes from somebody with rights in the repository, otherwise anybody could mark a report as fixed.
  Afterwards the labels are what counts. Editing the text only changes the tags that were changed in the text.

  Team members can also write into a comment, each on its own line:
      Status: To be Fixed
      Fixed in: 7e555e79
      Kind: Suggestion          (or Bug. Changes the label and the start of the title)
      AI: checked               (takes the mark for unchecked AI text away. AI: unchecked sets it)
      Severity: High            (or Medium, Low, None. Only the team sets it, a report has at most one)

  A suggestion never has the tag Bug, and a bug has it. That is also so if somebody sets the labels by hand: the last one counts.
  If the reporter answers a question, the report goes back to “seen”.
  Anybody can say “works now” to a fix that waits for a test: the report becomes “tester says fixed” and stays open. “still there” takes that back.
  Both in one comment, for example for two maps: “partly fixed”. After that only the team changes the status, nobody else knows if every case was tested.
  If a point of a test plan asks for something else after an edit, a comment says so, and older results no longer count for it.
  A new report that names the same event or key as an older one gets a comment with links to it.
"""
from __future__ import annotations

import json
import os
import re
import urllib.error
import urllib.parse
import urllib.request
from dataclasses import dataclass, field
from datetime import datetime

import plans
from build import AGAIN, CRASH, DONE, PARTLY, SEVERITY, SIMILAR, STATUS, TESTER, ai_in, fetch, fetch_pages, kind_of, label, report, sections, similar, site, status_name, tags_in

COMMAND = re.compile(r"^[ \t]*\**(status|fixed in|kind|severity|ai)\**[ \t]*:[ \t]*\**[ \t]*(\S.*?)[ \t]*$", re.I | re.M)
BUG, SUGGESTION = "tag: Bug", "kind: suggestion"
FIXED_IN = re.compile(r"^### +Fixed in[ \t]*\n.*?(?=^### |\Z)", re.I | re.M | re.S)


@dataclass
class Change:
    add: list[str] = field(default_factory=list)
    remove: list[str] = field(default_factory=list)
    patch: dict = field(default_factory=dict)                # state, state_reason, body


def at_once(a: str, b: str) -> bool:
    sec = lambda t: datetime.strptime(t, "%Y-%m-%dT%H:%M:%SZ")
    return abs((sec(a) - sec(b)).total_seconds()) <= 15


def lines(text: str) -> dict[str, str]:
    return {m[1].lower(): m[2].strip("`* ") for m in COMMAND.finditer(re.sub(r"^```.*?^```", "", (text or "").replace("\r\n", "\n"), flags=re.M | re.S))}


def commands(text: str) -> tuple[str, str]:
    """Status and version from a text, empty if there is none or the status is unknown."""
    got = lines(text)
    version = re.sub(r"[^\w.\- ]", "", got.get("fixed in", ""))[:60].strip()
    return status_name(got.get("status", "")), version


def kind_by_hand(action: str, event: dict, names: list[str]) -> str:
    """“bug” or “suggestion” if somebody has just set or removed the label by hand. Labels that a report was created with are no such change."""
    set_ = (event.get("label") or {}).get("name", "")
    if set_ == SUGGESTION:
        return {("labeled", True): "suggestion", ("unlabeled", False): "bug"}.get((action, set_ in names), "")
    return "bug" if (action, set_) == ("labeled", BUG) and {BUG, SUGGESTION} <= set(names) and not at_once(event["issue"]["created_at"], event["issue"]["updated_at"]) else ""


def kind_in(text: str) -> str:
    """“bug” or “suggestion” from a line “Kind: …”, otherwise empty. A test plan has other fields, so nothing turns into one."""
    return got if (got := lines(text).get("kind", "").lower()) in ("bug", "suggestion") else ""


def severity_in(text: str) -> str:
    """A severity from a line “Severity: …”, “none” to take it away, otherwise empty."""
    return got if (got := lines(text).get("severity", "").lower()) in (*SEVERITY, "none") else ""


def ai_by_word(text: str) -> str:
    """“checked” or “unchecked” from a line “AI: …”, otherwise empty."""
    return got if (got := lines(text).get("ai", "").lower()) in ("checked", "unchecked") else ""


def with_version(body: str, version: str) -> str:
    return FIXED_IN.sub("", (body or "").replace("\r\n", "\n")).rstrip() + f"\n\n### Fixed in\n\n{version}\n"


def closed_with_command(comments: list[dict], who: str, closed_at: str) -> bool:
    """“Close with comment” sends two events at once. If the comment names a status, its run decides, not the one of the closing."""
    return any(any(commands(c.get("body"))) and c["user"]["login"] == who and at_once(closed_at, c["created_at"]) for c in comments)


def plan(name: str, event: dict, issue: dict, trusted: bool, latest, owner: str = "") -> Change:
    """issue: as it is now. trusted: may the person behind the event change the status? latest(): the status label that was set last."""
    c, action, body = Change(), event.get("action", ""), issue.get("body") or ""
    names = [x["name"] for x in issue.get("labels", [])]
    have = [s for s in STATUS if f"status: {s}" in names]
    now, closed = have[0] if have else "", issue["state"] == "closed"
    if len(have) > 1:
        now = latest()
    want, act = now, action == "closed" and closed or action == "reopened" and not closed or action == "labeled" and event["label"]["name"].startswith("status: ")
    kind, to = kind_of(issue), "" if name == "issue_comment" else kind_by_hand(action, event, names)
    if name == "issue_comment":
        who = event["comment"]["user"]["login"]
        status, version = commands(event["comment"].get("body")) if trusted else ("", "")
        want = status or ("fixed" if version else now)
        act = bool(status or version)
        if version:
            c.patch["body"] = with_version(body, version)
        to = kind_in(event["comment"].get("body")) if trusted else ""
        if want == now == "question" and not closed and who == issue["user"]["login"]:
            want = "seen"                                    # the question is answered, now it is the team's turn
        if trusted and want in ("", "open") and not (status or to) and not closed and who not in (issue["user"]["login"], owner):
            want = "seen"
        said = {x[0].lower() for x in AGAIN.findall(event["comment"].get("body") or "")}
        if said and not (status or version or closed) and kind == "bug" and event["comment"]["user"].get("type") != "Bot":
            waits = now in ("fixed in dev", "pending beta testing")
            if len(said) == 2 and (waits or now == TESTER):
                want = PARTLY
            elif waits and "works now" in said:
                want = TESTER
            elif now == TESTER and "still there" in said:
                want = "pending beta testing"
    elif action in ("opened", "edited"):
        before = (event.get("changes", {}).get("body") or {}).get("from") if action == "edited" else ""
        if before is not None:                               # None: only the title was edited
            old, new = tags_in(before), tags_in(body)
            c.add += [f"tag: {t}" for t in new if t not in old and f"tag: {t}" not in names]
            c.remove += [f"tag: {t}" for t in old if t not in new and f"tag: {t}" in names]
            status = commands(body)[0]
            if trusted and status and status != commands(before)[0]:
                want = status
        if kind != "bug" and f"kind: {kind}" not in names:
            c.add.append(f"kind: {kind}")
        want = want or "open"
    elif action == "closed" and closed and now not in DONE:      # not if it was opened again in the meantime
        want = {"not_planned": "rejected", "duplicate": "duplicate"}.get(issue.get("state_reason") or "", "fixed")
    elif action == "reopened" and not closed and now in DONE:
        want = "open"
    if to and kind != "test plan" and (to != kind or name != "issue_comment"):      # label and title together, kind_of() reads both
        if not issue["title"].lower().startswith(f"[{to}]"):
            c.patch["title"] = f"[{to.capitalize()}] " + re.sub(r"^\s*\[(?:Bug|Suggestion)\]\s*", "", issue["title"], flags=re.I)
        want_, not_ = (SUGGESTION, BUG) if to == "suggestion" else (BUG, SUGGESTION)
        c.add += [want_] if want_ not in names else []
        c.remove += [not_] if not_ in names else []
    elif kind == "suggestion":                               # also when the tag comes from the text of the report
        c.add = [x for x in c.add if x != BUG]
        c.remove += [BUG] if BUG in names and BUG not in c.remove else []
    rank = severity_in(event["comment"].get("body")) if name == "issue_comment" and trusted else ""
    if action == "labeled" and (set_ := event["label"]["name"]).startswith("severity: ") and set_ in names:
        rank = set_[10:]                                     # by hand: the last one counts
    if rank:
        c.add += [f"severity: {rank}"] if rank != "none" and f"severity: {rank}" not in names else []
        c.remove += [n for n in names if n.startswith("severity: ") and n != f"severity: {rank}"]
    marks, ai = [n for n in names if n.startswith("ai: ")], None      # None: leave it as it is
    if name == "issue_comment":
        ai = {"checked": "", "unchecked": "unchecked"}.get(ai_by_word(event["comment"].get("body")) if trusted else "")
    elif action == "opened" or action == "edited" and before is not None and ai_in(before) != ai_in(body):
        ai = ai_in(body)
    elif action == "labeled" and (set_ := event["label"]["name"]) in marks:
        ai = set_[4:]                                        # by hand: the last one counts
    if ai is not None:
        c.add += [f"ai: {ai}"] if ai and f"ai: {ai}" not in names else []
        c.remove += [n for n in marks if n != f"ai: {ai}"]
    if want:
        c.add += [] if want in have else [f"status: {want}"]
        c.remove += [f"status: {s}" for s in have if s != want]
        if (act or want != now) and (want in DONE) != closed:        # not after every small change: a report can be closed a moment before its label follows
            c.patch |= {"state": "closed", "state_reason": "completed" if want == "fixed" else "not_planned"} if want in DONE else {"state": "open"}
    return c


def hint(issues: list[dict], issue: dict) -> str:
    """Comment for a new report, empty if there is nothing similar."""
    found = similar([report(i) for i in issues], report(issue))
    return f"{SIMILAR}\nThese reports name the same event or key. Is one of them the same problem?\n\n" + "\n".join(f"- #{r['number']}" for r in found) + "\n" if found else ""


def ask_for_crash(issue: dict, repo: str) -> str:
    """Comment for a crash without the crash folder. The form cannot make a field depend on a tag."""
    if "Crash" not in report(issue)["tags"] or re.search(r"stellaris_\d{8}_|exception\.txt|\]\(https://github\.com/user-attachments/files/[^)]+\.zip\)", issue.get("body") or ""):
        return ""
    return (f"{CRASH}\nThis is a crash, but the crash folder is missing. Please add it, without it a crash can hardly be found:\n\n1. Open [Files for your report]({site(repo)}files.html).\n"
            "2. Under *Crash folder* choose the newest folder in `Documents/Paradox Interactive/Stellaris/crashes`.\n3. Drag the new `.zip` into a comment here.\n\n"
            "The page takes out user names and leaves out `minidump.dmp`. Please do not upload that file, it can contain your account. No folder there? Then please add `error.log`.\n")


def changed_points(event: dict, issue: dict, notes) -> str:
    """Comment after a test plan was edited, empty if nobody has answered to the changed points. notes(): the comments."""
    before = (event.get("changes", {}).get("body") or {}).get("from")
    if event.get("action") != "edited" or before is None or kind_of(issue) != "test plan":
        return ""
    old, new = (sections(x).get("points", "") for x in (before, issue.get("body") or ""))
    if not (other := plans.changed(old, new)):
        return ""
    known = {p["no"] for p in plans.read(new, notes()) if p["takers"] or p["results"]}
    nos = ", ".join(n for n in other if n in known)
    return f"{plans.CHANGED}\nThese points ask for something else now. Results from before count for the old wording, please have another look.\n\nChanged: {nos}\n" if nos else ""


def call(method: str, url: str, token: str, data: dict | None = None):
    req = urllib.request.Request(url, method=method, data=json.dumps(data).encode() if data is not None else None,
                                 headers={"Accept": "application/vnd.github+json", "Authorization": f"Bearer {token}", "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.loads(r.read() or b"null")


def main():
    name, repo, token = (os.environ[k] for k in ("GITHUB_EVENT_NAME", "GITHUB_REPOSITORY", "GITHUB_TOKEN"))
    with open(os.environ["GITHUB_EVENT_PATH"], encoding="utf-8") as f:
        event = json.load(f)
    api = f"https://api.github.com/repos/{repo}"
    url = f"{api}/issues/{int(event['issue']['number'])}"
    try:
        role = call("GET", f"{api}/collaborators/{urllib.parse.quote(event['sender']['login'], safe='')}/permission", token)
    except urllib.error.HTTPError as e:                      # unknown = no rights
        print("no role:", e.code)
        role = {}
    trusted = role.get("role_name") in ("triage", "write", "maintain", "admin") or role.get("permission") in ("write", "admin")

    def latest() -> str:
        there = {x["name"] for x in issue["labels"]}
        set_ = [e["label"]["name"] for e in fetch_pages(f"{url}/events", token) if e.get("event") == "labeled" and e["label"]["name"] in there and e["label"]["name"].startswith("status: ")]
        return label({"labels": [{"name": n} for n in reversed(set_)]}, "status") or label(issue, "status")

    def apply(c: Change):
        print(f"#{issue['number']} trusted={trusted} add={c.add} remove={c.remove} patch={sorted(c.patch)}")
        if c.add:
            call("POST", f"{url}/labels", token, {"labels": c.add})
        for n in c.remove:
            try:
                call("DELETE", f"{url}/labels/{urllib.parse.quote(n, safe='')}", token)
            except urllib.error.HTTPError as e:
                if e.code != 404:                            # somebody else was faster
                    raise
        if c.patch:
            call("PATCH", url, token, c.patch)

    issue = call("GET", url, token)                          # the event may be older than the report
    if name == "issues" and event["action"] == "closed" and trusted and closed_with_command(fetch_pages(f"{url}/comments", token), event["sender"]["login"], event["issue"]["closed_at"]):
        print("the comment decides")
        return
    c = plan(name, event, issue, trusted, latest, repo.split("/")[0])
    apply(c)
    issue = call("GET", url, token)                          # another run may have been faster: tidy up if there are two statuses now
    count = sum(x["name"].startswith("status: ") for x in issue["labels"])
    if count > 1:
        apply(plan("issues", {"action": "labeled", "label": {"name": "status: "}}, issue, trusted, latest))
    elif not count and event["action"] != "unlabeled":       # after “unlabeled” the new status may still be on its way
        apply(Change(add=["status: fixed" if issue["state"] == "closed" else "status: open"]))
    if name == "issues" and event["action"] == "opened" and kind_of(issue) != "test plan":
        for text in filter(None, (hint(fetch(repo, token), issue), ask_for_crash(issue, repo))):
            call("POST", f"{url}/comments", token, {"body": text})
    if name == "issues" and (text := changed_points(event, issue, lambda: fetch_pages(f"{url}/comments", token))):
        call("POST", f"{url}/comments", token, {"body": text})


if __name__ == "__main__":
    main()

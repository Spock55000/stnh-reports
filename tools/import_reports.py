"""Creates issues from import/reports.json. Reports that are already there are not created again, so it can be run again.
If such a report is still “open” and the file knows more, it gets the status from the file. A status that somebody has set on GitHub stays. Standard library only."""
from __future__ import annotations

import argparse
import json
import os
import re
import time
import urllib.request
from pathlib import Path

from build import DONE, label

MARK = re.compile(r"<!-- report (\S+) -->")
POST = re.compile(r"^### +Discord[ \t]*\r?\n\s*(https://discord\.com/channels/[\d/]+)[ \t]*\r?$", re.M)      # the tool sends this field too, but no mark


def body(r: dict, repo: str) -> str:
    parts = [("Edition", r["edition"]), ("Mod version", r["mod_version"]), ("Tags", ", ".join(r["tags"])), *r.get("facts", {}).items(), ("Summary", r["summary"]), ("Problem", r["problem"]), ("Cause", r["cause"]),
             ("Suggested fix", r["fix"]), ("Attachments", "\n".join(f"- [{Path(f).name}](https://github.com/{repo}/blob/main/{f})" for f in r.get("files", []))), ("Reported by", r["reporter"]), ("Reported on", r["date"]), ("Discord", r["discord"])]
    return f"<!-- report {r['id']} -->\n" + "\n\n".join(f"### {h}\n\n{t.strip()}" for h, t in parts if t.strip()) + "\n"


def call(url: str, token: str, data: dict | None = None, method: str | None = None):
    req = urllib.request.Request(url, method=method, data=json.dumps(data).encode() if data else None,
                                 headers={"Accept": "application/vnd.github+json", "Authorization": f"Bearer {token}", "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.load(r)


def closing(status: str) -> dict:
    return {"state": "closed", "state_reason": "completed" if status == "fixed" else "not_planned"} if status in DONE else {}


def run(rows: list[dict], count: int, repo: str, list_issues, create, change) -> list[str]:
    """count: at most this many new reports, 0 = all. create(data) returns the number, change(number, data) changes a report."""
    issues = list_issues()
    there = {m[1]: i for i in issues if (m := MARK.search(i.get("body") or ""))}
    posts = {m[1].rstrip("/") for i in issues if not MARK.search(i.get("body") or "") and (m := POST.search(i.get("body") or ""))}
    for r in rows:
        i = there.get(r["id"])
        if i and i["state"] == "open" and i["user"]["login"] == "github-actions[bot]" and label(i, "status") in ("", "open") and r["status"] != "open":
            names = [x["name"] for x in i["labels"] if not x["name"].startswith("status: ")]
            change(i["number"], {"labels": [f"status: {r['status']}", *names], **closing(r["status"])})
    todo = [r for r in rows if r["id"] not in there and r["discord"].rstrip("/") not in posts]
    todo = todo[:count] if count else todo
    for r in todo:
        number = create({"title": f"[Bug] {r['title']}", "body": body(r, repo), "labels": [f"status: {r['status']}", f"edition: {r['edition']}", *(f"tag: {t}" for t in r["tags"])]})
        if done := closing(r["status"]):
            change(number, done)                             # GitHub can only close a report that is already there
    return [r["id"] for r in todo]


if __name__ == "__main__":
    a = argparse.ArgumentParser()
    a.add_argument("--count", type=int, default=1)
    a = a.parse_args()
    api, token = f"https://api.github.com/repos/{os.environ['GITHUB_REPOSITORY']}/issues", os.environ["GITHUB_TOKEN"]

    def every() -> list[dict]:
        out, page = [], 1
        while got := call(f"{api}?state=all&per_page=100&page={page}", token):
            out, page = out + got, page + 1
        return out

    def create(data: dict) -> int:
        number = call(api, token, data)["number"]
        print("#", number, data["title"])
        time.sleep(3)                                        # GitHub slows down accounts that write too fast
        return number

    def change(number: int, data: dict):
        call(f"{api}/{number}", token, data, "PATCH")
        print("#", number, data.get("labels", data))
        time.sleep(1)

    print(len(run(json.loads(Path("import/reports.json").read_text(encoding="utf-8")), a.count, os.environ["GITHUB_REPOSITORY"], every, create, change)), "new reports")

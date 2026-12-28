"""Keeps versions.json up to date and writes versions and tags into the forms. Standard library only.

  Everybody can write anything into a report. A version is only taken over if the report comes from the team, was imported,
  or if a developer has already looked at it. Wrong ones go into "never" in versions.json.
"""
from __future__ import annotations

import argparse
import json
import os
import re
from pathlib import Path

from build import EDITION, ROOT, TAGS, fetch, report

FORMS = ROOT / ".github" / "ISSUE_TEMPLATE"
MOST = 10                                                    # this many per edition in the forms, versions.json keeps all
MOD = re.compile(r"[0-9a-f]{6,12}\Z")
GAME = re.compile(r"\d{1,2}\.\d{1,2}(?:\.\d{1,2})?\Z")
TEAM = ("OWNER", "MEMBER", "COLLABORATOR")
OTHER = "other"


def checked(issue: dict, r: dict) -> bool:
    return r["bot"] or issue.get("author_association") in TEAM or r["light"] in ("seen", "question", "in progress", "partly fixed", "tester fixed", "solved")


def learn(known: dict, issues: list[dict]) -> dict:
    """New versions of the team go to the front. Those of others go behind the newest, because it could also be an old one."""
    out = {k: list(known.get(k, [])) for k in ("beta", "release", "game", "never")}
    fresh, later = ({k: [] for k in ("beta", "release", "game")} for _ in range(2))
    for i in sorted(issues, key=lambda i: i["created_at"], reverse=True):
        r = report(i)
        if not checked(i, r):
            continue
        for kind, value, rx in ((r["edition"], r["mod_version"].lower(), MOD), ("game", r["game_version"], GAME)):
            if kind and rx.match(value) and value not in out["never"] + out[kind] + fresh[kind] + later[kind]:
                (fresh if i.get("author_association") in TEAM and not r["bot"] else later)[kind].append(value)
    for k, new in fresh.items():
        out[k] = new + out[k]
        out[k][1:1] = later[k]
    out["game"].sort(key=lambda v: [int(x) for x in v.split(".")], reverse=True)
    return out


def newest(known: dict, kind: str, value: str) -> dict:
    """Entered by hand under Actions: this is the newest version now."""
    value = value.strip().lower().removeprefix("v")
    if not (GAME if kind == "game" else MOD).match(value):
        raise SystemExit(f"not a version: {value!r}")
    return known | {kind: [value] + [x for x in known[kind] if x != value], "never": [x for x in known["never"] if x != value]}


def options(v: dict) -> dict[str, list[str]]:
    return {"mod": [f"{x} ({e})" for e in EDITION for x in v[e][:MOST]] + [f"{OTHER} ({e})" for e in EDITION], "game": v["game"][:MOST] + [OTHER], "start": [f"{x} ({e})" for e in EDITION for x in v[e][:MOST]] + ["older"], "tags": list(TAGS)}


def fill(form: str, opts: dict[str, list[str]]) -> str:
    return re.sub(r"options: \[.*\]  # auto: (\w+)$", lambda m: f"options: {json.dumps(opts[m[1]], ensure_ascii=False)}  # auto: {m[1]}", form, flags=re.M)


def save(v: dict, path: Path = ROOT / "versions.json", forms: Path = FORMS):
    path.write_text("{\n" + ",\n".join(f' "{k}": {json.dumps(x, ensure_ascii=False)}' for k, x in v.items()) + "\n}\n", encoding="utf-8", newline="\n")
    for f in forms.glob("*.yml"):
        f.write_text(fill(f.read_text(encoding="utf-8"), options(v)), encoding="utf-8", newline="\n")


if __name__ == "__main__":
    a = argparse.ArgumentParser()
    a.add_argument("--repo", help="without: only write versions.json and labels.json into the forms")
    a.add_argument("--kind", choices=("beta", "release", "game"), default="beta")
    a.add_argument("--new", default="", help="newest version of this kind")
    a = a.parse_args()
    v = json.loads((ROOT / "versions.json").read_text(encoding="utf-8"))
    v = newest(v, a.kind, a.new) if a.new.strip() else v
    save(learn(v, fetch(a.repo, os.environ.get("GITHUB_TOKEN", "")) if a.repo else []))

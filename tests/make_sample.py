"""Writes tests/sample.json: invented test data in the shape of the GitHub interface."""
import json
from pathlib import Path


def issue(n, title, status, tags, body, state="open", edition="beta", kind="Bug", version="7e555e79 (beta)", closed=None, notes=(), extra="", too=0, way=()):
    return {"number": n, "title": f"[{kind}] {title}", "state": state, "state_reason": None, "user": {"login": "tester"}, "author_association": "NONE",
            "labels": [{"name": f"status: {status}"}] + ([{"name": "kind: suggestion"}] if kind == "Suggestion" else [{"name": "kind: test plan"}] if kind == "Test plan" else []),
            "created_at": f"2026-12-{10 + n}T10:00:00Z", "updated_at": f"2026-12-{10 + n}T11:00:00Z", "closed_at": closed, "comments": len(notes), "html_url": f"https://github.com/owner/stnh-reports/issues/{n}",
            "reactions": {"+1": too}, "events": [{"event": "labeled", "label": {"name": f"status: {x}"}, "created_at": f"2026-12-{d}T10:00:00Z"} for d, x in way],
            "notes": [{"user": {"login": who}, "author_association": role, "created_at": "2026-12-25T10:00:00Z", "body": t} for who, role, t in notes],
            "body": f"### Edition\n\n{edition}\n\n### Mod version\n\n{version}\n\n### Stellaris version\n\n4.6.2\n\n" + (f"### Tags\n\n{tags}\n\n" if tags else "") + body + extra}


rows = [
    issue(1, "Sample: fleet name is empty in STH_mia_event.5", "fixed", "Bug, Localization (Text), Event", "### Summary\n\nThe title shows no fleet name.\n\n### Problem\n\n1. Lose a fleet.\n2. Finish the rescue project.\n\n### Cause\n\n`TH_mia_fleet_1` instead of `STH_mia_fleet_1`.\n\n### Suggested fix\n\n_No response_",
          "closed", closed="2026-12-24T10:00:00Z", extra="\n\n### Fixed in\n\n0a1b2c3d", way=((11, "open"), (12, "seen"), (15, "to be fixed"), (24, "fixed"))),
    issue(2, "Sample: Undine can build Borg buildings", "confirmed", "Bug, Economy", "### Summary\n\nThree research labs per planet instead of one.\n\n### Problem\n\nOpen the building list as Undine.\n\n### Game mode\n\nMultiplayer\n\n### OS\n\nWindows\n\n### Graphics card\n\nNVIDIA GeForce RTX 4070, driver 566.14\n\n### RAM\n\n32 GB\n\n### Empire\n\nUndine Vanguard",
          edition="release", version="other\n\n### Other mod version\n\n287b59", too=4),
    issue(3, "Sample: <script>alert(1)</script> & \"quotes\"", "open", "Bug, Event", "### Summary\n\n<img src=x onerror=alert(1)> stays text.\n\n### Map\n\n<script>alert(2)</script>\n\n### Screenshots\n\n![a](https://github.com/user-attachments/assets/abc-123)\n![b](https://evil.example/x.png)\n![c](https://github.com/user-attachments/a\"onerror=1)", version="46479a94 (beta)",
          notes=[("somebody", "NONE", "<script>alert(3)</script> ![d](https://evil.example/y.png)")]),
    issue(4, "Sample: crash when opening the galaxy map", "question", "Bug, Crash, Generation (Map)", "### Summary\n\nThe game closes in year 2210.\n\n### Cause\n\nPerhaps STH_mia_event.5", notes=[("developer", "COLLABORATOR", "Which map size? Please add your `error.log`.")]),
    issue(5, "Sample: ship model without texture", "to be fixed", "Bug, 3D (Models)", "### Summary\n\nThe ship is white.", version="46479a94 (beta)", too=1),
    issue(6, "Sample: icon missing in the tradition tree", "pending beta testing", "Bug, 2D (Icons), UI (Interface)", "### Summary\n\nEmpty square instead of an icon.", too=2, extra="\n\n### Fixed in\n\n0a1b2c3d", way=((16, "open"), (20, "pending beta testing")),
          notes=[("tester2", "NONE", "Works now in 0a1b2c3d, thanks!"), ("tester3", "NONE", "**Still there**, but only as Borg.")]),
    issue(7, "Sample: Borg are too strong", "working as intended", "Bug, To be Categorized", "### Summary\n\nThey assimilated everything.", "closed", closed="2026-12-24T10:00:00Z"),
    issue(8, "Sample: sort the building list by name", "seen", "", "### Now\n\nThe order looks random.\n\n### Suggestion\n\nSort by name.\n\n### Why\n\nFaster to find.", kind="Suggestion"),
    issue(9, "Sample: the same as number 5", "duplicate", "Bug, 3D (Models)", "### Summary\n\nWhite ship.", "closed", closed="2026-12-24T10:00:00Z"),
    issue(10, "Sample: new trade system", "open", "", "### Summary\n\nTrade was rebuilt. Please check these points.\n\n### Points\n\n- [ ] 1.1 Trade route\n    Build two starbases.\n    Connect them.\n    Expected: a route appears\n    Wrong: <b>no route</b>\n    Empire: Ferengi\n- [ ] 1.2 Trade value\n    Look at the planet.\n- [ ] Tooltip", kind="Test plan",
          notes=[("tester2", "NONE", "1.1 ok\n1.2 bug the value is 0 <img src=x>"), ("tester3", "NONE", "1.1: ok\n9.9 ok\nTaking: 1.2, 3, 9.9")]),
    issue(11, "Sample: Xindi missing on the map", "tester says fixed", "Bug, Generation (Map)", "### Summary\n\nThe Xindi are not on the map.", extra="\n\n### Fixed in\n\n0a1b2c3d", way=((21, "open"), (22, "pending beta testing"), (25, "tester says fixed")),
          notes=[("tester2", "NONE", "Retested:\nworks now in 0a1b2c3d: 3K Map, new game")]),
    issue(12, "Sample: start fleets missing on one map", "partly fixed", "Bug, Event", "### Summary\n\nNo fleets after one month.", extra="\n\n### Fixed in\n\n0a1b2c3d", way=((21, "open"), (22, "pending beta testing"), (25, "partly fixed")),
          notes=[("tester2", "NONE", "Retested:\nworks now in 0a1b2c3d: 3K Map, new game\nstill there in 0a1b2c3d: 1400+ Map, new game")]),
]
Path(__file__).with_name("sample.json").write_text(json.dumps(rows, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")

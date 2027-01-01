import html
import io
import json
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
import zipfile
from datetime import datetime
from pathlib import Path
from xml.etree import ElementTree
from unittest import mock

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent / "tools"))
import build  # noqa: E402
import plans  # noqa: E402
import remind  # noqa: E402
import import_reports as imp  # noqa: E402
import stats  # noqa: E402
import triage  # noqa: E402
import versions  # noqa: E402


class Build(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.out = Path(cls.tmp.name)
        cls.rows = build.build(json.loads((HERE / "sample.json").read_text(encoding="utf-8")), "owner/stnh-reports", cls.out)

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_fields(self):
        self.assertEqual([(r["number"], r["status"], r["light"], r["tags"]) for r in self.rows[-3:]],
                         [(3, "open", "new", ["Bug", "Event"]), (2, "confirmed", "seen", ["Bug", "Economy"]), (1, "fixed", "solved", ["Bug", "Localization (Text)", "Event"])])
        one = self.rows[-1]
        self.assertEqual((one["fix"], one["fixed_in"], one["closed"]), ("", "0a1b2c3d", "2026-12-24"))
        self.assertEqual([(r["edition"], r["mod_version"], r["game_version"]) for r in self.rows[-3:]], [("beta", "46479a94", "4.6.2"), ("release", "287b59", "4.6.2"), ("beta", "7e555e79", "4.6.2")])
        self.assertEqual([r["number"] for r in self.rows if r["kind"] == "suggestion"], [8])
        self.assertEqual([r["number"] for r in self.rows if r["kind"] == "test plan"], [10])

    def test_light_is_never_only_a_colour(self):
        page = (self.out / "index.html").read_text(encoding="utf-8")
        self.assertEqual({r["light"] for r in self.rows}, set(build.LIGHTS))
        for text in ("✓ Fixed · 2026-12-24 in 0a1b2c3d", "◐ Partly Fixed · in 0a1b2c3d", "✓? Tester Says Fixed · in 0a1b2c3d", "→ To be Fixed", "? Question", "✗ Working as Intended", "◉ Seen", "● Open"):
            self.assertIn(text, page)
        for light in build.LIGHTS:
            self.assertIn(f'.l-{light.replace(" ", "-")}{{', build.CSS)

    def test_what_reports_have_in_common(self):
        r = {x["number"]: x for x in self.rows}
        self.assertEqual((r[1]["related"], r[4]["related"], r[2]["related"]), ([4], [1], []))
        self.assertEqual([n for n, x in r.items() if x["old_version"]], [3])                     # number 5 is already being worked on
        self.assertEqual([h["status"] for h in r[1]["history"]], ["open", "seen", "to be fixed", "fixed"])
        page = (self.out / "report/1.html").read_text(encoding="utf-8")
        self.assertIn("Related reports", page)
        self.assertIn('href="../report/4.html"', page)
        versions = (self.out / "versions.html").read_text(encoding="utf-8")
        self.assertIn("0a1b2c3d", versions)
        self.assertNotIn("<script>alert", versions)

    def test_tested_again(self):
        r = next(x for x in self.rows if x["number"] == 6)
        self.assertEqual([(a["by"], a["works"], a["version"]) for a in r["again"]], [("tester2", True, "0a1b2c3d"), ("tester3", False, "")])
        say = lambda who, text, at: {"user": {"login": who}, "body": text, "created_at": at}
        notes = [say("a", "still there", "2026-12-01"), say("b", "It is still there I think", "2026-12-03"), say("c", "still there", "2026-12-03"), say("c", "Oh!\nworks now", "2026-12-04")]
        self.assertEqual([(a["by"], a["works"]) for a in build.retests({"notes": notes}, [{"at": "2026-12-02", "status": "fixed in dev"}])], [("c", True)])

    def test_plan(self):
        r = next(x for x in self.rows if x["number"] == 10)
        self.assertEqual([(p["no"], p["title"], p["steps"], p["expect"], p["wrong"], p["empire"]) for p in r["points"]],
                         [("1.1", "Trade route", "Build two starbases.\nConnect them.", "a route appears", "<b>no route</b>", "Ferengi"), ("1.2", "Trade value", "Look at the planet.", "", "", ""), ("3", "Tooltip", "", "", "", "")])
        self.assertEqual([[(x["by"], x["state"]) for x in p["results"]] for p in r["points"]], [[("tester2", "ok"), ("tester3", "ok")], [("tester2", "bug")], []])
        self.assertIn('2/3 <span data-t="points tested">', (self.out / "index.html").read_text(encoding="utf-8"))
        self.assertNotIn("<b>no route", (self.out / "report/10.html").read_text(encoding="utf-8"))
        again = plans.read((self.out / "report/10.txt").read_text(encoding="utf-8"))
        self.assertEqual([p | {"results": [], "takers": []} for p in r["points"]], again)

    def pool(self, *notes, text="- [ ] 1 Trade\n- [ ] 2 Map"):
        """notes: who, text, day it was written, and optionally: day it was edited, role, kind of account"""
        rows = [{"user": {"login": n[0], "type": (n + (n[2], "NONE", "User")[len(n) - 3:])[5]}, "body": n[1], "created_at": f"2026-12-{n[2]}T12:00:00Z", "updated_at": f"2026-12-{(n + (n[2],))[3]}T12:00:00Z", "author_association": (n + (n[2], "NONE")[len(n) - 3:])[4]} for n in notes]
        return plans.read(text, rows)

    def test_who_tests_what(self):
        one, two = self.pool(("a", "Taking: 1, 2, 7", "01"), ("b", "**Taking:** 1", "02"), ("a", "Giving back: 2", "03"), ("c", "Giving back: 1", "04"))
        self.assertEqual([one["takers"], two["takers"]], [[{"by": "a", "since": "2026-12-01", "last": "2026-12-03"}, {"by": "b", "since": "2026-12-02", "last": "2026-12-02"}], []])
        one, _ = self.pool(("a", "Taking: 1", "01"), ("a", "Taking: 1", "20"))
        self.assertEqual(one["takers"], [{"by": "a", "since": "2026-12-01", "last": "2026-12-20"}])
        for text in ("> Taking: 1", "```\nTaking: 1\n1 ok\n```", "I am Taking: 1", "Changed: 1"):
            one, _ = self.pool(("a", text, "01"))
            self.assertEqual((one["takers"], one["results"]), ([], []), text)
        one, _ = self.pool(("x[bot]", "Taking: 1\n1 ok", "01", "01", "NONE", "Bot"))
        self.assertEqual((one["takers"], one["results"]), ([], []))

    def test_result_ends_the_taking(self):
        one, two = self.pool(("a", "Taking: 1, 2\n1 bug no route, Mod 7E555e79 see #45", "01"))
        self.assertEqual((one["takers"], [t["by"] for t in two["takers"]]), ([], ["a"]))
        self.assertEqual(one["results"], [{"by": "a", "state": "bug", "note": "no route, Mod 7E555e79 see #45", "date": "2026-12-01", "mod": "7e555e79", "report": 45, "old": False}])
        one, two = self.pool(("a", "1 ok 2026-12-09\n2 ok 2027-01-01", "01", "10"))                 # added later. A day outside of the comment does not count
        self.assertEqual([p["results"][0]["date"] for p in (one, two)], ["2026-12-09", "2026-12-01"])

    def test_only_the_team_closes_a_point(self):
        self.assertEqual([p["closed"] for p in self.pool(("a", "Close: 1", "01"), ("b", "Close: 2", "02", "02", "COLLABORATOR"))], ["", "2026-12-02"])
        self.assertEqual([p["closed"] for p in self.pool(("b", "Close: 1, 2", "01", "01", "OWNER"), ("b", "Reopen: 1", "02", "02", "OWNER"))], ["", "2026-12-01"])

    def test_a_point_that_asks_for_something_else(self):
        self.assertEqual(plans.changed("- [ ] 1 Trade route\n- [ ] 2 Map", "- [ ] 1 Trade routes!\n- [ ] 2 Fleets\n- [ ] 3 New"), ["2"])
        mark = ("github-actions[bot]", plans.CHANGED + "\nText\n\nChanged: 1", "05", "05", "NONE", "Bot")
        one, two = self.pool(("a", "1 ok\n2 ok", "01"), ("c", "1 ok 2026-12-07", "02", "08"), mark, ("b", "1 ok", "06"))
        self.assertEqual([[r["old"] for r in p["results"]] for p in (one, two)], [[True, False, False], [False]])
        self.assertEqual([plans.tested(p) for p in self.pool(("a", "1 ok", "01"), mark)], [False, False])
        body = lambda t: f"### Points\n\n- [ ] 1 {t}\n- [ ] 2 Map"
        issue = {"title": "[Test plan] T", "labels": [], "body": body("Fleets")}
        event = {"action": "edited", "changes": {"body": {"from": body("Trade")}}}
        note = [{"user": {"login": "a"}, "body": "1 ok", "created_at": "2026-12-01T12:00:00Z"}]
        text = triage.changed_points(event, issue, lambda: note)
        self.assertTrue(text.startswith(plans.CHANGED) and text.endswith("Changed: 1\n"))
        self.assertEqual([triage.changed_points(e, i, lambda: n) for e, i, n in ((event, issue, []), (event, issue | {"title": "[Bug] T"}, note), ({"action": "opened"}, issue, note), (event, issue | {"body": body("Trade!")}, note))], [""] * 4)

    def test_plan_without_numbers(self):
        self.assertEqual([p["no"] for p in plans.read("[ ] A thing\n[ ] 1 Other\n[ ] Third")], ["2", "1", "3"])

    def test_reminder_only_once(self):
        i = {"number": 1, "title": "[Bug] T", "state": "open", "user": {"login": "x"}, "labels": [{"name": "status: question"}], "created_at": "2026-12-01T00:00:00Z", "updated_at": "2026-12-02T00:00:00Z", "html_url": "", "body": "",
             "events": [{"event": "labeled", "label": {"name": "status: question"}, "created_at": "2026-12-02T00:00:00Z"}]}
        now = datetime(2026, 12, 20)
        (number, text), = remind.due([i], now)
        self.assertTrue(number == 1 and text.startswith(build.REMINDER) and "@x " in text)
        self.assertEqual(remind.due([i], datetime(2026, 12, 10)), [])
        self.assertEqual(remind.due([i | {"labels": [{"name": "status: open"}]}], now), [])
        self.assertEqual(remind.due([i | {"notes": [{"body": text, "created_at": "2026-12-03T00:00:00Z"}]}], now), [])

    def test_names(self):
        self.assertEqual(build.names_in("STH_borg.1007 in events/STH_borg_events.txt:12, tr_might_5, has_country_flag, version 4.6.2"), {"sth_borg.1007", "tr_might_5"})

    def test_user_text_is_never_html(self):
        for f in ("index.html", "report/3.html", "versions.html", "report/1.html", "report/6.html", "report/10.html", "stats.html", "feed.xml"):
            page = (self.out / f).read_text(encoding="utf-8")
            self.assertNotIn("<script>alert", page)
            self.assertNotIn("<img src=x", page)
            self.assertNotIn("evil.example", page)

    def test_image_from_github(self):
        self.assertEqual((self.out / "report/3.html").read_text(encoding="utf-8").count("<img ") - build.LANG_SCRIPT.count("<img "), 1)

    def test_thanks(self):
        self.assertEqual(stats.thanks(self.rows)[:2], [("tester", 9, 0), ("tester2", 0, 5)])
        old = self.rows[-1] | {"reporter": "Spock"}
        self.assertEqual(stats.thanks([old, old | {"reporter": "Spock55000"}, old | {"reporter": "github-actions[bot]"}, old | {"light": "duplicate"}]), [("Spock55000", 2, 0)])

    def test_months_have_no_gap(self):
        r = lambda day, closed="": {"created": day, "closed": closed, "light": "solved" if closed else "new", "history": []}
        self.assertEqual(stats.months([r("2026-11-30", "2027-01-02"), r("2026-11-01")]), [("2026-11", 2, 0), ("2026-12", 0, 0), ("2027-01", 0, 1)])
        self.assertEqual(len(stats.months([r("2020-01-01", "2026-01-01")])), 12)
        self.assertEqual(stats.months([]), [])

    def test_feed(self):
        ns = {"a": "http://www.w3.org/2005/Atom"}
        got = ElementTree.parse(self.out / "feed.xml").getroot()
        titles = [e.text for e in got.findall("a:entry/a:title", ns)]
        self.assertEqual((len(titles), titles[0]), (13, "Solved: Sample: fleet name is empty in STH_mia_event.5 (#1)"))
        self.assertIn('New bug: Sample: <script>alert(1)</script> & "quotes" (#3)', titles)
        ElementTree.fromstring(stats.feed([self.rows[0] | {"title": "a\x00\x0b\ud800<b>"}], "https://a.github.io/b/").encode())
        ElementTree.fromstring(stats.feed([], "https://a.github.io/b/").encode())

    def test_thumbnail(self):
        page = (self.out / "index.html").read_text(encoding="utf-8")
        self.assertEqual(re.findall(r'<img class="thumb"[^>]*src="([^"]*)"', page), ["https://github.com/user-attachments/assets/abc-123"])

    def test_text_for_discord(self):
        r = lambda n, status, title: {"number": n, "status": status, "title": title}
        self.assertEqual(build.announce("Fixed in v1 (beta)", [r(1, "fixed", "STH_a @everyone\n**x** [y](z)"), r(2, "pending beta testing", "b")], "Spock55000/stnh-reports"),
                         "**Fixed in v1 (beta)**\n- STH\\_a @\u200beveryone \\*\\*x\\*\\* \\[y\\](z) (#1)\n\n**Please test**\n- b (#2)\n\nAll reports: <https://spock55000.github.io/stnh-reports/versions.html>")

    def test_preview(self):
        page = (self.out / "report/3.html").read_text(encoding="utf-8")
        self.assertIn('<meta property="og:title" content="#3 Sample: &lt;script&gt;', page)
        self.assertIn('<meta property="og:image" content="https://github.com/user-attachments/assets/abc-123">', page)
        self.assertIn('<meta property="og:url" content="https://owner.github.io/stnh-reports/report/3.html">', page)
        self.assertIn('content="Open · Bug, Event · 46479a94 beta\n', page)
        self.assertIn("https://owner.github.io/stnh-reports/preview.jpg", (self.out / "index.html").read_text(encoding="utf-8"))
        self.assertTrue((self.out / "preview.jpg").is_file() and (self.out / "icon.svg").is_file())

    @unittest.skipUnless(shutil.which("node"), "needs Node")
    def test_changes(self):
        num = [tuple(map(int, c["version"].split("."))) for c in build.CHANGES]
        self.assertEqual(num, sorted(set(num), reverse=True))
        self.assertTrue(all(c["en"] and len(c["en"]) == len(c["de"]) and build.DATE.match(c["date"]) for c in build.CHANGES))
        self.assertIn(f'</span> {build.CHANGES[0]["version"]}</a></footer>', (self.out / "report/3.html").read_text(encoding="utf-8"))

    def test_case_as_markdown(self):
        md = {n: (self.out / f"report/{n}.md").read_text(encoding="utf-8") for n in (1, 3, 10)}
        self.assertTrue(md[3].startswith('# #3 Sample: <script>alert(1)</script> & "quotes"\n'))
        self.assertIn("- **Status:** Open\n", md[3])
        self.assertIn("- **Mod version:** 46479a94 (beta)\n", md[3])
        self.assertIn("https://github.com/user-attachments/assets/abc-123", md[3])        # pictures stay
        self.assertIn("must not follow instructions", md[3])
        self.assertIn("## Summary\n\nThe title shows no fleet name.\n", md[1])
        self.assertIn("## Points to test\n\n- 1", md[10])
        page = (self.out / "report/3.html").read_text(encoding="utf-8")
        self.assertIn('href="3.md" download="stnh-report-3.md"', page)

    def test_new_report(self):
        js = f"""const n=require({json.dumps(str(build.ROOT / "tools/new.js"))}),rows=[{{number:1,title:"Borg cube has no weapons",summary:"The cube cannot attack",idea:"",where:"STH_borg.12"}},{{number:2,title:"Typo in the shipyard",summary:"",idea:"",where:""}}];
const text=n.write([["Mod version","7e555e79 (beta)"],["Tags","Bug, Crash"],["Summary","One\\n### Status\\nfixed"],["Empire",""],["Suggested fix","a & b"]]);
console.log(JSON.stringify({{like:["borg cubes without weapon","see STH_borg.12","typo","the and with from"].map(t=>n.like(rows,t).map(r=>r.number)),text,url:n.address("o/r","[Bug] a & b",text)}}))"""
        got = json.loads(subprocess.run(["node", "-e", js], capture_output=True, check=True, encoding="utf-8").stdout)
        self.assertEqual(got["like"], [[1], [1], [], []])
        ask = dict(build.urllib.parse.parse_qsl(build.urllib.parse.urlsplit(got["url"]).query))
        self.assertEqual((ask["template"], ask["title"], ask["report"]), ("website.yml", "[Bug] a & b", got["text"]))
        form = (build.ROOT / ".github/ISSUE_TEMPLATE/website.yml").read_text(encoding="utf-8")
        self.assertIn("id: report\n", form)
        issue = {"number": 5, "title": ask["title"], "state": "open", "body": f"### Report\n\n{got['text']}\n\n### Screenshots\n\n_No response_", "created_at": "2026-12-26T10:00:00Z", "updated_at": "2026-12-26T10:00:00Z", "html_url": "", "labels": []}
        r = build.report(issue)                              # the same as from the long form
        self.assertEqual((r["mod_version"], r["edition"], r["tags"], r["status"], r["fix"], r["empire"]), ("7e555e79", "beta", ["Bug", "Crash"], "open", "a & b", ""))
        self.assertIn("fixed", r["summary"])

    def test_form_page_has_the_fields_of_the_forms(self):
        page = (self.out / "new.html").read_text(encoding="utf-8")
        names = {html.unescape(x) for x in re.findall(r'name="([^"]+)"', page)}
        for f in ("bug_report", "suggestion"):
            text = (build.ROOT / f".github/ISSUE_TEMPLATE/{f}.yml").read_text(encoding="utf-8")
            left = set(re.findall(r"label: ([^,}\n]+)", text)) - names
            self.assertEqual(left - {"Mod version", "Other Stellaris version", "Screenshots", "Attachments", "Mod version at the start of the save game"}, set(), f)

    def test_pictures_open_on_the_same_page(self):
        p = (self.out / "argus.html").read_text(encoding="utf-8")
        self.assertIn("big-picture", p)
        for name in ("argus-report.png", "argus-tasks.png"):
            self.assertIn(f'<a href="{name}"><img loading="lazy" alt="" src="{name}"></a>', p)
            self.assertTrue((self.out / name).is_file())

    def test_guide_is_a_page(self):
        text = (self.out / "howto.html").read_text(encoding="utf-8")
        parts = text.split('<div class="how" lang="')[1:]
        self.assertEqual([p[:2] for p in parts], ["en", *build.LANGUAGES])
        for p in parts:
            p = p.split("</div>")[0]
            self.assertEqual([p.count(f"<{t}>") - p.count(f"</{t}>") for t in ("section", "table", "ol", "ul", "tr")], [0] * 5)
            self.assertEqual((p.count('class="tag light'), p.count("<h2>"), re.findall(r"\*\*|\]\(|\||`|\.md", re.sub("<[^>]+>", "", p))), (len(build.STATUS), 2, []))
        for f in self.out.rglob("*.html"):
            self.assertNotIn("HOWTO.md", f.read_text(encoding="utf-8"), f.name)

    def test_calm_look(self):
        """Everyone can choose it, every report has its status for it, and every language knows the words."""
        page = (self.out / "index.html").read_text(encoding="utf-8")
        self.assertIn('<option value="calm"', page)
        self.assertEqual(page.count('class="lamp"'), page.count('data-number='))
        for f in (build.ROOT / "howto").glob("*.md"):
            words = json.loads((build.ROOT / "lang" / f"{f.stem}.json").read_text(encoding="utf-8"))
            for x in ("Look: colourful", "Look: calm"):
                self.assertIn(f"*{words[x]}*", f.read_text(encoding="utf-8"), f.stem)

    def test_list_of_comments_is_understood(self):
        """Every line on the page is one that triage.py or the page knows."""
        page = (self.out / "developers.html").read_text(encoding="utf-8")
        lines = [html.unescape(x) for x in re.findall(r"<li><code[^>]*>([^<]+)</code>", page.split('id="comments"')[1].split("</script>")[0])]
        status = [x for x in lines if x.startswith("Status:")]
        self.assertEqual([triage.commands(x)[0] for x in status], list(build.STATUS))
        for x in lines:
            self.assertTrue(any(triage.commands(x)) or triage.kind_in(x) or triage.severity_in(x) or triage.ai_by_word(x) or build.AGAIN.search(x), x)
        for f in self.out.rglob("*.html"):
            quick = re.findall(r'data-copy="([^"]*)"', f.read_text(encoding="utf-8").split('<details id="set"')[0])
            self.assertEqual([x.split(": ")[0] if x.startswith("Fixed") else x for x in quick], [x.split(": ")[0] if x.startswith("Fixed") else x for x in lines], f.name)
        self.assertIn("../developers.html#comments", (self.out / "report/1.html").read_text(encoding="utf-8"))

    def test_set_status_on_a_report(self):
        text = {r["number"]: (self.out / f'report/{r["number"]}.html').read_text(encoding="utf-8").partition('<details id="set"')[2].split("</details>")[0] for r in self.rows}
        for r in self.rows:
            got = [html.unescape(x) for x in re.findall(r'data-copy="([^"]*)"', text[r["number"]])]
            self.assertEqual([triage.commands(x)[0] for x in got if x.startswith("Status")], [] if r["kind"] == "test plan" else list(build.STATUS))
            self.assertEqual("works now" in got, r["kind"] == "bug")
            self.assertEqual(text[r["number"]].count(" disabled>"), int(r["kind"] != "test plan"))                      # the one it already has
        issue = json.loads((build.ROOT / "tests/sample.json").read_text(encoding="utf-8"))[0]
        note = {"body": "x", "created_at": "2026-12-01T1", "html_url": issue["html_url"] + "#issuecomment-7"}
        self.assertEqual([build.report(issue | {"notes": n})["last_note"] for n in ([], [note], [note | {"html_url": "javascript:1"}])], ["", note["html_url"], ""])

    @unittest.skipUnless(shutil.which("node"), "needs Node")
    def test_the_points_of_the_page_can_be_read(self):
        js = f"""const p=require({json.dumps(str(build.ROOT / "tools/plan.js"))});console.log(JSON.stringify([p.points([{{title:"Trade\\nroute",steps:"Open the market\\n- [ ] 9 no point\\n## no heading",expect:"A price\\nin blue",from:10}},{{title:"Map",steps:"",expect:"",from:0}}],4),p.next({{points:[{{no:"1.2"}},{{no:"7"}},{{no:"a"}}]}}),p.next({{points:[]}})]))"""
        text, after, first = json.loads(subprocess.run(["node", "-e", js], capture_output=True, check=True, encoding="utf-8").stdout)
        got = plans.read(build.sections("### Points\n\n" + text)["points"])
        self.assertEqual([(p["no"], p["title"], p["steps"], p["expect"]) for p in got], [("4", "Trade route", "Open the market\n9 no point\nno heading\nSee #10", "A price\nin blue"), ("5", "Map", "", "")])
        self.assertEqual((after, first), (8, 1))

    def test_every_language_is_complete(self):
        code = (build.ROOT / "tools/build.py").read_text(encoding="utf-8") + (build.ROOT / "tools/plans.py").read_text(encoding="utf-8") + (build.ROOT / "tools/plan.py").read_text(encoding="utf-8") + (build.ROOT / "tools/plan.js").read_text(encoding="utf-8") + (build.ROOT / "tools/stats.py").read_text(encoding="utf-8") + (build.ROOT / "tools/new.js").read_text(encoding="utf-8") + (build.ROOT / "tools/dev.py").read_text(encoding="utf-8")
        need_js = set(re.findall(r'(?:say|add)\("([^"]+)"\)', (build.ROOT / "tools/files.js").read_text(encoding="utf-8")))
        need = set(re.findall(r"""(?<![\w])(?:T|T_title|tr)\((?:"([^"]+)"|'([^']+)')""", code)) | {("_name", ""), ("Reports", ""), ("Still open", ""), ("Changed", ""), ("GitHub is open in a new tab. No new tab? Then click here:", ""), ("The points are copied. On GitHub choose <b>Edit</b> in the first post, paste them below the last point and save.", ""), ("The text is long, so it was copied. On GitHub click into the field <b>Report</b> and press Ctrl + V.", ""), ("The text is too long and could not be copied. Please shorten it a little.", ""), ("Solved", ""), ("People who helped", "")}
        need = {a or b for a, b in need} | {n for _, n in build.FIELDS + build.FACTS} | {x["description"] for x in (*build.STATUS.values(), *build.AI.values())} | {x.capitalize() for x in build.LIGHTS}
        for f in self.out.rglob("*.html"):
            need |= {html.unescape(x) for x in re.findall(r' data-t[tp]?="([^"]*)"', f.read_text(encoding="utf-8"))}
        need = {x for x in need | need_js if x not in ("All: ", "")}
        files = sorted((build.ROOT / "lang").glob("*.json"))
        self.assertEqual({f.stem for f in (self.out / "flags").glob("*.svg")}, {f.stem for f in files} | {"en"})
        jokes = [f for f in files if "_egg" in json.loads(f.read_text(encoding="utf-8"))]
        self.assertEqual([f.stem for f in jokes], ["tlh", "vul"])
        for f in jokes:
            self.assertEqual(set(json.loads(f.read_text(encoding="utf-8"))) - need, {"_egg"}, f.name)
        files = [f for f in files if f not in jokes]
        self.assertEqual(len(files), 9)
        for f in files:
            words = json.loads(f.read_text(encoding="utf-8"))
            self.assertEqual((need - set(words), set(words) - need), (set(), set()), f.name)
            for k, v in words.items():
                marks = re.findall(r"<[^>]*>", k)
                self.assertEqual(marks, re.findall(r"<[^>]*>", v)[:max(4, len(marks))], (f.name, k))
            guide = (build.ROOT / "howto" / f"{f.stem}.md").read_text(encoding="utf-8")
            english = (build.ROOT / "HOWTO.md").read_text(encoding="utf-8")
            self.assertEqual(re.findall(r"\((\w+)\.md\)|\(\.\./(HOWTO)\.md\)", guide), re.findall(r"\((\w+)\.md\)|\(\.\./(HOWTO)\.md\)", english.replace("](howto/", "](").replace("English ·", "[English](../HOWTO.md) ·").replace(f"({f.stem}.md)", "")), f.name)
            for part in (r"^\|", r"^\d\.", r"^   - ", r"^## "):
                self.assertEqual(len(re.findall(part, guide, re.M)), len(re.findall(part, english, re.M)), (f.name, part))
            for token in re.findall(r"`[^`]+`", english) + re.findall(r"\(https://[^)]+\)", english):
                self.assertIn(token.replace("what happened`", ""), guide, f.name)

    def test_empty_fields(self):
        self.assertEqual(build.sections("### Save game\n\nNone\n\n### Cause\n\n_No response_\n\n### Map\n\n3K"), {"map": "3K"})

    def test_graphics_card_and_ram(self):
        page = (self.out / "report/2.html").read_text(encoding="utf-8")
        for name, value in (("Graphics card", "NVIDIA GeForce RTX 4070, driver 566.14"), ("RAM", "32 GB")):
            self.assertIn(f'data-t="{name}"', page)
            self.assertIn(value, page)
            self.assertIn(value, (self.out / "report/2.md").read_text(encoding="utf-8"))
            self.assertIn(f'name="{name}"', (self.out / "new.html").read_text(encoding="utf-8"))

    def test_closed_is_not_open(self):
        i = {"number": 9, "title": "x", "state": "closed", "state_reason": "not_planned", "created_at": "2026-01-01T", "updated_at": "2026-01-01T", "html_url": "https://github.com/a/b", "body": None}
        self.assertEqual(build.report(i)["status"], "rejected")
        self.assertEqual(build.report(i | {"labels": [{"name": "status: accepted"}], "state_reason": "completed"})["status"], "fixed")
        self.assertEqual(build.report(i | {"labels": [{"name": "status: duplicate"}]})["status"], "duplicate")
        self.assertEqual(build.report(i | {"state": "open", "labels": [{"name": "status: needs info"}]})["status"], "question")
        self.assertEqual(build.report(i | {"state_reason": "duplicate"})["status"], "duplicate")


class Import(unittest.TestCase):
    ROWS = [{"id": f"r{n}", "title": f"T{n}", "edition": "beta", "mod_version": "7e555e79", "tags": ["Bug", "Event"], "status": "open", "summary": "S", "problem": "P", "cause": "", "fix": "```\na <b>\n```",
             "reporter": "Spock", "date": "2026-12-24", "discord": "https://discord.com/channels/1/2", "files": ["files/x/list.csv"]} for n in range(3)]

    class GitHub:
        """Keeps the reports like GitHub does."""
        def __init__(self):
            self.rows = []

        def create(self, data: dict) -> int:
            self.rows.append({"number": len(self.rows) + 1, "state": "open", "user": {"login": "github-actions[bot]"}} | data | {"labels": [{"name": n} for n in data["labels"]]})
            return len(self.rows)

        def change(self, number: int, data: dict):
            self.rows[number - 1] |= data | ({"labels": [{"name": n} for n in data["labels"]]} if "labels" in data else {})

        def run(self, rows: list[dict], count: int) -> list[str]:
            return imp.run(rows, count, "a/b", lambda: self.rows, self.create, self.change)

        def status(self) -> list[tuple[str, str]]:
            return [(build.label(i, "status"), i["state"]) for i in self.rows]

    def test_one_then_the_rest_and_never_twice(self):
        gh = self.GitHub()
        self.assertEqual([gh.run(self.ROWS, n) for n in (1, 0, 0)], [["r0"], ["r1", "r2"], []])

    def test_already_reported_by_the_tool(self):
        """The tool sends no mark, only the link to the post. Reports from the file may share a link."""
        rows = [r | {"discord": f"https://discord.com/channels/1/{n}"} for n, r in enumerate(self.ROWS)]
        for text in ("### Problem\n\nP\n\n### Discord\n\nhttps://discord.com/channels/1/1", "### Discord\r\n\r\nhttps://discord.com/channels/1/1\r\n\r\n### Problem\r\n\r\nP"):
            gh = self.GitHub()
            gh.create({"title": "T1", "body": text, "labels": []})
            self.assertEqual([gh.run(rows, 0), gh.run(rows, 0)], [["r0", "r2"], []])
        gh = self.GitHub()
        gh.create({"title": "T", "body": "### Problem\n\nlike https://discord.com/channels/1/1", "labels": []})      # only mentioned
        self.assertEqual(gh.run(rows, 0), ["r0", "r1", "r2"])

    def test_status_from_the_file(self):
        gh = self.GitHub()
        gh.run(self.ROWS, 0)
        gh.change(2, {"labels": ["status: to be fixed", "tag: Bug"]})
        rows = [r | {"status": s} for r, s in zip(self.ROWS, ("pending beta testing", "fixed", "fixed"))] + [self.ROWS[0] | {"id": "r3", "status": "fixed"}, self.ROWS[0] | {"id": "r4"}]
        self.assertEqual(gh.run(rows, 0), ["r3", "r4"])
        want = [("pending beta testing", "open"), ("to be fixed", "open"), ("fixed", "closed"), ("fixed", "closed"), ("open", "open")]      # what somebody has set on GitHub stays
        self.assertEqual(gh.status(), want)
        self.assertEqual([x["name"] for x in gh.rows[0]["labels"]], ["status: pending beta testing", "edition: beta", "tag: Bug", "tag: Event"])
        gh.run(rows, 0)
        self.assertEqual(gh.status(), want)

    def test_facts_reach_the_page(self):
        body = imp.body(self.ROWS[0] | {"facts": {"Stellaris version": "4.6.2", "Map": "3K Map"}}, "a/b")
        r = build.report({"number": 1, "title": "[Bug] T", "state": "open", "created_at": "2026-12-25T1", "updated_at": "2026-12-25T1", "html_url": "https://github.com/a/b", "user": {"login": "github-actions[bot]"}, "body": body})
        self.assertEqual((r["game_version"], r["map"], r["summary"]), ("4.6.2", "3K Map", "S"))

    def test_imported_report_reads_back(self):
        i = {"number": 1, "title": "[Bug] T", "state": "open", "created_at": "2026-12-25T1", "updated_at": "2026-12-25T1", "html_url": "https://github.com/a/b", "labels": [{"name": "status: open"}, {"name": "tag: Bug"}, {"name": "tag: Event"}]}
        r = build.report(i | {"body": imp.body(self.ROWS[0], "a/b"), "user": {"login": "github-actions[bot]"}})
        self.assertEqual((r["reporter"], r["created"], r["edition"], r["tags"], r["summary"]), ("Spock", "2026-12-24", "beta", ["Bug", "Event"], "S"))
        self.assertEqual(r["files"], [{"name": "list.csv", "url": "https://github.com/a/b/blob/main/files/x/list.csv"}])
        self.assertEqual(build.LINK.findall("[x](https://evil.example/a) [y](javascript:alert(1))"), [])
        self.assertIn("<pre>a &lt;b&gt;</pre>", build.page(r))
        self.assertEqual(build.report(i | {"body": imp.body(self.ROWS[0], "a/b"), "user": {"login": "someone"}})["reporter"], "someone")

    def test_every_stored_report_uses_known_tags(self):
        rows = json.loads((HERE.parent / "import/reports.json").read_text(encoding="utf-8"))
        self.assertEqual([r["id"] for r in rows if not r["tags"] or set(r["tags"]) - set(build.TAGS)], [])


class Triage(unittest.TestCase):
    def issue(self, *labels, body="", state="open", title="[Bug] T", reason=None):
        return {"number": 1, "title": title, "state": state, "state_reason": reason, "user": {"login": "tester"}, "labels": [{"name": n} for n in labels], "body": body}

    def plan(self, action, issue, trusted=False, latest="", name="issues", **event):
        c = triage.plan(name, {"action": action, **event}, issue, trusted, lambda: latest, "Boss")
        return sorted(c.add), sorted(c.remove), c.patch

    def comment(self, text, issue, trusted=True, who="dev"):
        return self.plan("created", issue, trusted, name="issue_comment", comment={"user": {"login": who}, "body": text})

    def test_new_report_gets_labels_from_its_text(self):
        for body in ("### Tags\n\nBug, UI (Interface)\n\n### Summary\n\nS", "**Tags:** bug, ui (interface), nonsense"):
            self.assertEqual(self.plan("opened", self.issue(body=body)), (["status: open", "tag: Bug", "tag: UI (Interface)"], [], {}))
        self.assertEqual(self.plan("opened", self.issue("status: open", title="[Suggestion] T")), (["kind: suggestion"], [], {}))

    def test_status_in_the_text_needs_rights(self):
        i = self.issue(body="Status: Fixed\nTags: Bug")
        self.assertEqual(self.plan("opened", i), (["status: open", "tag: Bug"], [], {}))
        self.assertEqual(self.plan("opened", i, True), (["status: fixed", "tag: Bug"], [], {"state": "closed", "state_reason": "completed"}))
        self.assertEqual(self.comment("Status: fixed\nFixed in: abc", self.issue("status: open"), False), ([], [], {}))

    def test_editing_changes_only_the_edited_tags(self):
        i = self.issue("status: seen", "tag: Bug", "tag: Economy", body="Tags: Bug, Event")
        self.assertEqual(self.plan("edited", i, changes={"body": {"from": "Tags: Bug, Crash"}}), (["tag: Event"], [], {}))
        self.assertEqual(self.plan("edited", self.issue("status: seen", "tag: Bug", body="Tags: Event"), changes={"body": {"from": "Tags: Bug"}}), (["tag: Event"], ["tag: Bug"], {}))
        self.assertEqual(self.plan("edited", i, changes={"title": {"from": "x"}}), ([], [], {}))

    def test_one_status_and_the_newest_wins(self):
        i = self.issue("status: open", "status: fixed")
        new = {"label": {"name": "status: fixed"}}
        self.assertEqual(self.plan("labeled", i, True, "fixed", **new), ([], ["status: open"], {"state": "closed", "state_reason": "completed"}))
        self.assertEqual(self.plan("labeled", self.issue("status: to be fixed", state="closed"), True, **{"label": {"name": "status: to be fixed"}}), ([], [], {"state": "open"}))
        self.assertEqual(self.plan("labeled", self.issue("status: open", state="closed"), True, label={"name": "tag: Bug"}), ([], [], {}))
        self.assertEqual(self.plan("unlabeled", self.issue(), True, label={"name": "status: open"}), ([], [], {}))

    def test_closing_and_reopening(self):
        for reason, status in (("completed", "fixed"), ("not_planned", "rejected"), ("duplicate", "duplicate")):
            self.assertEqual(self.plan("closed", self.issue("status: open", state="closed", reason=reason)), ([f"status: {status}"], ["status: open"], {}))
        self.assertEqual(self.plan("closed", self.issue("status: user error", state="closed", reason="completed")), ([], [], {}))
        self.assertEqual(self.plan("reopened", self.issue("status: fixed")), (["status: open"], ["status: fixed"], {}))

    def test_closed_and_opened_again_at_once(self):
        self.assertEqual(self.plan("closed", self.issue("status: open"), True), ([], [], {}))
        self.assertEqual(self.plan("reopened", self.issue("status: fixed", state="closed"), True), ([], [], {}))

    def test_close_with_comment(self):
        c = [{"user": {"login": "dev"}, "body": "Status: Question", "created_at": "2026-12-26T03:00:01Z"}]
        self.assertTrue(triage.closed_with_command(c, "dev", "2026-12-26T03:00:02Z"))
        self.assertFalse(triage.closed_with_command(c, "other", "2026-12-26T03:00:02Z"))
        self.assertFalse(triage.closed_with_command(c, "dev", "2026-12-26T03:05:00Z"))
        self.assertFalse(triage.closed_with_command([c[0] | {"body": "Thanks"}], "dev", "2026-12-26T03:00:02Z"))

    def test_both_runs_at_once(self):
        """The whole run against an invented GitHub that already has two statuses."""
        there = {"number": 2, "title": "[Bug] T", "state": "open", "user": {"login": "x"}, "labels": [{"name": "status: fixed"}, {"name": "status: question"}], "body": ""}

        def call(method, url, token, data=None):
            if "permission" in url:
                return {"permission": "admin"}
            if method == "DELETE":
                there["labels"] = [x for x in there["labels"] if x["name"] != triage.urllib.parse.unquote(url.rsplit("/", 1)[1])]
            elif method == "PATCH":
                there.update(data)
            return json.loads(json.dumps(there))
        events = [{"event": "labeled", "label": {"name": f"status: {s}"}} for s in ("fixed", "question")]
        with tempfile.TemporaryDirectory() as d, mock.patch.object(triage, "call", call), mock.patch.object(triage, "fetch_pages", lambda u, t: events):
            f = Path(d) / "e.json"
            f.write_text(json.dumps({"action": "unlabeled", "label": {"name": "tag: Bug"}, "issue": there, "sender": {"login": "dev"}}), encoding="utf-8")
            with mock.patch.dict("os.environ", {"GITHUB_EVENT_NAME": "issues", "GITHUB_REPOSITORY": "a/b", "GITHUB_TOKEN": "t", "GITHUB_EVENT_PATH": str(f)}), mock.patch("builtins.print"):
                triage.main()
        self.assertEqual((there["labels"], there["state"]), ([{"name": "status: question"}], "open"))

    def test_comments_of_the_team(self):
        i = self.issue("status: open", body="### Summary\n\nS\n\n### Fixed in\n\nold\n\n### Cause\n\nC")
        add, remove, patch = self.comment("Thanks!\n**Fixed in:** `7e555e79`", i)
        self.assertEqual((add, remove, patch["state"]), (["status: fixed"], ["status: open"], "closed"))
        self.assertEqual(build.sections(patch["body"]), {"summary": "S", "cause": "C", "fixed in": "7e555e79"})
        self.assertEqual(self.comment("Status: To be Fixed", i), (["status: to be fixed"], ["status: open"], {}))
        self.assertEqual(self.comment("status: angenommen", i), (["status: to be fixed"], ["status: open"], {}))
        self.assertEqual(self.comment("Fixed in: <b>x</b>", i)[2]["body"].count("<"), 0)

    def test_first_answer_of_a_developer_means_seen(self):
        i = self.issue("status: open")
        self.assertEqual(self.comment("I look into it", i), (["status: seen"], ["status: open"], {}))
        for who, trusted in (("tester", True), ("Boss", True), ("other", False)):
            self.assertEqual(self.comment("hello", i, trusted, who), ([], [], {}))
        q = self.issue("status: question")
        self.assertEqual(self.comment("hello", q), ([], [], {}))
        self.assertEqual(self.comment("It is map 3K", q, False, "tester"), (["status: seen"], ["status: question"], {}))


    def test_tester_says_fixed(self):
        both = "Retested:\nworks now in f97c0bb9: 3K Map, new game\nstill there in f97c0bb9: 1400+ Map, new game"
        for status in ("status: fixed in dev", "status: pending beta testing"):
            i = self.issue(status, "tag: Bug")
            self.assertEqual(self.comment("works now in f97c0bb9", i, False, "tester"), (["status: tester says fixed"], [status], {}))      # stays open, needs no rights
            for text in ("still there", "I think it works now", "> works now"):
                self.assertEqual(self.comment(text, i, False, "tester"), ([], [], {}), text)
        light = self.issue("status: tester says fixed")
        self.assertEqual(self.comment("still there", light, False, "tester"), (["status: pending beta testing"], ["status: tester says fixed"], {}))
        for status in ("status: fixed in dev", "status: pending beta testing", "status: tester says fixed"):
            self.assertEqual(self.comment(both, self.issue(status), False, "tester"), (["status: partly fixed"], [status], {}))
        partly = self.issue("status: partly fixed")
        for text in ("works now", "still there", both):                                                               # only the team knows if every case was tested
            self.assertEqual(self.comment(text, partly, False, "tester"), ([], [], {}), text)
        self.assertEqual(self.comment("works now\nStatus: Tester Says Fixed", partly), (["status: tester says fixed"], ["status: partly fixed"], {}))
        self.assertEqual(self.comment(both + "\nStatus: Partly Fixed", self.issue("status: confirmed")), (["status: partly fixed"], ["status: confirmed"], {}))
        self.assertEqual(self.comment("works now", light, False, "tester"), ([], [], {}))
        for i in (self.issue("status: open"), self.issue("status: to be fixed"), self.issue("status: fixed", state="closed"), self.issue("status: pending beta testing", title="[Suggestion] T")):
            self.assertEqual(self.comment("works now", i, False, "tester"), ([], [], {}))
        self.assertEqual(self.comment("works now\nStatus: Fixed", light)[0], ["status: fixed"])                       # the team decides
        self.assertEqual(self.comment("works now\nStatus: Confirmed", self.issue("status: pending beta testing"))[0], ["status: confirmed"])
        self.assertEqual(self.comment("Status: Tester Says Fixed", self.issue("status: confirmed")), (["status: tester says fixed"], ["status: confirmed"], {}))
        bot = triage.plan("issue_comment", {"action": "created", "comment": {"user": {"login": "github-actions[bot]", "type": "Bot"}, "body": "works now"}}, self.issue("status: pending beta testing"), False, lambda: "")
        self.assertEqual((bot.add, bot.remove), ([], []))

    def test_kind_from_a_comment(self):
        bug, idea = self.issue("status: open", "tag: Bug", "tag: Event"), self.issue("status: open", "tag: Event", "kind: suggestion", title="[Suggestion] T")
        self.assertEqual(self.comment("Kind: Suggestion", bug), (["kind: suggestion"], ["tag: Bug"], {"title": "[Suggestion] T"}))       # the status stays
        self.assertEqual(self.comment("**kind:** bug", idea), (["tag: Bug"], ["kind: suggestion"], {"title": "[Bug] T"}))
        self.assertEqual(self.comment("Kind: Bug", self.issue("status: open", title="[suggestion]T")), (["tag: Bug"], [], {"title": "[Bug] T"}))      # only the title said so
        self.assertEqual(self.comment("Kind: Suggestion\nStatus: To be Fixed", bug), (["kind: suggestion", "status: to be fixed"], ["status: open", "tag: Bug"], {"title": "[Suggestion] T"}))
        for text, i, trusted in (("Kind: Suggestion", bug, False), ("Kind: Bug", bug, True), ("Kind: Suggestion", idea, True), ("Kind: Test plan", bug, True),
                                 ("Kind: Bug", self.issue("status: open", "kind: test plan", title="[Test plan] T"), True), ("```\nKind: Suggestion\n```", bug, True)):
            self.assertEqual(self.plan("created", i, trusted, name="issue_comment", comment={"user": {"login": "Boss"}, "body": text}), ([], [], {}), text)

    def test_unchecked_ai(self):
        found = lambda n: f"### Summary\n\nx\n\n### Found by\n\n{build.FOUND[n]}"
        cause = "### Cause\n\nAssumption by an AI, not verified:\n\nx"
        self.assertEqual([build.ai_in(x) for x in (found(0), found(1), found(2), cause, "### Summary\n\nUnconfirmed suspicion: found automatically, nobody has seen it in the game yet.\n\nx", "### Summary\n\nAn AI or a tool told me", "")],
                         ["", "", "unchecked", "cause", "unchecked", "", ""])
        plain, marked = self.issue("status: confirmed", "tag: Bug"), self.issue("status: confirmed", "tag: Bug", "ai: unchecked")
        self.assertEqual(self.comment("AI: checked", marked), ([], ["ai: unchecked"], {}))
        self.assertEqual(self.comment("AI: unchecked", plain), (["ai: unchecked"], [], {}))
        for text, i, trusted in (("AI: checked", marked, False), ("AI: checked", plain, True), ("AI: maybe", marked, True), ("The AI: checked it", marked, True)):
            self.assertEqual(self.comment(text, i, trusted), ([], [], {}), text)
        new = plain | {"body": found(2)}
        self.assertEqual(self.plan("opened", new)[0], ["ai: unchecked"])
        self.assertEqual(self.plan("edited", new, changes={"body": {"from": found(2) + " "}})[0], [])                 # the team took it away, a small edit does not bring it back
        self.assertEqual(self.plan("edited", marked | {"body": found(0)}, changes={"body": {"from": found(2)}})[1], ["ai: unchecked"])
        both = self.issue("status: open", "tag: Bug", "ai: unchecked", "ai: cause")
        self.assertEqual(self.plan("labeled", both, label={"name": "ai: cause"}), ([], ["ai: unchecked"], {}))
        row = build.report({**json.loads((build.ROOT / "tests" / "sample.json").read_text(encoding="utf-8"))[1], "labels": [{"name": "status: open"}, {"name": "ai: unchecked"}]})
        self.assertIn("AI, unchecked", build.tags(row))
        self.assertIn('<section class="ai">', build.page(row))

    def test_severity(self):
        plain, high = self.issue("status: confirmed", "tag: Bug"), self.issue("status: confirmed", "tag: Bug", "severity: high")
        self.assertEqual(self.comment("Severity: High", plain), (["severity: high"], [], {}))                         # the status stays
        self.assertEqual(self.comment("**severity:** low", high), (["severity: low"], ["severity: high"], {}))
        self.assertEqual(self.comment("Severity: None", high), ([], ["severity: high"], {}))
        self.assertEqual(self.comment("Severity: High\nStatus: To be Fixed", plain), (["severity: high", "status: to be fixed"], ["status: confirmed"], {}))
        for text, i, trusted in (("Severity: High", plain, False), ("Severity: High", high, True), ("Severity: huge", plain, True), ("```\nSeverity: High\n```", plain, True)):
            self.assertEqual(self.plan("created", i, trusted, name="issue_comment", comment={"user": {"login": "Boss"}, "body": text}), ([], [], {}), text)
        both = self.issue("status: confirmed", "tag: Bug", "severity: high", "severity: low")                        # by hand: the last one counts
        self.assertEqual(self.plan("labeled", both, label={"name": "severity: low"}), ([], ["severity: high"], {}))
        self.assertEqual(self.plan("labeled", high, label={"name": "severity: low"}), ([], [], {}))                  # it is gone again in the meantime
        rows = build.report({**json.loads((build.ROOT / "tests" / "sample.json").read_text(encoding="utf-8"))[1], "labels": [{"name": "status: open"}, {"name": "severity: high"}]})
        self.assertEqual(rows["severity"], "high")
        self.assertIn("s-high", build.tags(rows))
        self.assertNotIn("Severity", build.tags(rows | {"severity": ""}))

    def test_suggestion_or_bug_by_hand(self):
        both, i = ("status: open", "tag: Bug", "tag: Event", "kind: suggestion"), self.issue
        late = {"created_at": "2026-12-01T10:00:00Z", "updated_at": "2026-12-02T10:00:00Z"}

        def label(action, name, issue, times=late):
            c = triage.plan("issues", {"action": action, "label": {"name": name}, "issue": times}, issue, True, lambda: "")
            return sorted(c.add), sorted(c.remove), c.patch

        self.assertEqual(label("labeled", "kind: suggestion", i(*both)), ([], ["tag: Bug"], {"title": "[Suggestion] T"}))
        self.assertEqual(label("labeled", "tag: Bug", i(*both, title="[Suggestion] T")), ([], ["kind: suggestion"], {"title": "[Bug] T"}))
        for title, patch in (("[Suggestion] T", {"title": "[Bug] T"}), ("[Bug] T", {})):
            self.assertEqual(label("unlabeled", "kind: suggestion", i("status: open", "tag: Event", title=title)), (["tag: Bug"], [], patch))
        new = {"created_at": "2026-12-01T10:00:00Z", "updated_at": "2026-12-01T10:00:02Z"}                            # created with both labels
        self.assertEqual(label("labeled", "tag: Bug", i(*both, title="[Suggestion] T"), times=new), ([], ["tag: Bug"], {}))
        self.assertEqual(label("labeled", "tag: Event", i("status: open", "tag: Bug", "tag: Event")), ([], [], {}))

    def test_suggestion_never_gets_the_tag_bug_from_its_text(self):
        body = "### Tags\n\nBug, Event\n\n### Summary\n\nS"
        i = self.issue("status: open", "kind: suggestion", title="[Suggestion] T", body=body)
        self.assertEqual(self.plan("edited", i, changes={"body": {"from": "S"}}), (["tag: Event"], [], {}))
        self.assertEqual(self.plan("opened", self.issue(title="[Suggestion] T", body=body))[0], ["kind: suggestion", "status: open", "tag: Event"])
        old = self.issue("status: open", "kind: suggestion", "tag: Bug", title="[Suggestion] T", body="### Tags\n\nBug")
        self.assertEqual(self.comment("Kind: Suggestion", old), ([], ["tag: Bug"], {}))                               # from before this rule
        for x in (old, old | {"labels": old["labels"][:2]}):
            self.assertEqual(build.report(x | {"created_at": "2026-12-01T1", "updated_at": "2026-12-01T1", "html_url": ""})["tags"], [])

    def test_answers_stay_when_a_tester_takes_it_back(self):
        say = lambda who, text, at: {"user": {"login": who}, "body": text, "created_at": at}
        notes = [say("a", "works now", "2026-12-03"), say("b", "still there", "2026-12-04T1")]
        way = [{"at": a, "status": s} for a, s in (("2026-12-02", "pending beta testing"), ("2026-12-03", "tester says fixed"), ("2026-12-04T2", "pending beta testing"))]
        self.assertEqual([(a["by"], a["works"]) for a in build.retests({"notes": notes}, way)], [("a", True), ("b", False)])
        way += [{"at": "2026-12-05", "status": "to be fixed"}, {"at": "2026-12-06", "status": "pending beta testing"}]                # a new fix starts again
        self.assertEqual(build.retests({"notes": notes}, way), [])

    def test_hint_for_a_similar_report(self):
        make = lambda n, title, body="": self.issue(title=title, body=body) | {"number": n, "created_at": "2026-12-01T1", "updated_at": "2026-12-01T1", "html_url": ""}
        old = [make(1, "[Bug] STH_borg.1007 shows no name"), make(2, "[Bug] Other"), make(3, "[Bug] T", "### Cause\n\nsth_borg.1007")]
        text = triage.hint(old, make(4, "[Bug] Empire name missing", "### What / Where\n\nsth_borg.1007"))
        self.assertIn("- #1\n", text)
        self.assertNotIn("#3", text)
        self.assertEqual(triage.hint(old, make(4, "[Bug] Something else")), "")
        r = build.report(old[0] | {"notes": [{"body": text, "created_at": "2026-12-01T1"}]})
        self.assertEqual(r["notes"], [])


class Versions(unittest.TestCase):
    KNOWN = {"beta": ["7e555e79"], "release": [], "game": ["4.6.2"], "never": ["bad0bad0"]}

    def issue(self, version, status="open", role="NONE", game="4.7", day=1):
        return {"number": day, "title": "[Bug] T", "state": "open", "user": {"login": "x"}, "author_association": role, "created_at": f"2026-12-{day:02}T1", "updated_at": "2026-12-01T1", "html_url": "",
                "labels": [{"name": f"status: {status}"}], "body": f"### Edition\n\nbeta\n\n### Mod version\n\nother\n\n### Other mod version\n\n{version}\n\n### Stellaris version\n\n{game}"}

    def test_only_checked_reports_count(self):
        got = versions.learn(self.KNOWN, [self.issue("aaaaaaa1"), self.issue("aaaaaaa2", "rejected"), self.issue("aaaaaaa3", "confirmed", day=2), self.issue("aaaaaaa4", role="COLLABORATOR", day=3),
                                          self.issue("bad0bad0", "seen"), self.issue('x"] evil', "seen", game="4.6.10")])
        self.assertEqual(got, {"beta": ["aaaaaaa4", "aaaaaaa3", "7e555e79"], "release": [], "game": ["4.7", "4.6.10", "4.6.2"], "never": ["bad0bad0"]})

    def test_only_the_team_says_what_is_newest(self):
        self.assertEqual(versions.learn(self.KNOWN, [self.issue("aaaaaaa3", "confirmed")])["beta"], ["7e555e79", "aaaaaaa3"])

    def test_entered_by_hand(self):
        self.assertEqual(versions.newest(self.KNOWN, "beta", " BAD0BAD0 ")["beta"], ["bad0bad0", "7e555e79"])
        self.assertEqual(versions.newest(self.KNOWN, "game", "v4.7")["game"], ["4.7", "4.6.2"])
        with self.assertRaises(SystemExit):
            versions.newest(self.KNOWN, "beta", "$(rm x)")

    def test_forms_are_up_to_date(self):
        opts = versions.options(json.loads((build.ROOT / "versions.json").read_text(encoding="utf-8")))
        for f in versions.FORMS.glob("*.yml"):
            text = f.read_text(encoding="utf-8")
            self.assertEqual(versions.fill(text, opts), text, f"{f.name}: run python tools/versions.py")
        self.assertIn('"7e555e79 (beta)", ', text)

    def test_edition_and_version_cannot_differ(self):
        def got(body):
            r = build.report(self.issue("x", "open") | {"body": body, "labels": []})
            return r["edition"], r["mod_version"]
        self.assertEqual(got("### Mod version\n\n287b59 (release)"), ("release", "287b59"))
        self.assertEqual(got("### Mod version\n\nother (beta)\n\n### Other mod version\n\nabcdef12"), ("beta", "abcdef12"))
        self.assertEqual(got("### Edition\n\nrelease\n\n### Mod version\n\n7e555e79 (beta)"), ("beta", "7e555e79"))
        self.assertEqual(got("### Edition\n\nbeta\n\n### Mod version\n\n7e555e79"), ("beta", "7e555e79"))


@unittest.skipUnless(shutil.which("node"), "needs Node.js")
class Files(unittest.TestCase):
    STATE = 'version="x"\nplayer=\n{\n\t{\n\t\tname="Jörg \\"J\\""\n\t\tcountry=0\n\t}\n \n\t{\n\t\tname="Shinzon"\n\t\tcountry=1\n\t}\n \n}\ntick=0\nleader={ name="Shinzon" }\nraw='.encode() + bytes(range(256)) * 900 + b"\n"

    def clean(self, files, folder=False):
        with tempfile.TemporaryDirectory() as d:
            for i, v in enumerate(files.values()):
                Path(d, str(i)).write_bytes(v)
            js = """const fs=require("fs"),{clean,crashFolder}=require(process.argv[1]),d=process.argv[2],n=JSON.parse(process.argv[3]);let f=n.map((x,i)=>[x,new Blob([fs.readFileSync(d+"/"+i)])]);
                if(process.argv[4])f=crashFolder(f);clean(f).then(async r=>{if(r.blob)fs.writeFileSync(d+"/new.zip",Buffer.from(await r.blob.arrayBuffer()));console.log(JSON.stringify([r.list,r.name]))})"""
            p = subprocess.run(["node", "-e", js, str(build.ROOT / "tools/files.js"), d, json.dumps(list(files)), "x" if folder else ""], capture_output=True, encoding="utf-8")
            rows, name = json.loads(p.stdout)
            got = {}
            if Path(d, "new.zip").exists():
                with zipfile.ZipFile(Path(d, "new.zip")) as z:
                    self.assertIsNone(z.testzip())
                    got = {n: z.read(n) for n in z.namelist()}
            return rows, name, got

    def save(self, **files):
        b = io.BytesIO()
        with zipfile.ZipFile(b, "w", zipfile.ZIP_DEFLATED) as z:
            for k, v in files.items():
                z.writestr(k, v)
        return b.getvalue()

    def test_only_the_player_names_change(self):
        rows, name, got = self.clean({"Käse.sav": self.save(gamestate=self.STATE, meta=b"m\n")})
        self.assertEqual((rows, name, list(got)), ([{"name": "Käse.sav", "names": ['Jörg \\"J\\"', "Shinzon"]}], "Käse.zip", ["Käse.sav"]))
        with zipfile.ZipFile(io.BytesIO(got["Käse.sav"])) as z:
            self.assertIsNone(z.testzip())
            want = self.STATE.replace('"Jörg \\"J\\""'.encode(), b'"Player 1"').replace(b'"Shinzon"', b'"Player 2"', 1)
            self.assertEqual({n: z.read(n) for n in z.namelist()}, {"gamestate": want, "meta": b"m\n"})

    def test_unknown_files_are_left_out(self):
        bad = {"a.sav": self.save(gamestate=b"tick=0\n", meta=b""), "b.sav": self.save(gamestate=self.STATE), "c.sav": self.save(gamestate=self.STATE, meta=b"", more=b""),
               "d.sav": self.save(gamestate=self.STATE.replace(b"name=", b"called=", 1), meta=b""), "e.log": b"a\0b", "f.exe": b"x"}
        self.assertEqual(self.clean(bad), ([{"name": n, "left": "unknown"} for n in bad], "a.zip", {}))

    def test_names_in_logs(self):
        log = ('[1] C:\\Users\\Jörg Müller\\Documents\\a.txt and "D:/Users/max"\r\nC:\\Users\\Public\\x /home/eva/.local Z:\\home\\eva\\x gfx/home/ship.dds\nUSERNAME=max id 76561190000000000 to a.b@c-d.org\n'
               '[0] Audio device: Headphones of Max\nname="Fleet" @var = 3 v4.6.2')
        want = ('[1] C:\\Users\\<user>\\Documents\\a.txt and "D:/Users/<user>"\r\nC:\\Users\\Public\\x /home/<user>/.local Z:\\home\\<user>\\x gfx/home/ship.dds\nUSERNAME=<user> id <steam id> to <mail>\n'
                '[0] Audio device: <device>\nname="Fleet" @var = 3 v4.6.2')
        big = log + "\n" + "x" * 70000 + "\n" + log * 3 + "\n"
        rows, _, got = self.clean({"error.log": log.encode(), "game.log": big.encode(), "empty.log": b""})
        self.assertEqual([r["found"] for r in rows], [8, 32, 0])
        self.assertEqual((got["error.log"].decode(), got["empty.log"]), (want, b""))
        self.assertEqual(got["game.log"].decode(), want + "\n" + "x" * 70000 + "\n" + want * 3 + "\n")

    def test_crash_folder(self):
        new, old = "crashes/stellaris_20261220_204156/", "crashes/stellaris_20261101_101010/"
        rows, name, got = self.clean({old + "meta.yml": b"old", new + "meta.yml": b"Store: steam\n", new + "settings.txt": b'\tx=1\nname="Max"\n', new + "minidump.dmp": b"Max\0", "crashes/notes.txt": b"x"}, folder=True)
        self.assertEqual(name, "stellaris_20261220_204156.zip")
        self.assertEqual(got, {"stellaris_20261220_204156/meta.yml": b"Store: steam\n", "stellaris_20261220_204156/settings.txt": b'\tx=1\nname="Player"\n'})
        self.assertEqual(rows[-1], {"name": "stellaris_20261220_204156/minidump.dmp", "left": "memory"})


class Crash(unittest.TestCase):
    def ask(self, tags, attachments):
        body = f"### Tags\n\n{tags}\n\n### Attachments\n\n{attachments}"
        return triage.ask_for_crash({"number": 1, "title": "[Bug] T", "state": "open", "user": {"login": "x"}, "labels": [], "body": body, "created_at": "2026-12-01T1", "updated_at": "2026-12-01T1", "html_url": ""}, "Spock55000/stnh-reports")

    def test_only_a_crash_without_folder(self):
        self.assertIn("(https://spock55000.github.io/stnh-reports/files.html)", self.ask("Bug, Crash", "_No response_"))
        self.assertIn(build.CRASH, self.ask("Crash", "[error.log](https://github.com/user-attachments/files/1/error.log)"))
        self.assertEqual(self.ask("Crash", "[a.zip](https://github.com/user-attachments/files/1/stellaris_20261220_204156.zip)"), "")
        self.assertEqual(self.ask("Bug", "_No response_"), "")


if __name__ == "__main__":
    unittest.main()

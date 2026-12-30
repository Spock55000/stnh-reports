# STNH Reports (draft)

Bug reports and suggestions for the Stellaris mod **Star Trek New Horizons**, collected as GitHub issues, with a readable overview page.
It covers the **release** and the **beta**; the page can be filtered by edition.

- **How it works for testers:** [How to report](https://spock55000.github.io/stnh-reports/howto.html), made from [HOWTO.md](HOWTO.md), auf Deutsch für Betreuer: [ANLEITUNG.md](ANLEITUNG.md)
- **Report a bug:** *Issues* → *New issue* → *Bug report* or *Suggestion*
- **Read reports:** the overview page (Settings → Pages shows its address)
- **Questions and answers about this repository:** [convo](convo/README.md)
- **For tools and AI:** `index.json` and `llms.txt` next to the overview page

This repository is **public**. Do not post real names or paths that contain your user name. Save games, logs and crash folders: [this page](https://spock55000.github.io/stnh-reports/files.html) takes the names out first, it works in the browser and sends nothing. Never upload `minidump.dmp`.

## First setup (once)

1. Upload these files to an empty repository, branch `main`.
2. Settings → Pages → Source: **GitHub Actions**.
3. Actions → **Create labels** → Run workflow. Later it runs by itself when `labels.json` changes.
4. Actions → **Build overview** → Run workflow. Later it runs by itself after every change.

## How it works

Every report is an issue. Labels carry status, tags and kind. Edition and versions come from the form. The comments are the notes of the team.

- `labels.json` is the only list of status, traffic light and tags.
- `tools/triage.py` (workflow *Set labels*) turns the text of a report into labels, keeps exactly one status, and closes or reopens the report to match.
- `tools/versions.py` (workflow *Update version list*) takes new versions from checked reports into `versions.json` and the forms, after every new report and once a day. The newest version can also be entered by hand. After changing tags in `labels.json`, it updates the form as well.
- `tools/plan.py` and `plan.js`: the page “New test plan”. Points are collected there, also from a report (`plan.html#10`), and handed to GitHub.
- `settings.json`: settings for everybody who uses A.R.G.U.S. `"discord": false` turns Discord off there.
- `tools/plans.py` reads test plans, and from their comments who tests what and the results. In `index.json` every point has `takers` (`by`, `since`, `last`: the last sign of life), `results` (`by`, `state`, `note`, `date`, `mod`, `report`, `old`) and `closed` (a date or empty).
- `tools/remind.py` (workflow *Remind*) reminds once if a question or a retest gets no answer for two weeks.
- `tools/build.py` (workflow *Build overview*) rebuilds the page after every change.

The page and the guide exist in ten languages. `lang/*.json` holds the words of the page, `howto/*.md` the guides. A new language needs one file in each folder and its flag as `lang/*.svg`. Files with `_egg` are jokes with few words. The translations were made with AI and not checked by native speakers, corrections are welcome. Reports, status and tags stay English.

Nothing has dependencies.

### For tools that create reports

Title `[Bug] …`, `[Suggestion] …` or `[Test plan] …`. The text uses the labels of the form as headings: `### Mod version`, an empty line, then the answer. `### Mod version` contains the edition: `7e555e79 (beta)` or `287b59 (release)`. For tags, a line `Tags: Bug, Event` works too.
Labels are not needed: testers without rights cannot set them, *Set labels* does it. A status in the text (`Status: To be Fixed`) only counts if the author has rights in this repository, everybody else starts with *Open*.

Reports are ordinary user text: the page escapes everything and shows images only from GitHub.

`import/reports.json` holds older reports from Discord. Actions → **Import reports** turns them into issues, one at a time or all at once, and never twice.

Test locally: `python tools/build.py --sample tests/sample.json --out site`, then open `site/index.html`. Tests: `python -m unittest discover -s tests`.

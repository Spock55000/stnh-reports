"""The page argus.html: how a tester reports straight from the tool A.R.G.U.S. The buttons are named as in the tool, in German or English."""
from __future__ import annotations

TOOL = "https://github.com/Spock55000/STNH-ARGUS"
GUIDES = "https://spock55000.github.io/STNH-ARGUS/"      # goes on to the language of the reader
CSS = """.tool{display:flex;gap:18px;align-items:center}.tool img{width:72px;height:72px;margin:0;flex:none}.tool h1,.tool p{margin:0}ol.steps{padding-left:24px;margin:6px 0}ol.steps li{margin:8px 0}"""


def head(tag: str, text: str) -> str:
    return f'<div class="tool"><img src="argus.png" alt=""><div><{tag}>A.R.G.U.S.</{tag}><p class="mut">Automated Report Generator &amp; Unified Scanner</p>{text}</div></div>'


def page(T) -> str:
    items = lambda *xs: "".join(f"<li>{x}</li>" for x in xs)
    return f'''{head("h1", "")}
<p>{T("A free tool for Windows. It searches the mod, save games and logs for the cause of a bug, writes the report and sends it here. You do not need it: the form on this page works for everybody.")}</p>
<p><a class="big" href="{TOOL}/releases/latest">{T("Get A.R.G.U.S.")}</a> · <a href="{GUIDES}">{T("Guides in ten languages")}</a></p>
<section><h2>{T("Report from A.R.G.U.S.")}</h2><p>{T("You need a free GitHub account and the newest version of the tool.")}</p><ol class="steps">{items(
        T("<b>Beginner</b>: follow the four steps in the window, in English please. After <b>Finish report</b> a preview opens. Nothing is sent yet."),
        T("<b>Advanced</b> and <b>Expert</b>: open your case, go to the tab <b>Bug report</b> and click <b>Report to the reports repo …</b>. The same preview opens. Title, problem and mod version are required."),
        T("Only the first time: click <b>Sign in to GitHub</b> and enter the code from the tool on github.com/login/device. The tool never sees your password. Never enter a code that somebody else gave you."),
        T("Read the preview. If the report may already be here, the tool shows the link. Then please add a note there instead."),
        T("Click <b>Report publicly</b>. Afterwards the link is in your case, and a few minutes later the report is in the overview."),
        T("Files do not go along by themselves. The report opens in the browser, and with it the folder with your files. Drag them into a comment there. Save games, logs and crash folders go through this page first:") + f' <a href="files.html">{T("Files for your report")}</a>')}</ol></section>
<section><h2>{T("What becomes public?")}</h2><ul class="short">{items(
        T("Your GitHub name and exactly the text from the preview: title, problem, cause, suggested fix, versions, system, map, empire and the other details."),
        T("Everybody on the internet can read it, without an account."),
        T("The tool takes your Windows user name out of folder paths. If the name stands somewhere else in the text, it warns you. Please look yourself as well."),
        T("Your files only become public when you drag them into the report yourself."))}</ul>
<p>{T("Something is wrong? You can change your report on GitHub at any time. Only Spock can delete it, please write to him.")}</p></section>
<section><h2>{T("More that A.R.G.U.S. can do with this page")}</h2><ul class="short">{items(
        T("Get a report from here as your own case, by its number or link."),
        T("Compare your cases with this page: what is new, where is the status different, what is still missing here."),
        T("Get test plans, see who is testing which point, and send your results."))}</ul></section>'''

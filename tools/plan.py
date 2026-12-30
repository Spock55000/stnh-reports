"""The page "New test plan" (plan.html, see plan.js): developers collect points for testers, also straight from a report."""
from __future__ import annotations

import html

CSS = """#plan{--err:#c62828}#plan label{display:block;margin:12px 0}#plan label>span{display:block;font-weight:600;margin-bottom:4px}#plan input,#plan select,#plan textarea{width:100%;box-sizing:border-box}#plan textarea{min-height:5em}#plan ol{padding-left:24px}#plan li{margin:10px 0}#plan li .text{display:block}#plan button:disabled{opacity:.5;cursor:default}
.ask{display:inline-block;font:700 1rem system-ui,sans-serif;background:none;color:var(--acc);cursor:pointer;padding:9px 18px;border:2px solid var(--line);border-radius:10px;text-decoration:none}"""


def page(repo: str, T, offered: list[str], now: str) -> str:
    esc = lambda s: html.escape(s, quote=True)
    star = ' <i class="star">*</i>'
    return f'''<h1>{T("New test plan")}</h1><p class="mut">{T("Collect the points here. Nothing is sent before you click <b>Create</b> on GitHub.")}</p>
<form id="plan" class="f" data-repo="{esc(repo)}" novalidate><section><h2>{T("Add a point")}</h2><label class="f"><span>{T("From a report")}</span><select name="from"><option value=""></option></select></label>
<label class="f"><span>{T("Title")}{star}</span><input type="text" name="title" maxlength="150" autocomplete="off"></label>
<label class="f"><span>{T("What to do")}</span><textarea name="steps"></textarea></label><label class="f"><span>{T("Expected")}</span><input type="text" name="expect" autocomplete="off"></label>
<p><button type="button" class="ask" id="add">＋ {T("Add to the list")}</button></p></section>
<section><h2>{T("Points")}</h2><p class="mut" id="none">{T("Nothing in the list yet.")}</p><ol id="list"></ol>
<label class="f"><span>{T("Where do the points go?")}</span><select name="into"><option value="" data-t="New test plan">New test plan</option></select></label>
<div id="fresh"><label class="f"><span>{T("What is the plan about?")}</span><input type="text" name="name" maxlength="150" autocomplete="off"></label><label class="f"><span>{T("Mod version")}</span><select name="version">{"".join(f'<option>{esc(v)}</option>' for v in offered)}</select></label></div>
<p class="end"><button class="big" id="send" disabled>{T("Continue on GitHub")}</button></p></section>
<section id="ready" role="status" hidden><p id="note"></p><p><a class="big" id="go" target="_blank" rel="noopener">{T("Open GitHub")}</a></p></section></form><script src="new.js?v={now}"></script><script src="plan.js?v={now}"></script>'''

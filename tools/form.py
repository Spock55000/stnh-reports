"""The page "New report" (new.html, see new.js). names.json has the empires and maps of the release that a player can choose."""
from __future__ import annotations

import html
import json

CSS = """.end{display:flex;flex-wrap:wrap;gap:6px 16px;align-items:center}fieldset{border:0;padding:0;margin:0;min-width:0}#form label.f{display:block;margin:12px 0}#form label.f>span,#form .cap{display:block;font-weight:600;margin-bottom:4px}#form .f input,#form .f select,#form .f textarea{width:100%}textarea{font:inherit;padding:8px 10px;border:1px solid var(--line);border-radius:8px;background:var(--card);color:var(--fg);min-height:96px;resize:vertical}
.two{display:grid;grid-template-columns:repeat(auto-fit,minmax(230px,1fr));gap:0 16px}.picks{display:flex;flex-wrap:wrap;gap:8px 18px}.picks label{display:flex;align-items:center;gap:6px}.star{color:var(--err);font-style:normal}#form{--err:#c62828}:root[data-theme=dark] #form{--err:#ff8a80}#form .wrong{border-color:var(--err);box-shadow:0 0 0 1px var(--err)}.picks.wrong{border:1px solid;border-radius:8px;padding:8px 10px}.more{margin:16px 0 4px}.more summary{display:flex;align-items:center;gap:14px;padding:12px 16px;border:2px solid var(--acc);border-radius:10px;background:var(--soft);background:color-mix(in srgb,var(--acc) 15%,var(--card));list-style:none}.more summary::-webkit-details-marker{display:none}.more summary:before{content:"▸";color:var(--acc);font-size:1.7rem;line-height:1}.more[open] summary:before{content:"▾"}.more summary:hover{background:color-mix(in srgb,var(--acc) 25%,var(--card))}.more b{display:block;font-size:1.2rem}.more small{color:var(--mut);font-size:.9rem}
#miss{border-left:6px solid var(--err)}#same{border-left:6px solid var(--acc)}@media(prefers-color-scheme:dark){:root:not([data-theme=light]) #form{--err:#ff8a80}}"""


def page(versions: dict, repo: str, T, tags: list[str], root, offered: list[str], found: tuple[str, ...], now: str) -> str:
    esc = lambda s: html.escape(s, quote=True)
    names = json.loads((root / "names.json").read_text(encoding="utf-8"))
    choices = lambda values: "".join(f'<option value="{esc(v)}">{esc(v)}</option>' for v in values)
    listed = lambda i, values: f'<datalist id="{i}">{choices(values)}</datalist>'
    star = lambda more: ' <i class="star">*</i>' if "required" in more else ""
    line = lambda name, more="": f'<label class="f"><span>{T(name)}{star(more)}</span><input type="text" name="{esc(name)}" autocomplete="off" {more}></label>'
    area = lambda name, more="": f'<label class="f"><span>{T(name)}{star(more)}</span><textarea name="{esc(name)}" {more}></textarea></label>'
    pick = lambda name, values: f'<label class="f"><span>{T(name)}</span><select name="{esc(name)}"><option value=""></option>{choices(values)}</select></label>'
    return f'''<h1>{T("New report")}</h1><p class="mut">{T("Please write in English, so that all developers understand it.")} <a href="https://github.com/{esc(repo)}/issues/new/choose">{T("Test plans and the forms of GitHub")}</a> · <a href="argus.html">{T("Report from A.R.G.U.S.")}</a></p>
<form id="form" data-repo="{esc(repo)}" novalidate><p>{T("Fields with a red star are required.")}</p><section><div class="picks"><label><input type="radio" name="kind" value="bug" checked>{T("Bug")}</label><label><input type="radio" name="kind" value="suggestion">{T("Suggestion")}</label></div>
<div class="two"><label class="f"><span>{T("Mod version")} <i class="star">*</i></span><select name="version">{choices(offered)}</select></label><fieldset id="other" hidden disabled>{line("Other mod version", "required")}</fieldset>{line("Stellaris version", f'list="games" value="{esc((versions.get("game") or [""])[0])}"')}</div>
<label class="f"><span>{T("Title")} <i class="star">*</i></span><input type="text" name="title" maxlength="150" autocomplete="off" required></label></section>
<section id="same" hidden><h2>{T("Is it one of these?")}</h2><ul class="short" id="like"></ul><p class="mut">{T("Then please open it and give it a 👍 or write a note there.")}</p></section>
<fieldset data-for="bug"><section><span class="cap">{T("Tags")} <i class="star">*</i></span><div class="picks" id="tags">{"".join(f'<label><input type="checkbox" name="Tags" value="{esc(t)}">{esc(t)}</label>' for t in tags)}</div>
<p id="crash" hidden>{T("With a crash we need your crash folder. Get it ready here, you can add it on GitHub:")} <a href="files.html" target="_blank">{T("Files for your report")}</a></p>
{area("Summary", "required")}{area("Problem", 'required placeholder="1. &#10;2. &#10;3. "')}<label class="f"><span>{T("Found by")} <i class="star">*</i></span><select name="Found by" required><option value=""></option>{"".join(f'<option value="{esc(v)}" data-t="{esc(v)}">{esc(v)}</option>' for v in found)}</select></label><p class="mut">{T("An AI can help, but it is often wrong. Please look in the game before you report.")}</p>{line("What / Where", 'placeholder="STH_borg.12"')}<div class="two">{line("Empire", 'list="empires"')}{line("Map", 'list="maps"')}{line("Year", 'inputmode="numeric"')}</div>
<details class="more"><summary><span><b>{T("More details")}</b><small>{", ".join(T(x) for x in ("Game mode", "Store", "Save game", "Cause", "Suggested fix"))} …</small></span></summary><div class="two">{pick("Game mode", ("Singleplayer", "Multiplayer"))}{pick("OS", ("Windows", "Linux", "macOS"))}{pick("Store", ("Steam", "GOG", "Microsoft Store / Game Pass", "other"))}{line("Graphics card", 'placeholder="NVIDIA GeForce RTX 4070, driver 566.14"')}{line("RAM", 'placeholder="32 GB"')}{pick("Save game", ("not available", "from the start", "from the end", "from the start and the end"))}{line("Recent action")}{line("Recent event")}</div>{area("Cause")}{area("Suggested fix")}</details></section></fieldset>
<fieldset data-for="suggestion" hidden disabled><section>{area("Now")}{area("Suggestion", "required")}{area("Why")}</section></fieldset>
<section id="miss" role="alert" hidden><b>{T("Something is still missing:")}</b><ul class="short"></ul></section>
<p class="end"><button class="big">{T("Continue on GitHub")}</button> <button type="button" class="plain" id="clear">{T("Empty the form")}</button></p>
<p class="mut">{T("GitHub opens in a new tab with your text. There you can add pictures and files. The report is only sent when you click <b>Create</b> there.")}</p>
<section id="ready" role="status" hidden><p id="note"></p><p><a class="big" id="go" target="_blank" rel="noopener">{T("Open GitHub")}</a></p></section></form>
{listed("games", versions.get("game", []))}{listed("empires", names["empires"])}{listed("maps", names["maps"])}<script src="new.js?v={now}"></script>'''

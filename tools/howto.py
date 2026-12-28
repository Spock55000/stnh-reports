"""The page howto.html, made from HOWTO.md and howto/*.md. Only the Markdown that these files use."""
from __future__ import annotations

import html
import re
from pathlib import Path

CSS = """.how td{vertical-align:middle}.how .tag{white-space:nowrap}.how table{border-collapse:collapse;width:100%}.how td,.how th{text-align:left;padding:8px 14px 8px 0;border-top:1px solid var(--line)}.how code{overflow-wrap:anywhere}.how li{margin:6px 0}.how .eg{overflow-wrap:anywhere}
@media(max-width:700px){.how table,.how tbody,.how tr,.how td{display:block}.how th{display:none}.how tr{border-top:1px solid var(--line);padding:8px 0}.how td{border:0;padding:2px 0}}"""
SCRIPT = """const show=()=>{const a=[...document.querySelectorAll(".how")],x=a.find(e=>e.lang===lang)||a[0];for(const e of a)e.hidden=e!==x};addEventListener("spoken",show);show()"""


def inline(s: str, site: str) -> str:
    s = re.sub(r"`([^`]+)`", r"<code>\1</code>", html.escape(s))
    s = re.sub(r"\[([^\]]+)\]\((https://[^)\s]+)\)", lambda m: f'<a href="{m[2].removeprefix(site) or "index.html"}">{m[1]}</a>', s)
    return re.sub(r"(?<!\w)\*([^*]+)\*(?!\w)", r"<i>\1</i>", re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", s))


def article(text: str, lang: str, site: str, status) -> str:
    """status(name) returns the coloured word and an example, for the table of the colours."""
    out, close = [], ""
    for line in text.splitlines():
        cells = [c.strip() for c in line.strip("|").split("|")] if line.startswith("|") else []
        kind = "table" if cells else "ul" if line.startswith("   - ") else "ol" if re.match(r"\d+\. ", line) else ""
        if close == "ul" and kind != "ul":
            out.append("</ul>")
            close = "ol"
        if close and kind not in (close, "ul"):
            out.append("</section>" if close == "table" else "</ol></section>")
            close = ""
        do = lambda s: inline(s, site)
        if cells:
            if not close:
                out.append("<section><table>")
                out.append(f"<tr><th>{do(cells[1])}</th><th>{do(cells[2])}</th><th data-t=\"Example\">Example</th></tr>")
            elif not set(cells[0]) <= set("-"):
                pill, example = status(cells[1])
                out.append(f'<tr><td>{pill}</td><td>{do(cells[2])}</td><td class="eg">{example}</td></tr>')
            close = "table"
        elif kind == "ul":
            out += ["<ul>"] if close != "ul" else []
            out.append(f"<li>{do(line[5:])}</li>")
            close = "ul"
        elif kind == "ol":
            out += ["<section><ol>"] if not close else []
            out.append(f"<li>{do(line.split('. ', 1)[1])}")
            close = "ol"
        elif m := re.match(r"(##?) (.+)", line):
            out.append(f"<h{len(m[1])}>{do(m[2])}</h{len(m[1])}>")
        elif line and "HOWTO.md)" not in line and "](howto/" not in line:         # the line with the other languages: the menu does that here
            out.append(f"<p>{do(line)}</p>")
    out.append({"table": "</table></section>", "ul": "</ul></ol></section>", "ol": "</ol></section>"}.get(close, ""))
    return f'<div class="how" lang="{lang}"{"" if lang == "en" else " hidden"}>' + "".join(out).replace("</tr></section>", "</tr></table></section>") + "</div>"


def page(root: Path, languages: list[str], site: str, status) -> str:
    texts = [("en", root / "HOWTO.md"), *((x, root / "howto" / f"{x}.md") for x in languages)]
    return "".join(article(f.read_text(encoding="utf-8"), x, site, status) for x, f in texts) + f"<script>{SCRIPT}</script>"

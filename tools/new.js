// The page "New report": suggests versions, empires and similar reports, then hands the text to a form on GitHub. It sends nothing itself.
const LONG = 5200;                                           // Without a login GitHub packs the address into another one. Tried: 5235 characters work, 6585 do not
const STOP = new Set("about after again also been before cannot could does doesn from game have into just like missing more only other shows some still than that their them then there these they this turn what when where which while will with without wrong your".split(" "));
const keys = s => new Set((s.match(/(?<![\w./])[A-Za-z]\w*_\w+\.\d+\b|(?<![\w./])(?!(?:has|is|any|every|random)_)[A-Za-z]+(?:_[A-Za-z0-9]+){2,}\b/g) || []).map(x => x.toLowerCase()));     // as in build.py
const words = s => new Set((s.toLowerCase().match(/[\p{L}\d]{4,}/gu) || []).filter(w => !STOP.has(w)));

function like(rows, text) {                                  // the same event or key, or enough of the same words. "crash" finds "crashes"
  const mine = words(text), id = keys(text), out = [];
  for (const r of rows) {
    const s = [r.title, r.summary, r.idea, r.where].join(" "), w = words(s), n = [...mine].filter(x => [...w].some(y => x.startsWith(y) || y.startsWith(x))).length, k = [...keys(s)].filter(x => id.has(x)).length;
    if (k || n >= 2 && n / Math.min(mine.size, w.size) >= 0.3) out.push([100 * k + n, r]);
  }
  return out.sort((a, b) => b[0] - a[0] || b[1].number - a[1].number).slice(0, 5).map(x => x[1]);
}

// [heading, answer] → the text that a form on GitHub writes
const write = fields => fields.filter(([, v]) => v.trim()).map(([k, v]) => `### ${k}\n\n${v.trim().replace(/^(?=#+ )/gm, "\\")}`).join("\n\n");

const address = (repo, title, report) => `https://github.com/${repo}/issues/new?` + new URLSearchParams({template: "website.yml", title, ...(report && {report})});

function start() {
  const $ = i => document.getElementById(i), form = $("form"), tags = [...form.querySelectorAll("[name=Tags]")], crash = tags.find(t => t.value === "Crash");
  let rows = [];
  const show = () => {
    for (const e of form.querySelectorAll("[data-for]")) e.hidden = e.disabled = e.dataset.for !== form.kind.value;
    $("other").hidden = $("other").disabled = !form.version.value.startsWith("other");
    $("crash").hidden = !crash.checked;
    $("ready").hidden = true;
    if (!$("miss").hidden) check();                          // the list gets shorter while the missing fields are filled in
    const found = like(rows, ["title", "Summary", "Suggestion", "What / Where"].map(n => form.elements[n]).filter(e => !e.matches(":disabled")).map(e => e.value).join(" "));
    $("same").hidden = !found.length;
    $("like").replaceChildren(...found.map(r => {
      const li = document.createElement("li"), a = document.createElement("a"), s = document.createElement("span");
      a.href = `report/${r.number}.html`; a.target = "_blank"; a.textContent = `#${r.number} ${r.title}`;
      s.className = `tag light l-${r.light.replace(" ", "-")}`; s.textContent = r.status;
      li.append(a, " ", s);
      return li;
    }));
  };
  const check = () => {                                      // marks and lists what is missing, returns the first field
    const empty = [...form.querySelectorAll("[required]")].filter(e => !e.matches(":disabled") && !e.value.trim());
    for (const e of form.querySelectorAll(".wrong")) e.classList.remove("wrong");
    if (!tags[0].matches(":disabled") && !tags.some(t => t.checked)) empty.push(tags[0]);
    empty.sort((a, b) => a.compareDocumentPosition(b) & Node.DOCUMENT_POSITION_FOLLOWING ? -1 : 1);
    $("miss").hidden = !empty.length;
    $("miss").querySelector("ul").replaceChildren(...empty.map(e => {
      const li = document.createElement("li"), b = document.createElement("button"), tag = e === tags[0];
      (tag ? $("tags") : e).classList.add("wrong");
      b.type = "button"; b.className = "plain";
      b.textContent = tr(tag ? "Tags" : e.name === "title" ? "Title" : e.name);
      b.addEventListener("click", () => { e.focus(); e.scrollIntoView({block: "center"}) });
      li.append(b);
      return li;
    }));
    return empty[0];
  };
  const keep = () => { try { localStorage.setItem("draft", JSON.stringify([...new FormData(form)])) } catch {} };
  try {
    const old = JSON.parse(localStorage.getItem("draft") || "[]"), has = (n, v) => old.some(x => x[0] === n && x[1] === v);
    for (const e of old.length ? form.elements : []) if (e.type === "radio" || e.type === "checkbox") e.checked = has(e.name, e.value);
    for (const [n, v] of old) if (["text", "textarea", "select-one"].includes(form.elements[n]?.type)) form.elements[n].value = v;
    if (form.version.selectedIndex < 0) form.version.selectedIndex = 0;      // this version is not in the list any more
    if (!form.kind.value) form.kind.value = "bug";
  } catch {}
  form.addEventListener("input", e => {
    if (e.target === crash && crash.checked) form.querySelector("details").open = true;      // a crash needs the system, the graphics card and the RAM
    show(); keep();
  });
  addEventListener("spoken", show);
  $("clear").addEventListener("click", () => { form.reset(); $("miss").hidden = true; for (const e of form.querySelectorAll(".wrong")) e.classList.remove("wrong"); show(); keep() });
  form.addEventListener("submit", async e => {
    e.preventDefault();
    if (check()) return $("miss").scrollIntoView({block: "nearest"});
    const all = [...new FormData(form)].filter(([k]) => !["kind", "title", "Tags"].includes(k)).map(([k, v]) => [k === "version" ? "Mod version" : k, v]);
    const bug = form.kind.value === "bug", title = `[${bug ? "Bug" : "Suggestion"}] ${form.title.value.trim()}`;
    if (bug) all.push(["Tags", tags.filter(t => t.checked).map(t => t.value).join(", ")]);
    const text = write(all), short = address(form.dataset.repo, title, text), fits = encodeURIComponent(short).length <= LONG;
    let copied = true;
    if (fits) open(short, "_blank", "noopener");
    else try { await navigator.clipboard.writeText(text) } catch { copied = false }
    $("note").innerHTML = tr(fits ? "GitHub is open in a new tab. No new tab? Then click here:" : copied ? "The text is long, so it was copied. On GitHub click into the field <b>Report</b> and press Ctrl + V." : "The text is too long and could not be copied. Please shorten it a little.");
    $("go").href = fits ? short : address(form.dataset.repo, title);
    $("go").hidden = !copied;
    $("ready").hidden = false;
    $("ready").scrollIntoView({block: "nearest"});
  });
  show();
  fetch("index.json").then(r => r.json()).then(x => { rows = x; show() }).catch(() => {});
}
if (typeof document !== "undefined") addEventListener("DOMContentLoaded", () => document.getElementById("form") && start());
if (typeof module !== "undefined") module.exports = {address, like, write};

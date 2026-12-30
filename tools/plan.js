// The page "New test plan": collects points, also from reports, then hands them to a form on GitHub. It sends nothing itself. address, write and LONG come from new.js.
const KEEP = "plan", INTO = "plan-into";                    // the points, and the plan they are meant for
const flat = s => s.trim().split("\n").map(x => x.trim()).filter(Boolean);

// The text that plans.py reads. A line of a point must not look like the start of another one or like a heading
function points(list, first = 1) {
  const safe = s => s.replace(/^[-*•]?\s*\[[ xX]\]/, "").replace(/^#+ /, "").trim();
  return list.map((p, n) => [`- [ ] ${first + n} ${flat(p.title).join(" ")}`, ...flat(p.steps).map(safe), ...(p.from ? [`See #${p.from}`] : []), ...flat(p.expect).map((x, i) => i ? safe(x) : `Expected: ${safe(x)}`)].filter(Boolean).join("\n    ")).join("\n");
}
const next = plan => 1 + Math.max(0, ...plan.points.map(p => parseInt(p.no) || 0));

function startPlan() {
  const $ = i => document.getElementById(i), form = $("plan"), f = form.elements;
  let list = [], rows = [];
  try { list = JSON.parse(localStorage.getItem(KEEP) || "[]").filter(p => ["title", "steps", "expect"].every(k => typeof p[k] === "string")) } catch {}
  const chosen = () => rows.find(r => r.number === +$("into").querySelector(":checked").value);
  const show = () => {
    try { localStorage.setItem(KEEP, JSON.stringify(list)) } catch {}
    $("ready").hidden = true;
    $("none").hidden = !!list.length;
    $("send").disabled = !list.length;
    const old = chosen();
    $("fresh").hidden = !!old;
    $("there").hidden = !old;
    $("there").querySelector("ul").replaceChildren(...(old ? old.points : []).map(p => { const li = document.createElement("li"); li.textContent = `${p.no} ${p.title}`; return li }));
    $("list").replaceChildren(...list.map((p, n) => {
      const li = document.createElement("li"), b = document.createElement("b"), s = document.createElement("span"), x = document.createElement("button");
      b.textContent = p.title; s.className = "text"; s.textContent = points([p]).split("\n").slice(1).map(y => y.trim()).join("\n");
      x.type = "button"; x.className = "plain"; x.textContent = tr("Remove"); x.addEventListener("click", () => { list.splice(n, 1); show() });
      li.append(b, " ", x, s);
      return li;
    }));
  };
  const from = () => {                                       // a report was chosen: its title is the title of the point
    const r = rows.find(r => r.number === +f.from.value);
    if (r) f.title.value = r.title;
  };
  f.from.addEventListener("change", from);
  $("into").addEventListener("change", e => { try { localStorage.setItem(INTO, e.target.value) } catch {} show() });
  $("add").addEventListener("click", () => {
    if (!f.title.value.trim()) return f.title.focus();
    list.push({title: f.title.value, steps: f.steps.value, expect: f.expect.value, from: +f.from.value || 0});
    for (const k of ["title", "steps", "expect", "from"]) f[k].value = "";
    show();
  });
  form.addEventListener("submit", async e => {
    e.preventDefault();
    if (!list.length) return;
    const old = chosen(), name = `[Test plan] ${f.name.value.trim() || f.version.value}`;
    const text = old ? points(list, next(old)) : write([["Mod version", f.version.value], ["Summary", f.name.value.trim() || f.version.value], ["Points", points(list)]]);
    const full = old ? old.url : address(form.dataset.repo, name, text), fits = !old && encodeURIComponent(full).length <= LONG;
    let copied = true;
    if (!fits) try { await navigator.clipboard.writeText(text) } catch { copied = false }
    const to = old || fits ? full : address(form.dataset.repo, name);
    if (copied) open(to, "_blank", "noopener");
    $("note").innerHTML = tr(!copied ? "The text is too long and could not be copied. Please shorten it a little." : old ? "The points are copied. On GitHub choose <b>Edit</b> in the first post, paste them below the last point and save." : fits ? "GitHub is open in a new tab. No new tab? Then click here:" : "The text is long, so it was copied. On GitHub click into the field <b>Report</b> and press Ctrl + V.");
    $("go").href = to;
    $("ready").hidden = false;
  });
  addEventListener("spoken", show);
  show();
  fetch("index.json").then(r => r.json()).then(x => {
    rows = x;
    const add = (e, r) => { const o = document.createElement("option"); o.value = r.number; o.textContent = `#${r.number} ${r.title}`; e.append(o) };
    for (const r of rows) if (r.kind !== "test plan") add(f.from, r); else if (r.status === "open") {
      const l = document.createElement("label"), i = document.createElement("input"), s = document.createElement("span"), m = document.createElement("small");
      i.type = "radio"; i.name = "into"; i.value = r.number; s.textContent = `#${r.number} ${r.title}`; m.className = "mut"; m.textContent = `${tr("Points")}: ${r.points.length}`;
      s.append(m); l.append(i, s); $("into").append(l);
    }
    const n = /^#\d+$/.test(location.hash) ? location.hash.slice(1) : "", asked = /^#into=(\d+)$/.exec(location.hash);
    let into = asked ? asked[1] : "";
    try { if (asked) localStorage.setItem(INTO, into); else into = localStorage.getItem(INTO) || "" } catch {}
    const box = [...$("into").querySelectorAll("input")].find(i => i.value === into);
    if (box) box.checked = true;
    show();
    if (n) { f.from.value = n; from(); f.steps.focus() }
  }).catch(() => {});
}
if (typeof document !== "undefined") addEventListener("DOMContentLoaded", startPlan);
if (typeof module !== "undefined") module.exports = {points, next};

"use strict";
const $ = id => document.getElementById(id), up = s => s.toUpperCase(), el = (tag, props = {}, ...kids) => { const e = Object.assign(document.createElement(tag), props); e.append(...kids); return e; };
const SIGN = Object.fromEntries(SIGNS.map(s => [s.id, s])), CASES = { text: "Normal text", names: "Names only", mixed: "Words and names" }, VERDICTS = ["", "Plausible", "Needs a change", "Unlikely", "Impossible"], STORE = "libyco-amazigh-text";
const COLUMNS = [["id", "No."], ["reading", "Reading"], ["meaning", "Word by word"], ["cut", "Division of the signs"], ["share", "Weight in its list"], ["change", "Changes to the text entered"], ["other", "Other words for the same signs"], ["similar", "Similar known names"], ["verdict", "Verdict"], ["note", "Note"]];
let state = { name: "", lines: [[], []] }, line = 0, sel = null, result = null, tab = null, ran = "", job = 0, ready = false, busy = false;

// ---- signs ----
const glyph = id => { const s = document.createElementNS("http://www.w3.org/2000/svg", "svg"); s.setAttribute("viewBox", "0 0 40 40"); s.setAttribute("aria-hidden", "true"); const p = document.createElementNS(s.namespaceURI, "path"); p.setAttribute("d", SIGN[id].draw); p.setAttribute("class", "glyph"); s.append(p); return s; };
const share = v => { const t = v.reduce((a, b) => a + b[1], 0) || 1; return v.map(([c, w]) => [c, w / t]).sort((a, b) => b[1] - a[1]); };
const label = c => c ? up(c) : "–", spoken = v => share(v).map(([c, w]) => (c ? up(c) : "not read") + " " + Math.round(w * 100) + "%").join(", ");
const fromSign = id => ({ sign: id, values: SIGN[id].values.map(v => v.slice()) }), fromLetter = c => ({ sign: null, values: [[c, 1]] });

function changed(keep) { $("confirm").checked = false; if (!keep) sel = null; try { localStorage.setItem(STORE, JSON.stringify(state)); } catch (e) { /* private browsing */ } draw(); }
function draw() {
  $("lines").replaceChildren(...state.lines.map((l, i) => {
    const box = el("div", { className: "line" + (i === line ? " on" : "") });
    box.onclick = e => { if (e.target.closest("button")) return; line = i; draw(); };
    const tools = el("div"), b = (t, f, a) => { const q = el("button", { type: "button", textContent: t, onclick: f }); q.setAttribute("aria-label", a); return q; };
    if (l.length > 1) tools.append(b("Reverse", () => { l.reverse(); changed(); }, "Reverse line " + (i + 1)));
    if (i) tools.append(b("Move up", () => { [state.lines[i - 1], state.lines[i]] = [l, state.lines[i - 1]]; line = i - 1; changed(); }, "Move line " + (i + 1) + " up"));
    if (state.lines.length > 1) tools.append(b("Delete", () => { state.lines.splice(i, 1); line = Math.min(line, state.lines.length - 1); changed(); }, "Delete line " + (i + 1)));
    const cells = el("div", { className: "cells" });
    if (!l.length) cells.append(el("span", { className: "empty", textContent: "Empty. Select this line, then add signs below." }));
    l.forEach((s, j) => {
      const v = share(s.values), c = el("button", { type: "button", className: "cell" + (v.length > 1 ? " unsure" : "") + (sel && sel[0] === i && sel[1] === j ? " sel" : "") });
      c.setAttribute("aria-label", `Line ${i + 1}, sign ${j + 1}: ${spoken(s.values)}. Edit`);
      c.append(s.sign ? glyph(s.sign) : el("span", { className: "typed", textContent: "letter" }), el("b", { textContent: label(v[0][0]) }), el("span", { className: "alt", textContent: v.length > 1 ? "or " + v.slice(1).map(q => q[0] ? up(q[0]) : "none").join(" ") : "\u00a0" }));
      c.onclick = () => { line = i; sel = sel && sel[0] === i && sel[1] === j ? null : [i, j]; draw(); if (sel) $("detail").scrollIntoView({ block: "nearest" }); };
      cells.append(c);
    });
    box.append(el("div", { className: "lineHead" }, "Line " + (i + 1), tools), cells); return box;
  }));
  $("target").textContent = sel ? `after sign ${sel[1] + 1} of line ${sel[0] + 1}` : `at the end of line ${line + 1}`;
  drawDetail(); gate(); if (result) $("stale").hidden = ran === key();
}
function drawDetail() {
  const d = $("detail"); d.hidden = !sel; if (!sel) return;
  const [i, j] = sel, l = state.lines[i], s = l[j]; const total = s.values.reduce((a, b) => a + b[1], 0) || 1;
  const rows = s.values.map((v, k) => {
    const pick = el("select"); pick.setAttribute("aria-label", "Value " + (k + 1)); pick.append(new Option("Not read (mark or container)", ""), ...CONSONANTS.map(c => new Option(up(c) + (SOUND[c] ? " (" + SOUND[c] + ")" : ""), c))); pick.value = v[0];
    pick.onchange = () => { if (s.values.some((q, m) => m !== k && q[0] === pick.value)) { pick.value = v[0]; return; } v[0] = pick.value; changed(true); };
    const out = el("output", { textContent: Math.round(100 * v[1] / total) + "%" }), w = el("input", { type: "range", min: 1, max: 100, value: Math.round(100 * v[1] / total), disabled: s.values.length < 2 }); w.setAttribute("aria-label", "Weight of value " + (k + 1));
    w.oninput = () => { const others = s.values.filter(q => q !== v), t = others.reduce((a, b) => a + b[1], 0) || 1, x = Math.min(+w.value, 99) / 100; others.forEach(q => q[1] = q[1] / t * (1 - x)); v[1] = x; [...d.querySelectorAll(".val")].forEach((r, m) => { r.querySelector("output").textContent = Math.round(100 * s.values[m][1]) + "%"; if (m !== k) r.querySelector("input").value = Math.round(100 * s.values[m][1]); }); };
    w.onchange = () => changed(true);
    const x = el("button", { type: "button", className: "small", textContent: "Remove", disabled: s.values.length < 2, onclick: () => { s.values.splice(k, 1); changed(true); } });
    return el("div", { className: "val" }, pick, w, out, x);
  });
  const act = (t, f, off) => el("button", { type: "button", className: "small", textContent: t, disabled: !!off, onclick: f });
  d.replaceChildren(el("h3", { textContent: `Line ${i + 1}, sign ${j + 1}${s.sign ? ": " + SIGN[s.sign].name.toLowerCase() : ""}` }), ...rows, el("div", { className: "row" },
    act("Add another possible value", () => { const c = CONSONANTS.concat("").find(q => !s.values.some(v => v[0] === q)); const t = s.values.reduce((a, b) => a + b[1], 0); s.values.push([c, t * .25]); changed(true); }, s.values.length >= 5),
    act("Move left", () => { [l[j - 1], l[j]] = [l[j], l[j - 1]]; sel = [i, j - 1]; changed(true); }, !j), act("Move right", () => { [l[j + 1], l[j]] = [l[j], l[j + 1]]; sel = [i, j + 1]; changed(true); }, j === l.length - 1),
    act("Delete this sign", () => { l.splice(j, 1); changed(); }), act("Close", () => { sel = null; draw(); })));
}
function add(s) { if (sel) { const [i, j] = sel; state.lines[i].splice(j + 1, 0, s); sel = [i, j + 1]; changed(true); } else { state.lines[line].push(s); changed(); } }
$("signs").append(...SIGNS.map(s => { const b = el("button", { type: "button", className: "key", title: s.name, onclick: () => add(fromSign(s.id)) }, glyph(s.id), el("span", { textContent: s.values[0][0] ? up(s.values[0][0]) : "mark" })); b.setAttribute("aria-label", s.name + ": " + spoken(s.values)); return b; }));
$("letters").append(...CONSONANTS.map(c => el("button", { type: "button", textContent: up(c), title: SOUND[c] || "", onclick: () => add(fromLetter(c)) })));
$("addLine").onclick = () => { state.lines.push([]); line = state.lines.length - 1; changed(); };
$("clear").onclick = () => { if (!state.lines.some(l => l.length) || confirm("Clear the whole text?")) { state = { name: "", lines: [[], []] }; line = 0; changed(); } };
$("example").onclick = () => { if (state.lines.some(l => l.length) && !confirm("Replace the current text with the Tazzarine example?")) return; state = { name: EXAMPLE.name, lines: EXAMPLE.lines.map(l => l.map(fromSign)) }; line = 0; changed(); };

// ---- open and save ----
function download(name, blob) { const a = el("a", { href: URL.createObjectURL(blob), download: name }); document.body.append(a); a.click(); a.remove(); setTimeout(() => URL.revokeObjectURL(a.href), 4000); }
$("save").onclick = () => download("inscription.json", new Blob([JSON.stringify({ format: 1, ...state, options: options(), review: result && result.review }, null, 1)], { type: "application/json" }));
$("open").onclick = () => $("openFile").click();
function valid(d) {
  if (!d || !Array.isArray(d.lines) || !d.lines.length || d.lines.length > 30) return null;
  const ok = new Set(["", ...CONSONANTS]); const lines = d.lines.map(l => Array.isArray(l) ? l.slice(0, 200).map(s => ({ sign: s && Object.hasOwn(SIGN, s.sign) ? s.sign : null, values: (Array.isArray(s && s.values) ? s.values : []).filter(v => Array.isArray(v) && ok.has(v[0]) && v[1] > 0 && isFinite(v[1])).slice(0, 5).map(v => [v[0], +v[1]]) })).filter(s => s.values.length) : []);
  return { name: String(d.name || "").slice(0, 80), lines };
}
$("openFile").onchange = async e => { const f = e.target.files[0]; e.target.value = ""; if (!f) return; try { const d = JSON.parse(await f.text()), s = valid(d); if (!s) throw 0; state = s; line = 0; setOptions(d.options); changed(); say("Text opened. Check it, then search."); } catch (x) { say("This file could not be read. Choose a file saved from this page.", true); } };

// ---- image ----
let img = { zoom: 1, x: 0, y: 0, turn: 0 };
const place = () => { $("photo").style.transform = `translate(${img.x}px,${img.y}px) scale(${img.zoom}) rotate(${img.turn}deg)`; $("photo").style.filter = `contrast(${$("contrast").value})` + ($("grey").checked ? " grayscale(1)" : "") + ($("invert").checked ? " invert(1)" : ""); };
function show(f) { if (!f || !f.type.startsWith("image/")) return; const p = $("photo"); if (p.src) URL.revokeObjectURL(p.src); p.src = URL.createObjectURL(f); p.hidden = false; $("pick").hidden = true; $("imageTools").hidden = false; $("stage").classList.add("full"); img = { zoom: 1, x: 0, y: 0, turn: 0 }; $("zoom").value = 1; place(); }
$("pick").onclick = () => $("imageFile").click(); $("imageFile").onchange = e => { show(e.target.files[0]); e.target.value = ""; };
$("removeImage").onclick = () => { const p = $("photo"); URL.revokeObjectURL(p.src); p.removeAttribute("src"); p.hidden = true; $("pick").hidden = false; $("imageTools").hidden = true; $("stage").classList.remove("full"); };
$("zoom").oninput = e => { img.zoom = +e.target.value; if (img.zoom === 1) img.x = img.y = 0; place(); }; $("contrast").oninput = $("grey").onchange = $("invert").onchange = place; $("rotate").onclick = () => { img.turn = (img.turn + 90) % 360; place(); };
const stage = $("stage"); let drag = null;
stage.onpointerdown = e => { if ($("photo").hidden) return; drag = [e.clientX - img.x, e.clientY - img.y]; stage.setPointerCapture(e.pointerId); }; stage.onpointermove = e => { if (drag) { img.x = e.clientX - drag[0]; img.y = e.clientY - drag[1]; place(); } }; stage.onpointerup = stage.onpointercancel = () => drag = null;
stage.onwheel = e => { if ($("photo").hidden || !(e.ctrlKey || e.metaKey)) return; e.preventDefault(); img.zoom = Math.min(6, Math.max(1, img.zoom - e.deltaY * .005)); $("zoom").value = img.zoom; place(); };
stage.onkeydown = e => { const m = { ArrowLeft: [30, 0], ArrowRight: [-30, 0], ArrowUp: [0, 30], ArrowDown: [0, -30] }[e.key]; if (m && !$("photo").hidden) { e.preventDefault(); img.x += m[0]; img.y += m[1]; place(); } };
["dragover", "dragleave", "drop"].forEach(t => stage.addEventListener(t, e => { e.preventDefault(); stage.classList.toggle("over", t === "dragover"); if (t === "drop") show(e.dataTransfer.files[0]); }));

// ---- search ----
const radio = n => document.querySelector(`input[name=${n}]:checked`).value;
const options = () => ({ cases: [...document.querySelectorAll("input[name=case]:checked")].map(c => c.value), directions: radio("directions"), crossing: radio("crossing"), limit: +$("limit").value, nameShare: $("nameShare").value / 100 });
function setOptions(o) { if (!o) return; if (Array.isArray(o.cases)) document.querySelectorAll("input[name=case]").forEach(c => c.checked = o.cases.includes(c.value)); for (const n of ["directions", "crossing"]) { const r = [...document.querySelectorAll(`input[name=${n}]`)].find(q => q.value === o[n]); if (r) r.checked = true; } if ([10, 25, 50, 100].includes(o.limit)) $("limit").value = o.limit; if (o.nameShare >= .05 && o.nameShare <= .6) { $("nameShare").value = Math.round(o.nameShare * 100); $("nameOut").textContent = $("nameShare").value + "%"; } }
const problem = () => ({ lines: state.lines.filter(l => l.length).map(l => l.map(s => ({ values: s.values }))), ...options() }), key = () => JSON.stringify(problem());
const say = (t, bad) => { $("status").textContent = t; $("status").classList.toggle("bad", !!bad); };
function why() {
  const read = state.lines.flat().filter(s => share(s.values)[0][0]).length;
  if (!read) return "Add the signs of the inscription first."; if (read < 3) return "Add at least 3 signs that are read."; if (read > 40) return "The search takes at most 40 signs. Shorten the text or search line by line.";
  if (!options().cases.length) return "Choose at least one kind of text."; if (!$("confirm").checked) return "Check the text, then tick the box."; if (!ready) return "Loading the word list."; return "";
}
function gate() { const w = why(); $("run").disabled = !!w || busy; if (!busy) say(w); }
$("confirm").onchange = gate; document.querySelectorAll(".options input,.options select").forEach(i => i.addEventListener("change", () => { gate(); if (result) $("stale").hidden = ran === key(); })); $("nameShare").oninput = e => $("nameOut").textContent = e.target.value + "%";
const worker = new Worker("worker.js"); let asked = "";
worker.onerror = () => { busy = false; say("The search could not start. Reload the page and try again.", true); };
worker.onmessage = ({ data: m }) => {
  if (m.type === "ready") { ready = true; gate(); return; }
  if (m.type === "error") { busy = false; $("bar").hidden = true; say("The search stopped: " + m.message + ". Reload the page and try again.", true); return; }
  if (m.id !== job) return;
  if (m.type === "progress") { const t = Math.round(m.value * 100); if (m.job === "search") $("bar").firstChild.style.width = t + "%"; else $("chanceOut").textContent = "Comparing: " + t + "%"; return; }
  busy = false; $("bar").hidden = true;
  if (m.job === "search") { result = m.result; result.review = {}; result.lines = JSON.parse(asked).lines; result.options = JSON.parse(asked); result.chance = null; ran = asked; tab = result.options.cases[0]; $("chanceOut").textContent = ""; $("results").hidden = false; $("stale").hidden = ran === key(); gate(); say("Done."); drawResults(); $("results").scrollIntoView({ block: "start" }); }
  else { result.chance = m.result; $("chance").disabled = false; gate(); $("chanceOut").textContent = chanceText(m.result); }
};
const start = (what, p) => { busy = true; $("run").disabled = true; worker.postMessage({ id: ++job, job: what, problem: p }); };
$("run").onclick = () => { asked = key(); $("bar").hidden = false; $("bar").firstChild.style.width = 0; say("Searching."); start("search", problem()); };
$("chance").onclick = () => { if (busy) return; $("chance").disabled = true; $("chanceOut").textContent = "Comparing: 0%"; start("chance", { ...result.options }); say("Comparing with random texts."); };
function chanceText(c) {
  if (!c.possible) return "No complete reading as normal text was found, so there is nothing to compare.";
  const n = `${c.better} of ${c.shuffles} random orders of the same signs did as well or better (p = ${c.p.toFixed(3)}). `;
  return n + (c.p <= .05 ? "The order of the signs fits Southern Tamazight better than chance. This does not confirm any reading. It counts only if the sign values and options were fixed before you saw results." : "The text does not fit Southern Tamazight clearly better than chance. This does not rule the readings out: names, short texts and other forms of Amazigh often fail this comparison.");
}

// ---- results ----
const shown = k => COLUMNS.filter(c => !(k === "names" && c[0] === "other") && !(k === "text" && c[0] === "similar"));
const pct = v => v >= .0005 ? (100 * v).toFixed(1) + "%" : "<0.1%";
function drawResults() {
  $("tabs").replaceChildren(...result.options.cases.map(k => { const b = el("button", { type: "button", textContent: `${CASES[k]} (${result.cases[k].rows.length})`, onclick: () => { tab = k; drawResults(); } }); b.setAttribute("role", "tab"); b.setAttribute("aria-selected", k === tab); return b; }));
  const r = result.cases[tab];
  $("about").textContent = r.rows.length ? `The weight compares the rows of this list only. It is not the chance of being right. ${result.settings.toLocaleString("en")} different texts were examined${result.covered < .995 ? `, covering ${Math.round(100 * result.covered)}% of the weight of your options` : ""}. Capital letters are possible names.` : "No reading was found for this kind of text. Check the sign values, or allow other reading orders.";
  $("table").tHead.replaceChildren(el("tr", {}, ...shown(tab).map(c => el("th", { textContent: c[1], scope: "col" }))));
  $("table").tBodies[0].replaceChildren(...r.rows.map(q => el("tr", {}, ...shown(tab).map(([k]) => {
    const v = result.review[q.id] || {};
    if (k === "verdict") { const s = el("select", { onchange: e => (result.review[q.id] ??= {}).verdict = e.target.value }); s.append(...VERDICTS.map(o => new Option(o || "–", o))); s.value = v.verdict || ""; s.setAttribute("aria-label", "Verdict for " + q.id); return el("td", {}, s); }
    if (k === "note") { const s = el("input", { value: v.note || "", oninput: e => (result.review[q.id] ??= {}).note = e.target.value }); s.setAttribute("aria-label", "Note for " + q.id); return el("td", {}, s); }
    return el("td", { className: { reading: "read", cut: "cut", share: "num", meaning: "wide", other: "wide" }[k] || "", textContent: k === "share" ? pct(q.share) : q[k] });
  }))));
}

// ---- export ----
const signsText = () => result.lines.map((l, i) => `Line ${i + 1}: ` + l.map(s => { const v = share(s.values); return v.length > 1 ? "(" + v.map(q => (q[0] ? up(q[0]) : "not read") + " " + Math.round(q[1] * 100) + "%").join(" / ") + ")" : label(v[0][0]); }).join(" "));
const optionText = () => { const o = result.options; return [`Kinds of text: ${o.cases.map(c => CASES[c].toLowerCase()).join(", ")}`, "Language: Southern Tamazight (Tashelhit)", `Reading order: ${o.directions === "all" ? "all directions and line orders" : "as entered"}`, `Words over a line end: ${{ both: "not sure", yes: "allowed", no: "not allowed" }[o.crossing]}`, `Share of names in mixed texts: ${Math.round(o.nameShare * 100)}%`]; };
const allRows = () => result.options.cases.flatMap(k => result.cases[k].rows.map(r => ({ ...r, kind: CASES[k], ...(result.review[r.id] || {}) })));
const fileName = x => (state.name ? state.name.toLowerCase().replace(/[^a-z0-9]+/g, "-").replace(/^-|-$/g, "") + "-" : "") + "candidate-readings." + x;
$("csv").onclick = () => {
  // a cell that starts like a formula is kept as text by spreadsheet programs
  const q = v => { v = String(v ?? ""); if (/^[=+\-@\t]/.test(v)) v = "'" + v; return /[",\n]/.test(v) ? '"' + v.replace(/"/g, '""') + '"' : v; };
  const rows = [["Kind of text", ...COLUMNS.map(c => c[1])], ...allRows().map(r => [r.kind, ...COLUMNS.map(([k]) => k === "share" ? r.share.toFixed(5) : r[k])])];
  download(fileName("csv"), new Blob(["\ufeff" + rows.map(r => r.map(q).join(",")).join("\r\n")], { type: "text/csv;charset=utf-8" }));
};
const script = src => new Promise((ok, no) => { const s = el("script", { src, onload: ok, onerror: () => no(new Error("load")) }); document.head.append(s); });
let pdfReady; const b64 = async f => { const r = await fetch(f), b = new Uint8Array(await r.arrayBuffer()); let s = ""; for (let i = 0; i < b.length; i += 32768) s += String.fromCharCode(...b.subarray(i, i + 32768)); return btoa(s); };
$("pdf").onclick = async () => {
  const btn = $("pdf"); btn.disabled = true; btn.textContent = "Preparing PDF";
  try {
    pdfReady ??= (async () => { await script("vendor/jspdf.umd.min.js"); await script("vendor/jspdf.plugin.autotable.min.js"); return Promise.all([b64("vendor/dejavu-regular.ttf"), b64("vendor/dejavu-bold.ttf")]); })();
    const [reg, bold] = await pdfReady, doc = new window.jspdf.jsPDF({ orientation: "landscape", unit: "mm", format: "a4" });
    doc.addFileToVFS("r.ttf", reg); doc.addFont("r.ttf", "DejaVu", "normal"); doc.addFileToVFS("b.ttf", bold); doc.addFont("b.ttf", "DejaVu", "bold");
    let y = 16; const W = 273, put = (t, size, style = "normal", gap = 1.5) => { doc.setFont("DejaVu", style).setFontSize(size); for (const l of doc.splitTextToSize(t, W)) { if (y > 196) { doc.addPage(); y = 16; } doc.text(l, 12, y); y += size * .43; } y += gap; };
    put("Candidate readings" + (state.name ? ": " + state.name : ""), 16, "bold", 2); put("These are candidates, not translations. Every reading needs a specialist.", 9, "bold", 3);
    signsText().forEach(t => put(t, 9)); y += 1.5; put(optionText().join(". ") + ".", 8); if (result.chance) put("Comparison with chance: " + chanceText(result.chance), 8); y += 2;
    const cols = [["id", 11], ["reading", 40], ["meaning", 50], ["cut", 33], ["share", 14], ["change", 32], ["other", 42], ["similar", 26], ["verdict", 25]];
    for (const k of result.options.cases) {
      if (y > 170) { doc.addPage(); y = 16; } put(CASES[k], 12, "bold", 1);
      doc.autoTable({ startY: y, margin: { left: 12, right: 12, top: 14, bottom: 14 }, head: [cols.map(([c]) => c === "verdict" ? "Verdict and note" : c === "share" ? "Weight" : COLUMNS.find(q => q[0] === c)[1])], body: result.cases[k].rows.map(r => { const v = result.review[r.id] || {}; return cols.map(([c]) => c === "share" ? pct(r.share) : c === "verdict" ? [v.verdict, v.note].filter(Boolean).join(": ") : r[c]); }),
        styles: { font: "DejaVu", fontSize: 7, cellPadding: 1.3, lineColor: [205, 211, 222], lineWidth: .1, textColor: [23, 32, 47], overflow: "linebreak" }, headStyles: { fillColor: [38, 60, 128], textColor: 255, fontStyle: "bold" }, columnStyles: Object.fromEntries(cols.map(([c, w], i) => [i, { cellWidth: w, fontStyle: c === "reading" ? "bold" : "normal", halign: c === "share" ? "right" : "left" }])), theme: "grid", rowPageBreak: "avoid" });
      y = doc.lastAutoTable.finalY + 9;
    }
    put("The weight compares the rows of one list only. It is not the chance of being right. Capital letters are possible names, given by their consonants.", 7.5);
    const n = doc.getNumberOfPages(); for (let i = 1; i <= n; i++) { doc.setPage(i).setFont("DejaVu", "normal").setFontSize(7); doc.text(`Page ${i} of ${n}`, 285, 204, { align: "right" }); doc.text("moroccanlanguageproject.github.io/Libyco-Amazigh-inscriptions", 12, 204); }
    download(fileName("pdf"), doc.output("blob"));
  } catch (e) { pdfReady = undefined; say("The PDF could not be made. Try again, or export the CSV.", true); }
  btn.disabled = false; btn.textContent = "Export PDF";
};

try { const s = valid(JSON.parse(localStorage.getItem(STORE))); if (s) state = s; } catch (e) { /* nothing saved */ }
draw();

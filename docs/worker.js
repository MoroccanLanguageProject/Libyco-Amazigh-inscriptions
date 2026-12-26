// Runs the search away from the page, so that the page stays responsive.
importScripts("engine.js?v=7", "small-words.js?v=7");
const engines = {}, loads = {}; // the two Tuareg word files are loaded when Tuareg is chosen
const SETS = { tuareg: "tuareg/+tuareg_west/" };
const load = set => loads[set] ??= (async () => {
  if (set.includes("+")) { const [a, b] = await Promise.all(set.split("+").map(load)); return engines[set] = new Engine(...both(a, b), a.namesText); }
  const get = async (f, how) => { const r = await fetch("model/" + f + "?v=7"); if (!r.ok) throw new Error("Could not load " + f); return r[how](); };
  const [w, p, m, n] = await Promise.all([get(set + "words.txt", "text"), get(set + "pairs.bin", "arrayBuffer"), get(set + "meta.json", "json"), get("names.json", "json")]);
  return engines[set] = Object.assign(new Engine(w, new Uint8Array(p), m, n), { namesText: n });
})().catch(e => { delete loads[set]; throw e; });
// Tuareg: the words of Niger and of Mali are joined here, in the browser. The files stay apart because their licences differ.
// The counts are scaled so that each source has the same total weight. This rule was fixed before any result was seen.
const PAIR_SCALE = 1000; // pair counts are stored as whole numbers
function both(A, B) {
  const a = A.words, b = B.words, at = new Map(), word = [], key = [], gloss = [], freq = [], pairs = [], tag = (g, t) => g ? g + " (" + t + ")" : "";
  a.word.forEach((w, i) => { at.set(w, i); word.push(w); key.push(a.keys[i]); gloss.push(a.gloss[i]); freq.push(a.freq[i]); pairs.push(new Map()); });
  const total = m => m.meta.restN + m.freq.reduce((s, v) => s + v, 0), na = total(a), nb = total(b), least = Math.min(na, nb), wa = least / na, wb = least / nb;
  freq.forEach((v, i) => freq[i] = v * wa);
  const seen = new Set(), to = b.word.map((w, i) => { let k = at.get(w); if (k === undefined) { at.set(w, k = word.length); word.push(w); key.push(b.keys[i]); gloss.push(/\((Ahaggar|Aïr)/.test(b.gloss[i]) ? b.gloss[i] : tag(b.gloss[i], "Mali")); freq.push(0); pairs.push(new Map()); } else if (!gloss[k]) gloss[k] = b.gloss[i]; seen.add(k); freq[k] += b.freq[i] * wb; return k; });
  a.word.forEach((w, i) => { if (!seen.has(i)) gloss[i] = tag(gloss[i], "Niger"); });
  const V = word.length, add = (m, map, w) => { for (let i = 0; i < m.V; i++) for (let p = m.po[i]; p < m.po[i + 1]; p++) { const q = m.pa[p] === m.V ? V : map(m.pa[p]), d = pairs[map(i)]; d.set(q, (d.get(q) || 0) + m.pc[p] * w); } };
  add(a, i => i, wa); add(b, i => to[i], wb);
  const out = [], put = x => { while (x > 127) { out.push(x & 127 | 128); x >>= 7; } out.push(x); };
  for (const d of pairs) { const l = [...d].sort((x, y) => x[0] - y[0]); put(l.length); let last = 0; for (const [q, n] of l) { put(q - last); last = q; put(Math.round(n * PAIR_SCALE)); } }
  const sum = k => a.meta[k] * wa + b.meta[k] * wb;
  return [word.map((w, i) => [w, key[i], freq[i], 3, gloss[i]].join("\t")).join("\n"), new Uint8Array(out), { V, restN: sum("restN"), restV: a.meta.restV + b.meta.restV, sentences: sum("sentences"), pairScale: PAIR_SCALE, mu: a.meta.mu, alpha: a.meta.alpha }];
}
load("").then(e => postMessage({ type: "ready", words: e.words.V, names: e.names.size }), e => postMessage({ type: "error", message: e.message }));
onmessage = async ({ data }) => {
  let engine; try { engine = await load(SETS[data.problem.language] || ""); } catch (e) { postMessage({ type: "error", id: data.id, message: e.message }); return; }
  let last = 0; const progress = v => { const t = Date.now(); if (t - last > 80) { last = t; postMessage({ type: "progress", id: data.id, job: data.job, value: v }); } };
  engine.words.kinds ??= smallWordKinds(engine.words.word, data.problem.language === "tuareg");
  try { postMessage({ type: "done", id: data.id, job: data.job, result: engine[data.job](data.problem, progress) }); }
  catch (e) { postMessage({ type: "error", id: data.id, message: e.message }); }
};

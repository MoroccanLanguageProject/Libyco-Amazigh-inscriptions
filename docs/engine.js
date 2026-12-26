// Search engine: runs in the visitor's browser, in worker.js. Same models as the paper (sections 2.5 and 2.8 to 2.9).
"use strict";
// ---------------- CONFIG ----------------
const CONFIG = {
  STOP: 0.20,          // chance that a text stops after a word or name
  NAME_SHARE: 0.20,    // mixed texts: chance that a unit is a name
  GO_ON: 0.5,          // names only: chance of one more name
  LINKS: { w: 0.45, wlt: 0.05, g: 0.10, n: 0.10, "": 0.30 }, // son of, daughter of, ag, of, nothing
  LISTED: 0.5,         // share of probability kept for names of the list
  SMOOTH: 0.3,
  MAX_SETTINGS: 3000,  // combinations of sign values and reading orders examined
  KEEP: 80,            // settings kept for drawing readings, in each case
  DRAWS: 2500,         // readings drawn in each kept setting
  ALTERNATIVES: 3,     // other words shown for the same signs
  SHUFFLES: 199, SHUFFLE_SETTINGS: 24,
  USUAL_ORDER: 0.6,    // weight of the order entered; the other orders share the rest
  SEED: 20261225
};
// ----------------------------------------
const LETTERS = "tndrlwmbyskgfzcjqxhṭḍṣẓɣ".split("");
const LINK_WORDS = { w: "son of", wlt: "daughter of", g: "son of (ag)", n: "of" };

function rng(seed) { let a = seed >>> 0; return () => { a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }

class WordModel {
  constructor(wordsText, pairs, meta) {
    const rows = wordsText.split("\n"), V = rows.length; this.V = V; this.word = new Array(V); this.gloss = new Array(V); this.len = new Uint8Array(V); this.freq = new Float64Array(V); this.lang = new Uint8Array(V); this.meta = meta;
    this.mp = new Float64Array(V); this.iD = new Float64Array(V + 1); this.keys = new Array(V);
    for (let i = 0; i < V; i++) {
      const [w, k, n, l, g] = rows[i].split("\t"); this.word[i] = w; this.gloss[i] = g || ""; this.len[i] = k.length; this.keys[i] = k; this.freq[i] = +n; this.lang[i] = +l; this.iD[i] = 1 / (+n + meta.mu);
    }
    this.iD[V] = 1 / (meta.sentences + meta.mu); this.mu = meta.mu;
    let p = 0; const vi = () => { let x = 0, s = 0, b; do { b = pairs[p++]; x |= (b & 127) << s; s += 7; } while (b & 128); return x; };
    this.po = new Int32Array(V + 1); const pa = [], pc = [];
    for (let i = 0; i < V; i++) { const n = vi(); let l = 0; for (let j = 0; j < n; j++) { l += vi(); pa.push(l); pc.push(vi()); } this.po[i + 1] = pa.length; }
    this.pa = Int32Array.from(pa); this.pc = Float64Array.from(pc, v => v / (meta.pairScale || 1)); this.al = []; this.L = []; this.use("both");
  }
  use(language, without = 0) { // both, southern or central: the words that may appear. without: kinds of small words left out, as in small-words.js
    if (language === this.language && without === this.without) return; this.language = language; this.without = without; const bit = { southern: 1, central: 2 }[language] || 3, m = this.meta; let N = m.restN, K = m.restV; this.by = new Map();
    for (let i = 0; i < this.V; i++) if (this.lang[i] & bit && !(this.kinds && this.kinds[i] & without)) { N += this.freq[i]; K++; const l = this.by.get(this.keys[i]); if (l) l.push(i); else this.by.set(this.keys[i], [i]); }
    for (let i = 0; i < this.V; i++) this.mp[i] = m.mu * (this.freq[i] + m.alpha) / (N + m.alpha * K);
  }
  count(a, b) { let lo = this.po[b], hi = this.po[b + 1]; const e = hi; while (lo < hi) { const m = lo + hi >> 1; if (this.pa[m] < a) lo = m + 1; else hi = m; } return lo < e && this.pa[lo] === a ? this.pc[lo] : 0; }
  // Total probability of x. pn(i,j): probability of x[i..j) as a name. brk: Set of positions that no unit may cross.
  forward(x, brk, pn, rho, words, names) {
    const n = x.length, V = this.V, S = CONFIG.STOP;
    while (this.al.length <= n) { this.al.push(new Float64Array(V + 1)); this.L.push([]); }
    for (let j = 0; j <= n; j++) { for (const a of this.L[j]) this.al[j][a] = 0; this.L[j] = []; }
    const tot = this.tot = new Float64Array(n + 1), tn = this.tn = new Float64Array(n + 1), nm = this.nm = Array.from({ length: n + 1 }, () => new Float64Array(n + 1));
    this.al[0][V] = 1; this.L[0].push(V); tot[0] = 1; this.n = n;
    for (let i = 0; i < n; i++) {
      if (tot[i] <= 0) continue;
      const al = this.al[i], L = this.L[i]; let A = 0; for (const a of L) A += al[a] * this.iD[a];
      const go = i ? 1 - S : 1;
      for (let j = i + 1; j <= n; j++) {
        const ws = words && this.by.get(x.slice(i, j));
        if (ws) for (const b of ws) {
          let v = this.mp[b] * A + tn[i] * this.mp[b] / this.mu; const p0 = this.po[b], p1 = this.po[b + 1];
          if (p1 - p0 < 4 * L.length) { for (let p = p0; p < p1; p++) { const q = al[this.pa[p]]; if (q) v += q * this.iD[this.pa[p]] * this.pc[p]; } }
          else for (const a of L) v += al[a] * this.iD[a] * this.count(a, b);
          v *= go * (1 - rho); this.al[j][b] = v; this.L[j].push(b); tot[j] += v; // a word fixes its own start, so each state is reached once
        }
        if (names && j - i >= 2) { const v = go * rho * tot[i] * pn(i, j); nm[j][i] += v; tn[j] += v; tot[j] += v; }
        if (brk.has(j)) break;
      }
    }
    return tot[n] * S;
  }
  draw(r) { // one reading, drawn from the exact distribution: [[word or -1, start, end], ...]
    const out = []; let j = this.n, nx = -2;
    while (j > 0) {
      const f = nx >= 0 ? this.mp[nx] / this.mu : 1, wn = this.tn[j] * f, L = this.L[j], al = this.al[j];
      const W = a => al[a] * (nx >= 0 ? this.iD[a] * (this.mp[nx] + this.count(a, nx)) : 1);
      let T = wn; const w = L.map(a => { const q = W(a); T += q; return q; }); let u = r() * T, i;
      if (u < wn) { u = r() * this.tn[j]; i = 0; for (; i < j - 2; i++) { u -= this.nm[j][i]; if (u < 0) break; } out.push([-1, i, j]); nx = -1; }
      else { u -= wn; let k = 0; for (; k < L.length - 1; k++) { u -= w[k]; if (u < 0) break; } nx = L[k]; i = j - this.len[nx]; out.push([nx, i, j]); }
      j = i;
    }
    return out.reverse();
  }
  exact(read, pn, rho) { // probability of one given reading
    let v = CONFIG.STOP, a = this.V;
    read.forEach(([b, i, j], k) => {
      if (k) v *= 1 - CONFIG.STOP;
      if (b < 0) v *= rho * pn(i, j); else v *= (1 - rho) * (a < 0 ? this.mp[b] / this.mu : this.iD[a] * (this.mp[b] + this.count(a, b)));
      a = b;
    });
    return v;
  }
}

class NameModel {
  constructor(list) {
    this.list = list; const keys = Object.keys(list).filter(k => k.length >= 2), n = LETTERS.length; this.size = keys.length;
    this.ix = new Map(LETTERS.map((a, i) => [a, i])); const T = Array.from({ length: n + 1 }, () => new Float64Array(n + 1).fill(CONFIG.SMOOTH)); T[n][n] = 0;
    for (const w of keys) { let a = n; for (const c of w) { const b = this.ix.get(c); if (b === undefined) continue; T[a][b]++; a = b; } T[a][n]++; }
    for (const r of T) { const s = r.reduce((x, y) => x + y, 0); for (let i = 0; i <= n; i++) r[i] /= s; }
    this.T = T; this.end = n;
    // real lengths of names in place of the lengths that a chain of letter pairs would give
    let v = Array.from(T[n].slice(0, n)); const g = {}, h = {}; for (const w of keys) h[w.length] = (h[w.length] || 0) + 1;
    for (let k = 1; k < 29; k++) { g[k] = v.reduce((s, q, i) => s + q * T[i][n], 0); const u = new Array(n).fill(0); for (let i = 0; i < n; i++) for (let j = 0; j < n; j++) u[j] += v[i] * T[i][j]; v = u; }
    const e = {}; let z = 0; for (let k = 2; k < 29; k++) { e[k] = (h[k] || 0) + CONFIG.SMOOTH * Math.pow(.5, Math.max(k - 6, 0)); z += e[k]; }
    this.fix = {}; for (const k in e) this.fix[k] = e[k] / z / g[k];
  }
  p(w) {
    if (w.length < 2 || w.length > 28) return 0;
    let v = 1, a = this.end; for (const c of w) { const b = this.ix.get(c); if (b === undefined) return 1e-12; v *= this.T[a][b]; a = b; } v *= this.T[a][this.end];
    return (1 - CONFIG.LISTED) * v * this.fix[w.length] + (this.list[w] ? CONFIG.LISTED / this.size : 0);
  }
  near(w) { // listed names with the same consonants, or one consonant changed, added or missing
    const same = this.list[w] || [], o = []; if (w.length < 3) return { same, close: [] };
    const seen = new Set([w]), add = k => { if (k.length >= 3 && !seen.has(k)) { seen.add(k); if (this.list[k]) o.push(...this.list[k]); } };
    for (let i = 0; i <= w.length; i++) { for (const a of LETTERS) { if (i < w.length) add(w.slice(0, i) + a + w.slice(i + 1)); add(w.slice(0, i) + a + w.slice(i)); } if (i < w.length) add(w.slice(0, i) + w.slice(i + 1)); }
    return { same, close: o };
  }
  forward(x, brk, pn) {
    const n = x.length, a = this.a = new Float64Array(n + 1), back = this.back = Array.from({ length: n + 1 }, () => []); this.n = n;
    const crosses = (i, j) => { for (const b of brk) if (b > i && b < j) return true; return false; };
    for (let i = 0; i < n; i++) {
      const from = i ? a[i] * CONFIG.GO_ON : 1; if (!from) continue;
      for (const [k, pk] of i ? Object.entries(CONFIG.LINKS) : [["", 1]]) {
        if (k && !x.startsWith(k, i)) continue; const s = i + k.length; if (k && crosses(i, s)) continue;
        for (let j = s + 2; j <= n; j++) { if (crosses(s, j)) break; const f = pk * pn(s, j) * (i ? CONFIG.GO_ON : 1); if (!f) continue; a[j] += (i ? a[i] : 1) * f; back[j].push([i, k, f]); }
      }
    }
    return a[n] * (1 - CONFIG.GO_ON);
  }
  draw(r) {
    const out = []; let j = this.n, v = 1 - CONFIG.GO_ON;
    while (j > 0) { let u = r() * this.a[j], c; for (c of this.back[j]) { u -= (c[0] ? this.a[c[0]] : 1) * c[2]; if (u < 0) break; } const [i, k, f] = c; v *= f; out.push([-1, i + k.length, j, k]); j = i; }
    return { read: out.reverse(), p: v };
  }
}

// ---- settings: every combination of sign values, reading orders and line crossing, with its weight ----
function settings(problem, cap) {
  const L = problem.lines, flat = []; L.forEach((l, i) => l.forEach((s, j) => flat.push({ i, j, v: norm(s.values) })));
  let combos = [{ w: 1, c: [] }];
  for (const s of flat) { const nx = []; for (const q of combos) s.v.forEach((v, k) => nx.push({ w: q.w * v[1], c: q.c.concat(k) })); nx.sort((a, b) => b.w - a.w); combos = nx.slice(0, cap); }
  const orders = [{ rev: L.map(() => false), swap: false }];
  if (problem.directions !== "entered") {
    const n = L.length, all = []; const flips = n <= 3 ? 1 << n : 2;
    for (let m = 0; m < flips; m++) for (const swap of n > 1 ? [false, true] : [false]) { const rev = L.map((_, i) => n <= 3 ? !!(m >> i & 1) : !!m); if (m || swap) all.push({ rev, swap }); }
    orders.push(...all);
  }
  const ow = orders.length > 1 ? orders.map((_, i) => i ? (1 - CONFIG.USUAL_ORDER) / (orders.length - 1) : CONFIG.USUAL_ORDER) : [1];
  const cross = L.length < 2 ? [[false, 1]] : problem.crossing === "yes" ? [[false, 1]] : problem.crossing === "no" ? [[true, 1]] : [[false, .5], [true, .5]];
  const start = []; let o = 0; L.forEach(l => { start.push(o); o += l.length; });
  const out = new Map(); let total = 0;
  const each = combos.length * orders.length * cross.length;
  for (const q of combos) orders.forEach((od, oi) => {
    let idx = L.map((l, i) => { const a = l.map((_, j) => start[i] + j); return od.rev[i] ? a.reverse() : a; }); let ids = L.map((_, i) => i); if (od.swap) { idx = idx.slice().reverse(); ids.reverse(); }
    let x = ""; const ends = [], pos = []; idx.forEach(l => { for (const f of l) { const c = flat[f].v[q.c[f]][0]; if (c) { x += c; pos.push(f); } } ends.push(x.length); });
    ends.pop(); if (!x) return;
    for (const [hard, pw] of cross) {
      const w = q.w * ow[oi] * pw; total += w; const key = x + "|" + ends + "|" + hard, e = out.get(key);
      if (!e) out.set(key, { x, ends, hard, w, best: w, c: q.c, od, ids }); else { e.w += w; if (w > e.best) { e.best = w; e.c = q.c; e.od = od; } }
    }
  });
  return { list: [...out.values()].sort((a, b) => b.w - a.w), flat, covered: total, each };
}
function norm(v) { const s = v.reduce((a, b) => a + Math.max(b[1], 0), 0) || 1; return v.map(([c, w]) => [c, Math.max(w, 0) / s]).filter(q => q[1] > 0).sort((a, b) => b[1] - a[1]); }

class Engine {
  constructor(words, pairs, meta, names) { this.words = new WordModel(words, pairs, meta); this.names = new NameModel(names); }
  nameTable(x) { const m = new Map(); return (i, j) => { const k = i * 64 + j; let v = m.get(k); if (v === undefined) { v = this.names.p(x.slice(i, j)); m.set(k, v); } return v; }; }
  mixedShare(rho) { const S = CONFIG.STOP; return 1 - S * (1 - rho) / (1 - (1 - S) * (1 - rho)) - S * rho / (1 - (1 - S) * rho); }
  total(kind, s, rho) {
    const brk = new Set(s.hard ? s.ends : []), pn = this.nameTable(s.x), W = this.words;
    if (kind === "text") return W.forward(s.x, brk, pn, 0, true, false);
    if (kind === "names") return this.names.forward(s.x, brk, pn);
    return Math.max(W.forward(s.x, brk, pn, rho, true, true) - W.forward(s.x, brk, pn, rho, true, false) - W.forward(s.x, brk, pn, rho, false, true), 0) / this.mixedShare(rho);
  }
  search(problem, progress = () => {}) {
    this.words.use(problem.language || "both", problem.without || 0); const rho = problem.nameShare || CONFIG.NAME_SHARE, S = settings(problem, CONFIG.MAX_SETTINGS), kinds = problem.cases, R = {}, work = kinds.length * (S.list.length + CONFIG.KEEP); let done = 0;
    const list = S.list.slice(0, CONFIG.MAX_SETTINGS), W = this.words;
    for (const kind of kinds) {
      const z = list.map(s => { if (++done % 20 === 0) progress(done / work); return s.w * this.total(kind, s, rho); }); const Z = z.reduce((a, b) => a + b, 0);
      const top = z.map((v, i) => [v, i]).filter(q => q[0] > 0).sort((a, b) => b[0] - a[0]).slice(0, CONFIG.KEEP), rows = new Map(), r = rng(CONFIG.SEED);
      for (const [, i] of top) {
        const s = list[i], pn = this.nameTable(s.x), seen = new Map(); progress(++done / work); this.total(kind, s, rho);
        if (kind === "mixed") W.forward(s.x, new Set(s.hard ? s.ends : []), pn, rho, true, true);
        for (let d = 0; d < CONFIG.DRAWS; d++) {
          let read, p; if (kind === "names") ({ read, p } = this.names.draw(r)); else { read = W.draw(r); if (kind === "mixed") { const m = read.filter(u => u[0] < 0).length; if (!m || m === read.length) continue; } }
          const k = read.map(u => u[0] + ":" + u[2] + (u[3] || "")).join(); if (seen.has(k)) continue; seen.set(k, 1);
          if (kind !== "names") p = W.exact(read, pn, kind === "mixed" ? rho : 0) / (kind === "mixed" ? this.mixedShare(rho) : 1);
          const v = p * s.w, key = s.x + "|" + read.map(u => (u[3] || "") + u[1] + "-" + u[2] + (u[0] < 0 ? "N" : "")).join(); let e = rows.get(key);
          if (!e) rows.set(key, e = { w: 0, s, sw: 0, best: null, bw: 0, slots: read.map(() => new Map()) });
          e.w += v; if (s.w > e.sw) { e.sw = s.w; e.s = s; } if (v > e.bw) { e.bw = v; e.best = read; }
          read.forEach((u, q) => { if (u[0] >= 0) e.slots[q].set(u[0], (e.slots[q].get(u[0]) || 0) + v); });
        }
      }
      R[kind] = { rows: [...rows.values()].sort((a, b) => b.w - a.w).slice(0, problem.limit).map((e, i) => this.row(e, kind, i, Z, S)), total: Z };
    }
    const all = kinds.reduce((a, k) => a + R[k].total, 0); for (const k of kinds) R[k].share = all ? R[k].total / all : 0;
    return { cases: R, settings: list.length, combinations: S.each, covered: Math.min(S.covered, 1) };
  }
  row(e, kind, i, Z, S) {
    const s = e.s, W = this.words, up = q => q.toUpperCase(), units = [];
    const cutText = (a, b) => { let o = ""; for (let q = a; q < b; q++) { if (q > a && s.ends.includes(q)) o += "/"; o += up(s.x[q]); } return o; };
    let cut = ""; const reading = [], meaning = [], other = [], similar = [];
    e.best.forEach(([b, a, z, k], q) => {
      const from = a - (k || "").length; cut += (q ? (s.ends.includes(from) ? " / " : " ") : "") + (k ? cutText(from, a) + (s.ends.includes(a) ? "/" : "·") : "") + cutText(a, z);
      if (b < 0) {
        const nm = up(s.x.slice(a, z)); reading.push((k ? up(k) + " " : "") + nm); meaning.push((k ? LINK_WORDS[k] + " " : "") + "[" + nm + "]");
        const { same, close } = this.names.near(s.x.slice(a, z)); if (same.length) similar.push(nm + " = " + same.slice(0, 3).join(", ")); else if (close.length) similar.push(nm + " ~ " + close.slice(0, 4).join(", "));
      } else {
        reading.push(W.word[b]); meaning.push(W.gloss[b] || "?");
        const alt = [...e.slots[q]].sort((x, y) => y[1] - x[1]).map(x => x[0]).filter(x => x !== b).slice(0, CONFIG.ALTERNATIVES).map(x => W.word[x]); if (alt.length) other.push(W.word[b] + ": " + alt.join(", "));
      }
    });
    const only = e.best.filter(u => u[0] >= 0).map(u => u[0]), names = q => ["", "Southern", "Central"][q], part = q => { const l = [...new Set(only.filter(b => W.lang[b] === q).map(b => W.word[b]))]; return l.length ? names(q) + " list only: " + l.join(", ") : ""; };
    const found = only.length ? [part(1), part(2)].filter(Boolean).join("; ") || (this.words.language === "tuareg" ? "" : "both lists") : "";
    const ch = []; s.c.forEach((k, f) => { if (k) { const q = S.flat[f], v = q.v[k][0]; ch.push("line " + (q.i + 1) + ", sign " + (q.j + 1) + (v ? " = " + up(v) : " not read")); } });
    if (s.od.swap) ch.push("lines in reverse order"); s.od.rev.forEach((v, l) => { if (v) ch.push("line " + (l + 1) + " read backwards"); });
    return { id: { text: "T", names: "N", mixed: "M" }[kind] + String(i + 1).padStart(2, "0"), kind, reading: reading.join(" "), units: e.best.map(u => u[0] < 0), meaning: meaning.join(" | "), cut, share: e.w / Z, change: ch.join("; ") || "none", found, other: other.join("; "), similar: similar.join("; ") };
  }
  chance(problem, progress = () => {}) { // joint comparison with the same signs in random order (normal text model)
    this.words.use(problem.language || "both", problem.without || 0); const score = p => { let z = 0; for (const s of settings(p, 400).list.slice(0, CONFIG.SHUFFLE_SETTINGS)) z += s.w * this.total("text", s, 0); return z; };
    const read = []; problem.lines.forEach((l, i) => l.forEach((s, j) => { if (norm(s.values)[0][0]) read.push([i, j]); }));
    const o = score(problem), r = rng(CONFIG.SEED + 1); let n = 0;
    for (let k = 0; k < CONFIG.SHUFFLES; k++) {
      const a = read.map((_, i) => i); for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(r() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; }
      const p = { ...problem, lines: problem.lines.map(l => l.slice()) }; read.forEach(([i, j], q) => { const [y, z] = read[a[q]]; p.lines[i][j] = problem.lines[y][z]; });
      if (score(p) >= o * (1 - 1e-9)) n++; progress((k + 1) / CONFIG.SHUFFLES);
    }
    return { p: (n + 1) / (CONFIG.SHUFFLES + 1), better: n, shuffles: CONFIG.SHUFFLES, possible: o > 0 };
  }
}
if (typeof module !== "undefined") module.exports = { Engine, settings, norm, CONFIG };

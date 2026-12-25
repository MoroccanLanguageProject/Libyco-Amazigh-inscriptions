// Finds the signs in a clean drawing or tracing. Geometry only, no trained model. The user checks every result.
"use strict";
// ---------------- CONFIG ----------------
const DETECT = {
  MAX_SIDE: 1400,      // images are reduced to this size
  WINDOW: 12,          // local background: window of 1/12 of the image
  MIN_CONTRAST: 20,    // grey levels between ink and background
  MIN_SIGN: 0.012,     // smallest part, as a share of the image side
  TILT: 1.2,           // how far a line of text may lean
  MAX_GAP: 3.4,        // largest gap in a line, in sign sizes
  MAX_SIGNS: 60        // more than this means texture, not a drawing
};
// ----------------------------------------
function inkMask(g, w, h) { // darker (or lighter) than the background around it
  const W = w + 1, I = new Float64Array(W * (h + 1)); for (let y = 0; y < h; y++) { let s = 0; for (let x = 0; x < w; x++) { s += g[y * w + x]; I[(y + 1) * W + x + 1] = I[y * W + x + 1] + s; } }
  const r = Math.max(8, Math.round(Math.max(w, h) / DETECT.WINDOW)), d = new Float32Array(w * h); let dark = 0, light = 0;
  for (let y = 0; y < h; y++) { const a = Math.max(0, y - r), b = Math.min(h, y + r + 1); for (let x = 0; x < w; x++) { const c = Math.max(0, x - r), e = Math.min(w, x + r + 1), v = (I[b * W + e] - I[a * W + e] - I[b * W + c] + I[a * W + c]) / ((b - a) * (e - c)) - g[y * w + x]; d[y * w + x] = v; if (v > 0) dark += v * v * v; else light -= v * v * v; } }
  const k = light > dark ? -1 : 1, H = new Float64Array(256); for (let i = 0; i < d.length; i++) { d[i] *= k; if (d[i] > 0) H[Math.min(255, d[i] | 0)]++; else H[0]++; }
  let n = d.length, s = 0; H.forEach((c, i) => s += c * i); let nb = 0, sb = 0, best = 0, t = 0; for (let i = 0; i < 255; i++) { nb += H[i]; sb += H[i] * i; const nf = n - nb; if (!nb || !nf) continue; const q = sb / nb - (s - sb) / nf, v = nb * nf * q * q; if (v > best) { best = v; t = i; } }
  t = Math.max(t, DETECT.MIN_CONTRAST); return Uint8Array.from(d, v => v > t ? 1 : 0);
}
function parts(m, w, h) { // connected parts
  const seen = new Uint8Array(m.length), out = [], st = [];
  for (let i = 0; i < m.length; i++) { if (!m[i] || seen[i]) continue; const px = []; let x0 = w, x1 = 0, y0 = h, y1 = 0; st.push(i); seen[i] = 1;
    while (st.length) { const p = st.pop(), x = p % w, y = (p - x) / w; px.push(p); if (x < x0) x0 = x; if (x > x1) x1 = x; if (y < y0) y0 = y; if (y > y1) y1 = y;
      for (let b = -1; b < 2; b++) for (let a = -1; a < 2; a++) { const u = x + a, v = y + b; if (u < 0 || v < 0 || u >= w || v >= h) continue; const q = v * w + u; if (m[q] && !seen[q]) { seen[q] = 1; st.push(q); } } }
    out.push({ px, x0, x1, y0, y1, bw: x1 - x0 + 1, bh: y1 - y0 + 1, size: Math.max(x1 - x0, y1 - y0) + 1, cx: (x0 + x1) / 2, cy: (y0 + y1) / 2 }); }
  return out;
}
const RING = [[0, -1], [1, -1], [1, 0], [1, 1], [0, 1], [-1, 1], [-1, 0], [-1, -1]];
function thin(m, w, h) { // Zhang-Suen
  let more = true; while (more) { more = false; for (const odd of [0, 1]) { const del = []; for (let y = 1; y < h - 1; y++) for (let x = 1; x < w - 1; x++) { const i = y * w + x; if (!m[i]) continue; const n = RING.map(([a, b]) => m[i + b * w + a]), B = n.reduce((a, b) => a + b); if (B < 2 || B > 6) continue; let A = 0; for (let k = 0; k < 8; k++) if (!n[k] && n[(k + 1) % 8]) A++; if (A !== 1) continue; if (odd ? !(n[0] * n[2] * n[6]) && !(n[0] * n[4] * n[6]) : !(n[0] * n[2] * n[4]) && !(n[2] * n[4] * n[6])) del.push(i); } del.forEach(i => m[i] = 0); if (del.length) more = true; } }
  // staircase corners, so that each inner point of a stroke has two neighbours
  for (let y = 1; y < h - 1; y++) for (let x = 1; x < w - 1; x++) { const i = y * w + x; if (!m[i]) continue; const n = RING.map(([a, b]) => m[i + b * w + a]); if ((n[0] && n[2] && !n[5] && !n[4] && !n[6]) || (n[2] && n[4] && !n[7] && !n[6] && !n[0]) || (n[4] && n[6] && !n[1] && !n[0] && !n[2]) || (n[6] && n[0] && !n[3] && !n[2] && !n[4])) m[i] = 0; }
}
const around = (m, w, i) => RING.map(([a, b]) => i + b * w + a).filter(q => m[q]);
function tips(m, w) { // ends of strokes; the looser test also takes an end two points wide, and is used only when the strict one finds an odd number of ends
  const o = [], wide = []; for (let i = 0; i < m.length; i++) if (m[i]) { const n = around(m, w, i); if (n.length === 1) o.push(i); else if (n.length === 2 && around(m, w, n[0]).includes(n[1])) wide.push(i); }
  return (o.length === 1 || o.length === 3) && wide.length === 1 ? o.concat(wide) : o;
}
function walk(m, w, i) { const path = [i], seen = new Set(path); for (;;) { const n = around(m, w, path[path.length - 1]).filter(q => !seen.has(q)); if (n.length !== 1) return { path, joined: n.length > 1 }; seen.add(n[0]); path.push(n[0]); } }
function route(m, w, a, b) { const from = new Map([[a, -1]]); let q = [a]; while (q.length && !from.has(b)) { const n = []; for (const i of q) for (const j of around(m, w, i)) if (!from.has(j)) { from.set(j, i); n.push(j); } q = n; } const o = []; for (let i = b; i !== undefined && i !== -1; i = from.get(i)) o.push(i); return o.reverse(); }
function prune(m, w, min, ring) { for (let k = 0; k < 6; k++) { let cut = false; for (const t of tips(m, w)) { const { path, joined } = walk(m, w, t); if (joined && path.length < min) { path.slice(0, -1).forEach(i => m[i] = 0); if (!ring && tips(m, w).length < 2) { path.forEach(i => m[i] = 1); continue; } cut = true; break; } } if (!cut) return; } }
function hull(P) { P = P.slice().sort((a, b) => a[0] - b[0] || a[1] - b[1]); const half = Q => { const o = []; for (const p of Q) { while (o.length > 1 && (o[o.length - 1][0] - o[o.length - 2][0]) * (p[1] - o[o.length - 2][1]) - (o[o.length - 1][1] - o[o.length - 2][1]) * (p[0] - o[o.length - 2][0]) <= 0) o.pop(); o.push(p); } o.pop(); return o; }; return half(P).concat(half(P.reverse())); }
function boxiness(P) { // area of the outline over the area of the tightest rectangle: about 0.79 for a circle, 1 for a square, 0.5 for a triangle
  const H = hull(P); let A = 0; H.forEach((p, i) => { const q = H[(i + 1) % H.length]; A += p[0] * q[1] - p[1] * q[0]; }); let R = Infinity, side = 1;
  for (let a = 0; a < 90; a += 2) { const c = Math.cos(a * Math.PI / 180), s = Math.sin(a * Math.PI / 180); let x0 = 1e9, x1 = -1e9, y0 = 1e9, y1 = -1e9; for (const [x, y] of H) { const u = x * c + y * s, v = y * c - x * s; x0 = Math.min(x0, u); x1 = Math.max(x1, u); y0 = Math.min(y0, v); y1 = Math.max(y1, v); } if ((x1 - x0) * (y1 - y0) < R) { R = (x1 - x0) * (y1 - y0); side = Math.min(x1 - x0, y1 - y0) / Math.max(x1 - x0, y1 - y0); } }
  return { fill: Math.abs(A) / 2 / R, side };
}
function bends(P, eps) { // corners of a stroke
  const rec = (a, b) => { const [x, y] = P[a], [u, v] = P[b], L = Math.hypot(u - x, v - y) || 1; let m = 0, k = 0; for (let i = a + 1; i < b; i++) { const d = Math.abs((P[i][0] - x) * (v - y) - (P[i][1] - y) * (u - x)) / L; if (d > m) { m = d; k = i; } } return m > eps ? [...rec(a, k), k, ...rec(k, b)] : []; }; return rec(0, P.length - 1);
}
function shape(c, w) { // one connected part -> kind of sign; a rough outline gets a second try after smoothing
  const s = shapeOf(c, w, false); if (s.kind !== "unknown") return s; const t = shapeOf(c, w, true); return t.kind === "unknown" || t.kind === "dot" ? s : { ...t, sure: false };
}
function shapeOf(c, w, smooth) {
  const W = c.bw + 6, H = c.bh + 6, m = new Uint8Array(W * H); for (const p of c.px) { const x = p % w; m[((p - x) / w - c.y0 + 3) * W + x - c.x0 + 3] = 1; }
  if (smooth) { const o = m.slice(), k = c.size > 120 ? 2 : 1; for (let y = k; y < H - k; y++) for (let x = k; x < W - k; x++) { let n = 0; for (let b = -k; b <= k; b++) for (let a = -k; a <= k; a++) n += o[(y + b) * W + x + a]; m[y * W + x] = n * 2 > (2 * k + 1) ** 2 ? 1 : 0; } }
  const bg = new Uint8Array(m.length), st = [0]; bg[0] = 1; const flood = s => { let n = 0; while (s.length) { const p = s.pop(), x = p % W, y = (p - x) / W; n++; for (const [a, b] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) { const u = x + a, v = y + b; if (u < 0 || v < 0 || u >= W || v >= H) continue; const q = v * W + u; if (!m[q] && !bg[q]) { bg[q] = 1; s.push(q); } } } return n; };
  flood(st); const holes = [], inner = []; for (let i = 0; i < m.length; i++) if (!m[i] && !bg[i]) { bg[i] = 1; const old = bg.slice(), n = flood([i]); if (n > .03 * W * H) { holes.push(n); for (let q = 0; q < m.length; q++) if (bg[q] && (!old[q] || q === i)) inner.push([q % W, (q - q % W) / W]); } }
  const area = c.px.length, pts = c.px.map(p => [p % w, (p - p % w) / w]); thin(m, W, H); let len = 0; m.forEach(v => len += v); const thick = area / Math.max(len, 1); prune(m, W, Math.max(1.3 * thick, .14 * c.size), holes.length > 0); const tail = holes.length && tips(m, W).length > 0; if (tail) prune(m, W, .3 * c.size, true);
  const T = tips(m, W), XY = i => [i % W, (i - i % W) / W];
  if (holes.length) {
    if (T.length) return { kind: "unknown" }; const b = boxiness(inner);
    if (holes.length === 2 && Math.min(...holes) > .3 * Math.max(...holes)) return { kind: "barCircle", sure: !tail };
    if (holes.length > 1 || b.fill < .68 || b.side < .45) return { kind: "unknown" }; return { kind: b.fill > .875 ? "square" : "circle", sure: !tail && Math.abs(b.fill - .875) > .03 };
  }
  if (T.length === 4) { const J = []; for (let i = 0; i < m.length; i++) if (m[i] && around(m, W, i).length > 2) J.push(XY(i)); const x = J.reduce((a, p) => a + p[0], 0) / (J.length || 1), y = J.reduce((a, p) => a + p[1], 0) / (J.length || 1), n = T.map(XY).map(p => Math.hypot(p[0] - x, p[1] - y)); return { kind: "cross", sure: Math.min(...n) > .35 * Math.max(...n) }; } // one very short arm may be a T
  if (T.length === 3 && smooth) { // a rough cross can lose an arm, so three branches count only after smoothing
    const J = []; for (let i = 0; i < m.length; i++) if (m[i] && around(m, W, i).length > 2) J.push(XY(i)); if (J.length) { const o = [J.reduce((a, p) => a + p[0], 0) / J.length, J.reduce((a, p) => a + p[1], 0) / J.length], A = T.map(XY).map(p => [p[0] - o[0], p[1] - o[1]]), n = A.map(p => Math.hypot(...p)), S = [[1, 2, 0], [0, 2, 1], [0, 1, 2]].map(([a, b, r]) => ({ r, cos: (A[a][0] * A[b][0] + A[a][1] * A[b][1]) / n[a] / n[b] })).sort((a, b) => a.cos - b.cos)[0]; if (Math.min(...n) > .22 * c.size) return S.cos < -.9 ? { kind: "T", leg: A[S.r], sure: false } : { kind: "fork", sure: false }; } }
  if (T.length !== 2) return c.size < 2.2 * thick ? { kind: "dot" } : { kind: "unknown" };
  const P = route(m, W, T[0], T[1]).map(XY), n = P.length, ends = Math.hypot(P[0][0] - P[n - 1][0], P[0][1] - P[n - 1][1]), mid = P[n >> 1];
  if (n < 1.6 * thick) return { kind: "dot" };
  const k = bends(P, .16 * c.size); // a shallow curve is still one stroke
  if (!k.length) { const a = Math.atan2(P[n - 1][1] - P[0][1], P[n - 1][0] - P[0][0]); return { kind: "stroke", angle: a, len: Math.max(ends + thick, 1) }; }
  if (ends < .34 * c.size && n > 2.1 * c.size) { const b = boxiness(pts); return { kind: b.fill > .875 ? "square" : "circle", sure: false }; }
  const V = [P[0], ...k.map(i => P[i]), P[n - 1]], turn = V.slice(1, -1).map((p, i) => Math.sign((p[0] - V[i][0]) * (V[i + 2][1] - p[1]) - (p[1] - V[i][1]) * (V[i + 2][0] - p[0]))), same = turn.every(t => t === turn[0]);
  const seg = V.slice(1).map((p, i) => Math.hypot(p[0] - V[i][0], p[1] - V[i][1])); if (k.length === 1 && Math.min(...seg) < .5 * Math.max(...seg)) return { kind: "hook", sure: false };
  if (!same && k.length === 2) return { kind: "zig" }; if (k.length === 3 && turn[0] !== turn[1] && turn[1] !== turn[2]) return { kind: "wave" };
  if (k.length === 1) return { kind: "angle", apex: [P[k[0]][0] - (P[0][0] + P[n - 1][0]) / 2, P[k[0]][1] - (P[0][1] + P[n - 1][1]) / 2] };
  if (same && k.length <= 3) return { kind: "bracket", open: [(P[0][0] + P[n - 1][0]) / 2 - (V[1][0] + V[V.length - 2][0]) / 2, (P[0][1] + P[n - 1][1]) / 2 - (V[1][1] + V[V.length - 2][1]) / 2], sure: k.length === 2 }; return { kind: "unknown" };
}
const median = a => { a = a.slice().sort((x, y) => x - y); return a.length ? a[a.length >> 1] : 0; };
function dropCaptions(C) { // printed captions (rows of small characters) and scale bars
  const big = C.map(c => c.size).sort((a, b) => b - a)[1] || 0, small = C.filter(c => c.size < .5 * big).sort((a, b) => a.x0 - b.x0), used = new Set();
  for (const s of small) { if (used.has(s)) continue; const run = [s]; let e = s; for (const c of small) if (!used.has(c) && c !== s && c.x0 > e.x0 && c.x0 - e.x1 < 1.4 * Math.max(s.size, e.size) && Math.abs(c.y1 - e.y1) < .45 * Math.max(c.size, e.size)) { run.push(c); e = c; }
    const t = median(run.map(c => c.size)); if (run.length < 3 || t > .4 * big || C.length - run.length < 2) continue;
    const x0 = run[0].x0 - 2 * t, x1 = e.x1 + 2 * t, y0 = Math.min(...run.map(c => c.y0)) - .3 * t, y1 = Math.max(...run.map(c => c.y1)) + .5 * t; small.forEach(c => { if (c.cx > x0 && c.cx < x1 && c.cy > y0 && c.cy < y1) used.add(c); });
    C.forEach(c => { if (c.bw > 12 * c.bh && c.x1 > x0 && c.x0 < x1 && c.y0 > y0 - t && c.y0 < y1 + 1.5 * t) used.add(c); }); } // the bar of a scale, next to its text
  const out = C.filter(c => !used.has(c)), z = median(out.map(c => c.size)); return out.filter(c => !(c.shape.kind === "stroke" && c.size > 2.4 * z));
}
function pairs(C) { // two parallel strokes side by side are one sign
  const S = C.filter(c => c.shape.kind === "stroke"), E = [];
  for (let i = 0; i < S.length; i++) for (let j = i + 1; j < S.length; j++) { const a = S[i], b = S[j]; let t = Math.abs(a.shape.angle - b.shape.angle) % Math.PI; t = Math.min(t, Math.PI - t); const L = (a.shape.len + b.shape.len) / 2, dx = b.cx - a.cx, dy = b.cy - a.cy; if (t > .42 || Math.min(a.shape.len, b.shape.len) < .5 * Math.max(a.shape.len, b.shape.len)) continue;
    const d = a.shape.angle, along = Math.abs(dx * Math.cos(d) + dy * Math.sin(d)), off = Math.abs(dy * Math.cos(d) - dx * Math.sin(d)); if (off > .08 * L && off < .95 * L && along < .5 * L) E.push({ a, b, off }); }
  const near = c => E.filter(e => e.a === c || e.b === c).map(e => e.off).sort((x, y) => x - y), gone = new Set(), made = [];
  for (const e of E.sort((x, y) => x.off - y.off)) { if (gone.has(e.a) || gone.has(e.b)) continue; const alone = [e.a, e.b].every(c => { const n = near(c); return n.length < 2 || n[1] > 1.5 * e.off; }); if (!alone) continue; // three or more equal strokes stay separate
    gone.add(e.a); gone.add(e.b); const x0 = Math.min(e.a.x0, e.b.x0), x1 = Math.max(e.a.x1, e.b.x1), y0 = Math.min(e.a.y0, e.b.y0), y1 = Math.max(e.a.y1, e.b.y1); made.push({ x0, x1, y0, y1, size: Math.max(x1 - x0, y1 - y0), cx: (x0 + x1) / 2, cy: (y0 + y1) / 2, shape: { kind: "pair", angle: e.a.shape.angle } }); }
  return C.filter(c => !gone.has(c)).concat(made);
}
function chains(C, flow) { // follow each line from sign to sign: upwards for vertical lines, to the left for horizontal ones
  const z = median(C.map(c => c.size)), along = (a, b) => flow === "v" ? a.cy - b.cy : a.cx - b.cx, across = (a, b) => flow === "v" ? b.cx - a.cx : b.cy - a.cy, E = [];
  for (const a of C) for (const b of C) { const l = along(a, b), s = Math.abs(across(a, b)); if (a !== b && l > .12 * z && s < DETECT.TILT * l + .15 * z && Math.hypot(l, s) < DETECT.MAX_GAP * z) E.push({ a, b, d: Math.hypot(l, 2 * s) }); }
  const next = new Map(), prev = new Map(); let cost = 0; for (const { a, b, d } of E.sort((x, y) => x.d - y.d)) if (!next.has(a) && !prev.has(b)) { next.set(a, b); prev.set(b, a); cost += d; }
  const L = C.filter(c => !prev.has(c)).map(c => { const l = [c]; while (next.has(l[l.length - 1])) l.push(next.get(l[l.length - 1])); return l; });
  return { L: L.sort((a, b) => flow === "v" ? median(a.map(c => c.cx)) - median(b.map(c => c.cx)) : median(a.map(c => c.cy)) - median(b.map(c => c.cy))), cost: L.length + cost / (z * C.length) / 4 };
}
// g: grey levels, w x h. Returns lines of { sign, sure, box } in reading order; sign is null when the shape is not known.
function findSigns(g, w, h, flow = "auto") {
  const m = inkMask(g, w, h), side = Math.max(w, h); let C = parts(m, w, h).filter(c => c.size > DETECT.MIN_SIGN * side / 3 && c.px.length > 8 && !(c.x0 < 2 || c.y0 < 2 || c.x1 > w - 3 || c.y1 > h - 3));
  if (C.length > 400) return { lines: [], flow, count: C.length, texture: true };
  const inside = c => C.filter(d => d !== c && d.cx > c.x0 && d.cx < c.x1 && d.cy > c.y0 && d.cy < c.y1); C = C.filter(c => inside(c).length < 2 && c.size < .7 * side);
  const z = median(C.map(c => c.size).filter(q => q > DETECT.MIN_SIGN * side)); const centred = c => C.some(d => d !== c && d.size < 3 * z && Math.hypot(c.cx - d.cx, c.cy - d.cy) < .2 * d.size && d.size > 3 * c.size); C = C.filter(c => c.size > Math.max(.12 * z, DETECT.MIN_SIGN * side) || centred(c)); C.forEach(c => c.shape = shape(c, w));
  C = dropCaptions(C); for (const c of C.slice()) if (["circle", "square"].includes(c.shape.kind)) { const q = inside(c).filter(d => C.includes(d)); if (q.length === 1) { c.shape = q[0].shape.kind === "stroke" && q[0].size > .4 * c.size ? { kind: "barCircle", sure: false } : { kind: "dotCircle" }; C = C.filter(d => d !== q[0]); } }
  C = pairs(C); if (!C.length) return { lines: [], flow, count: 0 };
  const v = flow === "h" ? null : chains(C, "v"), u = flow === "v" ? null : chains(C, "h"), pick = !u || v && v.cost <= u.cost ? [v, "v"] : [u, "h"];
  const lines = pick[0].L.map(l => l.map((c, i) => {
    const a = l[Math.max(i - 1, 0)], b = l[Math.min(i + 1, l.length - 1)]; let d = [b.cx - a.cx, b.cy - a.cy]; if (a === b) d = pick[1] === "v" ? [0, -1] : [-1, 0]; const s = c.shape; let sign = s.kind;
    if (sign === "pair") { const t = Math.abs(Math.cos(s.angle) * d[0] + Math.sin(s.angle) * d[1]) / Math.hypot(...d); sign = t > .7071 ? "pairAlong" : "pairAcross"; }
    const along = q => Math.abs(q[0] * d[0] + q[1] * d[1]) / (Math.hypot(...q) * Math.hypot(...d) || 1) > .7071;
    if (sign === "stroke" && l.length > 1) { const t = Math.abs(Math.cos(s.angle) * d[0] + Math.sin(s.angle) * d[1]) / Math.hypot(...d); if (t > .8) sign = "strokeAlong"; }
    if (sign === "bracket" && !along(s.open)) sign = d[0] * s.open[1] - d[1] * s.open[0] > 0 ? "bracketSide" : "bracketDown"; if (sign === "T") sign = along(s.leg) ? "tee" : "teeSide";
    if (sign === "angle") sign = along(s.apex) ? s.apex[0] * d[0] + s.apex[1] * d[1] > 0 ? "angle" : "vee" : d[0] * s.apex[1] - d[1] * s.apex[0] > 0 ? "angleRight" : "angleSide"; // point ahead, behind or to a side
    if (sign === "unknown" || sign === "dot") sign = null; return { sign, sure: s.sure !== false, box: [c.x0 / w, c.y0 / h, (c.x1 - c.x0 + 1) / w, (c.y1 - c.y0 + 1) / h].map(q => +q.toFixed(4)) };
  }));
  const count = C.length; return { lines, flow: pick[1], count, texture: count > DETECT.MAX_SIGNS || count > 12 && lines.flat().filter(s => !s.sign).length > .5 * count };
}
if (typeof module !== "undefined") module.exports = { findSigns, DETECT };

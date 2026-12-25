// Runs the search away from the page, so that the page stays responsive.
importScripts("engine.js?v=2");
let engine;
const load = (async () => {
  const get = async (f, how) => { const r = await fetch("model/" + f + "?v=2"); if (!r.ok) throw new Error("Could not load " + f); return r[how](); };
  const [w, p, m, n] = await Promise.all([get("words.txt", "text"), get("pairs.bin", "arrayBuffer"), get("meta.json", "json"), get("names.json", "json")]);
  engine = new Engine(w, new Uint8Array(p), m, n); postMessage({ type: "ready", words: engine.words.V, names: engine.names.size });
})().catch(e => postMessage({ type: "error", message: e.message }));
onmessage = async ({ data }) => {
  await load; if (!engine) return;
  let last = 0; const progress = v => { const t = Date.now(); if (t - last > 80) { last = t; postMessage({ type: "progress", id: data.id, job: data.job, value: v }); } };
  try { postMessage({ type: "done", id: data.id, job: data.job, result: engine[data.job](data.problem, progress) }); }
  catch (e) { postMessage({ type: "error", id: data.id, message: e.message }); }
};

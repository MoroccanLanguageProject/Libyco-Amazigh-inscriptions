// Runs the search away from the page, so that the page stays responsive.
importScripts("engine.js?v=4");
const engines = {}, loads = {}; // the Tuareg model is a separate one, loaded when it is chosen
const load = set => loads[set] ??= (async () => {
  const get = async (f, how) => { const r = await fetch("model/" + f + "?v=4"); if (!r.ok) throw new Error("Could not load " + f); return r[how](); };
  const [w, p, m, n] = await Promise.all([get(set + "words.txt", "text"), get(set + "pairs.bin", "arrayBuffer"), get(set + "meta.json", "json"), get("names.json", "json")]);
  return engines[set] = new Engine(w, new Uint8Array(p), m, n);
})().catch(e => { delete loads[set]; throw e; });
load("").then(e => postMessage({ type: "ready", words: e.words.V, names: e.names.size }), e => postMessage({ type: "error", message: e.message }));
onmessage = async ({ data }) => {
  let engine; try { engine = await load(data.problem.language === "tuareg" ? "tuareg/" : ""); } catch (e) { postMessage({ type: "error", id: data.id, message: e.message }); return; }
  let last = 0; const progress = v => { const t = Date.now(); if (t - last > 80) { last = t; postMessage({ type: "progress", id: data.id, job: data.job, value: v }); } };
  try { postMessage({ type: "done", id: data.id, job: data.job, result: engine[data.job](data.problem, progress) }); }
  catch (e) { postMessage({ type: "error", id: data.id, message: e.message }); }
};

// Runs the player's Python in a Web Worker, away from the page.
const PYODIDE = "https://cdn.jsdelivr.net/pyodide/v0.28.3/full/";
let api;

const ready = (async () => {
  importScripts(PYODIDE + "pyodide.js");
  const [pyodide, source] = await Promise.all([
    loadPyodide({ indexURL: PYODIDE }),
    fetch("player_api.py").then((r) => {
      if (!r.ok) throw new Error("player_api.py is missing");
      return r.text();
    }),
  ]);
  const scope = pyodide.globals.get("dict")();
  pyodide.runPython(source, { globals: scope, filename: "player_api.py" });
  api = { load: scope.get("load"), step: scope.get("step") };
})();

ready.then(
  () => postMessage({ type: "ready" }),
  (error) => postMessage({ type: "failed", message: String(error.message || error) })
);

onmessage = async ({ data }) => {
  await ready;
  try {
    postMessage({ type: "reply", reply: JSON.parse(api[data.call](data.argument)) });
  } catch (error) {
    // Python itself broke, for example out of memory
    postMessage({ type: "crashed", message: String(error.message || error).split("\n")[0] });
  }
};

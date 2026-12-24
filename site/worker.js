// Runs Python away from the page, so a slow program never freezes it.
// build.py puts this file and harness.py inside python.js as text.
const BASE = "https://cdn.jsdelivr.net/pyodide/v314.0.8/full/";
let started;

async function start(harness) {
  const { loadPyodide } = await import(BASE + "pyodide.mjs");
  const py = await loadPyodide({ indexURL: BASE });
  py.runPython(harness, { filename: "harness.py" });
  return { py, run: py.globals.get("run"), check: py.globals.get("check"), provide: py.globals.get("provide"), charts: py.globals.get("charts"), sounds: py.globals.get("sounds") };
}

// Packages that Pyodide doesn't bring, from PyPI, and data that another module needs.
const EXTRA = { flask: ["flask==3.1.3"], django: ["django==6.1.4"], openpyxl: ["openpyxl"], docx: ["python-docx"], pypdf: ["pypdf"], fpdf: ["fpdf2"] };
const ALSO = [[/\b(zoneinfo|django)\b/, "tzdata"], [/\bfastapi\.testclient\b/, "httpx"]];      // needed, but not seen in the imports
const fetched = new Set();

async function fetchPackages(py, programs) {
  const code = programs.join("\n");
  const failed = [];
  const say = { messageCallback: () => postMessage({ type: "loading" }), errorCallback: (text) => failed.push(text) };
  const check = () => { if (failed.length) throw Object.assign(new Error("A package that this code uses couldn't be downloaded. Check your internet connection, and press Run again."), { name: "NoPackage" }); };
  // One by one: a mistake in one of them must not hide the imports of the others.
  for (const program of programs) await py.loadPackagesFromImports(program, say).catch((problem) => failed.push(problem));
  for (const [sign, name] of ALSO) if (sign.test(code)) await py.loadPackage(name, say);
  check();
  for (const [name, wheels] of Object.entries(EXTRA)) {
    if (fetched.has(name) || !new RegExp(`^\\s*(from|import) ${name}\\b`, "m").test(code)) continue;
    postMessage({ type: "loading" });
    await py.loadPackage("micropip", say);
    await py.pyimport("micropip").install(wheels).catch((problem) => failed.push(problem));
    check();
    fetched.add(name);
  }
}

self.onmessage = async ({ data }) => {
  if (data.harness) {
    started = start(data.harness);
    started.then(() => postMessage({ type: "ready" }),
                 (problem) => postMessage({ type: "failed", text: String(problem) }));
    return;
  }
  const python = await started;
  let waiting = "", last = Date.now();
  const send = () => { if (waiting) postMessage({ type: "text", text: waiting }); waiting = ""; last = Date.now(); };
  const write = (text) => { waiting += text; if (Date.now() - last > 50) send(); };
  let error = "", results = [], charts = [], sounds = [], answer, dead = false;
  try {
    // Packages such as numpy are downloaded the first time a program imports them.
    await fetchPackages(python.py, [data.code, data.tests || "", ...Object.entries(JSON.parse(data.given)).filter(([name]) => name.endsWith(".py")).map(([, text]) => text)]);
    postMessage({ type: "running" });
    python.provide(data.given);
    if (data.tests) {
      answer = python.check(data.code, data.tests, data.typed, write);
      const [text, marks] = answer.toJs();
      error = text;
      results = marks.map(([label, passed, message]) => ({ label, passed, message }));
    } else {
      answer = python.run(data.code, data.typed, write);
      error = answer.get(2);
    }
    charts = python.charts.toJs();
    sounds = python.sounds.toJs();
  } catch (problem) {
    // Endless recursion can use up the browser's own stack. Python can't go on after that, so the page starts a new one.
    dead = problem.name !== "NoPackage";
    error = problem.name === "NoPackage" ? problem.message + "\n" : /call stack/i.test(String(problem)) ? "RecursionError: the program called itself too many times, so Python had to start again\n" : String(problem) + "\n";
  }
  if (!dead) answer?.destroy?.();
  send();
  postMessage({ type: "done", error, results, charts, sounds, dead });
};

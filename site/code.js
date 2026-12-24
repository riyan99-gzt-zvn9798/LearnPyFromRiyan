// Code boxes: the editor, running Python, and marking exercises.
(() => {
  // ----- colouring ----------------------------------------------------------
  const KEYWORDS = "False None True and as assert async await break class continue def del elif else except finally for from global if import in is lambda nonlocal not or pass raise return try while with yield".split(" ");
  const BUILTINS = "abs all any bool bytes dict dir divmod enumerate filter float frozenset getattr hasattr hash help id input int isinstance issubclass iter len list map max min next object open ord chr pow print property range repr reversed round set setattr sorted staticmethod classmethod str sum super tuple type vars zip".split(" ");
  const TOKEN = new RegExp([
    /(?<comment>#.*)/,
    /(?<string>\b(?:[rbfutRBFUT]{1,2})?(?:"""[\s\S]*?(?:"""|$)|'''[\s\S]*?(?:'''|$)|"(?:\\.|[^"\\\n])*"?|'(?:\\.|[^'\\\n])*'?)|"""[\s\S]*?(?:"""|$)|'''[\s\S]*?(?:'''|$)|"(?:\\.|[^"\\\n])*"?|'(?:\\.|[^'\\\n])*'?)/,
    /(?<number>\b\d[\d_]*(?:\.[\d_]*)?(?:[eE][+-]?\d+)?\b)/,
    /(?<word>[A-Za-z_]\w*)/,
  ].map((r) => r.source).join("|"), "g");

  const safe = (text) => text.replace(/[&<>]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;" }[c]));

  function colour(code) {
    let out = "", at = 0, before = "";
    for (const m of code.matchAll(TOKEN)) {
      out += safe(code.slice(at, m.index));
      const g = m.groups;
      let kind = g.comment ? "comment" : g.string ? "string" : g.number ? "number" : "";
      if (g.word) {
        const dotted = code[m.index - 1] === ".";
        if (!dotted && KEYWORDS.includes(g.word)) kind = "keyword";
        else if (before === "def" || before === "class") kind = "name";
        else if (!dotted && BUILTINS.includes(g.word)) kind = "builtin";
        before = g.word;
      }
      out += kind ? `<span class="t-${kind}">${safe(m[0])}</span>` : safe(m[0]);
      at = m.index + m[0].length;
    }
    return out + safe(code.slice(at));
  }

  // ----- Python -------------------------------------------------------------
  const python = {
    worker: null, ready: false, job: null,

    begin() {
      const source = window.PYTHON_WORKER;
      // A file opened by double-clicking may not start a worker from a blob address.
      const url = location.protocol === "file:"
        ? "data:text/javascript;charset=utf-8," + encodeURIComponent(source)
        : URL.createObjectURL(new Blob([source], { type: "text/javascript" }));
      this.worker = new Worker(url, { type: "module" });
      this.worker.onmessage = ({ data }) => this.hear(data);
      this.worker.onerror = (event) => { event.preventDefault(); this.hear({ type: "failed", text: event.message || "" }); };
      this.worker.postMessage({ harness: window.PYTHON_HARNESS });
    },

    hear(data) {
      const job = this.job;
      if (data.type === "ready") { this.ready = true; job?.onStart(); }
      else if (data.type === "loading") job?.onStart("Loading the packages that this code uses");
      else if (data.type === "running") job?.onStart();
      else if (data.type === "text") job?.onText(data.text);
      else if (data.type === "done") { this.job = null; if (data.dead) this.end(); job?.done(data); }
      else if (data.type === "failed") { this.end(); job?.done({ failed: true }); }
    },

    end() { this.worker?.terminate(); this.worker = null; this.ready = false; this.job = null; },

    run(request, onStart, onText) {
      return new Promise((done) => {
        this.job = { onStart, onText, done };
        if (!this.worker) this.begin();
        else if (this.ready) onStart();
        this.worker.postMessage(request);
      });
    },

    stop() { const job = this.job; this.end(); job?.done({ stopped: true }); },
  };

  const given = document.querySelector("script.given")?.textContent || "{}";   // files that come with the page

  // ----- one box ------------------------------------------------------------
  function setUp(figure) {
    const area = figure.querySelector("textarea"), shown = figure.querySelector(".layers code");
    const runButton = figure.querySelector(".run"), checkButton = figure.querySelector(".check");
    const reset = figure.querySelector(".reset"), state = figure.querySelector(".state");
    const paper = figure.querySelector(".paper"), printed = paper.querySelector("pre");
    const list = figure.querySelector(".results"), exercise = figure.closest(".exercise");
    const first = area.value;
    const saveKey = exercise && `${document.body.dataset.key}/${exercise.dataset.key}`;
    let typed = null;

    const paint = () => {
      shown.innerHTML = colour(area.value) + "\n";
      reset.hidden = area.value === first;
      const asks = /\b(input|breakpoint)\s*\(/.test(area.value);
      if (asks && !typed) {
        const label = document.createElement("label");
        label.className = "typed";
        label.innerHTML = "<span>Input: what you would type, one answer per line</span><textarea rows=\"2\" spellcheck=\"false\"></textarea>";
        figure.querySelector(".editor").after(label);
        typed = label.querySelector("textarea");
        typed.value = figure.dataset.typed;
      }
      if (typed) typed.parentElement.hidden = !asks;
    };

    // execCommand keeps the browser's own undo (Ctrl+Z) working.
    const put = (text) => { area.focus(); document.execCommand(text ? "insertText" : "delete", false, text); };
    let leaving = false;
    area.addEventListener("keydown", (event) => {
      if (event.key === "Enter" && (event.ctrlKey || event.metaKey)) { event.preventDefault(); (checkButton || runButton).click(); return; }
      if (event.key === "Escape") { leaving = true; return; }   // Esc, then Tab, leaves the box
      if (event.key === "Tab" && !leaving) { event.preventDefault(); indent(event.shiftKey); }
      else if (event.key === "Enter" && !event.shiftKey) {
        event.preventDefault();
        const line = area.value.slice(0, area.selectionStart).split("\n").pop();
        put("\n" + line.match(/^ */)[0] + (/:\s*(#.*)?$/.test(line) ? "    " : ""));
      }
      if (event.key !== "Shift") leaving = false;
    });

    function indent(back) {
      const { value, selectionStart: from, selectionEnd: to } = area;
      if (from === to && !back) return put("    ".slice((from - value.lastIndexOf("\n", from - 1) - 1) % 4));
      const top = value.lastIndexOf("\n", from - 1) + 1;
      const end = value.indexOf("\n", to) < 0 ? value.length : value.indexOf("\n", to);
      const old = value.slice(top, end);
      const fresh = old.split("\n").map((l) => (back ? l.replace(/^ {1,4}/, "") : l && "    " + l)).join("\n");
      if (fresh === old) return;
      area.setSelectionRange(top, end);
      put(fresh);
      if (from === to) area.setSelectionRange(Math.max(top, from + fresh.length - old.length), Math.max(top, from + fresh.length - old.length));
      else area.setSelectionRange(top, top + fresh.length);
    }

    area.addEventListener("input", () => { paint(); if (saveKey) store.saveCode(saveKey, area.value === first ? null : area.value); });
    reset.addEventListener("click", () => { area.focus(); area.select(); document.execCommand("insertText", false, first); area.setSelectionRange(0, 0); });

    async function go(button, tests) {
      if (python.job) return;
      const label = button.textContent, others = [...document.querySelectorAll(".run, .check")];
      let text = "";
      others.forEach((b) => { b.disabled = true; });
      state.textContent = python.ready ? "" : "Starting Python. The first time takes a few seconds.";
      if (list) list.hidden = true;
      // Offer Stop only when the wait is noticeable.
      const offerStop = setTimeout(() => { button.disabled = false; button.textContent = "Stop"; button.onclick = () => python.stop(); }, 700);
      const answer = await python.run({ code: area.value, typed: tests ? figure.dataset.typed : typed && !typed.parentElement.hidden ? typed.value : "", tests, given },
        (what) => { state.textContent = what || "Running"; }, (more) => { text += more; if (!tests) { printed.textContent = text; paper.hidden = false; } });
      clearTimeout(offerStop);
      button.onclick = null;
      button.textContent = label;
      others.forEach((b) => { b.disabled = false; });
      state.textContent = "";
      if (answer.failed) { state.textContent = "Python couldn't load. Check your internet connection, then try again."; return; }
      if (answer.stopped) state.textContent = "Stopped.";
      if (text && answer.error && !text.endsWith("\n")) text += "\n";
      printed.textContent = text;
      if (answer.error) {
        const red = document.createElement("span");
        red.className = "error";
        red.textContent = answer.error;
        printed.append(red);
      } else if (!text && !answer.stopped) state.textContent = "The program ran and printed nothing.";
      paper.querySelectorAll("img, .sound").forEach((old) => old.remove());
      for (const picture of answer.charts || []) {
        const img = document.createElement("img");
        img.src = `data:image/png;base64,${picture}`;
        img.alt = `Chart made by: ${figure.querySelector("figcaption")?.textContent || "your code"}`;
        paper.append(img);
      }
      for (const [name, data] of answer.sounds || []) {
        const sound = document.createElement("label"), player = document.createElement("audio");
        sound.className = "sound";
        player.controls = true;
        player.src = `data:audio/wav;base64,${data}`;
        sound.append(name, player);
        paper.append(sound);
      }
      printed.hidden = !(text || answer.error);
      const more = answer.charts?.length || answer.sounds?.length;
      if (more) state.textContent = "";
      paper.hidden = !(text || answer.error || more);
      paper.classList.remove("feed");
      void paper.offsetWidth;            // restarts the animation
      paper.classList.add("feed");
      if (tests && !answer.stopped) mark(answer);
    }

    function mark(answer) {
      const all = answer.results.length > 0 && answer.results.every((r) => r.passed);
      list.hidden = false;
      list.replaceChildren(...answer.results.map((r) => {
        const row = document.createElement("li");
        row.className = r.passed ? "passed" : "missed";
        row.innerHTML = `<span class="tick">${r.passed ? "Yes" : "Not yet"}</span> ${ticks(r.label)}` + (r.message ? `<br>${ticks(r.message)}` : "");
        return row;
      }));
      state.textContent = answer.error ? "Your code stopped with an error. Read its last line first."
        : all ? "All checks passed." : "Some checks didn't pass yet.";
      if (all) { store.solve(exercise.dataset.key); exercise.querySelector(".solved").hidden = false; }
    }

    const ticks = (text) => safe(text).replace(/(\w)'(\w)/g, "$1’$2").replace(/`([^`]+)`/g, "<code>$1</code>");

    runButton.addEventListener("click", () => { if (!runButton.onclick) go(runButton, ""); });
    checkButton?.addEventListener("click", () => {
      if (!checkButton.onclick) go(checkButton, JSON.parse(exercise.querySelector(".tests").textContent));
    });

    if (exercise) {
      const saved = store.code(saveKey);
      if (saved != null) area.value = saved;
      exercise.querySelector(".solved").hidden = !store.solved(exercise.dataset.key);
      const hints = [...exercise.querySelectorAll(".hints li")], more = exercise.querySelector(".hint");
      more.addEventListener("click", () => {
        hints.find((h) => h.hidden).hidden = false;
        if (!hints.some((h) => h.hidden)) more.hidden = true;
        else more.textContent = "Show another hint";
      });
    }
    paint();
  }

  // Programs to run on your own computer: copy the code.
  function setUpFile(figure) {
    const code = figure.querySelector("pre.show code"), text = code.textContent, state = figure.querySelector(".state");
    figure.querySelector(".copy").addEventListener("click", async () => {
      try { await navigator.clipboard.writeText(text + "\n"); state.textContent = "Copied."; }
      catch {
        getSelection().selectAllChildren(code);
        state.textContent = "The code is selected. Copy it with Ctrl+C, or Command+C on a Mac.";
      }
    });
  }

  document.querySelectorAll("figure.code").forEach(setUp);
  document.querySelectorAll("figure.file").forEach(setUpFile);
  document.querySelectorAll("pre.show:not(.plain) code, .visual .lines code, .terminal .py").forEach((c) => {
    if (!c.textContent.startsWith("Traceback")) c.innerHTML = colour(c.textContent);   // an error message isn't code
  });
})();

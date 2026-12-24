// Everything that isn't running Python: saved progress, colours, menu, search, quizzes.
const store = (() => {
  const NAME = "pylearner";
  const empty = () => ({ version: 1, lessons: {}, code: {}, last: null });
  let data = empty();
  try { data = { ...empty(), ...JSON.parse(localStorage.getItem(NAME) || "{}") }; } catch { /* storage is off or unreadable */ }
  const here = document.body.dataset.key;
  const save = () => { try { localStorage.setItem(NAME, JSON.stringify(data)); } catch { /* progress lasts until the page closes */ } };
  const lesson = (key = here) => (data.lessons[key] ||= { exercises: [], quiz: [], done: false });
  const add = (list, value) => { if (!list.includes(value)) list.push(value); };
  function maybeDone() {
    const { exercises, questions } = document.body.dataset, l = lesson();
    if (exercises && l.exercises.length >= +exercises && l.quiz.length >= +questions) l.done = true;
    save();
    document.dispatchEvent(new Event("progress"));
  }
  return {
    code: (key) => data.code[key],
    saveCode(key, text) { if (text == null) delete data.code[key]; else data.code[key] = text; save(); },
    solve(key) { add(lesson().exercises, key); maybeDone(); },
    solved: (key) => !!data.lessons[here]?.exercises.includes(key),
    answer(n) { add(lesson().quiz, n); maybeDone(); },
    answered: (n) => !!data.lessons[here]?.quiz.includes(n),
    setDone(value) { lesson().done = value; save(); document.dispatchEvent(new Event("progress")); },
    peek: (key) => data.lessons[key] || { exercises: [], quiz: [], done: false },
    visit(page) { data.last = page; save(); },
    get last() { return data.last; },
    text: () => JSON.stringify(data, null, 2),
    load(text) {
      const fresh = JSON.parse(text);
      if (fresh?.version !== 1 || typeof fresh.code !== "object" || typeof fresh.lessons !== "object"
        || !Object.values(fresh.lessons).every((l) => Array.isArray(l?.exercises) && Array.isArray(l?.quiz))) throw new Error("not a progress file");
      data = { ...empty(), ...fresh };
      save();
    },
    clear() { data = empty(); save(); },
  };
})();

(() => {
  const $ = (query, from = document) => from.querySelector(query);
  const $$ = (query, from = document) => [...from.querySelectorAll(query)];
  const root = document.body.dataset.root, key = document.body.dataset.key;

  // ----- the three looks ------------------------------------------------------
  const THEMES = { emerald: "dark", gold: "dark", frost: "light" };
  const themeButton = $("#theme"), themeList = $("#theme-list"), choices = $$("button", themeList);
  const calm = matchMedia("(prefers-reduced-motion: reduce)");
  const showLook = () => choices.forEach((b) => b.setAttribute("aria-pressed", b.dataset.look === document.documentElement.dataset.look));
  function openThemes(yes) { themeList.hidden = !yes; themeButton.setAttribute("aria-expanded", yes); }
  function wear(look) {
    Object.assign(document.documentElement.dataset, { look, theme: THEMES[look] });
    showLook();
    document.dispatchEvent(new Event("look"));
  }
  themeButton.addEventListener("click", () => {
    openThemes(themeList.hidden);
    if (!themeList.hidden) $("[aria-pressed=true]", themeList).focus({ focusVisible: false });
  });
  themeList.addEventListener("click", (event) => {
    const look = event.target.closest("button")?.dataset.look;
    if (!look) return;
    try { localStorage.setItem("pylearner-theme", look); } catch { /* not remembered */ }
    openThemes(false);
    themeButton.focus({ focusVisible: false });
    if (!document.startViewTransition || calm.matches || document.hidden) return wear(look);
    // The new look spreads out from the button.
    const page = document.documentElement, from = themeButton.getBoundingClientRect();
    page.style.setProperty("--from-x", `${from.x + from.width / 2}px`);
    page.style.setProperty("--from-y", `${from.y + from.height / 2}px`);
    page.dataset.turning = "";
    document.startViewTransition(() => wear(look)).finished.finally(() => { delete page.dataset.turning; });
  });
  document.addEventListener("click", (event) => { if (!event.target.closest(".themes")) openThemes(false); });
  $(".themes").addEventListener("focusout", (event) => { if (event.relatedTarget && !event.relatedTarget.closest(".themes")) openThemes(false); });
  $(".themes").addEventListener("keydown", (event) => {
    if (event.key === "Escape" && !themeList.hidden) { openThemes(false); themeButton.focus(); }
    const step = { ArrowDown: 1, ArrowUp: -1 }[event.key], at = choices.indexOf(document.activeElement);
    if (step && at >= 0) { event.preventDefault(); choices.at((at + step) % choices.length).focus(); }
  });
  showLook();

  // ----- the side menu ----------------------------------------------------------
  // Wide screens: the menu is beside the page and stays the way you left it.
  // Small screens, and the home page: it covers the page, and starts closed every time.
  const menu = $("#menu"), side = $("#side"), page = document.documentElement;
  const small = matchMedia("(max-width: 60rem)"), home = document.body.dataset.kind === "home";
  const covers = () => home || small.matches;
  const isOpen = () => (covers() ? document.body.classList.contains("menu-open") : page.dataset.menu !== "closed");
  const sayOpen = () => menu.setAttribute("aria-expanded", isOpen());
  function open(yes) {
    if (covers()) document.body.classList.toggle("menu-open", yes);
    else {
      page.dataset.menu = yes ? "open" : "closed";
      try { localStorage.setItem("pylearner-menu", page.dataset.menu); } catch { /* not remembered */ }
    }
    sayOpen();
  }
  menu.addEventListener("click", () => open(!isOpen()));
  small.addEventListener("change", sayOpen);
  sayOpen();
  side.addEventListener("click", (event) => { if (covers() && event.target.closest("a")) open(false); });
  if (home) document.addEventListener("click", (event) => { if (isOpen() && !event.target.closest("#side, #menu")) open(false); });

  // Groups you fold or unfold stay that way on the next page, but the group you are in is always open.
  let folds = {};
  try { folds = JSON.parse(localStorage.getItem("pylearner-folds")) || {}; } catch { /* start fresh */ }
  for (const group of $$(".group", side)) {
    const name = group.dataset.group;
    if (name in folds && !$("[aria-current]", group)) group.open = folds[name];
    $("summary", group).addEventListener("click", () => {
      folds[name] = !group.open;           // the click comes before the fold
      try { localStorage.setItem("pylearner-folds", JSON.stringify(folds)); } catch { /* not remembered */ }
    });
  }
  const current = $("[aria-current]", side);
  if (current) side.scrollTop = Math.max(0, current.getBoundingClientRect().top - side.getBoundingClientRect().top - 120);
  document.addEventListener("keydown", (event) => { if (event.key === "Escape" && document.body.classList.contains("menu-open")) { open(false); menu.focus(); } });

  // ----- progress marks ---------------------------------------------------------
  const finish = $("#finish");
  function showProgress() {
    for (const link of $$("[data-lesson]")) link.classList.toggle("done", store.peek(link.dataset.lesson).done);
    for (const group of $$(".group", side)) {
      const all = $$("[data-lesson]", group).length, done = $$(".done", group).length;
      $(".tally", group).textContent = done ? `${done} of ${all}` : "";
    }
    for (const card of $$(".card")) {
      const all = $$("[data-lesson]", card).length, done = $$(".done", card).length;
      $(".far", card).textContent = done ? `, ${done === all ? "all" : done} finished` : "";
    }
    if (finish) {
      const done = store.peek(key).done, word = document.body.dataset.word;
      finish.textContent = done ? "Mark as not finished" : `Mark this ${word} as finished`;
      $("#finished").textContent = done ? `You've finished this ${word}.` : "";
    }
    for (const row of $$("[data-progress]")) {
      const seen = store.peek(row.dataset.progress), parts = $$("td", row);
      parts[1].textContent = `${Math.min(seen.exercises.length, +row.dataset.exercises)} of ${row.dataset.exercises}`;
      parts[2].textContent = row.dataset.questions === "0" ? "None" : `${Math.min(seen.quiz.length, +row.dataset.questions)} of ${row.dataset.questions}`;
      parts[3].textContent = seen.done ? "Yes" : "Not yet";
    }
  }
  finish?.addEventListener("click", () => store.setDone(!store.peek(key).done));
  document.addEventListener("progress", showProgress);
  showProgress();

  const go = $("#continue");
  if (go && /^lessons\/[a-z0-9-]+\.html$/.test(store.last?.url)) { go.hidden = false; const a = $("a", go); a.href = store.last.url; a.textContent = store.last.title; }
  if (document.body.dataset.kind === "lesson") store.visit({ url: document.body.dataset.url, title: $("h1").textContent });

  // ----- quiz -------------------------------------------------------------------
  const questions = $$(".question");
  const score = () => {
    const right = questions.filter((q) => q.classList.contains("right")).length;
    if (questions.length) $(".score").textContent = right ? `${right} of ${questions.length} answered correctly.` : "";
  };
  questions.forEach((question, n) => {
    const choose = (button, save) => {
      const right = "right" in button.dataset;
      button.classList.add(right ? "is-right" : "is-wrong");
      button.nextElementSibling.hidden = false;
      if (right) {
        question.classList.add("right");
        $$("button", question).forEach((b) => { b.disabled = true; });
        if (save) store.answer(n);
      } else button.disabled = true;
      score();
    };
    question.addEventListener("click", (event) => { const b = event.target.closest(".answer"); if (b) choose(b, true); });
    if (store.answered(n)) choose($("[data-right]", question), false);
  });

  // ----- progress page ------------------------------------------------------------
  const said = $("#progress-said");
  $("#export")?.addEventListener("click", () => {
    const a = document.createElement("a");
    a.href = URL.createObjectURL(new Blob([store.text()], { type: "application/json" }));
    a.download = "learnfromriyan-progress.json";
    a.click();
    setTimeout(() => URL.revokeObjectURL(a.href), 1000);
    said.textContent = "Saved learnfromriyan-progress.json to your downloads.";
  });
  $("#import")?.addEventListener("change", async (event) => {
    try { store.load(await event.target.files[0].text()); said.textContent = "Progress loaded."; }
    catch { said.textContent = "That file isn't a LearnFromRiyan progress file. Nothing was changed."; }
    event.target.value = "";
    showProgress();
  });
  $("#erase")?.addEventListener("click", () => {
    if (!confirm("Erase all progress and saved code in this browser? This can't be undone.")) return;
    store.clear(); showProgress(); said.textContent = "Progress erased.";
  });

  // ----- search ---------------------------------------------------------------------
  const box = $("#search"), field = $("#search-field"), list = $("#search-results"), note = $("#search-note");
  let loading;
  const index = () => (loading ||= new Promise((done, failed) => {
    const script = document.createElement("script");
    script.src = `${root}search-index.js`;
    script.onload = () => done(window.SEARCH_INDEX);
    script.onerror = () => { loading = null; failed(); };
    document.head.append(script);
  }));
  const openSearch = () => { box.showModal(); field.select(); find(); };
  $$(".open-search").forEach((b) => b.addEventListener("click", openSearch));
  document.addEventListener("keydown", (event) => {
    if (event.key === "/" && !box.open && !event.target.closest("textarea, input")) { event.preventDefault(); openSearch(); }
  });
  box.addEventListener("click", (event) => { if (event.target === box || event.target.closest("a")) box.close(); });
  $("#search-close").addEventListener("click", () => box.close());
  field.addEventListener("input", find);
  $("form", box).addEventListener("submit", (event) => { event.preventDefault(); $("a", list)?.click(); });

  async function find() {
    let pages;
    try { pages = await index(); } catch { note.textContent = "Search couldn't load. Check your connection and try again."; return; }
    const words = field.value.toLowerCase().split(/\s+/).filter(Boolean);
    const found = !words.length ? [] : pages.map((p) => {
      const title = p.t.toLowerCase(), heading = p.h.toLowerCase(), text = p.x.toLowerCase();
      let points = 0;
      for (const w of words) {
        const here = (title.includes(w) ? 6 : 0) + (heading.includes(w) ? 8 : 0) + (text.includes(w) ? 1 : 0);
        if (!here) return null;
        points += here;
      }
      return { ...p, points };
    }).filter(Boolean).sort((a, b) => b.points - a.points).slice(0, 20);
    list.replaceChildren(...found.map((p) => {
      const item = document.createElement("li"), a = document.createElement("a"), more = document.createElement("span");
      a.href = root + p.u;
      a.textContent = p.h === p.t ? p.t : `${p.t}: ${p.h}`;
      const at = Math.max(0, p.x.toLowerCase().indexOf(words[0]) - 40);
      const piece = p.x.slice(at, at + 130), cut = p.x.length > at + 130;
      // Start and end on whole words.
      more.textContent = (at ? "… " + piece.replace(/^\S*\s/, "") : piece).replace(cut ? /\s\S*$/ : /$/, cut ? " …" : "");
      a.append(more);
      item.append(a);
      return item;
    }));
    note.textContent = !words.length ? "Type a word, such as copy or list." : found.length ? "" : `Nothing here matches “${field.value}”. Try a shorter word.`;
  }
})();

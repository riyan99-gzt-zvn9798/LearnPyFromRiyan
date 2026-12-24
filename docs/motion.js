// Movement: the splash, the reading line, things that glide in, the stack of cards.
// The page is complete without this file. It only hides something when it's about to bring it back.
(() => {
  const $ = (query, from = document) => from.querySelector(query);
  const $$ = (query, from = document) => [...from.querySelectorAll(query)];
  const page = document.documentElement, bar = $(".top"), glow = $(".glow"), home = document.body.dataset.kind === "home";
  const calm = matchMedia("(prefers-reduced-motion: reduce)").matches;
  const part = (value) => Math.min(1, Math.max(0, value));

  // ----- splash -------------------------------------------------------------
  // The styles play it and end it. Here a click, a key or a scroll winds it forward.
  const splash = $(".splash");
  if (page.dataset.splash) {
    const hurry = () => { for (const a of splash.getAnimations({ subtree: true })) a.playbackRate = 6; };
    const signs = ["pointerdown", "keydown", "wheel", "touchmove"];
    signs.forEach((name) => addEventListener(name, hurry, { passive: true }));
    splash.addEventListener("animationend", (event) => {
      if (event.animationName !== "splash-gone") return;
      page.dataset.splash = "done";
      signs.forEach((name) => removeEventListener(name, hurry));
    });
  }
  // A visit goes on for as long as pages are being opened and left.
  addEventListener("pagehide", () => { try { localStorage.setItem("pylearner-seen", Date.now()); } catch { /* not remembered */ } });

  // ----- things that glide in ---------------------------------------------------
  if (!calm && "IntersectionObserver" in window) {
    const arrive = (thing) => {
      watch.unobserve(thing);
      thing.classList.add("arrive");
      thing.classList.remove("wait");
      setTimeout(() => thing.classList.remove("arrive"), 1000);
    };
    const watch = new IntersectionObserver((seen) => {
      for (const { isIntersecting, boundingClientRect, target } of seen) if (isIntersecting || boundingClientRect.bottom < 0) arrive(target);
    }, { rootMargin: "0px 0px -7% 0px" });
    const things = home ? ".live, .home h2, .shelf" : "main > h2, main > figure, main > .table, main > .syntax, main > .exercise, main > .quiz, main > .ending";
    const below = $$(things).filter((thing) => thing.getBoundingClientRect().top > innerHeight);   // look first, then change
    for (const thing of below) { thing.classList.add("wait"); watch.observe(thing); }
    // With the keyboard you can get to something before it has arrived.
    document.addEventListener("focusin", (event) => { const thing = event.target.closest(".wait"); if (thing) arrive(thing); });
  }

  // ----- the part of the lesson you're in, marked in the menu -----------------------
  const parts = $$("#side ul ul a").map((a) => [document.getElementById(a.hash.slice(1)), a]).filter(([heading]) => heading);
  function markPart() {
    const now = parts.findLast(([heading]) => heading.getBoundingClientRect().top < innerHeight * .35);
    for (const one of parts) one[1].classList.toggle("here", one === now);
  }

  // ----- the sentence that lights up word by word -----------------------------------
  const sentence = !calm && $(".count-up");
  const words = !sentence ? [] : sentence.textContent.split(" ").map((word) => {
    const span = document.createElement("span");
    span.textContent = word;
    return span;
  });
  if (sentence) sentence.replaceChildren(...words.flatMap((span, n) => (n ? [" ", span] : [span])));

  // ----- scrolling ------------------------------------------------------------------
  const cards = $$(".card");
  let length = 1, tops = [], waiting = false;

  function measure() {
    length = Math.max(1, page.scrollHeight - innerHeight);
    tops = cards.map((card) => {
      card.classList.add("pin");
      if ($("details[open]", card)) return null;
      const top = parseFloat(getComputedStyle(card).top);
      if (calm || top + card.offsetHeight > innerHeight) card.classList.remove("pin");   // too tall to stand still
      return card.classList.contains("pin") ? top : null;
    });
    follow();
  }

  function follow() {
    waiting = false;
    const read = part(scrollY / length).toFixed(4);
    bar.style.setProperty("--read", read);
    if (!home && !calm) glow.style.setProperty("--read", read);
    markPart();
    if (calm) return;
    if (cards.length) {
      const at = cards.map((card) => card.getBoundingClientRect().top);
      cards.forEach((card, n) => {
        const covered = tops[n] === null || tops[n + 1] == null ? 0 : part((innerHeight - at[n + 1]) / (innerHeight - tops[n + 1]));
        card.style.setProperty("--back", covered.toFixed(3));
        card.classList.toggle("under", covered > .995 && !card.contains(document.activeElement));
      });
    }
    if (sentence) {
      const { top, height } = sentence.getBoundingClientRect();
      const lit = part((innerHeight * .92 - top) / (innerHeight * .42 + height * .5)) * (words.length + 4);
      words.forEach((span, n) => span.style.setProperty("--on", part((lit - n) / 4).toFixed(2)));
    }
  }

  const soon = () => { if (!waiting) { waiting = true; requestAnimationFrame(follow); } };
  addEventListener("scroll", soon, { passive: true });
  addEventListener("resize", measure);
  new ResizeObserver(measure).observe($("main"));
  $$(".card details").forEach((d) => d.addEventListener("toggle", measure));
  measure();

  // ----- light on the edge of the glass, where the pointer is -------------------------
  addEventListener("pointermove", (event) => {
    const glass = event.target.closest?.(".glass");
    if (!glass) return;
    const box = glass.getBoundingClientRect();
    glass.style.setProperty("--x", `${event.clientX - box.x}px`);
    glass.style.setProperty("--y", `${event.clientY - box.y}px`);
  }, { passive: true });
})();

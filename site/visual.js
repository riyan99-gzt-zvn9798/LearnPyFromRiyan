// Step-by-step pictures: names on the left, the objects they lead to on the right.
// The steps come from a real run, recorded by tools/site/tracer.py.
(() => {
  const NS = "http://www.w3.org/2000/svg";
  const ROW = 26, TAG = 28, GAP = 14, HEAD = 20, PAD = 9, WIRE = 46;
  const calm = matchMedia("(prefers-reduced-motion: reduce)");

  const make = (name, attributes, parent, text) => {
    const node = document.createElementNS(NS, name);
    for (const [k, v] of Object.entries(attributes)) node.setAttribute(k, v);
    if (text != null) node.textContent = text;
    parent?.append(node);
    return node;
  };

  function measure(stage) {
    const pen = document.createElement("canvas").getContext("2d");
    const style = getComputedStyle(stage);
    pen.font = `${style.fontSize} ${style.fontFamily}`;
    const one = pen.measureText("0000000000").width / 10;
    return (text) => Math.ceil(text.length * one);
  }

  // Work out one fixed place for everything, so nothing jumps between steps.
  function plan(steps, wide) {
    const tags = new Map(), boxes = new Map(), depth = new Map();
    const visit = (objects, id, level) => {
      if ((depth.get(id) ?? -1) < level) depth.set(id, level);
      const thing = objects[id], box = boxes.get(id) || { rows: 0, keys: 0, width: 0 };
      if (thing.items) {
        box.rows = Math.max(box.rows, thing.items.length, 1);
        for (const [key, item] of thing.items) {
          box.keys = Math.max(box.keys, wide(key));
          box.width = Math.max(box.width, item.text ? wide(item.text) : 16);
          if (item.to) visit(objects, item.to, level + 1);
        }
        if (!thing.items.length) box.width = Math.max(box.width, wide("empty"));
      } else box.width = Math.max(box.width, wide(thing.text));
      box.type = thing.type;
      box.width = Math.max(box.width, wide(thing.type) - box.keys - PAD);
      boxes.set(id, box);
    };
    for (const step of steps) {
      step.frames.forEach((frame, level) => {
        for (const [name, id] of frame.vars) {
          tags.set(`${level}/${frame.name}/${name}`, { frame: frame.name, name });
          visit(step.objects, id, 0);
        }
      });
    }
    let y = 4, left = 0, frame = "";
    for (const tag of tags.values()) {
      if (tag.frame !== frame) { y += 10; tag.title = y + 12; y += 20; frame = tag.frame; }
      tag.y = y; tag.width = wide(tag.name) + PAD * 2 + 10;
      left = Math.max(left, tag.width);
      y += TAG + GAP;
    }
    let height = y, x = left + WIRE;
    for (let level = 0; level <= Math.max(...depth.values()); level++) {
      let top = 4, widest = 0;
      for (const [id, box] of boxes) {
        if (depth.get(id) !== level) continue;
        box.full = box.width + PAD * 2 + (box.rows ? box.keys + PAD * 2 : 0);
        Object.assign(box, { x, y: top });
        box.height = HEAD + (box.rows || 1) * ROW;
        top += box.height + GAP;
        widest = Math.max(widest, box.full);
      }
      height = Math.max(height, top);
      x += widest + WIRE;
    }
    return { tags, boxes, width: x - WIRE + 2, height, left };
  }

  const wire = (x1, y1, x2, y2) => {
    const bend = Math.max(18, (x2 - x1) / 2);
    return `M${x1} ${y1} C${x1 + bend} ${y1 + 6} ${x2 - bend} ${y2 + 6} ${x2} ${y2}`;
  };

  function draw(stage, map, step, before) {
    const svg = make("svg", { width: map.width, height: map.height, viewBox: `0 0 ${map.width} ${map.height}`, role: "img" });
    const spoken = [], old = before ? before.objects : {};
    const wires = new Map();
    stage.wires = stage.wires || new Map();

    const connect = (key, x1, y1, box) => {
      const d = wire(x1, y1, box.x - 7, box.y + HEAD / 2 + 1), last = stage.wires.get(key);
      const path = make("path", { d, class: "wire" + (before && last !== d ? " fresh" : "") }, svg);
      make("path", { d: `M${box.x - 8} ${box.y + HEAD / 2 - 4} l8 5 l-8 5 z`, class: "tip" }, svg);
      if (last && last !== d && !calm.matches) path.animate([{ d: `path("${last}")` }, { d: `path("${d}")` }], { duration: 350, easing: "ease-out" });
      wires.set(key, d);
    };

    for (const [id, thing] of Object.entries(step.objects)) {
      const box = map.boxes.get(id) || map.boxes.get(+id), { x, y } = box;
      const was = old[id], g = make("g", { class: `thing k-${thing.type}` + (before && !was ? " fresh" : "") }, svg);
      const rows = thing.items ? Math.max(thing.items.length, 1) : 1;
      make("rect", { x, y, width: box.full, height: HEAD + rows * ROW, rx: 5, class: "body" }, g);
      make("path", { d: `M${x} ${y + HEAD} v${5 - HEAD} q0 -5 5 -5 h${box.full - 10} q5 0 5 5 v${HEAD - 5} z`, class: "head" }, g);
      make("text", { x: x + PAD, y: y + 14, class: "type" }, g, thing.type);
      if (!thing.items) { make("text", { x: x + PAD, y: y + HEAD + 18 }, g, thing.text); continue; }
      if (!thing.items.length) make("text", { x: x + PAD, y: y + HEAD + 18, class: "key" }, g, "empty");
      thing.items.forEach(([key, item], i) => {
        const top = y + HEAD + i * ROW, prior = was?.items?.[i];
        const changed = was && JSON.stringify(prior) !== JSON.stringify([key, item]);
        if (changed) make("rect", { x: x + 1.5, y: top + 1.5, width: box.full - 3, height: ROW - 3, rx: 3, class: "changed" }, g);
        if (i) make("path", { d: `M${x} ${top} h${box.full}`, class: "rule" }, g);
        make("text", { x: x + PAD, y: top + 18, class: "key" }, g, key);
        const at = x + box.keys + PAD * 3;
        if (item.text) make("text", { x: at, y: top + 18 }, g, item.text);
        else {
          make("circle", { cx: at + 4, cy: top + ROW / 2, r: 4, class: "knot" }, g);
          connect(`${id}/${key}`, at + 8, top + ROW / 2, map.boxes.get(String(item.to)) || map.boxes.get(item.to));
        }
      });
    }

    const lead = {};
    step.frames.forEach((frame, level) => {
      for (const [name, id] of frame.vars) {
        const key = `${level}/${frame.name}/${name}`, tag = map.tags.get(key);
        const right = tag.width;
        make("path", { d: `M4 ${tag.y} h${right - 14} l10 ${TAG / 2} l-10 ${TAG / 2} h${14 - right} q-4 0 -4 -4 v${8 - TAG} q0 -4 4 -4 z`, class: "tag" }, svg);
        make("text", { x: PAD, y: tag.y + 19, class: "name" }, svg, name);
        make("circle", { cx: right - 9, cy: tag.y + TAG / 2, r: 2.5, class: "hole" }, svg);
        connect(key, right - 9, tag.y + TAG / 2, map.boxes.get(id) || map.boxes.get(String(id)));
        (lead[id] ||= []).push(frame.name ? `${name} in ${frame.name}` : name);
      }
    });
    // Drawn last, so no wire crosses the words.
    for (const [key, tag] of map.tags) if (tag.title && wires.has(key)) make("text", { x: 0, y: tag.title, class: "frame" }, svg, `inside ${tag.frame}()`);
    const say = (id) => {
      const t = step.objects[id];
      return t.items ? `${t.type} [${t.items.map(([k, v]) => (t.type === "dict" ? k + ": " : "") + (v.text || say(v.to))).join(", ")}]` : `${t.type} ${t.text}`;
    };
    for (const [id, names] of Object.entries(lead)) spoken.push(`${names.join(" and ")} ${names.length > 1 ? "lead to the same" : "leads to"} ${say(id)}`);
    svg.setAttribute("aria-label", spoken.join(". "));
    stage.wires = wires;
    stage.replaceChildren(svg);
  }

  // A string as a row of numbered cells. The chosen ones slide down into the result.
  const CELL = 33, TALL = 36, TOP = 24, LOW = 142;

  function strip(stage, step, move) {
    const { text, picked, cuts, result } = step, n = text.length;
    const svg = make("svg", { width: n * CELL + 4, height: LOW + TALL + 4, viewBox: `-2 0 ${n * CELL + 4} ${LOW + TALL + 4}`, role: "img" });
    const middle = (x, y, words, name) => make("text", { x, y, class: name, "text-anchor": "middle" }, svg, words);
    const cell = (parent, x, y, letter, name) => {
      make("rect", { x, y, width: CELL, height: TALL, class: name }, parent);
      make("text", { x: x + CELL / 2, y: y + 24, class: "letter", "text-anchor": "middle" }, parent, letter);
    };
    [...text].forEach((letter, i) => {
      cell(svg, i * CELL, TOP, letter, picked.includes(i) ? "cell picked" : "cell");
      middle(i * CELL + CELL / 2, 15, i, picked.includes(i) ? "spot on" : "spot");
      middle(i * CELL + CELL / 2, TOP + TALL + 17, i - n, picked.includes(i) ? "spot on" : "spot");
    });
    for (const at of cuts) make("path", { d: `M${at * CELL} ${TOP - 7} v${TALL + 14}`, class: "cut" }, svg);
    if (result != null) {
      make("text", { x: 0, y: LOW - 12, class: "frame" }, svg, result ? "You get" : "You get an empty string");
      picked.forEach((from, i) => {
        const g = make("g", {}, svg);
        cell(g, i * CELL, LOW, text[from], "cell picked");
        if (move && !calm.matches) g.animate([{ transform: `translate(${(from - i) * CELL}px, ${TOP - LOW}px)` }, { transform: "none" }], { duration: 420, easing: "ease-out" });
      });
    }
    svg.setAttribute("aria-label", result == null ? `The string ${text}, with positions 0 to ${n - 1}` : `Positions ${picked.join(", ") || "none"} give "${result}"`);
    stage.replaceChildren(svg);
  }

  // Pictures made by tools/site/pictures.py: every shape has its place already.
  function sketch(stage, size, step, move) {
    const svg = make("svg", { width: size.w, height: size.h, viewBox: `-2 -2 ${size.w} ${size.h}`, role: "img" });
    const places = new Map(), said = [];
    for (const s of step.shapes) {
      const look = s.look ? ` l-${s.look}` : "", g = make("g", {}, svg);
      if (s.kind === "line") {
        const d = Math.hypot(s.x2 - s.x, s.y2 - s.y) || 1, ux = (s.x2 - s.x) / d, uy = (s.y2 - s.y) / d;
        make("path", { d: `M${s.x} ${s.y} L${s.x2} ${s.y2}`, class: "link" + look }, g);
        if (s.arrow) make("path", { d: `M${s.x2} ${s.y2} l${-8 * ux - 4 * uy} ${-8 * uy + 4 * ux} l${8 * uy} ${-8 * ux} z`, class: "arrow" + look }, g);
        continue;
      }
      if (s.kind === "cell") make("rect", { x: s.x, y: s.y, width: s.w, height: s.h, rx: 2, class: "box" + look }, g);
      if (s.kind === "dot") make("circle", { cx: s.x, cy: s.y, r: s.r, class: "box" + look }, g);
      if (s.text) {
        const x = s.kind === "cell" ? s.x + s.w / 2 : s.x, y = s.kind === "cell" ? s.y + s.h / 2 + 5 : s.kind === "dot" ? s.y + 5 : s.y;
        make("text", { x, y, class: (s.kind === "text" ? "note" : s.kind === "label" ? "label" : "in") + look, "text-anchor": s.kind === "text" && !s.middle ? "start" : "middle" }, g, s.text);
        said.push(s.text);
      }
      if (s.key != null) {
        const old = stage.places?.get(s.key);
        places.set(s.key, [s.x, s.y]);
        if (move && old && (old[0] !== s.x || old[1] !== s.y) && !calm.matches) g.animate([{ transform: `translate(${old[0] - s.x}px, ${old[1] - s.y}px)` }, { transform: "none" }], { duration: 380, easing: "ease-out" });
      }
    }
    stage.places = places;
    svg.setAttribute("aria-label", "Picture: " + said.join(", "));
    stage.replaceChildren(svg);
  }

  function setUp(figure) {
    const { steps, captions } = JSON.parse(figure.querySelector("script").textContent);
    const stage = figure.querySelector(".stage"), lines = figure.querySelectorAll(".lines li");
    const back = figure.querySelector(".back"), next = figure.querySelector(".next");
    const drawn = steps[0].shapes && { w: Math.max(...steps.map((s) => s.w)), h: Math.max(...steps.map((s) => s.h)) };
    const map = !drawn && steps[0].text == null && plan(steps, measure(stage));
    let at = 0;
    const show = (to, from) => {
      at = to;
      if (drawn) sketch(stage, drawn, steps[at], from != null);
      else if (map) draw(stage, map, steps[at], from == null || to < from ? null : steps[from]);
      else strip(stage, steps[at], from != null && to > from);
      lines.forEach((line, i) => line.classList.toggle("now", i + 1 === steps[at].line));
      figure.querySelector(".caption").innerHTML = captions[at];
      figure.querySelector(".count").textContent = `Step ${at + 1} of ${steps.length}`;
      back.disabled = at === 0;
      next.textContent = at === steps.length - 1 ? "Start over" : "Next step";
    };
    next.addEventListener("click", () => (at === steps.length - 1 ? show(0) : show(at + 1, at)));
    back.addEventListener("click", () => show(at - 1, at));
    show(0);
  }

  const figures = document.querySelectorAll("figure.visual");
  // Wait for the code font: the boxes are sized from its letters.
  if (figures.length) document.fonts.load('1em "Atkinson Hyperlegible Mono"').catch(() => {}).then(() => figures.forEach(setUp));
})();

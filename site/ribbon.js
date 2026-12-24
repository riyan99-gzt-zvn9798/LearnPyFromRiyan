// The ribbon on the home page: listing paper in 3D, printed with what programs in the lessons
// really print, and gold foil on the back. Drawn with WebGL. Without it, the page is just quieter.
(() => {
  const canvas = document.querySelector(".ribbon"), printout = JSON.parse(document.querySelector("#printout").textContent);
  const calm = matchMedia("(prefers-reduced-motion: reduce)").matches;
  const ALONG = 260, ACROSS = 12;              // how finely the paper bends
  const ROWS = 128;                            // printed lines before the pattern repeats

  const SHAPE = `#version 300 es
  precision highp float;
  layout(location = 0) in vec2 at;             // along the paper 0..1, across it -1..1
  uniform float time, feed, aspect, middle, swing, half_width, lower;
  uniform vec2 pointer;
  out vec2 paper; out vec3 place, facing;

  vec3 surface(float along, float across) {
    float y = mix(3.5, -3.5, along);
    float a = y * .82 + time * .21;
    vec3 line = vec3(middle + swing * sin(a) + swing * .3 * sin(a * 2.1 + 1.3), y, -.55 + .85 * cos(a * .9 + .4));
    // It lies open in the middle, to be read, and rolls over to its gold side above and below.
    float roll = y + lower + .45 * sin(time * .17);
    float twist = .5 * sin(y * .9 + time * .21) + 2.75 * smoothstep(.15, 1.9, roll) - 2.5 * smoothstep(-1.5, -3., roll) + pointer.x * .22;
    vec3 side = normalize(vec3(cos(twist), .24 * sin(y * .7 + time * .13) + pointer.y * .1, sin(twist)));
    float curl = .16 * sin(y * 1.1 + time * .3);
    return line + side * across * half_width + vec3(-side.z, 0., side.x) * across * across * curl * half_width;
  }

  void main() {
    const float d = .004;
    place = surface(at.x, at.y);
    vec3 down = surface(at.x + d, at.y) - surface(at.x - d, at.y);
    vec3 over = surface(at.x, at.y + d * 4.) - surface(at.x, at.y - d * 4.);
    facing = normalize(cross(down, over));
    paper = vec2(at.y, at.x * 8.6 / (2. * half_width) + feed);   // measured in widths of the paper
    float near = 5. - place.z, zoom = 2.414;
    gl_Position = vec4(place.x * zoom / aspect, place.y * zoom, near * 1.02 - .3, near);
  }`;

  const LIGHT = `#version 300 es
  precision highp float;
  in vec2 paper; in vec3 place, facing;
  uniform sampler2D print;
  uniform vec3 foil1, foil2, foil3, page;
  uniform float time, bright, presence;
  uniform vec2 pointer;
  out vec4 colour;

  void main() {
    vec3 eye = normalize(vec3(0., 0., 5.) - place), n = normalize(facing);
    bool front = dot(n, eye) > 0.;
    if (!front) n = -n;
    vec3 lamp = normalize(vec3(-1.4 + pointer.x * 2.2 + sin(time * .23) * .8, 1.7 + pointer.y * 1.6, 2.4));
    float lit = max(dot(n, lamp), 0.), glance = pow(max(dot(n, normalize(lamp + eye)), 0.), 42.);
    float rim = pow(1. - max(dot(n, eye), 0.), 3.);

    // Foil mirrors a room with a few bright windows in it.
    vec3 seen = reflect(-eye, n);
    float windows = smoothstep(.35, .95, sin(seen.y * 6.5 + seen.x * 3.2 + time * .12)) * .75 + smoothstep(.7, 1., sin(seen.x * 9. - seen.y * 2.)) * .35;
    vec3 foil = mix(foil3 * .55, foil2, .25 + .75 * lit) + foil1 * windows * .5 + foil1 * glance * .9;

    vec3 sheet = texture(print, vec2(paper.x * .5 + .5, paper.y / 4.)).rgb;
    sheet = sheet * mix(.42 + .8 * lit, .74 + .32 * lit, bright) + foil1 * (glance * mix(.32, .12, bright) + rim * mix(.2, .05, bright));
    vec3 c = front ? sheet : foil;

    float edge = abs(paper.x), soft = fwidth(paper.x);
    c = mix(c, foil * 1.1, smoothstep(.985 - soft, .985 + soft, edge));       // a gilded edge
    // Tractor holes, one per printed line.
    vec2 hole = vec2((edge - .925) * .5, (fract(paper.y * 16.) - .5) / 16.);
    float r = length(hole), s = max(fwidth(r), .0005), solid = smoothstep(.0125 - s, .0125 + s, r);
    c = mix(c, foil, front ? (1. - smoothstep(.0165 - s, .0165 + s, r)) * .8 : 0.);

    c = mix(page, c, smoothstep(-2.6, .2, place.z) * .75 + .25);              // further away is dimmer
    float a = solid * presence * smoothstep(1., 1. - soft * 1.5, edge);
    colour = vec4(c * a, a);
  }`;

  const style = () => getComputedStyle(document.documentElement);
  const hex = (name) => style().getPropertyValue(name).trim();
  const rgb = (name) => { const v = parseInt(hex(name).slice(1), 16); return [(v >> 16) / 255, ((v >> 8) & 255) / 255, (v & 255) / 255]; };

  // The printed side: green bars, and the output of one program after another.
  function drawPaper(wide) {
    const sheet = document.createElement("canvas"), row = wide / 32, pen = sheet.getContext("2d");
    sheet.width = wide; sheet.height = row * ROWS;
    pen.fillStyle = hex("--sheet"); pen.fillRect(0, 0, wide, sheet.height);
    pen.fillStyle = hex("--band");
    for (let n = 0; n < ROWS; n += 2) pen.fillRect(wide * .085, n * row, wide * .83, row);
    pen.strokeStyle = hex("--edge"); pen.lineWidth = wide / 700; pen.setLineDash([row * .2, row * .2]);
    for (const x of [.085, .915]) { pen.beginPath(); pen.moveTo(wide * x, 0); pen.lineTo(wide * x, sheet.height); pen.stroke(); }
    pen.textBaseline = "middle";
    let n = 1;
    for (const [lesson, ...lines] of printout) {
      if (n + lines.length + 2 > ROWS) break;
      pen.fillStyle = hex("--foil");
      pen.font = `${row * .58}px "Atkinson Hyperlegible Next", sans-serif`;
      pen.fillText(`Lesson ${lesson}`, wide * .12, (n + .53) * row);
      pen.fillStyle = hex("--ink");
      pen.font = `${row * .7}px "Atkinson Hyperlegible Mono", monospace`;
      lines.forEach((line, k) => pen.fillText(line, wide * .12, (n + k + 1.53) * row));
      n += lines.length + 2;
    }
    return sheet;
  }

  function start() {
    // On a computer without a graphics chip this would be slow, so there the page goes without.
    const gl = canvas.getContext("webgl2", { alpha: true, antialias: true, failIfMajorPerformanceCaveat: true });
    if (!gl) return;
    const program = gl.createProgram();
    for (const [kind, text] of [[gl.VERTEX_SHADER, SHAPE], [gl.FRAGMENT_SHADER, LIGHT]]) {
      const shader = gl.createShader(kind);
      gl.shaderSource(shader, text.trim());
      gl.compileShader(shader);
      gl.attachShader(program, shader);
    }
    gl.linkProgram(program);
    if (!gl.getProgramParameter(program, gl.LINK_STATUS)) { canvas.dataset.problem = gl.getProgramInfoLog(program) || gl.getAttachedShaders(program).map((s) => gl.getShaderInfoLog(s)).join("\n"); return; }
    gl.useProgram(program);
    const spot = new Proxy({}, { get: (known, name) => (known[name] ??= gl.getUniformLocation(program, name)) });

    const points = [], corners = [];
    for (let i = 0; i <= ALONG; i++) for (let j = 0; j <= ACROSS; j++) points.push(i / ALONG, (j / ACROSS) * 2 - 1);
    for (let i = 0; i < ALONG; i++) for (let j = 0; j < ACROSS; j++) { const a = i * (ACROSS + 1) + j, b = a + ACROSS + 1; corners.push(a, b, a + 1, a + 1, b, b + 1); }
    gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer());
    gl.bufferData(gl.ARRAY_BUFFER, new Float32Array(points), gl.STATIC_DRAW);
    gl.enableVertexAttribArray(0);
    gl.vertexAttribPointer(0, 2, gl.FLOAT, false, 0, 0);
    gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, gl.createBuffer());
    gl.bufferData(gl.ELEMENT_ARRAY_BUFFER, new Uint16Array(corners), gl.STATIC_DRAW);
    gl.enable(gl.DEPTH_TEST);
    gl.enable(gl.BLEND);
    gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA);
    gl.bindTexture(gl.TEXTURE_2D, gl.createTexture());
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR);
    const sharp = gl.getExtension("EXT_texture_filter_anisotropic");
    if (sharp) gl.texParameterf(gl.TEXTURE_2D, sharp.TEXTURE_MAX_ANISOTROPY_EXT, 8);

    let wide = 0, high = 0, scale = 1, quality = 1, alive = true, light = false;
    let time = 6, last = 0, scrolled = scrollY / innerHeight, busy = 0;
    const aim = { x: 0, y: 0 }, pointer = { x: 0, y: 0 };

    function dress() {
      light = document.documentElement.dataset.theme === "light";
      for (const [name, from] of [["foil1", "--foil-1"], ["foil2", "--foil-2"], ["foil3", "--foil-3"], ["page", "--page"]]) gl.uniform3fv(spot[name], rgb(from));
      gl.uniform1f(spot.bright, light ? 1 : 0);
      gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, drawPaper(innerWidth < 700 ? 512 : 1024));
      gl.generateMipmap(gl.TEXTURE_2D);
      if (calm) draw();
    }

    function size() {
      wide = canvas.clientWidth; high = canvas.clientHeight;
      scale = Math.min(devicePixelRatio || 1, Math.sqrt(2.4e6 / (wide * high))) * quality;
      canvas.width = Math.round(wide * scale); canvas.height = Math.round(high * scale);
      gl.viewport(0, 0, canvas.width, canvas.height);
      if (calm) draw();
    }

    function draw() {
      const aspect = wide / high, narrow = aspect < 1, screens = calm ? 0 : scrolled;
      // Beside the headline first, then slowly from side to side behind the glass.
      const side = narrow ? .12 : Math.min(1.75, aspect * .98);
      gl.uniform1f(spot.aspect, aspect);
      gl.uniform1f(spot.middle, side * Math.cos(screens * .75));
      gl.uniform1f(spot.swing, narrow ? .3 : .42);
      gl.uniform1f(spot.half_width, narrow ? .52 : .86);
      gl.uniform1f(spot.lower, narrow ? .95 : 0);                    // on a phone the gold side ends below the headline
      gl.uniform1f(spot.time, time);
      gl.uniform1f(spot.feed, (time * .035 + screens * .9) % 4);
      gl.uniform2f(spot.pointer, pointer.x, pointer.y);
      gl.uniform1f(spot.presence, 1 - (light ? .8 : .64) * Math.min(1, Math.max(0, screens - .35) / .6));   // quieter once there's something to read
      gl.clearColor(0, 0, 0, 0);
      gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT);
      gl.drawElements(gl.TRIANGLES, corners.length, gl.UNSIGNED_SHORT, 0);
    }

    let frames = 0, slow = 0;
    function step(now) {
      if (!alive) return;
      requestAnimationFrame(step);
      const gone = now - last, target = scrollY / innerHeight;
      // Further down the page, and while nothing moves, half the frames are enough.
      if (target > 1.2 && now > busy && gone < 30) return;
      last = now;
      if (gone < 200) {
        time += gone / 1000;
        if (target <= 1.2 && ++frames > 30) slow += gone > 26 ? 1 : 0;
        if (frames === 120) { if (slow > 45 && quality > .5) { quality -= .25; size(); } frames = slow = 0; }   // a slower computer gets fewer pixels
      }
      const ease = 1 - Math.exp(-Math.min(gone, 100) / 160);
      scrolled += (target - scrolled) * ease;
      pointer.x += (aim.x - pointer.x) * ease * .6;
      pointer.y += (aim.y - pointer.y) * ease * .6;
      draw();
    }

    addEventListener("resize", () => { if (alive && (canvas.clientWidth !== wide || Math.abs(canvas.clientHeight - high) > 120)) size(); });
    document.addEventListener("look", () => { if (alive) dress(); });
    canvas.addEventListener("webglcontextlost", (event) => { event.preventDefault(); alive = false; canvas.classList.remove("ready"); }, { once: true });
    canvas.addEventListener("webglcontextrestored", start, { once: true });
    if (!calm) {
      addEventListener("pointermove", (event) => { aim.x = (event.clientX / innerWidth) * 2 - 1; aim.y = 1 - (event.clientY / innerHeight) * 2; }, { passive: true });
      addEventListener("scroll", () => { busy = performance.now() + 700; }, { passive: true });
    }
    size();
    dress();
    canvas.classList.add("ready");
    if (!calm) requestAnimationFrame(step);
  }

  // The paper is printed in the site's own type, so wait for that, but not for ever.
  const type = Promise.all(["20px 'Atkinson Hyperlegible Mono'", "20px 'Atkinson Hyperlegible Next'"].map((font) => document.fonts.load(font)));
  Promise.race([type.catch(() => {}), new Promise((done) => setTimeout(done, 2500))]).then(start);
})();

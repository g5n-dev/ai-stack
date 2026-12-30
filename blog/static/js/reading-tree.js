/* Article history is server rendered. Decorative canvases illuminate
 * links. There is no graph library, fetching or text hit-testing in the tree. */
(() => {
  "use strict";
  const root = document.querySelector("[data-reading-tree]");
  if (!root) return;

  const field = root.querySelector(".tree-field");
  const branches = [...field.querySelectorAll(".tree-branch")];
  const details = [...field.querySelectorAll("details")];
  const toggleAll = root.querySelector("[data-tree-expand]");
  const motion = window.AIStackMotion;
  const base = field.querySelector(".tree-limbs");
  const overlay = field.querySelector(".tree-sparks");
  const depth = field.querySelector(".tree-depth");
  const haze = field.querySelector(".tree-haze");
  const veil = haze.getContext("2d");
  const art = base.getContext("2d"), fx = overlay.getContext("2d"), far = depth.getContext("2d");
  const { sin, cos, abs, min, max, PI } = Math;
  const tau = Math.PI * 2;
  // The widths of individual branches stay subordinate to the whole
  // bundle of threads, including during hover. Halos have no data scale.
  const branchRatio = [.19, .32, .52];
  let clock = 0, paths = [], length = 0, spine = 0, width = 0, start = 0;
  let pending = false, active = null, hovered = null, focused = null;
  let sway = 0, aim = 0, small = false, scale = 1, trunk = [], origin = 0;
  let halfWidth = 0, stemWidth = 0, pointerFrame = 0, lastLayout = "";
  const echoes = new Map();
  const filaments = [];
  const glints = ["#53fce6", "#bb9bff", "#88d7ff", "#ffc36e"];
  const tones = new Map(), mist = new Map();
  const backdrop = document.createElement("canvas");
  let mistFrame = -1, hazeFrame = -1, hazeImage, hazeHeight, hazeVisible = true;
  const arrivals = new Map(), visible = new Set();

  function illuminate(element, attribute) {
    if (!motion?.enabled || !element) return;
    element.setAttribute(attribute, "");
  }

  function syncControl() {
    if (!toggleAll) return;
    let more = 0;
    for (const item of details) {
      if (!item.open) more += item.querySelectorAll(".tree-bud").length;
    }
    toggleAll.setAttribute("aria-expanded", String(!more));
    toggleAll.textContent = more ? "再展开 " + more + " 篇" : "收起分枝";
  }
  if (toggleAll) {
    toggleAll.hidden = false;
    toggleAll.addEventListener("click", () => {
      const expand = toggleAll.getAttribute("aria-expanded") !== "true";
      for (const item of details) item.open = expand;
      syncControl();
    });
  }
  for (const item of details) {
    item.addEventListener("toggle", () => {
      syncControl();
      if (paths.length) layoutSoon();
      const branch = item.closest(".tree-branch");
      if (!motion?.enabled) return;
      if (item.open) {
        for (const bud of item.querySelectorAll(".tree-bud")) illuminate(bud, "data-grow");
      }
      launch(branch, true, !item.open);
      const target = branch.querySelector(".tree-pin");
      target.getAnimations?.().forEach(a => a.cancel());
      target.animate?.([
        { boxShadow: "0 0 3px 1px currentColor" },
        { boxShadow: "0 0 16px 6px currentColor", offset: .24 },
        { boxShadow: "0 0 9px currentColor" }
      ], { duration: 620, easing: "ease-out" });
    });
  }
  field.addEventListener("animationend", ({ target, animationName }) => {
    if (animationName === "bud-grow") target.removeAttribute("data-grow");
    if (animationName === "title-spark") target.removeAttribute("data-spark");
  });
  field.addEventListener("keydown", event => {
    if (event.key !== "Escape") return;
    const item = event.target.closest("details[open]");
    if (item) {
      item.open = false;
      item.querySelector("summary").focus();
    }
  });
  if (!art || !fx || !far || !veil) return;

  function layer(canvas, ctx, pixels, limit = 2) {
    const ratio = Math.min(window.devicePixelRatio || 1, limit, Math.sqrt(pixels / (width * length)));
    canvas.width = Math.ceil(ratio * width);
    canvas.height = Math.ceil(ratio * length);
    canvas.style.width = width + "px";
    canvas.style.left = start + "px";
    ctx.setTransform(canvas.width / width, 0, 0, canvas.height / length, 0, 0);
    ctx.lineCap = ctx.lineJoin = "round";
  }

  function aura(ctx, x, y, radius, ink, opacity) {
    let star = tones.get(ink);
    if (!star) {
      star = document.createElement("canvas");
      star.width = star.height = 64;
      const brush = star.getContext("2d");
      const gradient = brush.createRadialGradient(32, 32, 0, 32, 32, 32);
      gradient.addColorStop(0, "#ffffff");
      gradient.addColorStop(.11, ink);
      gradient.addColorStop(.23, ink + "9e");
      gradient.addColorStop(.53, ink + "29");
      gradient.addColorStop(1, ink + "00");
      brush.fillStyle = gradient;
      brush.fillRect(0, 0, 64, 64);
      tones.set(ink, star);
    }
    ctx.globalAlpha = Math.min(1, Math.max(0, opacity));
    ctx.drawImage(star, x - radius, y - radius, radius * 2, radius * 2);
  }


  // A tilted, tapered volume with the headings anchored to its focal plane.
  // z bends distant wood up and away; z=0 projects onto the exact HTML pin.
  function project(x, y, z) {
    return [spine + (x + z * .26) * 480 / (480 - z), y - .34 * z, z];
  }
  function stem(y) {
    const d = y - origin;
    const r = halfWidth * min(1, d / 96, (length - y) / 102);
    return [
      r * (.88 * sin(d / 93) - .43 * sin(d / 41) - .35 * sin(d / 195)),
      y,
      r * (1.05 * cos(d / 79) + .52 * sin(d / 34))
    ];
  }
  function axis(y, radius = 0, phi = 0) {
    const [x, , z] = stem(y);
    return project(x + radius * cos(phi), y, z + radius * sin(phi));
  }

  // Store projected samples once. Sparks follow exactly the same curves
  // without rebuilding any geometry on animation frames.
  function curve(p) {
    const [x, y, z] = stem(p.join);
    const dx = p.x - spine - x, dy = p.y - y;
    const a = p.index * 2.37 + .7;
    const depth = scale * (cos(a) * 46 + sin(a * 2.7) * 27);
    const points = [];
    for (let n = 0; n <= 48; n++) {
      const t = n / 48, u = 1 - t;
      const b = 3 * t * u * u, c = 3 * u * t * t;
      const rise = b * (.91 + .21 * sin(a)) + c * (1 + .32 * cos(a)) + t ** 3;
      const run = b * (.09 + .13 * cos(a)) + c * (.63 + .1 * sin(a)) + t ** 3;
      points.push(project(x + dx * run, y + dy * rise, z * (1 - t) + (b + c) * depth));
    }
    return points;
  }
  function along(points, t) {
    const f = max(0, min(1, t)) * (points.length - 1);
    const i = min(points.length - 2, Math.floor(f));
    const a = points[i], b = points[i + 1], w = f - i;
    return [a[0] + (b[0] - a[0]) * w, a[1] + (b[1] - a[1]) * w, a[2] + (b[2] - a[2]) * w];
  }
  function stroke(ctx, samples, ink, weight, alpha) {
    ctx.strokeStyle = ink;
    ctx.globalAlpha = alpha;
    ctx.lineWidth = weight;
    ctx.beginPath();
    for (const point of samples) ctx.lineTo(point[0], point[1]);
    ctx.stroke();
  }
  function star(ctx, x, y, radius, ink, alpha) {
    aura(ctx, x, y, radius, ink, alpha);
    ctx.globalAlpha = alpha * .89;
    const sprite = tones.get(ink);
    ctx.drawImage(sprite, x - radius * 1.37, y - radius * .1, radius * 2.74, radius * .2);
    ctx.drawImage(sprite, x - radius * .09, y - radius * .78, radius * .18, radius * 1.56);
  }
  // Build the silhouette entirely from points. A seed describes a band of
  // dust, not a leaf outline. The ends taper but a few specks always escape.
  function speck(ctx, x, y, size, ink, alpha) {
    if (size > 1.12) {
      aura(ctx, x, y, size * 2.68, ink, alpha);
    } else {
      ctx.fillStyle = ink;
      ctx.globalAlpha = min(1, alpha);
      ctx.fillRect(x - size / 2, y - size / 2, size, size);
    }
  }

  function plume(ctx, point, angle, size, ink, random, strength, branch) {
    const [x, y] = point;
    const bend = (random() - .48) * 1.14;
    const turns = branch ? 5 : 3;
    const colour = glints[Math.floor(random() * glints.length)];
    for (let i = 0; i < turns; i++) {
      const stem = i === 0;
      const u = stem ? 0 : .18 * i - random() * .1;
      const a = x + size * u * cos(angle + bend * u);
      const b = y + size * u * sin(angle + bend * u);
      const theta = angle + bend * u + (stem ? 0 : (i % 2 ? 1 : -1) * (.39 + random() * .84));
      const span = stem ? size : size * (.37 + random() * .64) * (1 - .32 * u);
      const spread = span * (stem ? .1 : .23 + random() * .16);
      const count = Math.ceil((branch ? 1.54 : .34) * span);
      for (let j = 0; j < count; j++) {
        const t = random();
        const w = (random() + random() - 1) * (1 + spread * sin(t * PI)) * (j % 7 ? 1 : 2);
        const phi = theta + bend * t * (stem ? 1 : -.53);
        const px = a + span * t * cos(phi) - w * sin(phi);
        const py = b + span * t * sin(phi) + w * cos(phi);
        const r = .43 + random() * .54 + random() ** 4 * 1.26;
        const tint = j % 13 ? ink : colour;
        if (branch && j % 17 === 0) {
          const at = .19 + random() * .61;
          branch.dust.push([px, py, along(branch.points, at), tint, 2.68 * r + 1.06, random() * tau]);
        } else {
          speck(ctx, px, py, r, tint, (.24 + random() * .59) * strength);
        }
      }
    }
  }

  function weave(end, palette) {
    // A fixed seed keeps the same thread identities on resize. The
    // gaps, twists, weight and the taper of each glimmer are independent.
    let seed = 98721;
    const random = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
    filaments.length = 0;
    for (let i = 0; i < 16; i++) {
      const phi = i * 2.399 + .44 * random();
      const speed = 1 / (25 + 39 * random());
      const radius = (.94 + (i % 11) * 1.13) * (small ? .58 : scale);
      const weight = (.53 + .58 * random()) * (small ? .88 : 1);
      const path = new Path2D();
      const steps = Math.ceil((end - origin) / 3.7);
      for (let k = 0; k <= steps; k++) {
        const u = k / steps, y = origin + u * (end - origin);
        const taper = min(1, u * 17, (1 - u) * 12);
        const r = radius * taper * (.92 + .28 * sin(.046 * y + phi) + .15 * cos(.094 * y - phi));
        const [x, py] = axis(y, r, y * speed + phi + .34 * sin(.036 * y + phi));
        path.lineTo(x, py);
      }
      // Fade each strand at different distances. The short glints and
      // longer runs overlap without forming a regular line of dashes.
      const ink = art.createLinearGradient(0, origin, 0, end);
      const span = end - origin;
      let y = -random() * 34;
      while (y < span) {
        const size = 8 + 92 * random() ** 1.44;
        const shade = min(palette.length - 1, max(0, Math.floor(
          (y + size / 2) / span * palette.length + random() - .5)));
        const tone = palette[shade];
        const mark = (at, colour) => ink.addColorStop(max(0, min(1, at / span)), colour);
        mark(y, tone + "00");
        mark(y + size * (.065 + .36 * random()), tone);
        mark(y + size * (.59 + .33 * random()), tone);
        mark(y + size, tone + "00");
        y += size + 2 + 41 * random() ** 1.6;
      }
      const alpha = (.55 + .37 * random()) * (1 - .026 * radius);
      if (i >= 11) {
        filaments.push({ path, ink, weight, alpha, phi, rate: .44 + .53 * random() });
      } else {
        art.lineWidth = weight;
        art.globalAlpha = alpha;
        art.strokeStyle = ink;
        art.stroke(path);
      }
    }
  }

  function paint() {
    let seed = 33071;
    const random = () => (seed = seed * 16807 % 2147483647) / 2147483647;
    art.clearRect(0, 0, width, length);
    far.clearRect(0, 0, width, length);
    far.globalCompositeOperation = "lighter";
    // Blur the distant particles once per layout. The animated light
    // patches move in front of this image on the same depth plane.
    for (let i = 0; i < min(48, length / 19); i++) {
      const y = origin + random() * (length - origin - 22);
      const a = axis(y, scale * (44 + 21 * sin(y / 74)), y / 85 - .91);
      const ink = glints[i % 4];
      plume(far, a, (random() - .5) * 4.6 + PI / 2,
        scale * (35 + 85 * random()), ink, random, .15 + .28 * random());
      aura(far, a[0], a[1], scale * (36 + 76 * random()), ink, .19);
    }
    for (let i = 0; i < min(490, length * .54); i++) {
      const x = (random() + random() - 1) * width * .67;
      aura(far, spine + x, random() * length, (5 + random() ** 5 * 33) * scale,
        glints[i % 4], .14 + .52 * random());
    }
    if ("filter" in far) {
      const temp = document.createElement("canvas");
      temp.width = depth.width;
      temp.height = depth.height;
      temp.getContext("2d").drawImage(depth, 0, 0);
      far.clearRect(0, 0, width, length);
      far.filter = "blur(" + max(.6, depth.width / width * 2.45) + "px)";
      far.globalAlpha = 1;
      far.drawImage(temp, 0, 0, width, length);
      far.filter = "none";
    }
    backdrop.width = depth.width;
    backdrop.height = depth.height;
    backdrop.getContext("2d").drawImage(depth, 0, 0);
    mistFrame = -1;
    const gradient = art.createLinearGradient(0, origin, 0, length);
    const colours = ["#ffcf90", "#5af7d5", "#85cbff", "#cb9bff", "#88baff", "#53ffe5"];
    colours.forEach((ink, i) => gradient.addColorStop(i / 5, ink));
    const end = length - 22;
    trunk = [];
    for (let i = 0; i <= 192; i++) trunk.push(axis(origin + (end - origin) * i / 192));
    art.globalCompositeOperation = "lighter";
    // Only a diffuse glow behind the weave. No central line.
    stroke(art, trunk, gradient, 17 * scale, .041);
    weave(end, colours);
    for (let i = 0; i < min(620, length * .67); i++) {
      const y = origin + random() * (length - origin - 16);
      const [x, py] = axis(y, scale * (18 + 140 * random() ** 1.74), random() * tau);
      const r = .53 + random() * .53 + random() ** 6 * 1.47;
      speck(art, x, py, r, glints[i % 4], .13 + random() * .52);
    }
    for (const p of paths) {
      seed = (p.index + 1) * 21029;
      const { points, ink, side, x, y } = p;
      p.dust = [];
      p.pull = 0;
      const lx = min(1.2, abs(x - points[0][0]) / 130);
      const peak = .86 + points[24][2] * .0028;
      // Keep an uninterrupted core even between crests and with motion off.
      // Its width encodes real, deduplicated continuations, never popularity.
      const w = p.beam;
      stroke(art, points, ink, 7 + 5 * w, .031 + w * .014);
      stroke(art, points, ink, 3 + 2.7 * w, .059 + w * .019);
      stroke(art, points, ink, w * 1.95, .084 + w * .036);
      stroke(art, points, ink, w, .41 + p.more * .129);
      for (let i = 0; i < (small ? 2 : 4); i++) {
        const u = .15 + i * .18 + .12 * random();
        const angle = .54 + random() * .94;
        const tilt = i % 2 ? -angle : angle;
        const colour = i === 0 ? glints[(p.index + 2) % 4] : ink;
        const size = (.32 + .68 * lx) * (28 + 37 * random());
        plume(art, along(points, u), side > 0 ? tilt : PI - tilt, size, colour, random, peak, p);
      }
      for (let i = 0; i < (small ? 225 : 510); i++) {
        const u = random();
        const [a, b] = along(points, u);
        const spread = (.36 + .64 * lx) * (3.4 + (i % 5 ? 13 : 44) * sin(u * PI));
        const r = .54 + random() * .56 + random() ** 6 * 1.19;
        speck(art, a + spread * (random() - .48), b + spread * (random() + random() - 1),
          r, i % 7 ? ink : "#ffde91", .21 + random() * .53);
      }
      const [a, b, z] = points[0];
      star(art, a, b, 16 + z * .12, ink, .78);
      star(art, x, y, 9 + p.more * 3, ink, .54 + .095 * p.more);
    }
    art.globalCompositeOperation = "source-over";
    art.globalAlpha = 1;
  }

  function layout() {
    pending = false;
    if (!field.clientWidth || !field.clientHeight) return;
    const host = field.getBoundingClientRect();
    // Opening one branch and closing another may shift the middle anchors
    // without changing the dimensions of the whole tree.
    const pins = branches.map(branch => branch.querySelector(".tree-pin").getBoundingClientRect());
    const key = [host.width, host.height, ...pins.flatMap(pin => [pin.x - host.x, pin.y - host.y])].join();
    if (lastLayout === key) return;
    lastLayout = key;
    const seed = field.querySelector(".tree-seed").getBoundingClientRect();
    spine = seed.left + seed.width / 2 - host.left;
    length = Math.ceil(host.height);
    small = field.clientWidth <= 620;
    stemWidth = small ? 2.35 : 2.85;
    origin = 6;
    scale = small ? min(.7, spine / 59) : min(1.15, host.width / 812);
    halfWidth = small ? min(18, spine * .35) : 25 * scale;
    let prior = origin - 7;
    const measured = branches.map((branch, index) => {
      const pin = pins[index];
      const x = pin.left + pin.width / 2 - host.left, y = pin.top + pin.height / 2 - host.top;
      const ink = getComputedStyle(branch).getPropertyValue("--ink").trim();
      const joint = min(104, max(36, abs(x - spine) * (.58 + .13 * sin(index * 1.72 + 1))));
      const join = max(prior + 29, y - joint);
      prior = join;
      const more = min(2, Number(branch.dataset.more) || 0);
      const beam = stemWidth * branchRatio[more];
      return { branch, more, beam, title: branch.querySelector(".branch-main .branch-title"),
        ink, x, y, join, side: Math.sign(x - spine), index };
    });
    const bleed = small ? 32 : 72;
    start = max(0, Math.floor(min(spine - bleed, ...measured.map(p => p.x)) - bleed));
    width = Math.ceil(min(host.width, max(spine + bleed, ...measured.map(p => p.x)) + bleed) - start);
    spine -= start;
    paths = measured.map(p => {
      p.x -= start;
      p.points = curve(p);
      return p;
    });
    layer(depth, far, 210000, .6);
    layer(base, art, 1100000);
    layer(overlay, fx, 420000, 1.6);
    prepareHaze(host.width);
    field.dataset.drawn = "";
    paint();
    draw(0);
  }

  function layoutSoon() {
    if (!pending) {
      pending = true;
      requestAnimationFrame(layout);
    }
  }

  function launch(branch, pulse = false, reverse = false) {
    if (!motion?.enabled || !branch) return;
    echoes.set(branch, { start: clock, pulse, reverse });
  }
  function highlight() {
    const next = hovered || focused;
    if (next === active) return;
    active = next;
    if (active) launch(active);
  }
  field.addEventListener("pointerover", event => {
    if (event.pointerType === "touch") return;
    hovered = event.target.closest(".tree-branch");
    highlight();
  });
  field.addEventListener("pointermove", event => {
    if (!motion?.enabled || event.pointerType === "touch" || pointerFrame) return;
    pointerFrame = requestAnimationFrame(() => {
      const rect = field.getBoundingClientRect();
      aim = (event.clientX - rect.left) / rect.width - .5;
      pointerFrame = 0;
    });
  }, { passive: true });
  field.addEventListener("pointerleave", () => { hovered = null; aim = 0; highlight(); });
  field.addEventListener("pointerdown", event => {
    launch(event.target.closest(".tree-branch"), true);
  }, { passive: true });
  field.addEventListener("focusin", event => {
    focused = event.target.closest(".tree-branch");
    if (event.target.matches(":focus-visible")) hovered = null;
    highlight();
  });
  field.addEventListener("focusout", event => {
    focused = event.relatedTarget?.closest?.(".tree-branch");
    highlight();
  });

  function shootingStar(p, value, dt, reverse = false) {
    if (value < 0 || value > .82) return;
    if (!reverse && value > .46 && value <= .46 + dt) illuminate(p.title, "data-spark");
    for (let i = 0; i < 16; i++) {
      const t = value / .46 - i * .04;
      if (t > 1 || t < 0) continue;
      const [x, y, z] = along(p.points, reverse ? 1 - t : t);
      if (i === 0) star(fx, x, y, 15 + .064 * z, p.ink, 1);
      else aura(fx, x, y, 7 - i * .26, p.ink, .95 - i * .057);
      if (i % 3 === 1) {
        const angle = i * 4.7 + value * 9;
        aura(fx, x + i * .6 * cos(angle), y + i * sin(angle), 3.6, p.ink, .86 - i * .04);
      }
    }
    if (value > .46) {
      const a = (value - .46) / .36;
      const [x, y] = reverse ? p.points[0] : p.points[48];
      star(fx, x, y, 29 * (1 - a), p.ink, (1 - a) * .88);
    }
  }

  // Overlapping waves flow out to the title. Offset the trains so one
  // already illuminates the path as another leaves the end of the branch.
  function current(p) {
    const bands = 1 + p.more;
    const time = clock * (.31 + .023 * sin(p.index * 3.7)) + .39 * p.index;
    for (let i = 0; i < bands; i++) {
      const head = (time + i / bands) % 1;
      for (let j = 0; j < 10; j++) {
        const u = (1 + head - j * .026) % 1;
        const [x, y] = along(p.points, u);
        const fade = min(1, u * 9, (1 - u) * 9) * (1 - j / 10);
        aura(fx, x, y, 3 + p.beam * (3.4 - j * .16), p.ink,
          fade * (.16 + .068 * p.more + .16 * p.pull));
      }
    }
  }
  function burst(p, age) {
    const a = 1 - (1 - age) ** 3;
    for (let i = 0; i < 19; i++) {
      const theta = i * 2.4, r = a * (17 + i * .86);
      aura(fx, p.x + r * .67 * cos(theta), p.y + r * sin(theta) - 10 * age,
        4.7 - 2 * age, i % 3 ? p.ink : "#ffce8a", 1 - age);
    }
  }

  // A low-resolution moving colour field under the last branches. Each
  // pixel represents a patch of diffuse light. Distort the coordinates
  // before sampling the two ridges so the shape changes as well as the hue.
  function prepareHaze(fieldWidth) {
    hazeHeight = min(510, length * .68);
    haze.style.height = hazeHeight + "px";
    haze.width = min(112, Math.ceil(fieldWidth / 6));
    haze.height = Math.ceil(hazeHeight / 6);
    hazeImage = veil.createImageData(haze.width, haze.height);
    for (const p of paths) {
      const x = Math.round((p.x + start) / fieldWidth * (haze.width - 1));
      const y = Math.round((1 - (length - p.y) / hazeHeight) * (haze.height - 1));
      p.sample = y < 0 || y >= haze.height ? -1 : (y * haze.width + x) * 4;
      if (p.sample < 0) p.branch.style.removeProperty("--mist-ink");
    }
    lowerHaze();
  }

  function lowerHaze() {
    hazeFrame = clock;
    const { width: w, height: h, data } = hazeImage;
    const t = clock * .226, center = small ? .17 : .5;
    for (let row = 0; row < h; row++) {
      const v = 1 - row / (h - 1);
      const edge = min(1, v * 9, (1 - v) * 3.3);
      const bend = .16 * sin(6.5 * v + t) + .09 * cos(11 * v - .73 * t);
      for (let col = 0; col < w; col++) {
        const u = (col / (w - 1) - center) * (small ? 1.42 : 2.07);
        const x = u + bend + .088 * sin(u * 5.4 + v * 8 - t * 1.28);
        const y = v + .108 * sin(x * 6.1 - t * .88) + .043 * sin(x * 11 + v * 8 + t);
        const body = max(0, 1 - .89 * u * u - 1.4 * (v - .36) ** 2);
        const fold = sin(x * 3.6 + y * 5.3 - 1.23 * t) + .44 * cos(y * 8 + t + 2.7 * x);
        const filament = y - .39 - .14 * cos(3.5 * x - t * 1.15);
        const glow = .24 + .64 / (1 + fold * fold * 2.18) + .45 / (1 + filament * filament * 173);
        const lilac = .5 + .5 * sin(3.8 * x + 3.5 * y - t * 1.13);
        const gold = max(0, sin(4.2 * x - 5.4 * y + .92 * t)) ** 4 * .74;
        const offset = 4 * (row * w + col);
        data[offset] = (34 + 133 * lilac) * (1 - gold) + 255 * gold;
        data[offset + 1] = (229 - 111 * lilac) * (1 - gold) + 175 * gold;
        data[offset + 2] = (218 + 37 * lilac) * (1 - gold) + 95 * gold;
        data[offset + 3] = 68 * edge * edge * body * glow;
      }
    }
    veil.putImageData(hazeImage, 0, 0);
    // The light tint under each pin comes from that exact spot in the
    // same image. Nothing needs to be read back from the GPU.
    if (!motion?.enabled) return;
    for (const p of paths) {
      const i = p.sample;
      if (i < 0 || !visible.has(p.branch)) continue;
      p.wash = data[i + 3] / 89;
      const colour = "rgb(" + data[i] + " " + data[i + 1] + " " + data[i + 2] + ")";
      p.branch.style.setProperty("--mist-ink",
        "color-mix(in srgb, var(--ink), " + colour + " " + Math.round(p.wash * 56) + "%)");
    }
  }

  // Cache soft, irregular clouds. Each branch gets two overlapping
  // layers, with different colours, drift directions and breathing periods.
  function fog(ink, x, y, w, h, angle, alpha) {
    let tile = mist.get(ink);
    if (!tile) {
      tile = document.createElement("canvas");
      tile.width = tile.height = 128;
      const ctx = tile.getContext("2d");
      for (let i = 0; i < 38; i++) {
        const u = 65 + 19 * cos(i * 1.72) + 8 * sin(i * 4.57);
        const v = 61 + 22 * sin(i * 2.01 + .75 * cos(i)) + 4 * sin(i * 7.56);
        const r = 17 + 17 * (.5 + .5 * sin(i * 7.15));
        const g = ctx.createRadialGradient(u, v, 0, u, v, r);
        g.addColorStop(0, ink + "54");
        g.addColorStop(.53, ink + "19");
        g.addColorStop(1, ink + "00");
        ctx.fillStyle = g;
        ctx.fillRect(0, 0, 128, 128);
      }
      mist.set(ink, tile);
    }
    far.save();
    far.globalAlpha = alpha;
    far.translate(x, y);
    far.rotate(angle);
    far.drawImage(tile, -w / 2, -h / 2, w, h);
    far.restore();
  }
  function drift() {
    if (clock - mistFrame < 1 / 16) return;
    mistFrame = clock;
    far.globalAlpha = 1;
    far.globalCompositeOperation = "copy";
    far.drawImage(backdrop, 0, 0, width, length);
    far.globalCompositeOperation = "lighter";
    for (const p of paths) {
      if (!visible.has(p.branch)) continue;
      const phase = clock * (.56 + .07 * sin(p.index * 1.7)) - p.join / 56;
      const wave = .5 + .5 * sin(phase);
      const intensity = min(1, wave * wave + .33 * p.pull);
      const [x, y] = along(p.points, .18 + .75 * wave);
      const size = scale * (169 + 46 * cos(phase * .63));
      fog(p.ink, x, y + 17 * scale * cos(phase), size, size * .81,
        p.side * .41 + .52 * sin(phase * .47), .087 + intensity * .47);
      const hue = glints[(p.index + 1) % 4];
      const [a, b] = along(p.points, .39 + .33 * cos(phase * .76));
      fog(hue, a, b + scale * 42 * sin(phase * .71), size * .86, size * 1.16,
        phase * -.26, .14 + (1 - intensity) * .18);
      // The same wavefront reaches the ink on the page. The gradient
      // travels outwards from the pin and fades without dimming the text.
      const tint = Math.round(92 * (intensity + (1 - intensity) * (p.wash || 0) * .69));
      if (p.tint !== tint) {
        p.branch.style.setProperty("--mist", tint + "%");
        p.tint = tint;
      }
    }
  }

  function draw(dt) {
    if (!paths.length) return;
    clock += dt;
    fx.clearRect(0, 0, width, length);
    if (!motion?.enabled) return;
    // Move the distant canopy in parallax while the article anchors stay put.
    sway += (aim - sway) * (1 - Math.exp(-dt * 4.7));
    const xShift = scale * (7 * sin(clock * .38) - sway * 24);
    const yShift = scale * 6 * cos(clock * .47);
    depth.style.transform = "translate3d(" + xShift + "px," + yShift + "px,0)";
    if (hazeVisible && clock - hazeFrame >= .08) lowerHaze();
    drift();
    fx.globalCompositeOperation = "lighter";
    for (const thread of filaments) {
      fx.lineWidth = thread.weight;
      fx.globalAlpha = thread.alpha * (.5 + .5 * sin(clock * thread.rate + thread.phi)) ** 1.5;
      fx.strokeStyle = thread.ink;
      fx.stroke(thread.path);
    }
    for (const p of paths) {
      const echo = echoes.get(p.branch);
      if (echo && clock - echo.start > .86) {
        arrivals.set(p.branch, -1);
        echoes.delete(p.branch);
      }
      if (!visible.has(p.branch)) continue;
      if (!arrivals.has(p.branch)) arrivals.set(p.branch, max(clock, p.join / 215));
      const age = echo ? clock - echo.start : clock - arrivals.get(p.branch);
      const hot = p.branch === active;
      current(p);
      if (hot) {
        const glow = .84 + .16 * sin(5 * clock);
        stroke(fx, p.points, p.ink, 3 + p.beam * 2.7, .13 * glow);
        stroke(fx, p.points, p.ink, .25 + p.beam, .33 * glow);
        const [x, y] = p.points[0];
        star(fx, x, y, 19, p.ink, .69 * glow);
        star(fx, p.x, p.y, 24, p.ink, .83 * glow);
      }
      // The breeze carries loose specks until a pointer or keyboard focus
      // pulls them into the branch. Releasing it reverses the same path.
      p.pull += ((hot ? 1 : 0) - p.pull) * (1 - Math.exp(-dt * (hot ? 6.3 : 3.1)));
      const shock = echo?.pulse && age < .76 ? sin(PI * age / .76) * (1 - age) : 0;
      for (const [a, b, attractor, colour, r, phase] of p.dust) {
        const f = .76 * p.pull;
        const theta = clock * (.57 + phase * .095) + phase;
        const lift = 2.7 + 2.6 * scale + 13 * shock;
        const x = a + f * (attractor[0] - a) + lift * cos(theta);
        const y = b + f * (attractor[1] - b) + lift * sin(theta * 1.27);
        aura(fx, x, y, r * (1 + .34 * p.pull), colour, .44 + .36 * sin(phase + 2.4 * clock) + .18 * p.pull);
      }
      const speed = hot ? .72 : .105 + .014 * (p.index % 5);
      for (let i = 0; i < (hot ? 21 : 11); i++) {
        const u = (i * .38197 + clock * speed + p.index * .19) % 1;
        const [x, y, z] = along(p.points, u);
        const angle = u * 7 + i * 4.3 + clock * 1.15;
        const spread = (hot ? 4 : 8) * sin(PI * u);
        const alpha = sin(u * PI) * (hot ? 1 : .65);
        const rx = x + spread * cos(angle), ry = y + spread * sin(angle);
        if (i === 0) star(fx, rx, ry, 10 + z * .049, p.ink, alpha);
        else aura(fx, rx, ry, 3.7 + 2.2 * cos(angle) + z * .01, p.ink, alpha);
      }
      if (echo?.pulse && age < .65) burst(p, age / .65);
      shootingStar(p, age, dt, echo?.reverse);
    }
    // Slow orbiting sparks and a few brighter meteors travel independently.
    const extent = length - origin - 22;
    for (let i = 0; i < 3; i++) {
      const d = i ? (clock * (38 + 11 * i) + extent * i * .21) % extent : clock * 215 - origin;
      if (d < 0 || d > extent) continue;
      for (let n = 0; n < 15; n++) {
        if (d < n * 1.63) break;
        const [x, y] = along(trunk, (d - n * 1.63) / extent);
        const dx = i ? sin((d - n * 1.63) / 26 + i * PI) * 5 : 0;
        const ink = i % 2 ? "#69ffea" : "#ffc87f";
        if (n === 0) star(fx, x + dx, y, i ? 8 : 17, ink, i ? .7 : 1);
        else aura(fx, x + dx, y, 4.5 - n * .17, ink, (1 - n / 15) * (i ? .62 : .97));
      }
    }
    for (let i = 0; i < min(68, length * .085); i++) {
      const angle = clock * (.27 + i % 4 * .08) + i * 2.4;
      const u = (i * .618 + clock * (.009 + .002 * (i % 8))) % 1;
      const [x, y] = along(trunk, u);
      const orbit = scale * (23 + 10 * (i % 10));
      const z = orbit * sin(angle), depthScale = 1 + z / 170;
      const s = 3.8 + 2.75 * sin(angle * 2.7);
      const a = (.46 + .36 * cos(tau * i / 26 + clock * 1.46)) * min(1, u * 19, (1 - u) * 19);
      const px = x + cos(angle) * orbit * depthScale + z * sway * .26;
      if (i % 13) aura(fx, px, y - z * .34, s * depthScale, glints[i % 4], a);
      else star(fx, px, y - z * .34, s * 2.3, glints[i % 4], a);
    }
  }
  function applyMotion() {
    if (!motion?.enabled) {
      for (const node of field.querySelectorAll("[data-grow],[data-spark]")) {
        node.removeAttribute("data-grow");
        node.removeAttribute("data-spark");
      }
      fx.clearRect(0, 0, width, length);
      echoes.clear();
      for (const p of paths) {
        p.branch.style.removeProperty("--mist");
        p.branch.style.removeProperty("--mist-ink");
        p.wash = 0;
        p.pull = 0;
        p.tint = null;
      }
      if (paths.length) {
        far.globalCompositeOperation = "copy";
        far.drawImage(backdrop, 0, 0, width, length);
      }
      depth.style.transform = "";
      for (const pin of field.querySelectorAll(".tree-pin")) pin.getAnimations?.().forEach(a => a.cancel());
    }
  }
  syncControl();
  window.addEventListener("ai-stack:motion", applyMotion);
  // Reserve all text space in HTML and defer raster allocation until near the footer.
  function activate() {
    // A long phone layout may span several screens. Let each heading
    // receive its first meteor when the reader actually reaches it.
    if (window.IntersectionObserver) {
      const observer = new IntersectionObserver(entries => {
        for (const entry of entries) {
          if (entry.target === field) {
            field.toggleAttribute("data-live", entry.isIntersecting);
            continue;
          }
          if (entry.target === haze) {
            hazeVisible = entry.isIntersecting;
            continue;
          }
          const branch = entry.target.closest(".tree-branch");
          if (entry.isIntersecting) visible.add(branch);
          else visible.delete(branch);
        }
      });
      observer.observe(field);
      observer.observe(haze);
      for (const item of branches) observer.observe(item.querySelector(".branch-main"));
    } else for (const item of branches) visible.add(item);
    layout();
    if (window.ResizeObserver) {
      const resize = new ResizeObserver(layoutSoon);
      resize.observe(field);
      for (const branch of branches) resize.observe(branch);
    } else window.addEventListener("resize", layoutSoon);
    motion?.watch(field, draw);
  }
  if (window.IntersectionObserver) {
    const observer = new IntersectionObserver(entries => {
      if (entries.some(entry => entry.isIntersecting)) {
        observer.disconnect();
        activate();
      }
    }, { rootMargin: "220px" });
    observer.observe(field);
  } else activate();
})();

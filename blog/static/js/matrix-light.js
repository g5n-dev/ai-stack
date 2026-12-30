/* An independent transparent layer. The data canvas and hit targets never move. */
(() => {
  "use strict";
  const tau = Math.PI * 2;
  // ~2.2 MiB of RGBA per frame (roughly 960 × 600). Apply this only to
  // translucent particles. The data, labels and hit areas stay independent.
  const lightPixels = 576000;
  const sprites = new Map();
  const amber = "255,177,69", teal = "55,237,226", ice = "151,225,255";
  const orchid = "236,112,247", coral = "255,109,124", violet = "164,104,255";
  const blue = "77,152,255", lilac = "153,134,255", gold = "255,225,153";

  // Stable samples keep the sky fixed through filter changes and make the
  // paused view reproducible across both pages. Reuse the same particles.
  function scatter(count) {
    let seed = 41867;
    const random = () => (seed = seed * 16807 % 2147483647) / 2147483647;
    return Array.from({ length: count }, () => ({
      u: random(), v: random(), z: random(), phase: random() * tau,
      spread: random() + random() + random() - 1.5,
    }));
  }
  let grains;

  function glow(rgb, grain = false) {
    const key = grain ? "dot" + rgb : rgb;
    if (sprites.has(key)) return sprites.get(key);
    const tile = document.createElement("canvas");
    const r = grain ? 12 : 64;
    tile.width = tile.height = 2 * r;
    const ctx = tile.getContext("2d");
    const ink = ctx.createRadialGradient(r, r, 0, r, r, r);
    if (grain) ink.addColorStop(0, "#ecffff");
    const stops = grain ? [[.13, 1], [.23, .92], [.35, .22], [.66, .06], [1, 0]]
      : [[0, 1], [.1, .84], [.28, .43], [.54, .16], [.8, .035], [1, 0]];
    for (const [stop, opacity] of stops) {
      ink.addColorStop(stop, `rgba(${rgb},${opacity})`);
    }
    ctx.fillStyle = ink;
    ctx.fillRect(0, 0, tile.width, tile.height);
    sprites.set(key, tile);
    return tile;
  }

  const grainInk = (rgb) => ({ color: `rgb(${rgb})`, light: glow(rgb, true) });

  // Draw a whole family of particle trails into one transparent sprite.
  // The small particles, glowing filaments and brighter leading rim can then
  // travel together. The same small set of textures serves all four views.
  function stream(palette, inner, shape) {
    const warm = shape === 0;
    const key = "arm" + shape + (inner ? "-rim" : "-orbit");
    if (sprites.has(key)) return sprites.get(key);
    const tile = document.createElement("canvas");
    const size = inner ? 200 : warm ? 400 : 224;
    tile.width = tile.height = size;
    const ctx = tile.getContext("2d");
    const r = size / 2;
    ctx.translate(r, r);
    ctx.globalCompositeOperation = "lighter";
    // Vary the inclination, spread and asymmetry of each plume. The
    // bright head remains clear, then breaks up into several fine strands.
    const bend = shape * 1.723 + (inner ? .5 : 0);
    const orbit = (angle, arm) => r * (.698 + .025 * arm +
      .071 * Math.sin(2 * angle + bend) + .035 * Math.cos(5 * angle - arm));
    const arms = inner ? 2 : shape === 3 ? 1 : 2;
    for (let arm = 0; arm < arms; arm++) {
      const head = arm * (2.18 + .29 * shape) + bend;
      const length = (inner ? 1.55 : 2.23) * (1 + .16 * shape - arm * .29);
      // Narrow coloured threads under a denser shower at the head.
      ctx.lineCap = "round";
      for (let i = 0; i < 30; i++) {
        const t = i / 30, angle = head - length * t;
        const next = angle - length / 30;
        const radius = orbit(angle, arm), end = orbit(next, arm);
        ctx.globalAlpha = (1 - t) ** 2 * (inner ? .68 : .42);
        ctx.strokeStyle = palette[i < 4 ? 1 : 0].color;
        ctx.lineWidth = (1 - t * .75) * (inner ? 2.5 : 1.5);
        ctx.beginPath();
        ctx.moveTo(Math.cos(angle) * radius, Math.sin(angle) * radius);
        ctx.lineTo(Math.cos(next) * end, Math.sin(next) * end);
        ctx.stroke();
      }
      const count = inner ? 115 : warm ? 530 : 235;
      for (let j = 0; j < count; j++) {
        const { u, v, z, spread } = grains[(shape * 277 + arm * 617 + j) % grains.length];
        const t = u ** 1.52;
        const angle = head - length * t + spread * (.067 + .12 * t);
        const plume = .06 * Math.sin(7 * t + j % 3 + arm) * t;
        const radius = orbit(angle, arm) + r * (plume + spread * (.052 + .245 * t + v * .115));
        const x = radius * Math.cos(angle), y = radius * Math.sin(angle);
        const ink = palette[z > .92 ? 1 : (t + spread * .32) > .51 ? 2 : v > .67 ? 3 : 0];
        ctx.globalAlpha = (.31 + .69 * z) * (1 - t * .55);
        const dot = 1.08 + z ** 3 * (inner ? 2.15 : 2.02);
        if (z > .94) ctx.drawImage(ink.light, x - 2 * dot, y - 2 * dot, dot * 4, dot * 4);
        else {
          ctx.fillStyle = ink.color;
          ctx.fillRect(x - dot / 2, y - dot / 2, dot, dot);
        }
      }
      const radius = orbit(head, arm);
      const width = inner ? 22 : 18;
      ctx.globalAlpha = .84;
      ctx.drawImage(palette[0].light, Math.cos(head) * radius - width / 2,
        Math.sin(head) * radius - width / 2, width, width);
    }
    sprites.set(key, tile);
    return tile;
  }

  // Diffuse knots of dust with empty space between them, each inclined
  // and drifting separately. There is no regularly sampled backdrop grid.
  function dust(palette, index) {
    const key = "dust" + index;
    if (sprites.has(key)) return sprites.get(key);
    const tile = document.createElement("canvas");
    tile.width = tile.height = 380;
    const ctx = tile.getContext("2d");
    ctx.globalCompositeOperation = "lighter";
    ctx.globalAlpha = .135;
    ctx.drawImage(palette[0].light, -85, -95, 560, 560);
    for (let j = 0; j < 690; j++) {
      const { u, v, z, spread } = grains[(j + index * 379) % grains.length];
      const a = (v - .5) * 2.66 + index - .5;
      const distance = (37 + (u - .5) * 133 + 44 * spread) * (.5 + v);
      const x = 190 + Math.cos(a) * distance + spread * 104;
      const y = 188 + Math.sin(2 * a) * (36 + spread * 52) + (u - .5) * 142;
      const ink = palette[j % palette.length];
      const size = 1.2 + 1.8 * z;
      ctx.globalAlpha = Math.max(0, 1 - Math.hypot(x - 190, y - 190) / 179) * (.25 + .64 * z);
      if (z > .96) ctx.drawImage(ink.light, x - 8, y - 8, 16, 16);
      else {
        ctx.fillStyle = ink.color;
        ctx.fillRect(x, y, size, size);
      }
    }
    sprites.set(key, tile);
    return tile;
  }

  const tints = [
    [amber, gold, coral, "255,146,58"],
    [teal, "189,255,248", blue, "68,255,153"],
    [violet, "226,203,255", orchid, "88,166,255"],
    ["74,173,255", ice, teal, "146,125,255"],
    [coral, "255,202,186", "185,112,255", "255,147,173"],
  ];
  // Each topic keeps its hue across the graph and trends workbenches.
  function tint(id) {
    let h = 17;
    for (const c of id) h = (h * 31 + c.codePointAt(0)) >>> 0;
    return 1 + ((h ^ (h >>> 11)) >>> 0) % (tints.length - 1);
  }

  // The light, mist and streaks of a topic share one palette index.
  let textures;
  function makeMist() {
    const size = 176;
    let seed = 741073;
    const random = () => (seed = seed * 16807 % 2147483647) / 2147483647;
    const grid = Float32Array.from({ length: 4096 }, random);
    const smooth = x => x * x * (3 - 2 * x);
    const at = (i, j) => grid[(i & 63) + ((j & 63) << 6)];
    function noise(x, y) {
      const i = Math.floor(x), j = Math.floor(y);
      const u = smooth(x - i), v = smooth(y - j);
      return (at(i, j) * (1 - u) + at(i + 1, j) * u) * (1 - v) +
        (at(i, j + 1) * (1 - u) + at(i + 1, j + 1) * u) * v;
    }
    // One density map for all hues. Fold and stretch the sampling
    // coordinates before adding dust and ridges at successively finer scales.
    const density = new Float32Array(size * size);
    for (let p = 0; p < density.length; p++) {
      const x = (p % size) / size * 2 - 1, y = Math.floor(p / size) / size * 2 - 1;
      const r = Math.hypot(x, y);
      if (r > 1) continue;
      const angle = 1.9 * r + .9 * noise(x * 3, y * 3);
      const u = (x * Math.cos(angle) + y * Math.sin(angle)) * 3.2;
      const v = (y * Math.cos(angle) - x * Math.sin(angle)) * 4;
      const fx = u + .87 * noise(v * 2, u), fy = v + .9 * noise(u * 2.6, v + 27);
      const gas = .45 * noise(fx, fy) + .3 * noise(2 * fx, 2.3 * fy) +
        .16 * noise(5 * fx, 5 * fy) + .09 * noise(14 * fx, 12 * fy);
      const edge = 1 / (1 + 1200 * (gas - .623) ** 2);
      const fade = smooth(Math.min(1, (1 - r) * 1.55)) * (.42 + .58 * Math.min(1, r * 3.8));
      density[p] = fade * (.09 + edge * .28 + Math.max(0, gas - .29) ** 1.8 * 3.65);
    }
    return tints.map(([primary, accent]) => {
      const rgb = primary.split(",").map(Number), high = accent.split(",").map(Number);
      const dark = rgb.map((c, i) => c * [.53, .42, .58][i]);
      const light = rgb.map((c, i) => Math.round(.79 * c + .21 * high[i]));
      const mist = document.createElement("canvas"), spray = document.createElement("canvas");
      mist.width = mist.height = size;
      const ctx = mist.getContext("2d");
      const img = ctx.createImageData(size, size);
      for (let p = 0; p < density.length; p++) {
        const d = Math.min(1, density[p]);
        for (let i = 0; i < 3; i++) img.data[p * 4 + i] = dark[i] + (light[i] - dark[i]) * d;
        img.data[p * 4 + 3] = 224 * d;
      }
      ctx.putImageData(img, 0, 0);
      // Uneven clusters of short arcs. Bake them once rather than
      // constructing hundreds of individual paths on each frame.
      spray.width = spray.height = 320;
      const pen = spray.getContext("2d");
      pen.translate(160, 160);
      pen.lineCap = "round";
      for (let j = 0; j < 12; j++) {
        const phase = 6.28 * random(), bend = .6 + .45 * random();
        const distance = 65 + 58 * random(), count = 8 + 32 * random();
        for (let f = 0; f < count; f++) {
          const n = random() + random() - 1;
          const a = phase + n * bend;
          const r = distance + Math.sin(a * 3 + phase) * 8 +
            n * (28 + random() * 16) + (random() + random() - 1) * 24;
          const len = (1.3 + random() ** 4 * 18) / r;
          pen.globalAlpha = (.13 + .76 * random() ** 2) * (1 - .55 * Math.abs(n));
          pen.strokeStyle = f % 5 ? "rgb(" + light + ")" : "#dcffff";
          pen.lineWidth = .6 + 1.45 * random() ** 3;
          pen.beginPath();
          pen.arc(0, 0, Math.min(151, r), a, a + len);
          pen.stroke();
        }
      }
      return { mist, spray };
    });
  }

  function atmosphere(lightLayer) {
    const archive = lightLayer.classList.contains("graph-particle-overlay");
    const layer = document.createElement("canvas");
    layer.className = "graph-nebula";
    layer.setAttribute("aria-hidden", "true");
    layer.style.cssText = "position:absolute;inset:0;width:100%;height:100%;pointer-events:none;z-index:2";
    layer.style.zIndex = archive ? "2" : "0";
    const g = layer.getContext("2d");
    if (!g) return null;
    let width, height, sample, elapsed = 0, time = 0, pending = false;
    const sheet = (tile, rx, ry, angle, alpha) => {
      g.save();
      g.rotate(angle);
      g.globalAlpha = Math.min(1, alpha);
      g.drawImage(tile, -rx, -ry, rx * 2, ry * 2);
      g.restore();
    };
    function draw(dt) {
      if (!textures || !sample) return;
      elapsed += dt;
      if (dt && elapsed < .075) return;
      time += elapsed;
      elapsed = 0;
      g.clearRect(0, 0, width, height);
      g.globalCompositeOperation = "lighter";
      const many = Math.min(1, 6 / sample.length);
      for (const p of sample) {
        const t = time, { x, y, seed: a, isCenter: core, base, ink } = p;
        const pulse = Math.sin(a + t * .38);
        const outer = base * (core ? (p.overview ? 4.9 : 2.94) : 2.36);
        const breathe = 1 + .075 * Math.sin(t * .47 + 1.3 * a);
        const u = textures[ink];
        p.light += (p.hot - p.light) * (1 - Math.exp(-3.6 * dt));
        const lit = (core ? .77 : .66) * (p.overview ? 1 : .73 * Math.sqrt(many)) + .32 * p.light;
        g.save();
        g.translate(x, y);
        g.rotate(.44 * Math.sin(a + t * .13));
        sheet(u.mist, outer * breathe, outer * (.62 + .13 * pulse), a + .052 * t, lit * (.72 + .08 * pulse));
        g.save();
        g.translate(.22 * outer * Math.sin(a * 2 + t * .19), .13 * outer * Math.cos(a - t * .26));
        sheet(u.mist, outer * .84, outer * .68 / breathe, -1.7 * a - .074 * t, lit * (.52 - .12 * pulse));
        g.restore();
        // Tilt the moving strands through the diffuse background.
        g.scale(1, .75 + .1 * pulse);
        sheet(u.spray, base * 1.94, base * 1.94, a + t * .21, lit * (1.13 + .12 * pulse));
        sheet(u.spray, base * 2.32, base * 2.32, -a - t * .15, lit * (.88 - .18 * pulse));
        g.restore();
      }
    }
    function clear() {
      layer.remove();
      elapsed = time = 0;
      sample = null;
    }
    return {
      draw,
      show(w, h, hubs, hover) {
        if (!hubs.length) return clear();
        if (!layer.parentElement) lightLayer.before(layer);
        if (width !== w || height !== h) {
          width = w; height = h;
          const ratio = Math.min(1.65, window.devicePixelRatio || 1, Math.sqrt(380000 / (w * h)));
          layer.width = Math.max(1, Math.round(w * ratio));
          layer.height = Math.max(1, Math.round(h * ratio));
          layer.style.height = h + "px";
          g.setTransform(ratio, 0, 0, ratio, 0, 0);
        }
        const extent = Math.min(w, h);
        sample = hubs.map((p, i) => {
          const overview = p.scene === "overview";
          return {
            id: p.id, x: p.x, y: p.y, isCenter: p.isCenter, seed: 1.97 + i * 2.39996,
            overview, ink: p.style, hot: +(p.hot || hover === p.id),
            base: Math.max(extent * (overview ? .1 : .045),
              Math.min(p.cellRadiusX * (overview ? 1.15 : .95), extent * (overview ? .24 : .18))),
            light: sample?.find(s => s.id === p.id)?.light || 0,
          };
        });
        // Let the evidence layer paint first, including on a cold phone.
        if (!textures && !pending) {
          pending = true;
          const build = () => {
            pending = false;
            if (!sample) return;
            textures ||= makeMist();
            draw(0);
          };
          if (window.requestIdleCallback) window.requestIdleCallback(build, { timeout: 380 });
          else window.requestAnimationFrame(build);
        }
      },
      clear,
    };
  }

  const layerStyles = new Map([
    ["language", 1], ["framework", 2], ["model", 0], ["application", 3], ["scenario", 4],
  ]);

  window.AIStackMatrixLight = (layer) => {
    const g = layer?.getContext("2d");
    const motion = window.AIStackMotion;
    if (!g || !motion) return null;
    const nebula = atmosphere(layer);
    let sky, sets, clouds;
    function prepare() {
      // An empty window or the list view needs no particle buffers.
      if (sets) return;
      grains ||= scatter(2048);
      sky = [teal, ice, blue, lilac, coral, orchid].map(grainInk);
      sets = tints.map((colors, i) => {
        const ink = colors.map(grainInk);
        return { ink, outer: stream(ink, false, i), inner: stream(ink, true, i) };
      });
      clouds = [1, 2, 3, 4].map(i => dust(sets[i].ink, i));
    }
    let width, height, points, routes, hovered, badges, stop;
    let time = 0, selectedAt = -1;
    const cursor = { x: 0, y: 0, force: 0 };
    let targetX = 0, targetY = 0, strength = 0;

    function follow(event) {
      if (!motion.enabled) return;
      const rect = layer.getBoundingClientRect();
      targetX = event.clientX - rect.left;
      targetY = event.clientY - rect.top;
      strength = targetX >= 0 && targetX <= width && targetY >= 0 && targetY <= height ? 1 : 0;
      if (cursor.force < .01) {
        cursor.x = targetX;
        cursor.y = targetY;
      }
    }
    function release(event) {
      if (event.type !== "pointerup" || event.pointerType !== "mouse") strength = 0;
    }

    // Most grains cover just one CSS pixel. Reserve scaled glow textures
    // for the bright foreground to keep the high-DPI canvas inexpensive.
    function dot(ink, x, y, r, alpha) {
      g.globalAlpha = Math.min(1, alpha);
      if (r > 3.15 && alpha > .31) g.drawImage(ink.light, x - r, y - r, r * 2, r * 2);
      else {
        g.fillStyle = ink.color;
        g.fillRect(x - r * .26, y - r * .26, r * .52, r * .52);
      }
    }

    // Moving specks sit at different depths. A pointer displaces only the
    // decorative dust, never a topic, a source or a real relationship.
    function skyField() {
      const count = Math.min(340, Math.round(width * height / 1400));
      const reach = Math.min(140, width * .23);
      const pressure = cursor.force;
      const px = (cursor.x - width / 2) * .024 * pressure;
      const py = (cursor.y - height / 2) * .024 * pressure;
      const size = Math.min(width, height);
      pool(width * .22 + px, height * .62 + py, size * .74, "12,94,135", .15);
      pool(width * .76 + px, height * .3 + py, size * .76, "33,57,154", .2);
      if (pressure > .01) pool(cursor.x, cursor.y, reach, teal, pressure * .065);
      for (let i = 0; i < count; i++) {
        const { u, v, z, phase } = grains[i];
        const speed = .16 + z * .24;
        let x = u * width + z * (px + 13 * Math.sin(time * speed + phase));
        let y = v * height + z * (py + 8 * Math.cos(time * speed + phase));
        const dx = x - cursor.x, dy = y - cursor.y;
        const push = pressure * Math.max(0, 1 - (dx * dx + dy * dy) / (reach * reach)) ** 3;
        x += (.55 * dx - .32 * dy) * push;
        y += (.55 * dy + .32 * dx) * push;
        const flicker = .7 + .3 * Math.sin(time * (1 + z) + phase);
        dot(sky[i % sky.length], x, y, 1.2 + z ** 3 * 2.6 + push, (.21 + z * .61 + push * .6) * flicker);
      }

      // Keep the clouds well away from a single horizon.
      for (let i = 0; i < clouds.length; i++) {
        const band = grains[i * 17 + 67];
        const a = band.phase + time * (.075 + .03 * band.v);
        const cx = width * ([.14, .72, .85, .32][i] + Math.cos(a) * .052);
        const cy = height * ([.6, .28, .7, .16][i] + Math.sin(a) * .11);
        const rx = size * (.2 + .21 * band.u);
        lane(clouds[i], cx + px, cy + py, rx, rx * (.48 + .35 * band.v),
          a * .4, band.phase - .23 * a, i === 3 ? .39 : .7);
      }
      g.globalCompositeOperation = "destination-out";
      const mask = glow(ice);
      g.globalAlpha = 1;
      for (const { x, y, cellRadiusX: rx, cellRadiusY: ry } of points) {
        g.drawImage(mask, x - rx * 2, y - ry * 2, rx * 4, ry * 4);
      }
      g.globalCompositeOperation = "lighter";
    }

    function lane(tile, x, y, rx, ry, angle, tilt, intensity) {
      g.save();
      g.globalAlpha = Math.min(1, intensity);
      g.translate(x, y);
      g.rotate(tilt);
      g.scale(rx, ry);
      g.rotate(angle);
      g.drawImage(tile, -1, -1, 2, 2);
      g.restore();
    }

    function halo(point, index) {
      const { x, y, cellRadiusX: rx, cellRadiusY: ry, isCenter, rank, heat, radius } = point;
      if (x + rx * 1.3 < 0 || x - rx * 1.3 > width || y + ry * 1.3 < 0 || y - ry * 1.3 > height) return;
      const lit = hovered === point.id;
      const seed = (rank || index + 1) * 2.39996;
      const pulse = Math.sin(seed + time * 1.69);
      const arrival = isCenter ? Math.max(0, 1 - (time - selectedAt) / .85) ** 2 : 0;
      const pressure = (isCenter || lit ? 1 : .73) + arrival * .2;
      const scale = 1.21 + arrival * .34;
      const rim = radius + 7 + heat.glow * 7 + (lit ? 2 : 0);
      const style = point.style;
      const { outer, inner } = sets[style];
      const color = tints[style][0];

      pool(x, y, rim * (2.23 + .25 * pulse), heat.rgb, (.23 + .11 * pulse) * pressure);
      // The wider lanes slip past one another at different angular speeds.
      // Inclination varies without translating the node or its hit target.
      const roll = Math.sin(seed * 3.4) * .47 + .19 * Math.sin(time * .34 + seed);
      const phase = time * (.26 + .055 * style);
      pool(x, y, rim * 3.55, color, pressure * .26);
      lane(outer, x, y, rx * scale * 1.1, ry * scale, seed + phase, roll, pressure * 1.2);
      lane(outer, x, y, rx * .99, ry * 1.35, seed + 1.05 - phase * .72, -.4 - roll, pressure * .67);
      lane(inner, x, y, rim * 1.38, rim * 1.19, seed + time * 1.26, -.38, pressure);
      if (isCenter || lit) {
        lane(inner, x, y, rim * 1.81, rim * 1.29, seed - time * .84, .52 + roll, .77);
        const step = (time * .42 + .18) % 1;
        g.strokeStyle = sets[style].ink[1].color;
        g.globalAlpha = .48 * (1 - step) ** 2;
        g.lineWidth = .85;
        g.beginPath();
        g.arc(x, y, rim + step * Math.min(32, ry * .45), phase, phase + tau * .38);
        g.stroke();
      }
    }

    function pool(x, y, r, rgb, alpha) {
      g.globalAlpha = alpha;
      g.drawImage(glow(rgb), x - r, y - r, r * 2, r * 2);
    }

    function spark(x, y, r, rgb, alpha) {
      pool(x, y, r * 7, rgb, alpha);
      g.globalAlpha = alpha;
      g.fillStyle = "#f3ffff";
      g.beginPath();
      g.arc(x, y, r, 0, tau);
      g.fill();
    }

    // Follow the exact cubic from the shared-event link, never a shortcut
    // between nodes. Alternate direction because overlap is symmetric.
    function link(route, index) {
      const { start: a, firstControl: b, secondControl: c, end: d, length, id } = route;
      const lit = id === hovered;
      const shade = route.style;
      const colors = sets[shade].ink;
      const phase = time / Math.max(1.8, length / 79) + .39 + index * .63;
      const u = phase % 1;
      const alpha = Math.min(1, u * 10, (1 - u) * 10) * (lit ? 1 : .83);
      const count = Math.min(lit ? 42 : 20, Math.ceil(length * .27));
      for (let j = 0; j < count; j++) {
        const grain = grains[(j + index * 127) % grains.length];
        const v = (grain.u + phase * (.34 + grain.z * .33)) % 1;
        const t = j % 2 ? v : 1 - v, s = 1 - t;
        const x = s ** 3 * a.x + 3 * s * s * t * b.x + 3 * s * t * t * c.x + t ** 3 * d.x;
        const y = s ** 3 * a.y + 3 * s * s * t * b.y + 3 * s * t * t * c.y + t ** 3 * d.y;
        const radius = Math.sin(t * Math.PI) * (grain.spread * 7 + 1.4);
        const turn = 11 * t + grain.phase + time;
        const ink = t < .26 ? sets[0].ink[1] : t > .7 ? colors[0] : colors[1];
        dot(ink, x + Math.sin(turn) * radius, y + Math.cos(turn) * radius,
          1.6 + grain.z * 1.35, (lit ? .76 : .41) * (.48 + .52 * grain.v));
      }
      for (let j = 0; j <= 10; j++) {
        const p = u - j * Math.min(.018, 1.8 / length);
        if (p < 0) break;
        const t = Math.floor(phase) % 2 ? 1 - p : p, s = 1 - t;
        const x = s ** 3 * a.x + 3 * s * s * t * b.x + 3 * s * t * t * c.x + t ** 3 * d.x;
        const y = s ** 3 * a.y + 3 * s * s * t * b.y + 3 * s * t * t * c.y + t ** 3 * d.y;
        const color = t < .28 ? amber : t < .65 ? ice : tints[shade][0];
        if (!j) spark(x, y, lit ? 2.15 : 1.6, color, alpha);
        else pool(x, y, 5.2 - j * .29, color, alpha * .76 * (1 - j / 11));
      }
    }

    function draw(dt) {
      nebula?.draw(dt);
      time += dt;
      const ease = 1 - Math.exp(-dt * 9);
      cursor.force += (strength - cursor.force) * ease;
      cursor.x += (targetX - cursor.x) * ease;
      cursor.y += (targetY - cursor.y) * ease;
      g.clearRect(0, 0, width, height);
      g.globalCompositeOperation = "lighter";
      skyField();
      routes.forEach(link);
      points.forEach(halo);
      for (const b of badges) g.clearRect(b.left - 1, b.top - 1, b.width + 2, b.height + 2);
    }

    function show(w, h, nodes, paths, hoverId, bounds) {
      if (!nodes.length) return clear();
      prepare();
      const dpr = Math.min(window.devicePixelRatio || 1, 2, Math.sqrt(lightPixels / (w * h)));
      const center = (items) => items?.find((point) => point.isCenter)?.id;
      if (stop && center(points) !== center(nodes)) selectedAt = motion.enabled ? time : -1;
      width = w;
      height = h;
      points = nodes.map(point => ({
        ...point,
        style: point.isCenter ? 0 : (point.scene === "overview" ? layerStyles.get(point.layer) : null)
          ?? tint(String(point.id)),
      }));
      nebula?.show(w, h, points, hoverId);
      const byTopic = new Map(points.map(node => [node.id, node.style]));
      routes = paths.map(path => ({ ...path, style: byTopic.get(path.id) || 1 }));
      hovered = hoverId;
      badges = bounds;
      if (layer.width !== Math.round(w * dpr) || layer.height !== Math.round(h * dpr)) {
        layer.width = Math.round(w * dpr);
        layer.height = Math.round(h * dpr);
      }
      layer.style.height = h + "px";
      g.setTransform(dpr, 0, 0, dpr, 0, 0);
      draw(0);
      if (!stop) {
        const host = layer.parentElement;
        const listeners = new AbortController();
        const options = { signal: listeners.signal, passive: true, capture: true };
        for (const event of ["pointermove", "pointerdown"]) host.addEventListener(event, follow, options);
        host.addEventListener("pointerleave", release, { signal: listeners.signal });
        host.addEventListener("pointercancel", release, options);
        host.addEventListener("pointerup", release, options);
        const unwatch = motion.watch(layer, draw);
        stop = () => { listeners.abort(); unwatch(); };
      }
    }

    function clear() {
      if (!stop) return;
      stop();
      stop = null;
      nebula?.clear();
      time = strength = cursor.force = 0;
      selectedAt = -1;
      g.clearRect(0, 0, width, height);
    }
    return { show, clear };
  };
})();

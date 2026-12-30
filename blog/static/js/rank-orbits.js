/* The medals share the same animation clock, pause setting and viewport
   observer as the star field. All scores and labels remain native HTML. */
document.getElementById("rank-movement")?.addEventListener("boardchange", function mountOrbits() {
  "use strict";
  // Scores and heat use these medals. Prices, the catalogue and annual
  // races can stay open indefinitely without allocating their canvases.
  if (this.dataset.cadence === "year") return;
  this.removeEventListener("boardchange", mountOrbits);
  const tau = Math.PI * 2;
  const motion = window.AIStackMotion;
  const colors = ["#ffbb45", "#85caff", "#ff8054"];

  function sprite(color) {
    const image = document.createElement("canvas");
    image.width = image.height = 64;
    const ctx = image.getContext("2d");
    const halo = ctx.createRadialGradient(32, 32, 0, 32, 32, 32);
    for (const [stop, value] of [[0, "#ffffff"], [.07, "#fffefa"], [.15, color], [.34, color + "6a"], [1, color + "00"]]) {
      halo.addColorStop(stop, value);
    }
    ctx.fillStyle = halo;
    ctx.fillRect(0, 0, 64, 64);
    return image;
  }
  // On short screens the podium can start below the fold. Prepare the
  // textures shortly before it scrolls into view. Reduced motion still
  // gets all three static medals immediately.
  const nearby = motion?.enabled && window.IntersectionObserver &&
    new IntersectionObserver(entries => {
      for (const { target, isIntersecting } of entries) {
        if (!isIntersecting) continue;
        nearby.unobserve(target);
        mountMedal(target);
      }
    }, { rootMargin: "160px 0px" });
  const lights = [];
  for (const canvas of document.querySelectorAll(".rank-orbit")) {
    if (nearby) nearby.observe(canvas);
    else mountMedal(canvas);
  }
  function mountMedal(canvas) {
    const ctx = canvas.getContext("2d");
    if (!ctx) return;
    const card = canvas.parentElement;
    const medal = card.querySelector(".rank-medal");
    const lane = Number(card.dataset.place);
    let seed = lane * 8319;
    function random() {
      seed = (1664525 * seed + 1013904223) >>> 0;
      return seed / 4294967296;
    }
    const dust = Array.from({ length: 132 }, () => ({
      phase: random() * tau, distance: .6 + random() * .82,
      tilt: random() * 2 - 1, speed: .31 + random() * .6, size: 2.4 + random() * 5.4,
    }));
    let w = 0, h = 0, x, y, radius, spread, seconds = lane * 2.5;
    let light, ink, cheer = 0;
    card.addEventListener("salute", () => { cheer = 1.55; });
    window.addEventListener("ai-stack:motion", () => { cheer = 0; });

    function glow(px, py, size, alpha = 1) {
      ctx.globalAlpha = alpha;
      ctx.drawImage(light, px - size / 2, py - size / 2, size, size);
    }
    function arc(cx, cy, rx, ry, a, start, extent, alpha, width) {
      ctx.beginPath();
      ctx.ellipse(cx, cy, rx, ry, a, start, start + extent);
      ctx.globalAlpha = alpha;
      ctx.lineWidth = width;
      ctx.strokeStyle = ink;
      ctx.stroke();
    }
    function draw() {
      if (!w || !h) return;
      ctx.clearRect(0, 0, w, h);
      ctx.globalCompositeOperation = "lighter";
      const t = seconds;
      const r = radius;
      const angle = .062 * Math.sin(t * .44 + lane) - .025;
      const scale = Math.min(1, w / 232);
      // A thin corona around the number and two illuminated satellite arcs.
      arc(x, y, r, r, 0, 0, tau, .64, .9);
      arc(x, y, r + 3, r + 3, 0, 0, tau, .22, .7);
      for (let i = 0; i < 2; i++) {
        const a = t * .95 + i * Math.PI;
        for (let j = 0; j < 8; j++) {
          arc(x, y, r + 3, r + 3, 0, a - (j + 1) * .16, .162, .81 - j * .094, 1.25);
        }
        glow(x + Math.cos(a) * (r + 3), y + Math.sin(a) * (r + 3), r * .88);
      }
      // Different inclinations give the two elliptical planes their own
      // foreground and background. The number itself is never overpainted.
      for (let j = 0; j < 2; j++) {
        const a = angle + (j ? .128 : -.128) * scale;
        const rx = spread * (j ? .83 : .98);
        const ry = r * (j ? .68 : .88);
        const cs = Math.cos(a), sn = Math.sin(a);
        const phase = t * (j ? -.73 : .93) + j * 3.8;
        for (let i = 0; i < 3; i++) {
          arc(x, y, rx + i * 1.6, ry + i * .9, a, 0, tau, .18 - i * .061, .7);
        }
        for (let i = j; i < dust.length * (.48 + .52 * scale); i += 2) {
          const s = dust[i];
          const phi = s.phase + t * s.speed * (j ? -1 : 1);
          const sx = rx * Math.cos(phi) * s.distance;
          const sy = ry * Math.sin(phi) + r * s.tilt * .48;
          const depth = .5 + .5 * Math.sin(phi);
          const alpha = (.24 + depth * .5) * (.7 + .3 * Math.sin(t * 2.5 + i));
          glow(x + sx * cs - sy * sn, y + sx * sn + sy * cs,
            s.size * (.38 + .55 * depth), alpha);
        }
        // Comet tails taper towards the back of each orbit.
        for (let i = 0; i <= 22; i++) {
          const k = i / 22;
          const phi = phase - k * (j ? -1 : 1) * 1.27;
          const depth = .55 + .45 * Math.sin(phi);
          const sx = rx * Math.cos(phi), sy = ry * Math.sin(phi);
          const px = x + sx * cs - sy * sn, py = y + sx * sn + sy * cs;
          const alpha = (.55 + .45 * depth) * (1 - k);
          arc(x, y, rx, ry, a, phi - (j ? 0 : .06), .062, alpha, .45 + alpha);
          if (i === 0) {
            const size = (17 + 13 * depth) * (.55 + scale * .45);
            glow(px, py, size);
            ctx.save();
            ctx.translate(px, py);
            ctx.rotate(a);
            ctx.scale(1.5, .1);
            glow(0, 0, size * 2.1, .88);
            ctx.restore();
          } else if (i % 2 === 0) glow(px, py, 15, alpha * .26);
        }
      }
      if (cheer) {
        const t = 1 - cheer / 1.55;
        for (let i = 0; i < 36; i++) {
          const a = i * 2.4, distance = r + (1 - (1 - t) ** 3) * (28 + (i * 13 % 49));
          const px = x + Math.cos(a) * distance;
          const py = y + Math.sin(a) * distance * .62 + 19 * t * t;
          glow(px, py, i % 4 ? 6 : 14, Math.sin(Math.PI * t) * .96);
        }
      }
      // A soft glint travels along the outer rim, away from the score text.
      const edgeX = (w - 10) * (.5 + .5 * Math.sin(t * .71 + lane)) + 5;
      ctx.save();
      ctx.translate(edgeX, 0);
      ctx.scale(2.6, .23);
      glow(0, 0, 32, .9);
      ctx.restore();
      ctx.globalAlpha = 1;
      ctx.globalCompositeOperation = "source-over";
    }
    function metal() {
      const rank = Number(medal.textContent) || lane;
      if (ink === colors[rank - 1]) return;
      ink = colors[rank - 1];
      light = lights[rank - 1] ||= sprite(ink);
      draw();
    }
    function layout() {
      w = canvas.clientWidth;
      h = canvas.clientHeight;
      if (!w || !h) return;
      const dpr = Math.min(window.devicePixelRatio || 1, 2);
      x = w / 2;
      radius = medal.offsetHeight / 2;
      y = medal.parentElement.offsetTop + radius;
      spread = Math.min(w * .39, 149);
      canvas.width = Math.round(w * dpr);
      canvas.height = Math.round(h * dpr);
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
      draw();
    }
    // Medal text changes can affect colour, never geometry. Read geometry
    // after layout only, avoiding three forced layouts during a board swap.
    metal();
    new MutationObserver(metal).observe(medal, { childList: true });
    if (window.ResizeObserver) new ResizeObserver(layout).observe(canvas);
    else {
      window.addEventListener("resize", layout);
      requestAnimationFrame(layout);
      document.getElementById("rank-movement")?.addEventListener("boardchange", () => requestAnimationFrame(layout));
    }
    motion?.watch(canvas, dt => {
      seconds += dt;
      cheer = Math.max(0, cheer - dt);
      draw();
    });
  }
  // Each trail joins two observations. No intermediate ranks are implied.
  // Bake the coloured dust and filament once; the shared 30 fps clock only
  // composites them and advances two sparks when their lane is in view.
  const movement = document.getElementById("rank-movement");
  if (!movement) return;
  const trails = [];
  const paintColors = { up: "#54f6d3", down: "#ff967d", new: "#cca3ff" };
  for (const canvas of movement.querySelectorAll(".rank-flight")) {
    const lane = canvas.parentElement, key = lane.dataset.move;
    const ctx = canvas.getContext("2d");
    if (!ctx) continue;
    const stars = document.createElement("canvas");
    const field = stars.getContext("2d");
    const color = paintColors[key], light = sprite(color);
    let width = 0, height = 0, phase = 0, burst = 0, hovered = false;
    const vertical = t => key === "down" ? .13 + .70 * t * t :
      key === "new" ? .81 - .69 * t ** 3 : .84 - .68 * t * t * (3 - 2 * t);
    function draw(dt = 0) {
      if (!width || !height) return;
      const elapsed = hovered ? dt * 1.65 : dt;
      phase = (phase + elapsed * .19) % 1;
      burst = Math.max(0, burst - dt);
      ctx.clearRect(0, 0, width, height);
      ctx.globalAlpha = 1;
      ctx.globalCompositeOperation = "source-over";
      ctx.drawImage(stars, 0, 0, width, height);
      ctx.globalCompositeOperation = "lighter";
      const size = Math.min(height * .7, 27);
      for (let i = 0; i < 2; i++) {
        const t = i ? (phase + .54) % 1 : burst > 0 ? 1 - burst / 1.28 : phase;
        const px = width * (.06 + .84 * t);
        const py = height * vertical(t);
        const gain = (i ? .4 : (burst || hovered) ? 1 : .82) * Math.min(1, t * 9, (1 - t) * 10);
        ctx.globalAlpha = gain;
        ctx.drawImage(light, px - size, py - size * .5, size * 2, size);
        const length = Math.min(.23, t);
        const tail = ctx.createLinearGradient(px - width * length, 0, px, 0);
        tail.addColorStop(0, color + "00");
        tail.addColorStop(.8, color);
        tail.addColorStop(1, "#ffffff");
        ctx.beginPath();
        for (let j = 0; j <= 6; j++) {
          const s = t - length * (1 - j / 6);
          ctx.lineTo(width * (.06 + .84 * s), height * vertical(s));
        }
        ctx.strokeStyle = tail;
        ctx.lineWidth = i ? .7 : 1.38;
        ctx.stroke();
      }
      const end = height * vertical(1), x = width * .9;
      ctx.globalAlpha = .68 + .25 * Math.sin(phase * tau * 2);
      ctx.drawImage(light, x - size * .75, end - size * .75, size * 1.5, size * 1.5);
      if (key === "new" || hovered || burst > 0) {
        ctx.drawImage(light, x - size, end - 2, 2 * size, 4);
        ctx.drawImage(light, x - 2, end - size * .58, 4, size * 1.16);
      }
      ctx.globalAlpha = 1;
    }
    function layout() {
      width = canvas.clientWidth;
      height = canvas.clientHeight;
      if (!width || !height) return;
      const ratio = Math.min(2, window.devicePixelRatio || 1);
      canvas.width = stars.width = Math.round(width * ratio);
      canvas.height = stars.height = Math.round(height * ratio);
      field.setTransform(ratio, 0, 0, ratio, 0, 0);
      ctx.setTransform(ratio, 0, 0, ratio, 0, 0);
      const mist = field.createLinearGradient(0, 0, width, 0);
      mist.addColorStop(0, color + "00");
      mist.addColorStop(.7, color + "8a");
      mist.addColorStop(1, color);
      field.globalCompositeOperation = "lighter";
      for (let line = -1; line <= 1; line++) {
        field.beginPath();
        for (let i = 0; i <= 48; i++) {
          const t = i / 48;
          const x = (.06 + t * .84) * width, y = vertical(t) * height;
          field.lineTo(x, y + line * Math.sin(t * 4.4) * 3);
        }
        field.lineWidth = line ? .55 : 1;
        field.strokeStyle = mist;
        field.globalAlpha = line ? .4 : .9;
        field.stroke();
      }
      let seed = key === "up" ? 9521 : key === "new" ? 2961 : 844;
      function random() {
        seed = (1664525 * seed + 1013904223) >>> 0;
        return seed / 4294967296;
      }
      for (let i = 0; i < 112; i++) {
        const t = random(), x = width * (.06 + t * .84);
        const y = height * (vertical(t) + (random() - .5) * random() * .7);
        const size = i % 12 ? 1.2 + 4.4 * random() : 18 + 22 * random();
        field.globalAlpha = i % 12 ? (.4 + random() * .49) * t : .24;
        field.drawImage(light, x - size / 2, y - size / 2, size, size);
      }
      draw();
    }
    function start() {
      if (!motion?.enabled) return;
      burst = 1.28;
      phase = .25;
    }
    lane.addEventListener("pointerenter", () => { hovered = true; start(); });
    lane.addEventListener("pointerleave", () => { hovered = false; });
    lane.addEventListener("focus", start);
    trails.push(start);
    if (window.ResizeObserver) new ResizeObserver(layout).observe(canvas);
    else {
      window.addEventListener("resize", layout);
      movement.addEventListener("boardchange", () => requestAnimationFrame(layout));
    }
    motion?.watch(canvas, draw);
  }
  movement.addEventListener("launch", () => trails.forEach(start => start()));
});

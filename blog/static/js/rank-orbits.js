/* The medals share the same animation clock, pause setting and viewport
   observer as the star field. All scores and labels remain native HTML. */
(() => {
  "use strict";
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
  const lights = colors.map(sprite);

  for (const canvas of document.querySelectorAll(".rank-orbit")) {
    const ctx = canvas.getContext("2d");
    if (!ctx) continue;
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
    let light, ink;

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
    function layout() {
      w = canvas.clientWidth;
      h = canvas.clientHeight;
      if (!w || !h) return;
      const dpr = Math.min(window.devicePixelRatio || 1, 2);
      const rank = Number(medal.textContent) || lane;
      ink = colors[rank - 1];
      light = lights[rank - 1];
      canvas.width = Math.round(w * dpr);
      canvas.height = Math.round(h * dpr);
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
      x = w / 2;
      y = medal.offsetTop + medal.offsetHeight / 2;
      radius = medal.offsetHeight / 2;
      spread = Math.min(w * .39, 149);
      draw();
    }
    if (window.ResizeObserver) new ResizeObserver(layout).observe(canvas);
    else window.addEventListener("resize", layout);
    new MutationObserver(layout).observe(medal, { childList: true });
    layout();
    motion?.watch(canvas, dt => { seconds += dt; draw(); });
  }
})();

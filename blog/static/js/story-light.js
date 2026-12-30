/* The canvas is the width of the measured value. It cannot move the
   endpoint or draw into the unmeasured part of the scale. */
(() => {
  "use strict";
  const motion = window.AIStackMotion;

  document.querySelectorAll(".story-bar-fill canvas").forEach((canvas, row) => {
    const ctx = canvas.getContext("2d");
    if (!ctx) return;
    const tone = getComputedStyle(canvas).color;
    let width = 0, height = 0, phase = 1.7 + row * 3.8;

    // One trail texture per row. Tint it from the printed number, including
    // the warmer second reading, and leave the leading edge narrow and bright.
    const sprite = document.createElement("canvas");
    sprite.width = 144;
    sprite.height = 14;
    const ink = sprite.getContext("2d");
    if (!ink) return;
    const beam = ink.createLinearGradient(0, 0, 144, 0);
    beam.addColorStop(0, "transparent");
    beam.addColorStop(.78, tone);
    beam.addColorStop(.97, "#f5ffff");
    beam.addColorStop(1, "transparent");
    ink.fillStyle = beam;
    ink.beginPath();
    ink.moveTo(0, 7);
    ink.lineTo(138, 4);
    ink.lineTo(144, 7);
    ink.lineTo(138, 10);
    ink.fill();

    // Rasterise the light once. The much smaller moving points remain
    // separate from the softer, slower moving cloud behind each stream.
    const cloud = document.createElement("canvas");
    cloud.width = cloud.height = 64;
    const fog = cloud.getContext("2d");
    if (!fog) return;
    const glow = fog.createRadialGradient(32, 32, 0, 32, 32, 32);
    glow.addColorStop(0, tone);
    glow.addColorStop(1, "transparent");
    fog.fillStyle = glow;
    fog.fillRect(0, 0, 64, 64);

    let seed = 127 + row * 211;
    function random() {
      seed = Math.imul(seed, 1664525) + 1013904223 >>> 0;
      return seed / 4294967296;
    }
    const dust = Array.from({length: 360}, () => ({
      at: random(), side: (random() - random()) * 14,
      orbit: random() * Math.PI * 2, drift: .024 + random() * .07,
      size: .64 + random() ** 3 * 1.3
    }));

    function wave(x, strand) {
      const arc = Math.sin(Math.PI * x);
      return arc * (4.8 * Math.sin(x * 6 + phase + strand * 2.4)
        + 2.1 * Math.cos(x * 13 - phase * .81 + strand));
    }

    function draw(dt) {
      if (width < 2 || !height) return;
      phase += dt;
      const mid = height / 2;
      ctx.clearRect(0, 0, width, height);
      ctx.globalCompositeOperation = "lighter";
      ctx.strokeStyle = ctx.fillStyle = tone;
      for (let lane = 0; lane < 3; lane++) {
        const center = .22 + lane * .26 + .095 * Math.sin(phase * .58 + lane * 2);
        const radius = width * (.22 + .1 * Math.sin(phase * .82 + lane));
        ctx.globalAlpha = .14;
        ctx.drawImage(cloud, center * width - radius, mid + wave(center, lane) - 12,
          radius * 2, 24);
        ctx.beginPath();
        for (let i = 0; i <= 40; i++) {
          const x = i / 40;
          ctx.lineTo(x * width, mid + wave(x, lane));
        }
        ctx.lineWidth = 5.5;
        ctx.globalAlpha = .033;
        ctx.stroke();
        ctx.lineWidth = .7;
        ctx.globalAlpha = .18;
        ctx.stroke();

        const t = (phase * (.18 + lane * .054) + lane * .34) % 1;
        const y = mid + wave(t, lane);
        const tail = Math.min(69, width * .19);
        ctx.save();
        ctx.translate(t * width, y);
        ctx.rotate(Math.atan2(wave(t, lane) - wave(t - .06, lane), width * .06));
        ctx.globalAlpha = Math.min(.95, t * 9, (1 - t) * 10);
        ctx.drawImage(sprite, -tail, -2.2, tail, 4.4);
        ctx.fillStyle = "#eaffff";
        ctx.fillRect(-1.3, -.9, 2, 1.8);
        ctx.restore();
      }

      const count = Math.min(dust.length, Math.ceil(width * .94));
      for (let i = 0; i < count; i++) {
        const p = dust[i];
        const x = (p.at + phase * p.drift) % 1;
        const y = mid + wave(x, i % 3) + p.side + 1.2 * Math.sin(phase + p.orbit);
        ctx.globalAlpha = (.58 + .32 * Math.sin(phase * 2 + p.orbit)) * Math.min(1, 8 * x);
        if (p.size > 1.7) ctx.drawImage(cloud, x * width - 2.5, y - 2.5, 7, 7);
        ctx.fillRect(x * width, y, p.size, p.size);
      }
    }

    function resize() {
      const rect = canvas.getBoundingClientRect();
      width = rect.width;
      height = rect.height;
      if (!width || !height) return;
      const dpr = Math.min(window.devicePixelRatio || 1, 2);
      canvas.width = Math.ceil(width * dpr);
      canvas.height = Math.ceil(height * dpr);
      ctx.setTransform(canvas.width / width, 0, 0, canvas.height / height, 0, 0);
      draw(0);
    }
    if (window.ResizeObserver) new ResizeObserver(resize).observe(canvas);
    else {
      resize();
      window.addEventListener("resize", resize);
    }
    motion?.watch(canvas, draw);
  });
})();

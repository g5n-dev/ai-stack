/* Procedural depth field. The canvas is decorative and independent of every data scale. */
(() => {
  const canvas = document.querySelector("[data-particles]");
  if (!canvas) return;
  const g = canvas.getContext("2d", { alpha: true });
  if (!g) return;
  const motion = window.AIStackMotion;
  const hero = canvas.parentElement;
  const focus = { x: .68, y: .5, strength: 0 };
  const target = { ...focus };
  let time = 0, width = 0, height = 0;
  let stars, sprites, thread;
  const tau = Math.PI * 2;

  function sprite(rgb) {
    const c = document.createElement("canvas");
    c.width = c.height = 48;
    const ctx = c.getContext("2d");
    const grad = ctx.createRadialGradient(24, 24, 0, 24, 24, 24);
    [[0, 1], [0.14, 0.98], [0.24, 0.29], [0.55, 0.075], [1, 0]].forEach(([pos, alpha]) => {
      grad.addColorStop(pos, `rgba(${rgb},${alpha})`);
    });
    ctx.fillStyle = grad;
    ctx.fillRect(0, 0, 48, 48);
    return c;
  }
  function resize() {
    const dpr = Math.min(window.devicePixelRatio || 1, 2);
    width = canvas.clientWidth;
    height = canvas.clientHeight;
    canvas.width = Math.round(width * dpr);
    canvas.height = Math.round(height * dpr);
    g.setTransform(dpr, 0, 0, dpr, 0, 0);
    let seed = 9343;
    const random = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
    stars = Array.from({ length: Math.round(width * height / 215) }, () => [
      random(), random(), random(), random(), random(),
    ]);
    sprites = ["80,244,212", "89,204,255", "147,140,255", "213,255,249"].map(sprite);
    thread = g.createLinearGradient(width * .24, 0, width, 0);
    thread.addColorStop(0, "#4feede00");
    thread.addColorStop(.35, "#49f5d9");
    thread.addColorStop(.62, "#78f5ff");
    thread.addColorStop(1, "#968aff");
    draw();
  }

  function draw() {
    if (!width || !height) return;
    g.clearRect(0, 0, width, height);
    g.globalCompositeOperation = "lighter";
    const mobile = width < 680;
    const start = mobile ? 0.16 : 0.19;
    const w = width * (1 - start);
    const t = time * 1.34;
    const ox = width * start;
    const at = (focus.x - start) / (1 - start);
    const lens = (u) => {
      const distance = (u - at) * 7;
      return focus.strength / (1 + distance * distance);
    };
    const offset = (u, v) => ox + (u + Math.sin(u * 8 + v * 3 + t * .7) * .027) * w;
    const position = (u, v) => {
      const a = Math.sin(t * 0.64 + u * 8.6 + v * 1.6);
      const b = Math.cos(u * 12.2 - v * 2.2 - t * 0.56);
      const c = Math.sin(u * 4.6 + v * 3.6 + t * 0.42);
      const wave = .51 + a * .18 + b * .14 + c * .072 + v * .19;
      return height * (wave + (focus.y - wave) * lens(u) * .56);
    };
    for (const [u, v, l, k, z] of stars) {
      const r = (1 + k * k * 6) * (mobile ? 0.82 : 1);
      const x = u * width + Math.sin(t * .42 + z * tau) * (1 + k * 6) + (focus.x - .5) * focus.strength * k * 20;
      const y = v * height + Math.cos(u * 32 + t * 0.87) * 4 + (focus.y - .5) * focus.strength * k * 12;
      g.globalAlpha = (0.32 + 0.2 * Math.cos(l * tau + t)) * (u < start ? 0.34 : 1);
      g.drawImage(sprites[z > 0.6 ? 1 : 3], x - r, y - r, r * 2, r * 2);
    }
    const cols = Math.min(315, Math.round(w / (mobile ? 3.9 : 4.4)));
    const bands = mobile ? 24 : 35;
    for (let row = 0; row < bands; row++) {
      const v = 2 * row / (bands - 1) - 1;
      const sheen = Math.pow(Math.cos(v * 4.5 + 0.6), 6);
      for (let col = 0; col < cols; col++) {
        const u = (col + (row % 2) * 0.5) / cols;
        const x = offset(u, v);
        const y = position(u, v);
        const noise = Math.sin(u * 84 + v * 77 - t * 2);
        const a = (u - start * 0.4) * 3;
        const brightness = Math.max(0, Math.min(1, a)) * (0.62 + 0.38 * Math.cos(v * 2.45));
        const r = (2.35 + sheen * 1.65 + noise * 0.55 + .53 * lens(u)) * (mobile ? 0.82 : 1);
        g.globalAlpha = Math.min(1, brightness * (0.4 + 0.54 * sheen + .16 * lens(u)));
        const color = u + v * 0.11 + noise * 0.07;
        const sprite = color > 0.79 ? 2 : color > 0.59 ? 1 : 0;
        g.drawImage(sprites[sprite], x - r, y - r, r * 2, r * 2);
      }
    }
    // The filaments and their travelling highlights use the same surface as
    // the dots, so they remain attached when a pointer bends the wave.
    g.lineCap = "round";
    for (const [i, v] of [-.82, -.14, .56].entries()) {
      const lead = (time * (.13 + .022 * i) + .44 + i * .277) % 1.15;
      g.strokeStyle = thread;
      g.lineWidth = .65;
      g.globalAlpha = .36;
      g.beginPath();
      for (let j = 0; j <= 144; j++) {
        const u = j / 144;
        g.lineTo(offset(u, v), position(u, v));
      }
      g.stroke();
      if (lead < .08 || lead > 1.05) continue;
      const alpha = Math.min(1, (lead - .08) * 5);
      const headX = offset(lead, v), headY = position(lead, v);
      const size = mobile ? 11 : 18;
      const color = lead > .8 ? 2 : lead > .6 ? 1 : 0;
      for (let j = 0; j < 28; j++) {
        const u = lead - j * .0032;
        const r = size * (.26 - .005 * j);
        g.globalAlpha = alpha * .68 * (1 - j / 28);
        g.drawImage(sprites[color], offset(u, v) - r, position(u, v) - r, 2 * r, 2 * r);
      }
      g.globalAlpha = alpha * .78;
      g.drawImage(sprites[color], headX - size, headY - size, size * 2, size * 2);
      g.drawImage(sprites[3], headX - size, headY - 5, size * 2, 10);
    }
    // Larger pinpoints drift along separate trajectories at a shallower depth.
    for (let i = 0; i < stars.length; i += 3) {
      const [s, v, z, l, h] = stars[i];
      const u = (s + t * (0.009 + 0.012 * l)) % 1;
      const x = ox + u * w;
      const y = position(u, v * 2 - 1) + (z - 0.5) * height * 0.48;
      const r = 2 + 5 * h * h + (i % 33 ? 0 : 5);
      g.globalAlpha = Math.min(1, u * 2) * (0.5 + 0.42 * Math.cos(t + i * 14));
      g.drawImage(sprites[i % 4], x - r, y - r, r * 2, r * 2);
    }
    g.globalAlpha = 1;
  }

  function follow(event) {
    if (!motion?.enabled || event.target.closest("button, a")) return relax();
    const rect = canvas.getBoundingClientRect();
    target.x = (event.clientX - rect.left) / rect.width;
    target.y = (event.clientY - rect.top) / rect.height;
    target.strength = 1;
  }
  function relax() { target.strength = 0; }
  hero.addEventListener("pointermove", follow, { passive: true });
  hero.addEventListener("pointerdown", follow, { passive: true });
  hero.addEventListener("pointerleave", relax);
  hero.addEventListener("pointercancel", relax);
  hero.addEventListener("pointerup", (event) => { if (event.pointerType === "touch") relax(); });
  if (window.ResizeObserver) new ResizeObserver(resize).observe(canvas);
  else window.addEventListener("resize", resize);
  resize();
  motion?.watch(canvas, (dt) => {
    time += dt;
    for (const key of ["x", "y", "strength"]) {
      focus[key] += (target[key] - focus[key]) * (1 - Math.exp(-dt * 10));
    }
    draw();
  });
})();

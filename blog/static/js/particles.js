/* Procedural depth field. The canvas is decorative and independent of every data scale. */
(() => {
  const canvas = document.querySelector("[data-particles]");
  if (!canvas) return;
  const g = canvas.getContext("2d", { alpha: true });
  if (!g) return;
  const motion = window.AIStackMotion;
  const hero = canvas.parentElement;
  const centered = canvas.dataset.particles === "center";
  const focus = { x: .68, y: .5, strength: 0 };
  const target = { ...focus };
  let time = 0, width = 0, height = 0;
  let stars, wisps, pixelRatio;
  const tau = Math.PI * 2;
  const lanes = [-.76, -.12, .56];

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
  const sprites = ["80,244,212", "99,201,255", "186,142,255", "213,255,249", "255,191,119"].map(sprite);

  function resize() {
    const next = window.devicePixelRatio || 1;
    if (width === canvas.clientWidth && height === canvas.clientHeight && pixelRatio === next) return;
    pixelRatio = next;
    width = canvas.clientWidth;
    height = canvas.clientHeight;
    if (!width || !height) return;
    const dpr = Math.min(next, 2, Math.sqrt(570000 / (width * height)));
    canvas.width = Math.round(width * dpr);
    canvas.height = Math.round(height * dpr);
    g.setTransform(canvas.width / width, 0, 0, canvas.height / height, 0, 0);
    let seed = 9343;
    const random = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
    stars = Array.from({ length: Math.min(1140, Math.round(width * height / 317)) }, () => [
      random(), random(), random(), random(), random(),
    ]);
    // Sample uneven ribbons once. Their wide edges, close cores and depth
    // stay coherent as they drift, even when rendering at low frame rates.
    wisps = Array.from({length: Math.min(4550, Math.round(width * 3.45))}, (_, i) => {
      const u = random(), lane = i % lanes.length, near = random();
      const drift = (random() + random() - 1) * (.035 + near ** 3 * .81);
      const angle = random() * tau;
      const spread = (random() - .5) * near ** 3 * Math.min(85, height * .44);
      const radius = 1.4 + random() ** 2 * 3.55 + (random() > .982 ? 4.3 : 0);
      const shade = u + lanes[lane] * .13 + random() * .22;
      const tint = random() < .085 ? 4 : shade > .85 ? 2 : shade > .57 ? 1 : 0;
      return [u, lanes[lane] + drift, spread, angle, radius, tint, 1 - .56 * near];
    });
    draw();
  }

  function draw() {
    if (!width || !height) return;
    g.clearRect(0, 0, width, height);
    g.globalCompositeOperation = "lighter";
    const mobile = width < 680;
    const start = centered ? 0 : mobile ? 0.16 : 0.19;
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
    for (const [s, v, spread, phase, radius, tint, density] of wisps) {
      const u = (s + t * (.008 + density * .017)) % 1;
      const pulse = Math.sin(phase + t + u * 18);
      const x = offset(u, v) + spread * .41 + pulse * 2;
      const y = position(u, v) + spread + pulse * (4 - density * 3.4);
      const r = (radius + .63 * lens(u)) * (mobile ? .84 : 1);
      const fade = Math.min(1, u * 3.7, (1 - u) * 10);
      g.globalAlpha = Math.min(1, fade * density * (.75 + .21 * pulse + .24 * lens(u)));
      g.drawImage(sprites[tint], x - r, y - r, r * 2, r * 2);
    }
    // Draw a soft colour wash on the same path as each travelling highlight.
    for (const [i, v] of lanes.entries()) {
      const lead = (time * (.13 + .022 * i) + .44 + i * .277) % 1.15;
      for (let j = 1; j < 54; j++) {
        const u = j / 54;
        const r = (33 + 15 * Math.sin(u * 19 + i + t)) * (mobile ? .7 : 1);
        g.globalAlpha = .086 * Math.min(1, u * 3, (1 - u) * 7);
        g.drawImage(sprites[i], offset(u, v) - r, position(u, v) - r * .53, 2 * r, 1.06 * r);
      }
      if (lead < .08 || lead > 1.05) continue;
      const alpha = Math.min(1, (lead - .08) * 5);
      const headX = offset(lead, v), headY = position(lead, v);
      const size = mobile ? 11 : 18;
      const color = i === 0 ? 4 : i === 1 ? 0 : 2;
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
  function start() {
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
  }
  // Let the heading and the server-rendered articles paint first.
  if (window.requestIdleCallback) window.requestIdleCallback(start, { timeout: 300 });
  else window.requestAnimationFrame(start);
})();

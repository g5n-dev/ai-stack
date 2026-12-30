/* A travelling solar system for the home and trend banners. The motion is decorative. */
(() => {
  "use strict";
  const tau = 2 * Math.PI;
  const paths = [
    { x: .178, y: .268, phase: -1.14, period: 6.73, size: .61, tint: 0 },
    { x: .097, y: .26, phase: 2.09, period: 4.83, size: .391, tint: 4 },
    { x: .126, y: .232, phase: 4.85, period: 4.19, size: .37, tint: 2 },
    { x: .016, y: .219, phase: 2.67, period: 3.19, size: .245, tint: 1 },
  ];

  // The angular speed of a sight line along an eccentric orbit peaks at
  // closest approach. Precess the orbital plane continuously so even a
  // long trail straddling the right/left seam has a single camera pose.
  const crossing = 13;
  const trailTime = crossing * 1.34;
  // Distribute close flybys two or three passes apart. A random starting
  // view selects the first interval, never a jump on the opening pass.
  const cadence = (3 - Math.sqrt(5)) / 2;
  function projection(left, middle, span, rise, view = .25, overhang = 0) {
    const direction = view < .5 ? -1 : 1;
    const azimuth = (view % .5) * 4 - 1;
    const offset = (1 - view) * .6;
    return function project(t, track) {
      const lap = .45 + t / crossing;
      const angle = lap * Math.PI * Math.SQRT2 * .59 - .63 + azimuth;
      const drift = lap * Math.sqrt(3) + .78 * azimuth;
      const anomaly = tau * (lap - .5 - .068 * Math.sin(drift + .2));
      const e = .833 + .025 * Math.cos(angle);
      const side = Math.sin(anomaly), forward = 1 - e * Math.cos(anomaly);
      const distance = Math.sqrt(forward * forward + e * e * side * side);
      const near = (1 - e) / distance;
      const turn = Math.atan2(e * side, forward);
      const flight = lap + .58 * turn / tau + .018 * Math.sin(angle);
      const bank = direction * Math.sin(lap * Math.PI + .45 * Math.cos(drift));
      const arc = -.12 * Math.sin(angle) + .047 * Math.cos(drift + .99);
      const pass = Math.floor(lap) * cadence + offset;
      const close = Math.floor(pass + cadence) > Math.floor(pass);
      // The extra camera motion is exactly zero at both edges. This also
      // holds for the negative sample times used to draw the initial wake.
      const f = close ? Math.max(0, (near - .31) / .69) : 0;
      const leap = f * f * (3 - 2 * f);
      const sweep = arc * (1 - near) ** 2 + bank * side / distance * (.17 + .15 * near)
        * (1 - .38 * leap) + overhang * .21 * leap;

      // Orbit the camera around the direction of travel. A side view shows
      // the helix in profile. Looking down the axis brings the sun close
      // to the lens and fans the planets out around it.
      const profile = .5 + .5 * Math.cos((lap - .56) * tau * cadence + azimuth);
      const face = profile + (1 - profile) * leap;
      const rush = face * near * near;
      let dx = 0, dy = 0, z = 0;
      if (track) {
        const theta = track.phase + tau * t / track.period + azimuth + turn * (.56 + .67 * face);
        const inclination = .43 + .74 * face + .19 * Math.sin(drift + track.phase);
        const roll = .43 * bank * near + .16 * Math.cos(angle + track.phase);
        const a = -Math.cos(theta) * Math.sin(inclination);
        const b = Math.sin(theta);
        z = Math.cos(theta) * Math.cos(inclination);
        // Project the two in-plane basis vectors before wrapping the screen
        // coordinate. Keep the light vector in this unwrapped camera space.
        const depth = 1 / (1 - .126 * z * near);
        dx = (a * Math.cos(roll) - b * Math.sin(roll)) * track.x * depth * (.89 + .38 * near + .38 * rush);
        dy = (a * Math.sin(roll) + b * Math.cos(roll)) * track.y * depth *
          (.64 + .41 * near + .53 * rush) * (.97 - 5.4 * sweep * sweep);
        // Compress only the outer edge of the orbit under a steep bank.
        const room = .46 - sweep * Math.sign(dy) - track.size * (.05 + .155 * near);
        dy /= (1 + (dy / room) ** 6) ** (1 / 6);
      }
      const scale = .276 + 1.1 * near + (track ? .38 * rush :
        2 * rush * rush + (.93 + 1.12 * overhang) * leap);
      const u = flight + dx - Math.floor(flight + dx);
      return {
        x: left + span * u,
        y: middle + rise * (sweep + dy),
        edge: Math.min(u, 1 - u),
        dx: dx * span, dy: dy * rise, z, scale, near, flight, bank, rush, leap,
      };
    };
  }

  if (typeof AI_STACK_BROWSER === "undefined" && typeof module === "object" && module.exports) {
    module.exports = { paths, crossing, projection };
    return;
  }

  const canvas = document.querySelector("[data-particles]");
  if (!canvas) return;
  const g = canvas.getContext("2d", { alpha: true });
  if (!g) return;
  const hero = canvas.parentElement;
  const status = hero.querySelector(".trend-hero__status");
  const copy = hero.querySelector(".trend-hero__copy, .pulse-hero__copy");
  const motion = window.AIStackMotion;
  const focus = { x: .5, y: .5, strength: 0 };
  const target = { ...focus };
  const narrow = window.matchMedia("(max-width: 760px)");
  const view = Math.random();
  let time = 0, width = 0, height = 0, extra = 0, pixelRatio;
  let left, middle, span, rise, radius, project, sky, stars, dust, worlds;

  function surface(w, h = w) {
    const c = document.createElement("canvas");
    c.width = w;
    c.height = h;
    return c.getContext("2d");
  }
  function generator(seed) {
    return () => (seed = (seed * 16807) % 2147483647) / 2147483647;
  }
  const field = Float32Array.from({ length: 256 * 256 }, generator(917));
  const mix = (a, b, f) => a + (b - a) * f;
  const clamp = n => Math.min(1, Math.max(0, n));
  const fade = n => n * n * (3 - 2 * n);
  function noise(x, y) {
    const i = Math.floor(x), j = Math.floor(y);
    const a = fade(x - i), b = fade(y - j);
    const u = i & 255, v = (i + 1) & 255, s = (j & 255) * 256, t = ((j + 1) & 255) * 256;
    return mix(mix(field[s + u], field[s + v], a), mix(field[t + u], field[t + v], a), b);
  }
  function clouds(x, y) {
    return noise(x, y) * .49 + noise(x * 2, y * 2) * .27 +
      noise(x * 4, y * 4) * .15 + noise(x * 8, y * 8) * .09;
  }

  // A cached, domain-warped nebula. Drift this layer more slowly than the dust.
  function nebula() {
    const w = Math.min(960, Math.ceil(width * .8)), h = Math.min(180, height);
    const ctx = surface(w, h), img = ctx.createImageData(w, h);
    for (let y = 0, p = 0; y < h; y++) {
      for (let x = 0; x < w; x++, p += 4) {
        const u = (x / w * width - left) / span - .5;
        const v = (y / h * height - middle) / rise;
        const band = v + .29 * Math.sin(u * 6.7) + .07 * Math.sin(u * 17);
        const a = 8 * u + 71, b = v * 2.3 + 32;
        const twist = clouds(a, b) - .5;
        const n = clouds(a * 2 + 4 * twist, b * 2 + 6 * twist);
        const plume = band + twist * .9 + (n - .5) * .48;
        const gas = clamp((n + twist * .25 - .23) * 1.55) ** 2;
        const light = gas * Math.exp(-plume * plume * 8) * clamp((.79 - Math.abs(u)) * 4);
        const violet = fade(clamp(.45 + u * 1.55 + twist));
        img.data[p] = 28 + violet * 104;
        img.data[p + 1] = 202 - 115 * violet;
        img.data[p + 2] = 220 + 35 * violet;
        img.data[p + 3] = light * 164;
      }
    }
    ctx.putImageData(img, 0, 0);
    return ctx.canvas;
  }

  function sprite(rgb) {
    const c = surface(64);
    const grad = c.createRadialGradient(32, 32, 0, 32, 32, 32);
    for (const [stop, opacity] of [[0, 1], [.09, .92], [.2, .31], [.45, .092], [1, 0]]) {
      grad.addColorStop(stop, 'rgba(' + rgb + ',' + opacity + ')');
    }
    c.fillStyle = grad;
    c.fillRect(0, 0, 64, 64);
    return c.canvas;
  }
  const colors = ["80,244,212", "110,202,255", "182,144,255", "224,255,250", "255,175,98"];
  const sprites = colors.map(sprite);
  function glow(x, y, size, color, alpha, halfHeight = size) {
    g.globalAlpha = clamp(alpha);
    g.drawImage(sprites[color], x - size, y - halfHeight, 2 * size, 2 * halfHeight);
  }
  function flare(x, y, r, tint, alpha) {
    glow(x, y, r * 2.1, tint, alpha * .66);
    glow(x, y, r * 2.5, tint, alpha, r * .16);
    glow(x, y, r * .12, 3, alpha * .75, r);
    glow(x, y, r * .6, 3, alpha);
  }

  // Wrap a longitude map seamlessly. Cloud bands and eddies travel with the
  // surface. Lighting uses the direction to the sun before horizontal wrap.
  function globe(size, palette, tilt, period, seed, { rings = false, emissive = false } = {}) {
    const ctx = surface(size), image = ctx.createImageData(size, size);
    const map = new Float32Array(256 * size);
    for (let j = 0; j < size; j++) {
      const lat = j / size;
      for (let i = 0; i < 256; i++) {
        const angle = i / 256 * tau;
        const u = 13 + seed + 3 * Math.cos(angle);
        const v = 29 + 7 * lat + 3 * Math.sin(angle);
        const warp = clouds(u, v) - .5;
        const y = lat + warp * .082;
        const gas = clouds(u * 1.7 + warp, v + y * 18);
        if (emissive) {
          const x = 8 * u + 5 * gas, y = 9 * v + 7 * warp;
          const plasma = clouds(x, y);
          const filaments = 1 - Math.abs(noise(2 * x, 2 * y + 9 * plasma) * 2 - 1);
          const cells = noise(x * 7, y * 7);
          map[j * 256 + i] = clamp(.45 + (gas - .5) * .85 + warp * 1.32 +
            (plasma - .5) * 1.52 + (cells - .5) * .34 + (filaments - .58) * .37);
          continue;
        }
        const belts = .5 + .22 * Math.cos(y * 47) + .11 * Math.sin(y * 113);
        map[j * 256 + i] = clamp(rings
          ? belts + (gas - .5) * 1.12 + warp * .47 + .05 * Math.sin(y * 221)
          : .47 + (gas - .5) * 1.67 + warp * 1.25 + .12 * Math.sin(y * 45));
      }
    }
    const normals = [];
    const [dark, light, edge] = palette;
    for (let j = 0; j < size; j++) {
      for (let i = 0; i < size; i++) {
        const x = (2 * i + 1) / size - 1, y = (2 * j + 1) / size - 1;
        const d = Math.hypot(x, y);
        if (d >= 1) continue;
        const z = Math.sqrt(1 - d * d);
        const lon = Math.atan2(x, z) / tau * 256 + 256;
        const row = Math.floor((.5 + Math.asin(y) / Math.PI) * size) * 256;
        const tx = x * Math.cos(tilt) - y * Math.sin(tilt);
        const ty = y * Math.cos(tilt) + x * Math.sin(tilt);
        const ringShadow = rings && y - .245 * z > .22 && y - .245 * z < .36;
        const p = (j * size + i) * 4;
        image.data[p + 3] = clamp((1 - d) * size / 2) * 255;
        normals.push(p, row, lon, tx, ty, z, (1 - z) ** 3, ringShadow ? .66 : 1);
      }
    }
    const lookup = new Float32Array(normals);
    return ({ x, y, r, z, dx, dy }) => {
      const distance = Math.hypot(dx, dy) || 1;
      const lx = -dx / distance;
      const ly = -dy / distance;
      const spin = (time / period % 1) * 256;
      const pixels = image.data;
      for (let i = 0; i < lookup.length; i += 8) {
        const p = lookup[i], row = lookup[i + 1], u = lookup[i + 2] + spin;
        const dot = lookup[i + 3] * lx + lookup[i + 4] * ly + lookup[i + 5] * (.18 - z * .48);
        const shine = (.15 + clamp(dot + .1) * 1.02) * lookup[i + 7];
        const rim = lookup[i + 6] * (.38 + clamp(dot + .31) * 1.4);
        const pigment = mix(map[row + (u & 255)], map[row + ((u + 1) & 255)], u - Math.floor(u));
        for (let c = 0; c < 3; c++) {
          pixels[p + c] = emissive
            ? mix(dark[c], light[c], pigment) + lookup[i + 5] * edge[c] + lookup[i + 6] * 103
            : 3 + c * 4 + shine * mix(dark[c], light[c], pigment) + edge[c] * rim;
        }
      }
      ctx.putImageData(image, 0, 0);
      g.save();
      g.translate(x, y);
      g.rotate(tilt);
      if (rings) ring(r, Math.PI);
      g.globalCompositeOperation = "source-over";
      g.globalAlpha = 1;
      g.drawImage(ctx.canvas, -r, -r, 2 * r, 2 * r);
      if (rings) ring(r, 0);
      g.restore();
    };
  }

  function ring(r, from) {
    g.globalCompositeOperation = "lighter";
    for (const [distance, thick, light, color] of [
      [1.41, .22, .14, 1], [1.61, .15, .21, 0], [1.68, .03, .56, 3],
      [1.76, .025, .45, 0], [1.91, .11, .19, 1], [2, .023, .61, 1], [2.12, .013, .48, 3],
    ]) {
      g.lineWidth = Math.max(.42, thick * r);
      g.strokeStyle = 'rgb(' + colors[color] + ')';
      g.globalAlpha = light;
      g.beginPath();
      g.ellipse(0, 0, distance * r, distance * r * .235, 0, from, from + Math.PI);
      g.stroke();
    }
  }

  // Sample earlier positions on the same flight, splitting paths at the
  // seam. A line between the two edges would flash across the whole banner.
  function stream(track) {
    const count = Math.round(Math.min(348, 140 + span * .243));
    const intensity = Math.min(1, span / 740);
    const tint = track.tint;
    let prev = project(time, track);
    g.strokeStyle = 'rgb(' + colors[tint] + ')';
    for (let i = 1; i <= count; i++) {
      const age = i / count;
      const p = project(time - trailTime * age, track);
      const light = (1 - age) ** 1.24 * (.73 + p.z * .15) * clamp(p.edge * 18);
      const beam = Math.max(0, Math.cos(18 * age - time * .9 + track.phase)) ** 9;
      if ((i - 1) % 5 === 0) {
        g.beginPath();
        g.moveTo(prev.x, prev.y);
      }
      // Near the camera one sample can span dozens of pixels. Subdivide
      // just this bend so the glowing arc does not turn into a polygon.
      const steps = p.near > .75 ? 5 : p.near > .45 ? 2 : 1;
      for (let j = 1; j <= steps; j++) {
        const q = j === steps ? p : project(time - trailTime * (i - 1 + j / steps) / count, track);
        if (Math.abs(q.x - prev.x) > span / 2) g.moveTo(q.x, q.y);
        else g.lineTo(q.x, q.y);
        prev = q;
      }
      if (i % 5 === 0 || i === count) {
        g.lineWidth = .58 + p.scale * (.48 + beam * .54);
        g.globalAlpha = clamp(light * (1 + beam * .37));
        g.stroke();
      }
      glow(p.x, p.y, 4 + p.scale * (7 + beam * 7), tint, light * (.23 + .35 * beam) * intensity);
      if (beam > .99) flare(p.x, p.y, 8 + 6 * intensity, tint, light * .54);
    }
  }

  // A short, paired fan of light carries the leading edge from right to left.
  function handoff(star) {
    if (star.edge >= .058) return;
    const pulse = 1 - fade(star.edge / .058);
    for (const side of [-1, 1]) {
      const x = left + (side < 0 ? span : 0);
      const light = pulse * .9;
      const tint = side > 0 ? 0 : 4;
      for (let i = 0; i < 70; i++) {
        const v = ((side * time * .77 + i * .618) % 1 + 1) % 1;
        const r = radius * v * (1 + .55 * Math.cos(i * 1.8));
        glow(x + side * v * radius * 3.5, star.y + r * Math.sin(i * 2.1),
          2 + 4 * (1 - v), tint, light * (1 - v));
      }
      flare(x, star.y, radius * 1.2, tint, light);
    }
  }

  function sun(star) {
    const { x: cx, y: cy, r } = star;
    // The bright central strand follows the actual dive, including when it
    // curves away. Taper the fan with both its age and its distance.
    let last = star;
    g.strokeStyle = 'rgb(' + colors[4] + ')';
    for (let i = 1; i <= 78; i++) {
      const age = i / 78;
      const p = project(time - age * 1.48);
      const a = (1 - age) ** 2 * clamp(p.edge * 18) * (.26 + .74 * p.near);
      const beam = radius * Math.min(p.scale, 1.65);
      if (Math.abs(p.x - last.x) < span / 2) {
        g.lineWidth = .72 + beam * .19 * a;
        g.globalAlpha = .85 * a;
        g.beginPath();
        g.moveTo(last.x, last.y);
        g.lineTo(p.x, p.y);
        g.stroke();
      }
      glow(p.x, p.y, beam * 1.65, 4, .128 * a);
      glow(p.x, p.y, beam * .55, 4, .32 * a);
      last = p;
    }
    const flicker = 1 + .053 * Math.sin(time * 1.73);
    glow(cx, cy, r * 5.7, 4, .77);
    glow(cx, cy, r * 7.7, 4, .43, r * .26);
    glow(cx, cy, r * 3.4, 4, .67);
    for (let i = 0; i < 103; i++) {
      const angle = i * tau / 103;
      const pulse = Math.sin(17 * angle + time * .87);
      const offset = r * (1 + .055 * Math.sin(time * 1.5 + 5 * angle) + .059 * pulse);
      glow(cx + offset * Math.cos(angle), cy + offset * Math.sin(angle),
        r * (.58 + .13 * pulse), 4, .22 * flicker);
    }
    // Curved tongues of plasma resolve as the corona sweeps past the lens.
    if (r > 18) {
      g.save();
      g.translate(cx, cy);
      g.strokeStyle = 'rgb(' + colors[4] + ')';
      for (let i = 0; i < 24; i++) {
        const phase = time * 1.6 + i * 2.73;
        const loop = .94 + .31 * Math.sin(phase);
        g.rotate(2.4);
        g.lineWidth = .52 + .5 * Math.sin(phase) ** 2;
        g.globalAlpha = clamp((r - 18) / 56) * (.46 + .17 * Math.cos(phase));
        g.beginPath();
        g.moveTo(.96 * r, -.16 * r);
        g.bezierCurveTo(loop * r, -.09 * r, (loop + .07) * r, .26 * r, .92 * r, .15 * r);
        g.stroke();
      }
      g.restore();
    }
    worlds[0](star);
    flare(cx + r * .89, cy - r * .43, r * .78 * flicker, 4, .96);
  }

  function draw() {
    if (!width || !height) return;
    g.clearRect(0, 0, width, height + extra);
    g.save();
    g.beginPath();
    g.rect(0, 0, width, height);
    g.clip();
    g.globalCompositeOperation = "lighter";
    const dx = (focus.x - .5) * focus.strength * 16;
    const dy = (focus.y - .5) * focus.strength * 10;
    g.globalAlpha = 1;
    const star = project(time);
    // At periapsis the gas moves a little, nearby stars move a lot. Stretch
    // their highlights along the optical flow, away from the vanishing point.
    const rush = star.near ** 2 * .65 + .74 * star.rush;
    const originX = left + span * .39, originY = middle - rise * .16 * star.bank;
    const expansion = rush * .078;
    g.drawImage(sky, -37 + dx * .3 - Math.sin(time * .13) * 32 - expansion * originX,
      -8 + dy * .3 + Math.cos(time * .17) * 4 - expansion * originY,
      width * (1 + expansion) + 74, height * (1 + expansion) + 16);
    for (const [x, y, depth, phase, tint] of stars) {
      const speed = .18 + depth * depth * 1.9;
      const distance = (star.flight * span * speed) % width;
      const sx = (x + width - distance) % width;
      const sy = (y + (x - sx) / width * rise * .13 + height) % height;
      const zoom = depth * depth * rush;
      const a = sx + (sx - originX) * zoom * .38 + depth * dx;
      const b = sy + (sy - originY) * zoom * .65 + depth * dy;
      const light = (.46 + .32 * Math.cos(phase + time * .87)) * clamp(Math.min(sx, width - sx) / 25);
      // Keep bright streaks off the heading, timestamps and controls.
      const lane = fade(clamp(Math.min(a - left, left + span - a) / Math.min(span * .18, 100)));
      const clear = lane * fade(clamp((rise * .65 - Math.abs(b - middle)) / (rise * .17)));
      if (zoom * clear > .07) {
        const vx = (a - originX - span * .18) * zoom * .135;
        const vy = (b - originY - rise * .18 * star.bank) * zoom * .28;
        g.lineWidth = .4 + zoom * .74;
        g.strokeStyle = 'rgb(' + colors[tint] + ')';
        g.globalAlpha = clamp(light * zoom * .91 * clear);
        g.beginPath();
        g.moveTo(a - vx, b - vy);
        g.lineTo(a, b);
        g.stroke();
      }
      if (depth > .988) flare(a, b, 6 + zoom * clear * 18, tint, light);
      else glow(a, b, 1.4 + depth ** 3 * (5 + rush * clear * 6), tint, light, 1.4 + depth ** 3 * 3.4);
    }
    g.translate(dx * .5, dy * .34);
    // Sheets of wind from the solar corona run through the orbital wakes.
    const rows = Math.min(7, Math.ceil(span / 100));
    for (let n = -rows; n <= rows; n++) {
      const phase = n / rows;
      for (let i = 0; i < 70; i++) {
        const u = (i + (time * 2.4 + .17 * n + 4) % 1) / 70;
        const angle = 12 * u - time * .53 + phase * 1.34;
        const y = Math.sin(angle) * .203 + phase * .045;
        const size = 1.25 + 2.1 * (.5 + .5 * Math.cos(angle * 3 + 1.23 * n));
        const p = project(time - u * crossing);
        glow(p.x, p.y + p.scale * rise * y * Math.min(u * 4, 1),
          size, n > 0 ? 1 : 0, .47 * clamp(p.edge * 16) * Math.sin(Math.PI * u) * (1 - Math.abs(phase) * .58));
      }
    }
    for (const path of paths) stream(path);
    for (const [track, when, spread, phase, size] of dust) {
      const age = (when + time / trailTime) % 1;
      const p = project(time - trailTime * age, track);
      const x = p.x + spread * rise * Math.cos(phase) + dx * .34;
      const y = p.y + spread * rise * Math.sin(phase) + dy * .34;
      glow(x, y, size * (.4 + .66 * p.scale), track.tint, (1 - age) * (.59 + .32 * Math.sin(phase + time)) * clamp(age * 14) * clamp(p.edge * 16));
    }
    handoff(star);
    // Keep the sky and trails framed. Only nearby bodies can cross the
    // bottom rule, in a transparent margin that takes no layout space.
    g.restore();
    g.save();
    const spill = extra && star.leap > 0;
    if (!spill) {
      g.beginPath();
      g.rect(0, 0, width, height);
      g.clip();
    }
    g.globalCompositeOperation = "lighter";
    g.save();
    g.translate(dx * .5, dy * .34);
    const bodies = paths.map((track, i) => ({
      ...project(time, track), size: track.size, tint: track.tint, draw: worlds[i + 1],
    }));
    bodies.push({ ...star, size: 1, draw: sun });
    for (const body of bodies.sort((a, b) => a.z - b.z)) {
      const entry = fade(clamp(body.edge * span / (radius * body.scale * 2.5)));
      body.r = radius * body.size * body.scale * (1 + body.z * .126) * entry;
      if (body.r < .25) continue;
      if (body.draw !== sun) glow(body.x, body.y, body.r * 2.7, body.tint, .66);
      body.draw(body);
    }
    g.restore();
    if (spill) {
      const fadeOut = g.createLinearGradient(0, height, 0, height + extra);
      fadeOut.addColorStop(0, 'rgba(0,0,0,' + (1 - fade(star.leap)) + ')');
      fadeOut.addColorStop(.53, 'rgba(0,0,0,' + (1 - fade(star.leap)) + ')');
      fadeOut.addColorStop(1, "#000");
      g.globalCompositeOperation = "destination-out";
      g.fillStyle = fadeOut;
      g.fillRect(0, height, width, extra);
    }
    g.restore();
  }

  function resize() {
    const next = window.devicePixelRatio || 1;
    const w = canvas.clientWidth;
    const h = hero.clientHeight;
    const margin = Math.max(0, canvas.clientHeight - h);
    // On phones the snapshot moves below the heading. Keep the solar
    // system clear of both as text, fonts and available space change.
    const compact = narrow.matches;
    const start = compact ? Math.min(w * .55, 240) : (copy?.offsetWidth || 0) + 18;
    const right = compact ? w - 5 : w - (status?.offsetWidth || 0) - 23;
    const lane = Math.max(1, right - start);
    if (w === width && h === height && margin === extra && pixelRatio === next && left === start && span === lane) return;
    width = w;
    height = h;
    extra = margin;
    pixelRatio = next;
    if (!width || !height) return;
    const dpr = Math.min(next, 2, Math.sqrt(570000 / (width * (height + extra))));
    canvas.width = Math.round(width * dpr);
    canvas.height = Math.round((height + extra) * dpr);
    g.setTransform(canvas.width / width, 0, 0, canvas.height / (height + extra), 0, 0);
    left = start;
    span = lane;
    rise = compact ? Math.min(101, height * .60) : Math.min(202, height * (status ? .96 : extra ? .845 : .68));
    middle = compact ? rise * .47 + 3 : height * (status ? .5 : extra ? .445 : .38);
    radius = Math.min(rise * .1, span * .054);
    project = projection(left, middle, span, rise, view, extra ? 1 : 0);
    if (!worlds) {
      worlds = [
        globe(180, [[215, 17, 3], [255, 223, 95], [44, 49, 29]], -.08, 29, 0, { emissive: true }),
        globe(88, [[7, 65, 126], [172, 255, 234], [97, 237, 255]], -.34, 17, 3, { rings: true }),
        globe(44, [[140, 51, 27], [255, 210, 133], [255, 162, 83]], -.17, 11, 7),
        globe(52, [[58, 40, 155], [224, 177, 255], [161, 171, 255]], .28, 13, 23),
        globe(44, [[8, 76, 167], [167, 235, 255], [92, 206, 255]], -.68, 8, 57),
      ];
    }
    sky = nebula();
    const random = generator(9343);
    stars = Array.from({ length: Math.min(950, Math.round(width * height / 236)) }, () => [
      random() * width, random() * height, random(), random() * tau, random() < .4 ? 1 : 3,
    ]);
    dust = Array.from({ length: Math.min(1250, Math.round(span * 2.15)) }, (_, i) => [
      paths[i % paths.length], random(), (random() - .5) * (.026 + .22 * random() ** 3),
      random() * tau, 1.6 + random() ** 3 * 4.5,
    ]);
    draw();
  }

  function follow(event) {
    if (!motion?.enabled || event.target.closest("button, a")) return relax();
    const rect = canvas.getBoundingClientRect();
    if (!rect.width || !rect.height) return;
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
    if (window.ResizeObserver) {
      const observer = new ResizeObserver(resize);
      for (const element of [canvas, status, copy]) if (element) observer.observe(element);
    } else window.addEventListener("resize", resize);
    narrow.addEventListener("change", resize);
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

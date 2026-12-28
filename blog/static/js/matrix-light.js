/* An independent transparent layer. The data canvas and hit targets never move. */
(() => {
  "use strict";
  const tau = Math.PI * 2;
  const sprites = new Map();
  const amber = "255,177,69", teal = "55,237,226", ice = "151,225,255";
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

  window.AIStackMatrixLight = (layer) => {
    const g = layer?.getContext("2d");
    const motion = window.AIStackMotion;
    if (!g || !motion) return null;
    grains ||= scatter(2048);
    const cool = [teal, teal, ice, blue].map(grainInk);
    const warm = [amber, gold, amber, "255,126,54"].map(grainInk);
    const sky = [cool[0], cool[2], cool[3], grainInk(lilac)];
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
      const count = Math.min(grains.length, Math.round(width * height / 525));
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
        dot(sky[i % 4], x, y, 1.2 + z ** 3 * 2.6 + push, (.14 + z * .54 + push * .6) * flicker);
      }

      // A distant, continuous current runs off both sides of the stage. Give
      // it a different scale and colour from the short event-to-event links.
      const columns = Math.min(316, Math.ceil(width / 3.7));
      const rows = width < 540 ? 9 : 15;
      const drift = time * .33;
      for (let i = 0; i <= columns; i++) {
        const u = i / columns;
        const wave = u * tau * 1.8 - drift;
        const origin = (.32 + .36 * u) * height + py;
        const arc = .105 * size * Math.sin(wave);
        const twist = .13 * size * Math.cos(wave * .78 + .23 * time);
        const dx = (u * width - cursor.x) / reach;
        const dy = (origin + arc - cursor.y) / reach;
        const bending = pressure * Math.exp(-.8 * (dx * dx + dy * dy));
        for (let j = 0; j < rows; j++) {
          const v = (j / (rows - 1) - .5) * 2;
          const grain = grains[(i * rows + j) % grains.length];
          const y = origin + arc * (1 - v * v * .34) + twist * v
            + grain.spread * 2 + bending * (cursor.y - origin - arc) * .47;
          const x = u * width + grain.z * 1.6 + v * Math.sin(wave * 1.4) * 25 + px;
          const colour = u + v * .11 + grain.spread * .04;
          const alpha = (1 - Math.abs(v) * .78) * (.24 + .12 * Math.sin(wave + v + drift * .32));
          dot(sky[colour < .38 ? 0 : colour < .68 ? 2 : 3], x, y, 2.1 + grain.z + bending, alpha);
        }
      }
      g.globalCompositeOperation = "destination-out";
      const mask = glow(ice);
      g.globalAlpha = 1;
      for (const { x, y, cellRadiusX: rx, cellRadiusY: ry } of points) {
        g.drawImage(mask, x - rx * 2, y - ry * 2, rx * 4, ry * 4);
      }
      g.globalCompositeOperation = "lighter";
    }

    // Several gently warped orbital lanes form a tilted, luminous disc.
    // Outer particles travel more slowly; the perspective scales the front rim.
    function orbit(point, index) {
      const { x, y, cellRadiusX: rx, cellRadiusY: ry, isCenter, rank } = point;
      if (x + rx * 1.3 < 0 || x - rx * 1.3 > width || y + ry * 1.3 < 0 || y - ry * 1.3 > height) return;
      const lit = hovered === point.id;
      const palette = isCenter ? warm : cool;
      const seed = (rank || index + 1) * 2.39996;
      const count = Math.min(isCenter ? 1460 : 430, Math.round(rx * (isCenter ? 8.9 : 4.1)));
      const tilt = seed + time * .29;
      const offset = index * 313;
      const arrival = isCenter ? Math.max(0, 1 - (time - selectedAt) / .85) ** 2 : 0;
      const gain = (isCenter ? 1.07 : .94) + (lit ? .36 : 0) + arrival * .44;
      const scale = Math.min(1, .62 + ry * .008);
      const lean = .108 * Math.sin(tilt);
      const accent = isCenter ? amber : teal;
      // A thin, tapered wake illuminates two of the lanes as it passes.
      for (let lane = 0; lane <= 2; lane += 2) {
        const head = seed + time * (.62 + lane * .085) + lane * 1.7;
        const start = head - 1.84;
        const path = new Path2D();
        let x0, y0, endX, endY;
        for (let j = 0; j <= 30; j++) {
          const a = start + (head - start) * j / 30;
          const ca = Math.cos(a), sa = Math.sin(a);
          const band = .98 - lane * .092 + Math.sin(2 * a - tilt + lane * .97) * .078;
          endX = x + ca * band * (1 + sa * .095) * rx;
          endY = y + (sa * band + ca * lean) * ry;
          if (!j) { x0 = endX; y0 = endY; }
          path.lineTo(endX, endY);
        }
        const ink = g.createLinearGradient(x0, y0, endX, endY);
        ink.addColorStop(0, `rgba(${accent},0)`);
        ink.addColorStop(.6, `rgba(${accent},.52)`);
        ink.addColorStop(.94, `rgba(${accent},.93)`);
        ink.addColorStop(1, isCenter ? "#ffe8a8" : "#b8fffd");
        g.strokeStyle = ink;
        g.globalAlpha = gain * .14;
        g.lineWidth = 3.4 * scale;
        g.stroke(path);
        g.globalAlpha = gain * .66;
        g.lineWidth = (isCenter || lit ? .94 : .76) * scale;
        g.stroke(path);
        spark(endX, endY, scale * (isCenter || lit ? 1.55 : 1.18), accent, .93);
      }
      for (let i = 0; i < count; i++) {
        const { u, v, z, phase, spread } = grains[(i + offset) % grains.length];
        const lane = i % 3;
        const a = u * tau + seed + time * (.52 + lane * .082 + z * .039);
        const ca = Math.cos(a), sa = Math.sin(a);
        const sweep = Math.sin(2 * a - tilt + lane * .97);
        const band = .98 - lane * .092 + sweep * .078 + spread * (.042 + v * v * .19)
          + arrival * (.08 + z * .28);
        const depth = 1 + sa * .095;
        const dx = ca * band * depth;
        const dy = sa * band + ca * lean + (v - .5) * (.061 + .07 * sweep);
        const shimmer = .69 + .31 * Math.cos(phase + time * (1 + z));
        const light = .42 + .58 * (.5 + .5 * Math.cos(3 * a - time * .6 + lane * .4));
        const r = scale * depth * (1.87 + z ** 3 * 1.85 + (lit ? .55 : 0));
        dot(palette[i % 4], x + dx * rx, y + dy * ry, r, gain * depth * light * shimmer);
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

    function hub(point) {
      const { x, y, rank, radius, heat, isCenter, id } = point;
      const hot = hovered === id;
      const rgb = isCenter ? amber : teal;
      const phase = time * 1.98 + rank * 1.7;
      const pulse = .5 + .5 * Math.sin(phase);
      const intensity = (isCenter || hot ? 1 : .59) + heat.glow * .48;
      const r = radius + (hot ? 2 : 0);
      const halo = r + 5 + heat.glow * 8 + (isCenter ? 2 : 0);
      pool(x, y, halo * (1.98 + .48 * pulse), heat.rgb, (.14 + .25 * pulse) * intensity);
      pool(x, y, r * 1.35, rgb, (.19 + .32 * pulse) * intensity);

      // A sharp moving rim, soft tail and point light around the fixed hub.
      const angle = rank * 2.4 + time * (isCenter ? 1.34 : .84);
      g.strokeStyle = `rgb(${rgb})`;
      g.lineCap = "round";
      for (let i = 0; i < 9; i++) {
        const a = angle - i * .15;
        g.globalAlpha = (.79 - i * .09) * intensity;
        g.lineWidth = (isCenter || hot ? 1.55 : 1.15) - .07 * i;
        g.beginPath();
        g.arc(x, y, halo, a - .15, a);
        g.stroke();
      }
      spark(x + Math.cos(angle) * halo, y + Math.sin(angle) * halo,
        hot || isCenter ? 1.85 : 1.1, rgb, Math.min(1, intensity));
      if (!isCenter && !hot) return;
      const step = (time * .42 + .18) % 1;
      g.globalAlpha = .64 * (1 - step) ** 2;
      g.lineWidth = .85;
      g.beginPath();
      g.arc(x, y, halo + step * Math.min(32, point.cellRadiusY * .45), 0, tau);
      g.stroke();
    }

    // Follow the exact cubic from the shared-event link, never a shortcut
    // between nodes. Alternate direction because overlap is symmetric.
    function link(route, index) {
      const { start: a, firstControl: b, secondControl: c, end: d, length, id } = route;
      const lit = id === hovered;
      const phase = time / Math.max(1.8, length / 79) + .39 + index * .63;
      const u = phase % 1;
      const alpha = Math.min(1, u * 10, (1 - u) * 10) * (lit ? 1 : .83);
      const count = Math.min(128, Math.ceil(length * .58));
      for (let j = 0; j < count; j++) {
        const grain = grains[(j + index * 127) % grains.length];
        const v = (grain.u + phase * (.34 + grain.z * .33)) % 1;
        const t = j % 2 ? v : 1 - v, s = 1 - t;
        const x = s ** 3 * a.x + 3 * s * s * t * b.x + 3 * s * t * t * c.x + t ** 3 * d.x;
        const y = s ** 3 * a.y + 3 * s * s * t * b.y + 3 * s * t * t * c.y + t ** 3 * d.y;
        const radius = Math.sin(t * Math.PI) * (grain.spread * 7 + 1.4);
        const turn = 11 * t + grain.phase + time;
        const ink = t < .26 ? warm[1] : t > .7 ? cool[0] : cool[2];
        dot(ink, x + Math.sin(turn) * radius, y + Math.cos(turn) * radius,
          1.6 + grain.z * 1.35, (lit ? .76 : .41) * (.48 + .52 * grain.v));
      }
      for (let j = 0; j <= 18; j++) {
        const p = u - j * Math.min(.018, 1.35 / length);
        if (p < 0) break;
        const t = Math.floor(phase) % 2 ? 1 - p : p, s = 1 - t;
        const x = s ** 3 * a.x + 3 * s * s * t * b.x + 3 * s * t * t * c.x + t ** 3 * d.x;
        const y = s ** 3 * a.y + 3 * s * s * t * b.y + 3 * s * t * t * c.y + t ** 3 * d.y;
        const color = t < .28 ? amber : t < .72 ? ice : teal;
        if (!j) spark(x, y, lit ? 2.15 : 1.6, color, alpha);
        else pool(x, y, 4.9 - j * .16, color, alpha * .76 * (1 - j / 19));
      }
    }

    function draw(dt) {
      time += dt;
      const ease = 1 - Math.exp(-dt * 9);
      cursor.force += (strength - cursor.force) * ease;
      cursor.x += (targetX - cursor.x) * ease;
      cursor.y += (targetY - cursor.y) * ease;
      g.clearRect(0, 0, width, height);
      g.globalCompositeOperation = "lighter";
      skyField();
      routes.forEach(link);
      points.forEach(orbit);
      points.forEach(hub);
      for (const b of badges) g.clearRect(b.left - 1, b.top - 1, b.width + 2, b.height + 2);
    }

    function show(w, h, nodes, paths, hoverId, bounds) {
      const dpr = Math.min(window.devicePixelRatio || 1, 2, Math.sqrt(4000000 / (w * h)));
      const center = (items) => items?.find((point) => point.isCenter)?.id;
      if (stop && center(points) !== center(nodes)) selectedAt = motion.enabled ? time : -1;
      width = w;
      height = h;
      points = nodes;
      routes = paths;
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
      time = strength = cursor.force = 0;
      selectedAt = -1;
      g.clearRect(0, 0, width, height);
    }
    return { show, clear };
  };
})();

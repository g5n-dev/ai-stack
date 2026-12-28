/* An independent transparent layer. The data canvas and hit targets never move. */
(() => {
  "use strict";
  const tau = Math.PI * 2;
  const sprites = new Map();
  const amber = "255,177,69", teal = "55,237,226", ice = "151,225,255";

  function glow(rgb) {
    if (sprites.has(rgb)) return sprites.get(rgb);
    const tile = document.createElement("canvas");
    tile.width = tile.height = 128;
    const ctx = tile.getContext("2d");
    const ink = ctx.createRadialGradient(64, 64, 0, 64, 64, 64);
    for (const [stop, opacity] of [[0, 1], [.1, .84], [.28, .43], [.54, .16], [.8, .035], [1, 0]]) {
      ink.addColorStop(stop, `rgba(${rgb},${opacity})`);
    }
    ctx.fillStyle = ink;
    ctx.fillRect(0, 0, 128, 128);
    sprites.set(rgb, tile);
    return tile;
  }

  window.AIStackMatrixLight = (layer) => {
    const g = layer?.getContext("2d");
    const motion = window.AIStackMotion;
    if (!g || !motion) return null;
    let width, height, points, routes, hovered, badges, stop;
    let time = 0;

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
      g.clearRect(0, 0, width, height);
      g.globalCompositeOperation = "lighter";
      routes.forEach(link);
      points.forEach(hub);
      for (const b of badges) g.clearRect(b.left - 1, b.top - 1, b.width + 2, b.height + 2);
    }

    function show(w, h, nodes, paths, hoverId, bounds) {
      const dpr = Math.min(window.devicePixelRatio || 1, 2, Math.sqrt(4000000 / (w * h)));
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
      if (!stop) stop = motion.watch(layer, draw);
    }

    function clear() {
      if (!stop) return;
      stop();
      stop = null;
      g.clearRect(0, 0, width, height);
    }
    return { show, clear };
  };
})();

/* Canvas is the moving illustration. Dates, actions, scores and the list of
   protagonists also exist as keyboard accessible HTML beside it. */
(function (root) {
  "use strict";
  const { PI, sin, cos, min, max, abs, round } = Math;
  const tau = PI * 2, clamp = t => max(0, min(1, t));
  const gold = "#ffe49b";
  function randomStream() {
    let n = 1969;
    return () => ((n = (Math.imul(1664525, n) + 1013904223) >>> 0) / 4294967296);
  }
  function layer(w, h, scale) {
    const tile = document.createElement("canvas");
    tile.width = Math.floor(w * scale);
    tile.height = Math.floor(h * scale);
    const c = tile.getContext("2d");
    c.scale(scale, scale);
    return c;
  }
  function haze(c, x, y, rx, ry, color, power, tilt = 0) {
    c.save();
    c.translate(x, y);
    c.rotate(tilt);
    c.scale(rx, ry);
    c.globalAlpha *= power;
    const g = c.createRadialGradient(0, 0, 0, 0, 0, 1);
    g.addColorStop(0, color);
    g.addColorStop(.44, color + "66");
    g.addColorStop(1, color + "00");
    c.fillStyle = g;
    c.fillRect(-1, -1, 2, 2);
    c.restore();
  }
  function cosmos(w, h, scale, racing) {
    const c = layer(w, h, scale), noise = randomStream(), lights = [];
    const base = c.createLinearGradient(0, 0, w, h);
    base.addColorStop(0, "#06101f");
    base.addColorStop(.44, "#0b1932");
    base.addColorStop(1, "#090c21");
    c.fillStyle = base;
    c.fillRect(0, 0, w, h);
    c.globalCompositeOperation = "lighter";
    haze(c, .18 * w, .66 * h, .5 * w, .64 * h, "#005c8d", .36, -.37);
    haze(c, .84 * w, .26 * h, .52 * w, .54 * h, "#5a32c2", .29, -.37);
    const colors = ["#59d6ff", "#4e8cff", "#a687ff", "#e6d4ff", "#92fff2"];
    for (let i = 0; i < 116; i++) {
      const x = noise(), peak = .84 - .7 * x + sin(x * 17) * .092;
      const y = peak + (noise() - .5) * .38, v = noise() ** 2;
      haze(c, w * x, h * y, 8 + w * v * .17, 4 + h * v * .11,
        colors[(x < .43 ? 0 : 1) + i % 3], (racing ? .075 : .029) * noise(), -.51);
    }
    for (let i = 0; i < w * h / 178; ++i) {
      const x = noise() * w, y = noise() * h;
      const r = .4 + noise() ** 7 * 1.4, color = colors[i % 5];
      if (i % 53 === 0) {
        lights.push([x, y, r + .6, color]);
        haze(c, x, y, r * 6, r * 6, color, .22);
      }
      c.globalAlpha = .12 + noise() * .56;
      c.fillStyle = color;
      c.fillRect(x, y, r, r);
    }
    return { tile: c.canvas, lights };
  }

  // Bake irregular, tinted dust into three small transparent tiles. Their
  // changing depth and drift imply flight without moving the standings.
  function vapour() {
    const noise = randomStream();
    return [["#08accc", "#74ffee"], ["#436cfb", "#bca5ff"], ["#8745d0", "#ffafd4"]].map(pair => {
      const ink = layer(240, 128, 1);
      ink.globalCompositeOperation = "lighter";
      haze(ink, 120, 64, 116, 59, pair[0], .36);
      for (let i = 0; i < 56; i++) {
        const x = (noise() - .5) * 150, y = (noise() - .5) * 36 + sin(x * .05) * 12;
        haze(ink, x + 120, 64 + y, 6 + 29 * noise(), 4 + 19 * noise(),
          pair[i % 5 ? 0 : 1], .025 + noise() * .13, (noise() - .5) * .94);
      }
      return ink.canvas;
    });
  }

  root.AIStackRaceTrack = (canvas, racers) => {
    const c = canvas.getContext("2d", { alpha: false });
    const glows = new Map(), names = new Map(), fields = new WeakMap();
    let w, h, scale, space, spread, race, view, format;
    let lines, grid, paths, left, right, height, slope, actors = [], labels = [];
    const xOf = f => left + (right - left) * f;
    const value = e => view === "rank" ? 1 - (e.rank - 1) / max(1, race.lowest - 1) :
      race.best.score === race.worst.score ? .5 :
        (e.score - race.worst.score) / (race.best.score - race.worst.score);
    const yOf = (v, f) => 56 + (1 - v) * height + (1 - f) * slope;
    function glow(x, y, r, color, power = 1) {
      let image = glows.get(color);
      if (!image) {
        const tile = layer(80, 80, 1);
        haze(tile, 40, 40, 40, 40, color, 1);
        image = tile.canvas;
        if (glows.size > 100) glows.delete(glows.keys().next().value);
        glows.set(color, image);
      }
      const alpha = c.globalAlpha;
      c.globalAlpha = alpha * power;
      c.drawImage(image, x - r, y - r, r * 2, r * 2);
      c.globalAlpha = alpha;
    }
    function star(x, y, r, color) {
      c.fillStyle = color;
      c.beginPath();
      c.moveTo(x - r, y);
      c.lineTo(x - r * .18, y - r * .2);
      c.lineTo(x, y - r * 1.2);
      c.lineTo(x + r * .18, y - r * .2);
      c.lineTo(x + r, y);
      c.lineTo(x + r * .18, y + r * .2);
      c.lineTo(x, y + r * 1.2);
      c.lineTo(x - r * .18, y + r * .2);
      c.fill();
    }
    const actions = root.AIStackPilotActions(c, racers, glow, star);

    function layout(data, mode, formatter, width, height) {
      const ratio = min(2, devicePixelRatio || 1, Math.sqrt(1080000 / (width * height)));
      const resize = w !== width || h !== height || scale !== ratio;
      const backdrop = resize || (mode === "race") !== (view === "race");
      const update = mode !== view || data !== race || format !== formatter;
      if (update || resize) names.clear();
      race = data;
      view = mode;
      format = formatter;
      if (resize) {
        w = width;
        h = height;
        scale = ratio;
        canvas.width = Math.floor(w * scale);
        canvas.height = Math.floor(h * scale);
        c.scale(scale, scale);
        c.lineCap = "round";
        c.lineJoin = "round";
        spread = min(h * .116, w * .102);
      }
      // Changing the followed family only affects the actors and captions.
      // Keep one background per mounted race, regardless of filter count.
      if (!backdrop && (mode === "race" || !update)) return;
      lines = paths = grid = null;
      if (backdrop) space = cosmos(w, h, scale, mode === "race");
      if (mode === "race") {
        const sky = space.tile.getContext("2d");
        sky.resetTransform();
        sky.globalAlpha = 1;
        sky.drawImage(road(), 0, 0);
      } else buildHill();
    }
    function buildHill() {
      const g = layer(w, h, scale), art = layer(w, h, scale);
      const rank = view === "rank";
      const size = w < 510 ? 10 : 11;
      g.font = size + "px ui-monospace,monospace";
      const text = f => rank ? "#" + round(1 + (1 - f) * (race.lowest - 1)) :
        format(race.worst.score + (race.best.score - race.worst.score) * f);
      left = max(32, min(w * .24, max(g.measureText(text(1)).width, g.measureText(text(0)).width) + 13));
      right = w - (w < 510 ? 20 : 35);
      slope = rank ? 0 : h * .21;
      height = max(20, h - 127 - slope);
      paths = new Map();
      const ticks = w < 510 ? 3 : 6;
      for (let i = 0; i <= ticks; i++) {
        const f = i / ticks, x = xOf(f);
        g.strokeStyle = "#7cb2eb2b";
        g.beginPath();
        g.moveTo(x, yOf(1, f) - 9);
        g.lineTo(x, yOf(0, f));
        g.stroke();
        g.textAlign = "center";
        g.fillStyle = "#afc6e2";
        const day = race.times[race.first] + (race.times[race.end] - race.times[race.first]) * f;
        if (race.end !== race.first || i === 0) {
          const d = new Date(day * 86400000).toISOString().slice(5, 10);
          g.fillText(d, race.end === race.first ? xOf(.5) : x, h - 43);
        }
      }
      const levels = rank ? max(1, min(5, race.lowest - 1)) : 4;
      g.textAlign = "right";
      for (let i = 0; i <= levels; i++) {
        const f = rank && race.lowest > 1 ? round(i * (race.lowest - 1) / levels) / (race.lowest - 1) : i / levels;
        if ((rank ? race.lowest === 1 : race.best.score === race.worst.score) && f !== (rank ? 1 : .5)) continue;
        g.beginPath();
        g.moveTo(left, yOf(f, 0));
        g.lineTo(right, yOf(f, 1));
        g.strokeStyle = "#a7d9fd45";
        g.stroke();
        g.fillStyle = "#bcd6ed";
        g.fillText(text(f), left - 7, yOf(f, 0) + 3, left - 9);
      }
      art.lineJoin = "round";
      for (const [row, points] of race.paths) {
        const color = racers.color(row), line = new Path2D();
        let last;
        for (const entry of points) {
          const tick = entry.tick, f = race.positions[tick];
          const x = xOf(f), y = yOf(value(entry), f);
          if (last !== tick - 1 || race.times[tick] - race.times[last] > 45) line.moveTo(x, y);
          else line.lineTo(x, y);
          last = tick;
          art.fillStyle = color + "b7";
          art.fillRect(x - 1, y - 1, 2, 2);
        }
        art.strokeStyle = color + (race.paths.size > 12 ? "7e" : "c8");
        art.lineWidth = race.paths.size > 12 ? 1.15 : 1.8;
        art.stroke(line);
        paths.set(row, { line, points });
      }
      grid = g.canvas;
      lines = art.canvas;
    }
    function hill(state, selected) {
      const { fraction, tick, time } = state;
      c.drawImage(grid, 0, 0, w, h);
      const x = xOf(fraction);
      c.save();
      c.beginPath();
      c.rect(0, 0, x + 2, h);
      c.clip();
      c.globalAlpha = selected ? .31 : 1;
      c.drawImage(lines, 0, 0, w, h);
      c.globalAlpha = 1;
      if (selected && paths.has(selected)) {
        c.strokeStyle = racers.color(selected);
        c.lineWidth = 2.6;
        c.stroke(paths.get(selected).line);
      }
      // Movable packets run only between consecutive real observations.
      for (const [row, { points }] of paths) {
        if (points.length < 2 || points[0].tick > tick || (selected && row !== selected)) continue;
        const span = min(tick - points[0].tick + 1, points.length);
        for (let i = 0; i < (row === selected ? 4 : 1); i++) {
          const cursor = ((time * .17 + row.slot * .31831 + i / 4) % 1) * (span - 1);
          const a = points[Math.floor(cursor)], b = points[Math.floor(cursor) + 1];
          if (!b || b.tick > tick || b.tick - a.tick !== 1 || race.times[b.tick] - race.times[a.tick] > 45) continue;
          const start = race.positions[a.tick], end = race.positions[b.tick], f = cursor % 1;
          const u = start + (end - start) * f;
          const v = value(a) + (value(b) - value(a)) * f;
          const px = xOf(u), py = yOf(v, u), color = racers.color(row);
          glow(px, py, 8, color, .87);
          star(px, py, selected ? 3 : 1.8, "#f4fcff");
        }
      }
      c.restore();
      c.strokeStyle = "#b7ffef66";
      c.lineWidth = 1;
      c.beginPath();
      c.moveTo(x, yOf(1, fraction) - 6);
      c.lineTo(x, yOf(0, fraction) + 5);
      c.stroke();
      const frame = race.frames[tick];
      const next = race.frames[tick + 1];
      const joined = tick < race.end && race.times[tick + 1] - race.times[tick] <= 45;
      for (const entry of frame) {
        const row = entry.row, color = racers.color(row);
        const f = race.positions[tick];
        const b = joined && next.find(e => e.row === row);
        const u = b ? clamp((fraction - f) / (race.positions[tick + 1] - f)) : 0;
        const px = b ? x : xOf(f);
        const py = yOf(value(entry) + (b ? (value(b) - value(entry)) * u : 0), b ? fraction : f);
        const featured = row === selected || row === state.event?.entry.row;
        actors.push({ row, entry, x: px, y: py, color, z: featured ? 2 : 1 / entry.rank,
          size: featured ? (w < 500 ? 18 : 24) : 7, alpha: selected && selected !== row ? .3 : 1,
          dot: !featured, spotlight: featured });
      }
    }

    // All models use one rising course. Crosswise sway is cosmetic; the
    // longitudinal position comes from one shared ordering per snapshot.
    function trackY(f) {
      return h * (.845 - .681 * f + .043 * sin(3.1 * PI * f - .7) - .014 * sin(f * tau));
    }
    function road() {
      const g = layer(w, h, scale);
      const noise = randomStream();
      const hue = g.createLinearGradient(0, h * .85, w, h * .18);
      hue.addColorStop(0, "#2cabbf");
      hue.addColorStop(.23, "#4ae6eb");
      hue.addColorStop(.48, "#728bff");
      hue.addColorStop(.78, "#c2a2ff");
      hue.addColorStop(1, "#ffe5aa");
      // The aurora, reflection and banks of dust are stationary. Paint
      // them once per resize, with cutaways rather than full-width bands.
      g.globalCompositeOperation = "lighter";
      for (let j = 0; j < 44; ++j) {
        const f = j / 43;
        const a = Math.atan2(trackY(f + .012) - trackY(f), w * .012);
        const tint = f < .35 ? "#2785b3" : f < .68 ? "#494bdb" : "#9659be";
        haze(g, w * f, trackY(f) + spread * .4, .12 * w, spread * 2.6, tint, .067, a);
      }
      g.strokeStyle = hue;
      for (let i = 0; i < 145; i++) {
        const edge = i < 2;
        const u = edge ? -.1 : noise() - .12;
        const end = edge ? 1.1 : u + .027 + noise() ** 2 * .65;
        const band = edge ? i ? 1 : -1 : (noise() - .5) * 2.4;
        g.beginPath();
        for (let j = 0; j <= 80; j++) {
          const f = u + j / 80 * (end - u);
          const curve = band * (.61 + .28 * sin(12 * f + .6)) + .14 * sin(f * 15 + i * 2.1);
          const y = trackY(f) + spread * curve;
          if (!j) g.moveTo(f * w, y);
          else g.lineTo(f * w, y);
        }
        g.lineWidth = edge ? 1.25 : .25 + noise() * .79;
        g.globalAlpha = edge ? .33 : .03 + noise() * .095;
        g.stroke();
      }
      for (let i = 0; i < w * 2.55; i++) {
        const f = noise(), variance = (noise() - .5) * (noise() * 3.9 + .3);
        const v = variance * (.67 + .3 * sin(12 * f + .6)), r = .4 + noise() ** 3 * 1.5;
        g.globalAlpha = .15 + noise() ** 3 * .7;
        g.fillStyle = i % 4 ? hue : "#edffff";
        g.fillRect(f * w, trackY(f) + spread * v, r, r);
      }
      return g.canvas;
    }
    let dust;
    const wrap = x => x - Math.floor(x);
    function drift(time) {
      dust ||= vapour();
      c.save();
      c.globalCompositeOperation = "lighter";
      const tilt = -Math.atan2(h * .67, w);
      // Two different speeds, with the seams beyond the visible edges.
      for (let i = 0; i < 6; ++i) {
        const f = 2.06 * wrap(.12 + .38197 * i - time * (i % 2 ? .034 : .051)) - .53;
        const a = time * .55 + i * 2.4;
        const size = w * (.55 + .095 * sin(a));
        const thick = h * (.31 + .11 * cos(a * .7));
        const y = .84 - .68 * f + (i % 2 ? .13 : -.12) + sin(a) * .09;
        c.save();
        c.translate(w * f, h * y);
        c.rotate(tilt + .17 * cos(a));
        c.globalAlpha = .39 + .11 * cos(a);
        c.drawImage(dust[i % 3], -.5 * size, -.5 * thick, size, thick);
        c.restore();
      }
      // Long nearby sparks over a slower carpet of distant dust.
      const n = w < 540 ? 50 : 94;
      for (let layer = 0; layer < 2; layer++) {
        c.beginPath();
        c.lineWidth = layer ? 1.38 : .9;
        c.strokeStyle = layer ? "#aeedff88" : "#a6c4ff73";
        for (let i = layer; i < n; i += 2) {
          const speed = .055 + .015 * (i % 7) + .089 * layer;
          const f = 1.18 * wrap(i * .618034 - time * speed) - .09;
          const v = wrap(i * .37173 + .75 - .62 * f);
          const length = layer ? .004 + .012 * (i % 11 === 1 ? 1.55 : .32) : .002;
          c.moveTo(f * w, v * h);
          c.lineTo((f + length) * w, (v - length * .62) * h);
        }
        c.stroke();
      }
      c.restore();
    }

    function currents(time) {
      c.save();
      c.globalCompositeOperation = "lighter";
      // A few luminous, interweaving currents belong to the course itself.
      const colors = ["#64fff1", "#81baff", "#e6afff", "#a3e6ff", "#ffd0a5"];
      for (let i = 0; i < 7; ++i) {
        const color = colors[i % colors.length];
        const start = (i * .317 + time * (.077 + .007 * (i % 3))) % 1.48 - .23;
        const yAt = f => trackY(f) + spread * (.88 * sin(10.6 * f + i * 2.45 - time * .71) + .23 * cos(f * 21 + i));
        const head = yAt(start);
        const a = c.createLinearGradient(w * (start - .41), 0, w * start, 0);
        a.addColorStop(0, color + "00");
        a.addColorStop(.84, color + "82");
        a.addColorStop(1, "#faffff");
        c.beginPath();
        for (let k = 0; k <= 36; ++k) {
          const f = start - k / 36 * .41;
          if (!k) c.moveTo(f * w, head);
          else c.lineTo(f * w, yAt(f));
        }
        c.lineWidth = 1.1;
        c.strokeStyle = a;
        c.stroke();
        glow(start * w, head, 14, color, .63);
        star(start * w, head, 3, "#f3ffff");
        for (let k = 0; k < 17; ++k) {
          const f = start - k * .006;
          const y = yAt(f) + .46 * k * sin(k * 89 + time * 4.3);
          c.globalAlpha = .66 * (1 - k / 17);
          c.fillStyle = color;
          c.fillRect(f * w, y, 1.6, 1.6);
        }
        c.globalAlpha = 1;
      }
      c.restore();
    }

    function field(frame) {
      if (fields.has(frame)) return fields.get(frame);
      const stations = new Map(), places = new Map();
      const tied = frame[0]?.rank === frame.at(-1)?.rank;
      for (let i = 0; i < frame.length; i++) {
        const { row, rank } = frame[i];
        if (!stations.has(rank)) stations.set(rank, frame.length === 1 ? .63 :
          tied ? .5 : 1 - (i / (frame.length - 1)) ** .77);
        places.set(row, stations.get(rank));
      }
      fields.set(frame, places);
      return places;
    }
    function stream(state, selected) {
      const { time, tick, fraction, event, age } = state;
      const frame = race.frames[tick], next = race.frames[tick + 1];
      const joined = tick < race.end && race.times[tick + 1] - race.times[tick] <= 45;
      const progress = joined ? clamp((fraction - race.positions[tick]) /
        (race.positions[tick + 1] - race.positions[tick])) : 0;
      const small = w < 525, busy = frame.length > 25;
      currents(time);
      const length = small ? .79 : .80;
      // Once the formation arrives the camera tracks it. Only the real
      // ordering moves pilots along the course. Depth is stable per pilot.
      const start = (1 - length) / 2 - .22 * (state.entry || 0) ** 3;
      const last = race.frames[tick - 1];
      const encounter = event && age < 1.6 && tick === event.tick;
      const current = field(frame), after = joined && field(next);
      const entering = joined && (race.stops || race.featured).find(e => e.tick === tick + 1);
      // At a featured pass, animate the two rivals on the date it happened.
      const staged = entering && ["pass", "rise", "fall"].includes(entering.kind);
      const crossing = encounter && last?.length && ["pass", "rise", "fall"].includes(event.kind);
      const previous = crossing && field(last);
      const t = crossing ? clamp((age - .12) / 1.07) : 1;
      const easing = t * t * (3 - 2 * t);
      for (const entry of frame) {
        const row = entry.row, { seed, color } = racers.suit(row);
        const driver = encounter && event.entry.row === row;
        const partner = encounter && event.donor === row;
        const followed = race.following(row);
        const hero = row === selected || followed || driver || partner;
        const featured = entry.rank === 1 || hero;
        let place = current.get(row);
        if (!staged && after && after.has(row)) place += (after.get(row) - place) * progress;
        if (previous && previous.has(row)) place += (previous.get(row) - place) * (1 - easing);
        const f = start + length * place;
        const stride = time * (7.8 + row.slot % 5 * .44) + row.slot;
        const z = .91 * sin(seed % 719);
        const track = trackY(f);
        const x = w * f, y = track + z * spread * .77;
        const size = (small ? 13.7 : 18.2) * (1 + .072 * z) * (busy ? .79 : 1) *
          (featured ? 1.08 : 1);
        const alpha = selected && !hero ? .67 : !hero && z < -.6 ? .84 : 1;
        const p = { x, y, z, size, row, entry, color, bright: featured, alpha, stride,
          spotlight: !!(driver || partner || followed), followed, driver, partner };
        actors.push(p);
      }
      // The outgoing version may be behind the family representative.
      // Show it briefly at its real position and never mint an extra rank.
      if (encounter && event.donor && !current.has(event.donor)) {
        const e = race.stats.frames[tick].find(e => e.row === event.donor);
        if (e) {
          const i = frame.findIndex(point => point.rank >= e.rank);
          const front = i === 0 ? 1 : current.get(frame[i < 0 ? frame.length - 1 : i - 1].row);
          const back = i < 0 ? 0 : current.get(frame[i].row);
          const f = start + length * (front + back) / 2;
          actors.push({ x: w * f, y: trackY(f) + spread * .76, z: .5, size: small ? 14 : 19,
            row: e.row, entry: e, color: racers.color(e.row), bright: true, alpha: 1 - clamp((age - 1) / .6),
            stride: 0, spotlight: true, ghost: true });
        }
      }
      // Avoid collisions perpendicular to the course. Do not slide a
      // lower-ranked pilot past a better one while placing their sprites.
      for (let pass = 0; pass < 4; pass++) {
        let moved = false;
        for (let i = 0; i < actors.length; ++i) {
          const p = actors[i];
          for (let j = i - 1; j >= 0; j--) {
            const q = actors[j], reach = (p.size + q.size) * .55;
            const dx = p.x - q.x;
            if (abs(dx) >= reach) continue;
            const dy = p.y - q.y, wanted = Math.sqrt(reach * reach - dx * dx);
            if (abs(dy) >= wanted) continue;
            const offset = (dy >= 0 ? 1 : -1) * (wanted - abs(dy)) * .5;
            if (abs(offset) < .01) continue;
            moved = true;
            p.y += offset;
            q.y -= offset;
          }
          const y = max(42, min(h - 38, p.y));
          if (y !== p.y) moved = true;
          p.y = y;
        }
        if (!moved) break;
      }
      for (const p of actors) {
        const { x, y, size, stride, color } = p;
        p.y -= abs(sin(stride)) * size * .21;
        p.tilt = .083 * cos(stride * 2);
        const distance = size * (1.9 + .42 * sin(stride * .6));
        const tail = x - distance;
        const trail = c.createLinearGradient(tail, y, x, y);
        trail.addColorStop(0, color + "00");
        trail.addColorStop(.8, color);
        trail.addColorStop(1, "#faffff");
        c.globalAlpha = p.alpha;
        c.lineWidth = p.bright ? 2.1 : 1.3;
        c.strokeStyle = trail;
        c.beginPath();
        c.moveTo(tail, y + distance * .43);
        c.quadraticCurveTo(x - .3 * distance, y + distance * .35, x, y + size * .28);
        c.stroke();
        // A small constellation follows the feet, never a separate lane.
        glow(x, y, size * 1.55, color, p.bright ? .8 : .54);
        for (let i = 0; i < (busy ? 2 : 4); i++) {
          const a = stride * .34 + i * 1.87;
          const d = size * (.63 + .14 * sin(3 * a));
          const px = x + d * cos(a), py = p.y + d * (.65 * sin(a) - .32 * cos(a));
          c.globalAlpha = p.alpha * (.71 + .25 * cos(a + i));
          if (!i) {
            glow(px, py, 5.4, color, .97);
            star(px, py, p.bright ? 2.6 : 1.93, "#edffff");
          } else {
            c.fillStyle = color;
            c.fillRect(px, py, i === 2 ? 1.6 : 1.2, i === 2 ? 1.6 : 1.2);
          }
        }
        for (let j = 1; j < 9; j++) {
          const a = (time * 1.68 + j * .61) % 1;
          c.globalAlpha = (1 - a) * p.alpha;
          star(x - distance * a, y + .22 * size + a * (.32 * distance + 6 * cos(j * 114)), j % 3 ? 1.1 : 2.1, color);
        }
        c.globalAlpha = 1;
      }
    }
    function pilot(p) {
      const { x, y, size, color, alpha, entry, row } = p;
      if (alpha <= .015) return;
      c.save();
      c.globalAlpha = alpha;
      if (p.dot) {
        glow(x, y, 7, color);
        c.fillStyle = color;
        c.beginPath();
        c.arc(x, y, 2.9, 0, tau);
        c.fill();
      } else {
        const image = racers.get(row, size * scale, p.pose);
        c.translate(x, y);
        c.rotate(p.tilt || 0);
        if (image) {
          c.drawImage(image, -size / 2, -size / 2, size, size);
        } else star(0, 0, size * .33, color);
        if (entry.rank === 1 && !p.ghost && !p.feature) {
          const s = size * .21;
          c.translate(0, -size * .47);
          c.beginPath();
          c.moveTo(-s, -.73 * s);
          c.lineTo(-s * .42, -.32 * s);
          c.lineTo(0, -s * 1.2);
          c.lineTo(s * .42, -.32 * s);
          c.lineTo(s, -.73 * s);
          c.lineTo(.72 * s, .14 * s);
          c.lineTo(-s * .72, .14 * s);
          c.closePath();
          c.strokeStyle = "#9d6127";
          c.lineWidth = 1.3;
          c.fillStyle = gold;
          c.stroke();
          c.fill();
          star(0, -s * 1.1, 2.3, "#fff8db");
        }
      }
      c.restore();
    }

    const clash = (a, b) => a.x < b.x + b.w && b.x < a.x + a.w && a.y < b.y + b.h && b.y < a.y + a.h;
    function captions(selected) {
      const small = w < 518, duel = actors.some(p => p.partner);
      const limit = small ? duel ? 3 : 4 : duel ? 6 : 8, line = small ? 18 : 21;
      c.font = "600 " + (small ? 10 : 11.5) + "px system-ui, sans-serif";
      c.textBaseline = "middle";
      const sorted = [...actors].sort((a, b) => a.entry.rank - b.entry.rank ||
        b.z - a.z);
      const first = sorted.find(a => a.row === selected) || sorted.find(a => a.driver) || sorted.find(a => a.followed) || sorted.find(a => a.spotlight);
      if (first) sorted.unshift(...sorted.splice(sorted.indexOf(first), 1));
      const rival = sorted.findIndex(a => a.partner);
      if (rival > 1) sorted.splice(1, 0, ...sorted.splice(rival, 1));
      const obstacles = actors.filter(a => !a.dot).map(a =>
        ({ x: a.x - a.size * .39, y: a.y - a.size * .4, w: a.size * .78, h: a.size * .8 }));
      for (const p of actors) if (p.panel) obstacles.push(p.panel);
      for (const p of sorted) {
        if (labels.length >= limit) break;
        if ((p.ghost && !p.feature) || p.alpha < .3 || (p.dot && !p.spotlight)) continue;
        const important = p.entry.rank === 1 || p === first || p.partner;
        const key = p.row.slot * 2 + Number(important);
        let title = names.get(key);
        if (title?.entry !== p.entry || title.feature !== p.feature) {
          const text = p.feature || p.entry.name;
          // The card retains the exact published name. Keep family and
          // version legible on the character even in a narrow viewport.
          const maxWidth = small ? min(116, w * .38) : 195;
          const prefix = p.feature ? "" : "#" + p.entry.rank + " ";
          const score = important && !p.feature ? " · " + format(p.entry.score) : "";
          let short = text;
          if (c.measureText(prefix + short + score).width > maxWidth) {
            short = text.replace(/[- ]20\d{6}/g, "").replace(/\s*\([^()]*\)$/, "");
            if (c.measureText(prefix + short + score).width > maxWidth && p.row.family) {
              const version = short.match(/[- ]?v?\d+(?:\.\d+)*/i);
              short = p.row.family + (version ? " " + version[0].replace(/^[- ]/, "") : "");
              if (c.measureText(prefix + short + score).width > maxWidth) short = p.row.family;
            }
          }
          let length = c.measureText(prefix + short + score).width;
          while (short.length > 5 && length > maxWidth) {
            short = short.slice(0, -2) + "…";
            length = c.measureText(prefix + short + score).width;
          }
          title = { short: prefix + short + score, width: length + (small ? 10 : 14),
            entry: p.entry, feature: p.feature };
          names.set(key, title);
        }
        const side = p.size * (p.margin || .5) + 4, ww = title.width;
        const positions = [[-ww / 2, side], [-ww / 2, -side - line - 3],
          [side, -line / 2], [-side - ww, -line / 2]];
        if (duel && p.driver) [positions[0], positions[1]] = [positions[1], positions[0]];
        let placed;
        for (const [dx, dy] of positions) {
          const box = { row: p.row, x: max(5, min(w - ww - 5, p.x + dx)), y: p.y + dy, w: ww, h: line };
          if (box.y < 34 || box.y + line > h - 33 || labels.some(b => clash(b, box))) continue;
          if (duel && box.y < (small ? 80 : 110) && box.x < w * .43) continue;
          if (!placed && (p.spotlight || p.row === selected)) placed = box;
          if (obstacles.some(b => clash(b, box))) continue;
          placed = box;
          break;
        }
        if (!placed) continue;
        labels.push(placed);
        const { x, y } = placed;
        const color = p.entry.rank === 1 && !p.feature ? gold : p.color;
        c.fillStyle = "#061023e8";
        c.strokeStyle = color + (p.bright || p.spotlight ? "b0" : "55");
        c.lineWidth = .8;
        c.beginPath();
        if (c.roundRect) c.roundRect(x, y, ww, line, 5);
        else c.rect(x, y, ww, line);
        c.fill();
        c.stroke();
        c.fillStyle = color;
        c.fillText(title.short, x + (small ? 5 : 7), y + line / 2 + .5);
      }
    }

    function draw(state) {
      const { time, event, age, hover, focus } = state;
      const selected = hover || focus;
      actors = [];
      labels = [];
      c.globalAlpha = 1;
      c.drawImage(space.tile, 0, 0, w, h);
      if (view === "race") drift(time);
      for (const [x, y, r, color] of space.lights) {
        c.globalAlpha = .42 + .36 * sin(2 * time + x);
        star(x, y, r * 1.38, color);
      }
      c.globalAlpha = 1;
      if (view === "race") stream(state, selected);
      else hill(state, selected);
      if (event?.url && event.tick === state.tick && age < 1.6 &&
          !actors.some(a => a.row === event.entry.row) && view === "race") {
        const row = event.entry.row;
        actors.push({ row, entry: event.entry, x: w * .55, y: trackY(.55), z: 1, size: w < 510 ? 18 : 24,
          color: racers.color(row), alpha: 1, ghost: true });
      }
      actions(actors, event, age, w, h, view === "race" && state.playing ? time : 0);
      for (const p of actors) {
        // Product news can differ from the version in that day's rankings.
        // Never print a prior model's score on top of the guest capability.
        if (view === "race" && state.featureLabel && event?.tick === state.tick && p.row === event.entry.row) {
          p.feature = state.featureLabel;
          p.spotlight = true;
        }
        if (p.row === selected) p.spotlight = true;
        if (p.spotlight) {
          if (p.row === selected && p.row !== event?.entry.row) p.alpha = 1;
          glow(p.x, p.y, p.size, p.color, p.alpha * .57);
        }
      }
      actors.sort((a, b) => Number(!!a.spotlight) - Number(!!b.spotlight) || a.z - b.z);
      for (const p of actors) pilot(p);
      captions(selected);
      if (state.seam) {
        // A light breeze separates seasons without drawing a December
        // to January line. Shared star field and clock never rewind.
        const u = 1 - abs(state.seam) / .6;
        const v = state.seam < 0 ? u * .5 : 1 - .5 * u;
        if (view !== "race") {
          c.globalAlpha = .86 * u;
          c.drawImage(space.tile, 0, 0, w, h);
          c.globalAlpha = 1;
        }
        glow(w * (1.5 * v - .25), h * (1 - v), h * .85, "#67cdff", .48 * u);
        for (let i = 0; i < 90; ++i) {
          const a = (i * 159.37 % 11) * .09;
          const x = w * (v * 1.9 - .44 - a * .63 + i % 7 * .06);
          star(x, h * a, (1 + i % 3) * u, i % 2 ? "#92fff5" : "#efdbff");
        }
      }
    }
    function pick(x, y) {
      const label = labels.find(box => x >= box.x && x <= box.x + box.w && y >= box.y && y <= box.y + box.h);
      if (label) return label.row;
      let nearest, distance = Infinity;
      for (let i = actors.length - 1; i >= 0; i--) {
        const p = actors[i];
        const d = Math.hypot(x - p.x, y - p.y);
        if (d < max(14, p.size * .59) && d < distance && !p.ghost) {
          nearest = p.row;
          distance = d;
        }
      }
      return nearest;
    }
    return {
      layout, draw, pick,
      fraction: x => clamp(view === "race" ? x / w : (x - left) / (right - left)),
    };
  };
})(globalThis);

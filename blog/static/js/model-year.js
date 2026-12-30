/* Loaded on demand. Dates are snapshots, never synthetic monthly ranks. */
(function (root) {
  "use strict";

  const day = 86400000;
  const colors = ["#56f5d2", "#ffc05c", "#b99aff", "#68bcff"];
  function chartYears(source) {
    const counts = new Map();
    for (const [stamp] of source.frames) {
      const year = stamp.slice(0, 4);
      counts.set(year, (counts.get(year) || 0) + 1);
    }
    return [...counts.keys()].filter(year => counts.get(year) > 1).sort().reverse();
  }
  function seriesFor(source, year, ties) {
    const dates = [], leaders = [], models = new Map();
    for (const [date, frame] of source.frames) {
      if (!date.startsWith(year + "-")) continue;
      const tick = dates.length;
      dates.push(date);
      const seen = new Map();
      let rank = 0;
      for (let i = 0; i < frame.length; i += 2) {
        const name = source.names[frame[i]], score = frame[i + 1];
        if (!i || !ties || score !== frame[i - 1]) rank = i / 2 + 1;
        const id = name.toLowerCase();
        // A duplicated name has no stable identity in a public export.
        seen.set(id, seen.has(id) ? null : { name, tick, rank, score });
      }
      let leader;
      for (const [id, point] of seen) {
        if (!point) continue;
        if (!models.has(id)) models.set(id, { name: point.name, points: [], firsts: 0, value: 0 });
        const row = models.get(id);
        row.points.push(point);
        if (point.rank === 1) {
          leader ||= row;
          row.firsts++;
        }
        row.value += 1 / point.rank;
      }
      leaders.push(leader);
    }
    const all = [...models.values()].sort((a, b) => b.value - a.value);
    const start = leaders[0], last = leaders.at(-1);
    const winners = [...all].sort((a, b) => b.firsts - a.firsts);
    const often = winners.find(r => r !== start && r !== last && r.firsts);
    const late = winners.find(r => r !== start && r !== last && r !== often &&
      r.points.at(-1).tick === dates.length - 1);
    const picks = [...new Set([start, often, late, last, ...all].filter(Boolean))].slice(0, 4);
    return { dates, all, picks, leaders };
  }
  if (typeof AI_STACK_BROWSER === "undefined" && typeof module === "object" && module.exports) {
    module.exports = { seriesFor, chartYears };
    return;
  }

  function mount({ source, byId, params, ties, format }) {
    const canvas = byId("curve"), ctx = canvas.getContext("2d");
    const date = byId("year-day"), title = byId("year-title"), leader = byId("year-leader");
    const year = byId("year-date"), picker = byId("year-pick"), hints = byId("year-hints");
    const key = byId("chart-key"), motion = root.AIStackMotion;
    const panel = byId("chart"), controller = new AbortController();
    const on = (el, name, fn) => el.addEventListener(name, fn, { signal: controller.signal });
    const years = chartYears(source);
    year.replaceChildren(...years.map(y => new Option(y + " 年", y)));
    year.hidden = years.length < 2;
    if (years.includes(params.get("year"))) year.value = params.get("year");
    let stats, series, positions, layers, grid, ink, width, height, ratio, left, right;
    let progress = 1, current = -1, focus = -1, tracked = null, cursor = false, clock = 0;
    const dots = colors.map(color => {
      const img = document.createElement("canvas");
      img.width = img.height = 64;
      const g = img.getContext("2d"), glow = g.createRadialGradient(32, 32, 0, 32, 32, 32);
      for (const [s, c] of [[0, "#fff"], [.09, "#fff"], [.19, color], [.36, color + "78"], [1, color + "00"]]) glow.addColorStop(s, c);
      g.fillStyle = glow;
      g.fillRect(0, 0, 64, 64);
      return img;
    });
    // Render the mist and its dust once per colour. The frame loop scales the
    // same small sprite with the pulse, without per-particle DOM or blur.
    const mist = colors.map((color, i) => {
      const img = document.createElement("canvas");
      img.width = 176;
      img.height = 88;
      const g = img.getContext("2d");
      g.save();
      g.scale(2, 1);
      const halo = g.createRadialGradient(44, 44, 0, 44, 44, 44);
      halo.addColorStop(0, color + "62");
      halo.addColorStop(.45, color + "24");
      halo.addColorStop(1, color + "00");
      g.fillStyle = halo;
      g.fillRect(0, 0, 88, 88);
      g.restore();
      for (let j = 0; j < 52; j++) {
        const t = (j * .618033 + .13 * i) % 1;
        const x = 100 - Math.sin(j * 74.83) * t * 78;
        const y = 44 + Math.cos(j * 17.1 + i) * t * 33;
        const r = j % 9 === 0 ? 6 : 2 + (j % 5) * .5;
        g.globalAlpha = 1 - t * .84;
        g.drawImage(dots[i], x - r, y - r, 2 * r, 2 * r);
      }
      return img;
    });

    function surface(paint) {
      const image = document.createElement("canvas");
      image.width = canvas.width;
      image.height = canvas.height;
      const g = image.getContext("2d");
      g.scale(ratio, ratio);
      paint(g);
      return image;
    }
    // Rasterize once on resize or legend changes. Playback only reveals a
    // slice of this one bitmap and draws the moving light over it.
    function combine() {
      ink = surface(g => {
        for (const [i, layer] of layers.entries()) {
          layer.paint(g, focus < 0 || focus === i ? 1 : .14);
        }
      });
    }
    function layout() {
      width = canvas.clientWidth;
      height = canvas.clientHeight;
      if (!width || !height) return;
      ratio = Math.min(2, root.devicePixelRatio || 1);
      canvas.width = Math.round(width * ratio);
      canvas.height = Math.round(height * ratio);
      ctx.setTransform(ratio, 0, 0, ratio, 0, 0);
      left = width < 500 ? 38 : 48;
      right = width - 27;
      const top = 27, bottom = height - 33, dates = stats.dates;
      const times = dates.map(d => Date.parse(d) / day);
      const span = times.at(-1) - times[0];
      positions = times.map(d => span ? left + (right - left) * (d - times[0]) / span : (left + right) / 2);
      const worst = Math.max(5, ...series.flatMap(r => r.points.map(p => p.rank)));
      const step = Math.ceil((worst - 1) / 4);
      const y = rank => top + (rank - 1) * (bottom - top) / (step * 4);
      grid = surface(g => {
        g.font = "11px ui-monospace, monospace";
        g.textBaseline = "middle";
        for (let i = 0; i <= 4; i++) {
          const value = step * i + 1;
          g.fillStyle = "#9cb1c9";
          g.fillText("#" + value, 3, y(value));
          g.fillStyle = "#91c9ff20";
          g.fillRect(left, y(value), right - left, 1);
        }
        g.textAlign = "center";
        let prev = -100;
        for (let i = 0; i < dates.length; i++) {
          const x = positions[i];
          if (i !== dates.length - 1 && (x - prev < Math.max(66, width / 10) || right - x < 62)) continue;
          g.fillStyle = "#9cb1c9";
          g.fillText(dates[i].slice(5), x, height - 11);
          g.fillStyle = "#91c9ff13";
          g.fillRect(x, top, 1, bottom - top);
          prev = x;
        }
      });
      layers = series.map((row, i) => {
        const color = colors[i], points = row.points.map(p => ({
          ...p, x: positions[p.tick], y: y(p.rank),
        }));
        const path = new Path2D(), samples = [];
        for (let j = 0; j < points.length; j++) {
          const a = points[j - 1], b = points[j];
          if (a && a.tick + 1 === b.tick && times[b.tick] - times[a.tick] <= 45) {
            const mid = (a.x + b.x) / 2;
            path.bezierCurveTo(mid, a.y, mid, b.y, b.x, b.y);
            // Sample the same cubic for moving light only. Text is read
            // exclusively from the two observed endpoints in row.points.
            for (let s = 1; s < 12; s++) {
              const t = s / 12, u = 1 - t;
              samples.push({ x: u ** 3 * a.x + 3 * t * u * mid + t ** 3 * b.x,
                y: a.y + (b.y - a.y) * t * t * (3 - 2 * t) });
            }
          } else path.moveTo(b.x, b.y);
          samples.push(b);
        }
        function paint(g, weight) {
          g.strokeStyle = color;
          g.lineCap = "round";
          g.lineJoin = "round";
          for (const [size, alpha] of [[13, .036], [6, .12], [1.8, .95]]) {
            g.lineWidth = size;
            g.globalAlpha = alpha * weight;
            g.stroke(path);
          }
          for (const [index, p] of points.entries()) {
            const first = p.rank === 1 && points[index - 1]?.rank !== 1;
            const size = first ? 17 : width < 600 ? 6 : 9;
            g.globalAlpha = (first ? .87 : .57) * weight;
            g.drawImage(dots[i], p.x - size / 2, p.y - size / 2, size, size);
          }
        }
        return { paint, samples, points: new Map(points.map(p => [p.tick, p])) };
      });
      combine();
      draw();
    }
    function closest(x) {
      let lo = 0, hi = positions.length - 1;
      while (lo < hi) {
        const mid = (lo + hi) >> 1;
        if ((positions[mid] + positions[mid + 1]) / 2 < x) lo = mid + 1;
        else hi = mid;
      }
      return lo;
    }
    function read(index) {
      if (index === current) return;
      current = index;
      const stamp = stats.dates[index];
      date.textContent = stamp;
      const winner = stats.leaders[index];
      const name = winner?.name || "同名配置无法区分";
      if (leader.lastElementChild.textContent !== name) {
        leader.lastElementChild.textContent = name;
        leader.disabled = !winner;
        leader.title = winner ? "追踪 " + name : name;
      }
      leader.setAttribute("aria-pressed", String(!!winner && winner === tracked));
      const labels = [];
      for (const [i, layer] of layers.entries()) {
        const value = layer.points.get(index);
        const first = series[i].points[0], last = series[i].points.at(-1);
        const text = value ? "第 " + value.rank + " 名 · " + format(value.score) :
          index < first.tick ? stats.dates[first.tick].slice(5) + " 首次记录" :
          index > last.tick ? stats.dates[last.tick].slice(5) + " 末次 · 第" + last.rank + "名" :
          "当期无可比记录";
        const label = key.children[i].lastElementChild;
        if (label.textContent !== text) label.textContent = text;
        labels.push(series[i].name + " " + text);
      }
      canvas.setAttribute("aria-valuenow", String(index + 1));
      canvas.setAttribute("aria-valuetext", stamp + "，当期榜首 " + name + "，" + labels.join("，"));
    }
    function draw(dt = 0) {
      if (!grid || !width || !height) return;
      clock += dt;
      if (!motion.enabled) progress = 1;
      else progress = Math.min(1, progress + dt / 5.4);
      const cut = left + (right - left) * progress;
      const done = progress === 1;
      if (!cursor) {
        let index = done ? positions.length - 1 : closest(cut);
        if (index && positions[index] > cut) index--;
        read(index);
      }
      const state = done ? "ready" : "drawing";
      if (panel.dataset.phase !== state) panel.dataset.phase = state;
      ctx.clearRect(0, 0, width, height);
      ctx.drawImage(grid, 0, 0, width, height);
      ctx.save();
      if (!done) {
        ctx.beginPath();
        ctx.rect(0, 0, cut + 2, height);
        ctx.clip();
      }
      ctx.drawImage(ink, 0, 0, width, height);
      ctx.restore();
      const pointer = cursor ? positions[current] : cut;
      if (cursor || !done) {
        ctx.fillStyle = "#bbfaff56";
        ctx.fillRect(pointer, 13, 1, height - 41);
      }
      ctx.globalCompositeOperation = "lighter";
      for (const [i, layer] of layers.entries()) {
        if (focus >= 0 && focus !== i) continue;
        const { samples } = layer;
        if (samples[0].x > cut) continue;
        let last = samples.length - 1, lo = 0;
        if (samples[last].x > cut) {
          while (lo < last) {
            const mid = (lo + last + 1) >> 1;
            if (samples[mid].x > cut) last = mid - 1;
            else lo = mid;
          }
        }
        const dot = dots[i];
        const head = cursor ? layer.points.get(current) : samples[last];
        if (head && (done || cut - head.x < 12)) {
          const live = cursor || cut - head.x < 12;
          const pulse = Math.sin(clock * 2.6 + i) * 1.8;
          const radius = live ? (width < 600 ? 12 : 17) + pulse : 9;
          if (live) {
            const w = (width < 600 ? 74 : 122) + pulse * 4;
            ctx.globalAlpha = done && !cursor ? .44 : .8;
            ctx.drawImage(mist[i], head.x - w * .57, head.y - w * .25, w, w * .5);
          }
          ctx.globalAlpha = live ? .8 : .53;
          ctx.drawImage(dot, head.x - radius, head.y - radius, radius * 2, radius * 2);
          ctx.drawImage(dot, head.x - radius * 1.35, head.y - 1.7, radius * 2.7, 3.4);
        }
        const total = Math.min(28, Math.ceil(last / 7));
        for (let s = 0; s < total; s++) {
          const t = (s * .618 + clock * .066 * (1 + i * .12)) % 1;
          const pos = samples[Math.floor(t * last)], star = s % 7 === 0;
          const size = star ? 15 : 5;
          const y = pos.y + (star ? 0 : Math.sin(s * 41 + clock * 1.8) * (3 + s % 8));
          ctx.globalAlpha = (star ? .8 : .68) * Math.sin(Math.PI * t);
          if (s === 0 && width > 500) ctx.drawImage(mist[i], pos.x - 50, y - 22, 88, 44);
          ctx.drawImage(dot, pos.x - size / 2, y - size / 2, size, size);
          if (star) ctx.drawImage(dot, pos.x - 15, y - 1.4, 30, 2.8);
        }
      }
      ctx.globalAlpha = 1;
      ctx.globalCompositeOperation = "source-over";
    }
    function replay() {
      cursor = false;
      progress = motion.enabled ? 0 : 1;
      current = -1;
      draw();
    }
    function publish() {
      const url = new URL(location.href);
      if (years.length > 1) url.searchParams.set("year", year.value);
      if (tracked) url.searchParams.set("track", tracked.name);
      else url.searchParams.delete("track");
      history.replaceState(null, "", url);
    }
    function legends() {
      series = tracked ? [tracked, ...stats.picks.filter(r => r !== tracked)].slice(0, 4) : stats.picks;
      focus = -1;
      key.replaceChildren();
      for (const [i, row] of series.entries()) {
        const button = document.createElement("button");
        button.type = "button";
        button.style.setProperty("--line", colors[i]);
        button.setAttribute("aria-pressed", "false");
        const name = document.createElement("strong");
        name.textContent = row.name;
        button.title = row.name + " · " + row.points.length + " 期有记录";
        button.append(name, document.createElement("span"));
        button.onclick = () => {
          focus = focus === i ? -1 : i;
          for (const [pos, node] of [...key.children].entries()) {
            node.setAttribute("aria-pressed", String(focus === pos));
          }
          combine();
          draw();
        };
        key.append(button);
      }
      current = -1;
      progress = motion.enabled ? 0 : 1;
      cursor = false;
      layout();
    }
    const normal = name => name.toLowerCase().normalize("NFKC").replace(/[- _()]/g, "");
    function matches() {
      const q = normal(picker.value);
      const found = [];
      for (const row of stats.all) {
        if (!q || normal(row.name).includes(q)) found.push(row);
        if (found.length === 12) break;
      }
      hints.replaceChildren(...found.map(row => new Option(row.name, row.name)));
      return found;
    }
    function choose(next) {
      if (tracked === next) return;
      tracked = next;
      picker.value = next?.name || "";
      picker.setCustomValidity("");
      publish();
      legends();
    }
    function season(target) {
      stats = seriesFor(source, year.value, ties);
      tracked = stats.all.find(r => r.name === target);
      picker.value = tracked?.name || "";
      title.textContent = year.value + " · " + stats.dates.length + " 期";
      canvas.setAttribute("aria-valuemax", String(stats.dates.length));
      matches();
      legends();
    }
    on(year, "change", () => { season(); publish(); });
    on(picker, "input", event => {
      if (event.isComposing) return;
      picker.setCustomValidity("");
      matches();
      if (!picker.value) choose(null);
      else {
        const selected = stats.all.find(r => r.name === picker.value);
        if (selected) choose(selected);
      }
    });
    on(picker, "keydown", event => {
      if (event.key !== "Enter" || event.isComposing) return;
      event.preventDefault();
      const found = matches();
      const exact = stats.all.find(r => normal(r.name) === normal(picker.value));
      if (found.length || exact) choose(exact || found[0]);
      else {
        picker.setCustomValidity("当年未找到该型号，请更换关键词。");
        picker.reportValidity();
      }
    });
    function inspect(index) {
      if (cursor && index === current) return;
      progress = 1;
      cursor = true;
      read(Math.min(positions.length - 1, Math.max(0, index)));
      draw();
    }
    function point(event) {
      const rect = canvas.getBoundingClientRect();
      inspect(closest((event.clientX - rect.left) * width / rect.width));
    }
    on(leader, "click", () => {
      const at = current, winner = stats.leaders[at];
      if (!winner) return;
      choose(tracked === winner ? null : winner);
      inspect(at);
    });
    on(canvas, "pointerdown", point);
    on(canvas, "pointermove", event => {
      if (event.buttons || (event.pointerType === "mouse" && progress === 1)) point(event);
    });
    // Retain the inspected date when crossing from the plot to the leader
    // button. Otherwise that click would always track the latest champion.
    on(canvas, "keydown", event => {
      if (event.key === "Escape") {
        cursor = false;
        progress = 1;
        draw();
        return;
      }
      const target = { ArrowLeft: current - 1, ArrowRight: current + 1, Home: 0, End: positions.length - 1 };
      if (Object.hasOwn(target, event.key)) {
        event.preventDefault();
        inspect(target[event.key]);
      }
    });
    on(byId("replay"), "click", replay);
    on(root, "ai-stack:motion", () => draw());
    season(params.get("track"));
    const size = new ResizeObserver(() => {
      if (canvas.clientWidth !== width || canvas.clientHeight !== height ||
          ratio !== Math.min(2, root.devicePixelRatio || 1)) layout();
    });
    size.observe(canvas);
    const detach = motion.watch(canvas, draw);
    return {
      destroy() {
        detach();
        controller.abort();
        size.disconnect();
        key.replaceChildren();
        hints.replaceChildren();
      },
    };
  }
  root.AIStackYear = { mount };
})(globalThis);

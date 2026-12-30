/* Same-window keyword exploration. Each canonical event contributes at most once per word. */
(function (root, factory) {
  const api = factory();
  if (typeof AI_STACK_BROWSER === "undefined" && typeof module === "object" && module.exports) module.exports = api;
  else root.AIStackKeywords = api;
})(globalThis, function () {
  "use strict";

  const HOUR = 3600000;
  const KINDS = { title: "仅标题", excerpt: "原文节选", abstract: "论文摘要",
    analysis: "要点解读", rewrite: "原文整理", article: "正文" };
  // Low, signature and highlight hues. A word keeps its hue at every scale.
  const INKS = [
    ["#08afbf", "#46f2d2", "#b2fff1"],
    ["#765af2", "#ac94ff", "#e3cdff"],
    ["#ed733e", "#ffb65d", "#ffe8a1"],
    ["#3772f5", "#67bfff", "#bbecff"],
  ];
  const COLORS = INKS.map((ink) => ink[1]);
  const norm = (value) => value.normalize("NFC").trim().replace(/[‐‑‒–—]/gu, "-").toLowerCase();
  const day = (timestamp, hourly = false) => {
    const local = new Date(timestamp + 8 * HOUR).toISOString();
    return hourly ? local.slice(11, 16) : local.slice(5, 10).replace("-", "/");
  };
  const signed = (n) => (n > 0 ? "+" : "") + n.toFixed(1);
  const countPair = (line, basis) =>
    `${basis.previous.total ? line.previous : "—"} → ${basis.current.total ? line.current : "—"}`;
  const groupFor = (state) => {
    if (["emerging", "returning"].includes(state)) return "new";
    if (state === "rising") return "rising";
    return "other";
  };

  function canonicalWords(requested, choices) {
    return [...new Set(requested.map((word) => {
      const matches = choices.filter((term) => norm(term) === norm(word));
      return matches.length === 1 ? matches[0] : word;
    }))];
  }

  // All charts, matrices and keyword lists read the same ranked candidates.
  // A single observation may be a useful lead but never a new trend.
  const isBrand = (name, kinds) => ["机构", "品牌"].includes(kinds?.get(name));

  function ranking(items, group, kinds) {
    if (group === "all") return items;
    // Partition before taking the first twenty. A busy news cycle about
    // institutions should not displace a technical term from the list.
    items = items.filter(({ name }) => isBrand(name, kinds) === (group === "brands"));
    if (group === "popular" || group === "brands") {
      items.sort((a, b) => b.current - a.current || b.sources - a.sources);
      return group === "popular" ? items.slice(0, 20) : items;
    }
    if (group === "watch") return items.filter((item) => item.state === "watch");
    return items.filter((item) => groupFor(item.state) === group);
  }

  function earlyLeads(data, group, length, kinds) {
    if (group !== "new" || length >= 5) return [];
    const days = data.window === "24h" ? 1 : parseInt(data.window, 10);
    const start = Date.parse(data.basis.as_of) - days * 24 * HOUR;
    return data.discovery.filter((row) => !isBrand(row.name, kinds) && row.state === "watch" && row.current < 3
      && row.previous === 0 && Date.parse(row.first) >= start).slice(0, 5 - length);
  }

  // Count joint events separately from a word's full-window total. Prefer
  // product/version detail over catch-all subjects without changing ranks.
  function relatedWords(records, topic, candidates, kinds) {
    const counts = new Map();
    for (const row of records) {
      for (const name of new Set(row.terms)) {
        if (name !== topic) counts.set(name, (counts.get(name) || 0) + 1);
      }
    }
    const tier = (name) => {
      const kind = kinds.get(name);
      if (["版本", "工具", "平台", "协议"].includes(kind)) return 0;
      if (isBrand(name, kinds)) return 3;
      if (kind === "领域") return 2;
      return 1;
    };
    return candidates.filter(({ name }) => counts.has(name))
      .map(({ name, current }) => ({ name, count: counts.get(name), current }))
      .sort((a, b) => tier(a.name) - tier(b.name) || b.count - a.count);
  }

  function titleMatch(title, key) {
    if (!key) return false;
    const text = norm(title);
    let at = text.indexOf(key);
    while (at !== -1) {
      const left = at > 0 && /[a-z0-9]/u.test(text[at - 1]) && /^[a-z0-9]/u.test(key);
      const right = /[a-z0-9]$/u.test(key) && /[a-z0-9]/u.test(text[at + key.length] || "");
      if (!left && !right) return true;
      at = text.indexOf(key, at + 1);
    }
    return false;
  }

  function series(rows, words, asOf, windowName, metric = "index", subjects = []) {
    const end = Date.parse(asOf);
    const hourly = windowName === "24h";
    const size = hourly ? HOUR : 24 * HOUR;
    const span = hourly ? 24 : parseInt(windowName, 10);
    const start = end - size * span * 2;
    const buckets = Array.from({ length: 2 * span }, () => []);
    // A curated topic can have zero hits across the entire 60-day history.
    // Keep its definition stable even if a headline names a related product.
    const known = new Set(subjects);
    rows.forEach((row) => {
      row.terms.forEach((name) => known.add(name));
      const at = Date.parse(row.at);
      if (at < start || at > end) return;
      buckets[Math.min(buckets.length - 1, Math.floor((at - start) / size))].push(row);
    });
    const totals = buckets.map((bucket) => bucket.length);
    // Build all exact-match series in one traversal, including empty bins.
    // Free-text comparisons alone need a separate headline search.
    const indexed = new Map(words.filter((name) => known.has(name)).map((name) =>
      [name, buckets.map(() => [])]));
    buckets.forEach((bucket, i) => {
      for (const row of bucket) {
        for (const name of new Set(row.terms)) indexed.get(name)?.[i].push(row);
      }
    });
    let maximum = 0;
    const lines = words.map((name, index) => {
      const key = norm(name);
      const custom = !known.has(name);
      const evidence = indexed.get(name)
        || buckets.map((bucket) => bucket.filter((row) => titleMatch(row.title, key)));
      const counts = evidence.map((items) => items.length);
      const values = counts.map((count, i) => {
        if (!totals[i]) return null;
        const value = metric === "count" ? count : count / totals[i];
        maximum = Math.max(maximum, value);
        return value;
      });
      const sum = (a, b) => counts.slice(a, b).reduce((total, n) => total + n, 0);
      return { name, custom, counts, values, evidence, color: COLORS[index],
        previous: sum(0, span), current: sum(span) };
    });
    // One maximum across ALL words AND both periods, never a local peak per line.
    if (metric === "index") {
      lines.forEach((line) => {
        line.values = line.values.map((value) => (
          value === null ? null : Math.round(100 * value / (maximum || 1))
        ));
      });
    }
    const ceiling = metric === "index" ? 100 : Math.max(4, Math.ceil(maximum / 4) * 4);
    return { lines, totals, span, start, size, hourly, ceiling };
  }

  function checkedTraces(rows, data) {
    const terms = data.discovery.map((entry) => entry.name);
    const all = series(rows, terms, data.basis.as_of, data.window, "count");
    const sum = (values) => values.reduce((total, n) => total + n, 0);
    if (sum(all.totals.slice(0, all.span)) !== data.basis.previous.total
        || sum(all.totals.slice(all.span)) !== data.basis.current.total) {
      throw new Error("window totals");
    }
    const traces = new Map();
    all.lines.forEach((line, i) => {
      const entry = data.discovery[i];
      const sources = new Set(line.evidence.slice(all.span).flat().map((row) => row.source));
      if (line.custom || traces.has(line.name) || line.previous !== entry.previous
          || line.current !== entry.current || sources.size !== entry.sources) {
        throw new Error("keyword totals");
      }
      traces.set(line.name, line.values.slice(all.span));
    });
    return traces;
  }

  function node(tag, css, text) {
    const item = document.createElement(tag);
    if (css) item.className = css;
    if (text !== undefined) item.textContent = text;
    return item;
  }

  function svg(parent, tag, attrs, value) {
    const el = document.createElementNS("http://www.w3.org/2000/svg", tag);
    Object.entries(attrs).forEach(([key, item]) => el.setAttribute(key, String(item)));
    if (value !== undefined) el.textContent = value;
    parent.append(el);
    return el;
  }

  // Monotone Hermite interpolation for uniformly spaced bins. Slopes vanish at
  // a turn or plateau. The Bézier handles never leave the two samples' range.
  function curvePath(points, trail) {
    if (!points.length) return "";
    const slope = points.slice(1).map((p, i) => p[1] - points[i][1]);
    const tangent = points.map((_, i) => {
      if (!i) return slope[0] || 0;
      if (i === slope.length) return slope[i - 1];
      const a = slope[i - 1], b = slope[i];
      return a * b > 0 ? 2 * a * b / (a + b) : 0;
    });
    const pos = (x, y) => Math.round(x * 1000) / 1000 + "," + Math.round(y * 1000) / 1000;
    let d = "M" + pos(...points[0]);
    if (trail) trail.push(points[0].slice(0, 2));
    for (let i = 1; i < points.length; i++) {
      const [x0, y0] = points[i - 1], [x1, y1] = points[i];
      const dx = (x1 - x0) / 3;
      const a = y0 + tangent[i - 1] / 3, b = y1 - tangent[i] / 3;
      if (y0 === y1) d += " L" + pos(x1, y1);
      else d += " C" + pos(x0 + dx, a) + " " + pos(x1 - dx, b) + " " + pos(x1, y1);
      // Cache the same cubic for the light trails. Uniform x handles make x(t)
      // linear. No SVG geometry queries or layout reads on the frame clock.
      if (!trail) continue;
      const steps = Math.max(1, Math.ceil(Math.hypot(x1 - x0, y1 - y0) / 1.5));
      for (let k = 1; k <= steps; k++) {
        const t = k / steps, u = 1 - t;
        const y = u ** 3 * y0 + 3 * u * t * (u * a + t * b) + t ** 3 * y1;
        trail.push([x0 + (x1 - x0) * t, y]);
      }
    }
    return d;
  }

  function trace(values, x, y, floor, trails) {
    const runs = [];
    values.forEach((v, i) => {
      if (v === null) return;
      if (values[i - 1] == null) runs.push([]);
      runs.at(-1).push([x(i), y(v), i]);
    });
    let stroke = "", area = "";
    const markers = [];
    const max = Math.max(0, ...values);
    for (const run of runs) {
      const trail = trails && run.length > 1 && run.some(([, cy]) => cy < floor) ? [] : null;
      const d = curvePath(run, trail);
      if (trail) trails.push(trail);
      if (run.length > 1) {
        stroke += d;
        area += d + ` L${run.at(-1)[0]},${floor} L${run[0][0]},${floor} Z`;
      }
      for (const [cx, cy, i] of run) {
        const peak = max > 0 && values[i] === max && values[i + 1] !== max;
        if (peak || run.length === 1 || values.length <= 14) {
          markers.push({ cx, cy, peak, lone: run.length === 1 });
        }
      }
    }
    return { stroke, area, markers };
  }

  let paintId = 0;
  function ramp(defs, id, attrs, stops) {
    const gradient = svg(defs, "linearGradient", { id, ...attrs });
    stops.forEach(([offset, color, alpha = 1]) => {
      svg(gradient, "stop", { offset, "stop-color": color, "stop-opacity": alpha });
    });
    return `url(#${id})`;
  }

  function miniPlot(parent, counts, width = 66, height = 24) {
    const chart = svg(parent, "svg", {
      class: "kw-mini", viewBox: `0 0 ${width} ${height}`, "aria-hidden": "true",
    });
    const maximum = Math.max(1, ...counts);
    const step = width / counts.length;
    const line = trace(counts, (i) => (i + .5) * step,
      (count) => height - 3 - count * (height - 6) / maximum, height - 3);
    // A list may contain hundreds of tiny charts. Keep every sample and
    // break, but batch the dots into one path. Save gradients, masks and
    // individual grid lines for the larger, inspectable plots.
    if (height <= 32) {
      chart.classList.add("kw-mini-compact");
      svg(chart, "path", { class: "kw-mini-area", d: line.area, fill: "currentColor", opacity: .34 });
      svg(chart, "path", { class: "kw-mini-ink", d: line.stroke, stroke: "currentColor", fill: "none" });
      let peaks = "";
      for (const { cx, cy, peak, lone } of line.markers) {
        if (!lone && !peak) continue;
        const r = peak ? 1.6 : 1;
        peaks += "M" + (cx - r).toFixed(2) + "," + cy.toFixed(2)
          + "a" + r + "," + r + " 0 1 0 " + (2 * r) + ",0a" + r + "," + r + " 0 1 0 -" + (2 * r) + ",0Z";
      }
      if (peaks) svg(chart, "path", { d: peaks, fill: "currentColor" });
      return;
    }
    const id = "spark-" + ++paintId;
    const defs = svg(chart, "defs", {});
    if (height > 32) {
      const gap = svg(defs, "pattern", { id: id + "-gap", width: 5, height: 5, patternUnits: "userSpaceOnUse" });
      svg(gap, "path", { d: "M0,5 L5,0", stroke: "#91b1cb", opacity: .2 });
      counts.forEach((count, i) => {
        if (count === null) svg(chart, "rect", { x: i * step, y: 3, width: step, height: height - 6,
          fill: `url(#${id}-gap)` });
      });
      for (const y of [3, height / 2, height - 3]) {
        svg(chart, "line", { x1: 0, x2: width, y1: y, y2: y, class: "kw-grid-y" });
      }
    }
    const axis = { gradientUnits: "userSpaceOnUse", x1: 0, x2: 0, y1: 3, y2: height - 3 };
    const fill = ramp(defs, id + "-fill", axis, [[0, "currentColor", .34], [1, "currentColor", .015]]);
    const ink = ramp(defs, id + "-ink", axis,
      [[0, "currentColor"], [.7, "currentColor", .92], [1, "currentColor", .48]]);
    svg(chart, "path", { d: line.area, fill });
    svg(chart, "path", { class: "kw-mini-ink", d: line.stroke, stroke: ink, fill: "none" });
    for (const { cx, cy, peak, lone } of line.markers) {
      if (peak || lone) svg(chart, "circle", { cx, cy, r: peak ? 1.6 : 1, fill: "currentColor" });
    }
  }

  // A shared peak or cursor value gets one ring split between its series,
  // instead of the last word hiding the others at exactly the same point.
  function addPoint(points, cx, cy, index) {
    const key = cx + "," + cy;
    if (!points.has(key)) points.set(key, { cx, cy, indices: [] });
    points.get(key).indices.push(index);
  }

  function ring(parent, { cx, cy, indices }, radius) {
    const count = indices.length;
    const mark = svg(parent, "g", { class: "kw-ring", transform: `translate(${cx} ${cy})` });
    svg(mark, "circle", { r: radius, fill: "#071322", "fill-opacity": .9 });
    indices.forEach((index, i) => {
      const arc = count === 1 ? {} : { pathLength: count, "stroke-dasharray": `.93 ${count - .93}`,
        transform: `rotate(${i * 360 / count - 90})` };
      svg(mark, "circle", { ...arc, "data-curve": index, r: radius, fill: "none",
        stroke: COLORS[index], "stroke-width": count > 1 ? 2.5 : 1.4 });
    });
    svg(mark, "circle", { r: radius * .44, fill: "#fff",
      stroke: count === 1 ? COLORS[indices[0]] : "#c5e9ff", "stroke-width": 1 });
  }

  // Hugo defines AI_STACK_GRAPH_ONLY for /scenarios/. Drop page-specific
  // UI at build time while keeping the same data and matrix code.
  const drawTraces = typeof AI_STACK_GRAPH_ONLY === "undefined" && function drawTraces(group, defs, chart, axis) {
    const { left, right, top, bottom, x, y, step, prefix } = axis;
    const vertical = { gradientUnits: "userSpaceOnUse", x1: 0, x2: 0, y1: bottom, y2: top };
    // One blur pass for all four lines. Clip its output to the observed runs
    // so two neighboring pools of light cannot bridge a missing bucket.
    const filter = svg(defs, "filter", { id: prefix + "-blur", filterUnits: "userSpaceOnUse",
      x: left - 12, y: top - 16, width: right - left + 24, height: bottom - top + 32,
      "color-interpolation-filters": "sRGB" });
    svg(filter, "feGaussianBlur", { stdDeviation: "4.6" });
    const clip = svg(defs, "clipPath", { id: prefix + "-observed" });
    const bands = [];
    for (let i = 0; i < chart.totals.length; i++) {
      if (!chart.totals[i]) continue;
      const first = i;
      while (chart.totals[i + 1]) i++;
      svg(clip, "rect", { x: x(first) - step / 2, width: (i - first + 1) * step,
        y: top - 24, height: bottom - top + 38 });
      bands.push([x(first) - step / 2, (i - first + 1) * step]);
    }
    const cut = svg(group, "g", { "clip-path": `url(#${prefix}-observed)` });
    const areas = svg(cut, "g", { class: "kw-areas" });
    const glow = svg(cut, "g", { class: "kw-bloom", filter: `url(#${prefix}-blur)` });
    const lines = svg(group, "g", { class: "kw-lines" });
    const flares = svg(group, "g", { "clip-path": `url(#${prefix}-observed)` });
    const markers = svg(group, "g", { class: "kw-markers" });
    const layers = [], peakPoints = new Map();
    const compact = right - left < 480;
    const radius = compact ? 5 : 6.5;
    chart.lines.forEach((line, j) => {
      const id = prefix + "-" + j;
      const [base, accent, light] = INKS[j];
      const trails = [];
      const path = trace(line.values, x, y, bottom, trails);
      const stroke = ramp(defs, id + "-ink", vertical,
        [[0, base, .14], [.055, base, .93], [.28, accent], [.86, accent], [1, light]]);
      const fill = ramp(defs, id + "-wash", vertical,
        [[0, base, .02], [.16, base, .16], [.52, base, .31], [.88, accent, .42], [1, light, .55]]);
      const grain = svg(defs, "pattern", { id: id + "-grain", width: 4, height: 5, patternUnits: "userSpaceOnUse" });
      svg(grain, "path", { d: "M2 0V5", stroke: accent, "stroke-width": .65, opacity: .31 });
      svg(grain, "circle", { cx: 2, cy: 2, r: .58, fill: light, opacity: .45 });
      const lightPool = svg(defs, "radialGradient", { id: id + "-peak" });
      svg(lightPool, "stop", { offset: 0, "stop-color": light });
      svg(lightPool, "stop", { offset: .26, "stop-color": accent, "stop-opacity": .46 });
      svg(lightPool, "stop", { offset: 1, "stop-color": base, "stop-opacity": 0 });
      const series = { "data-curve": j };
      const area = svg(areas, "g", series);
      svg(area, "path", { d: path.area, fill });
      svg(area, "path", { d: path.area, fill: `url(#${id}-grain)`, opacity: compact ? .32 : .56 });
      svg(defs, "path", { id, d: path.stroke, fill: "none" });
      const attrs = { ...series, href: "#" + id, stroke };
      svg(glow, "use", attrs);
      const ink = svg(lines, "g", series);
      svg(ink, "use", { href: "#" + id, stroke, class: "kw-rim" });
      svg(ink, "use", { href: "#" + id, stroke, class: "kw-ink" });
      const shine = ramp(defs, id + "-shine", vertical,
        [[0, base, 0], [.08, light, .32], [.28, light, .76], [.76, "#fff", .94], [1, "#fff"]]);
      svg(ink, "use", { href: "#" + id, stroke: shine, class: "kw-flow" });
      const halos = svg(flares, "g", series);
      const dots = svg(markers, "g", series);
      const peaks = path.markers.filter(p => p.peak);
      layers.push({ trails, peaks, ink, accent, light });
      for (const { cx, cy, peak, lone } of path.markers) {
        if (peak) {
          addPoint(peakPoints, cx, cy, j);
          const [start, size] = bands.find(([x, w]) => x <= cx && cx <= x + w);
          const edge = Math.min(cx - start, start + size - cx);
          const beam = { cx, cy, fill: `url(#${id}-peak)` };
          svg(area, "ellipse", { ...beam, cy: (cy + bottom) / 2, rx: Math.min(edge, radius * 14),
            ry: (bottom - cy) / 2 + 10, opacity: .21 });
          svg(area, "ellipse", { ...beam, cy: bottom, rx: Math.min(edge, radius * 9), ry: 9, opacity: .45 });
          svg(halos, "ellipse", { ...beam, rx: Math.min(edge, radius * 4.4), ry: radius * 3.4, opacity: .84 });
          svg(halos, "ellipse", { ...beam, rx: Math.min(edge, radius * 8), ry: 2.1 });
          svg(halos, "ellipse", { ...beam, rx: 1.6, ry: radius * 3.6 });
          continue;
        }
        svg(dots, "circle", { cx, cy, r: lone ? 1.95 : 2.1, fill: accent, stroke: "#081320", "stroke-width": 1 });
      }
    });
    for (const point of peakPoints.values()) ring(markers, point, radius);
    return { layers, bands, peakPoints, radius, compact };
  };

  // Only the moving light is rasterised. The chart, hover and keyboard targets
  // remain SVG/HTML and don't depend on canvas support or the animation clock.
  const animateTraces = typeof AI_STACK_GRAPH_ONLY === "undefined" && function animateTraces(frame, scene, axis) {
    const motion = window.AIStackMotion;
    if (!motion || !scene.peakPoints.size) return;
    const { width, height, top, bottom } = axis;
    const canvas = node("canvas", "kw-sparks");
    const ratio = Math.min(2, window.devicePixelRatio || 1);
    canvas.width = Math.round(width * ratio);
    canvas.height = Math.round(height * ratio);
    const c = canvas.getContext("2d");
    if (!c) return;
    canvas.setAttribute("aria-hidden", "true");
    frame.append(canvas);
    c.scale(canvas.width / width, canvas.height / height);
    c.beginPath();
    for (const [x, w] of scene.bands) c.rect(x, top - 21, w, bottom - top + 21);
    c.clip();
    c.lineCap = "round";
    const stride = scene.compact ? 220 : 197;
    const tail = scene.compact ? 19 : 27;
    const haloSize = scene.compact ? 9 : 13;

    function spark(x, y, radius, color) {
      c.beginPath();
      c.arc(x, y, radius, 0, Math.PI * 2);
      c.fillStyle = color;
      c.fill();
    }
    function streak(track, head, layer, brightness) {
      const i = Math.floor(head);
      const a = track[i], b = track[i + 1] || a;
      if (a[1] >= bottom - 1) return;
      const x = a[0] + (b[0] - a[0]) * (head - i);
      const y = a[1] + (b[1] - a[1]) * (head - i);
      const power = brightness * Math.min(1, (bottom - y) / 15, head / 6, (track.length - head) / 6);
      if (power <= 0) return;
      let px = x, py = y;
      c.strokeStyle = layer.light;
      for (let n = 0; n < tail && i >= n; n++) {
        const [tx, ty] = track[i - n];
        if (ty >= bottom - 1) break;
        const fade = 1 - n / tail;
        c.globalAlpha = power * fade * fade;
        c.lineWidth = .5 + (scene.compact ? 1.35 : 2.1) * fade;
        c.beginPath();
        c.moveTo(px, py);
        c.lineTo(tx, ty);
        c.stroke();
        if (n % 4 === 2) {
          const spread = Math.sin(head * .18 + n) * (2 + .33 * n);
          spark(tx + spread, ty + Math.cos(n) * 5, .6 + .55 * fade, layer.light);
        }
        px = tx;
        py = ty;
      }
      const halo = c.createRadialGradient(x, y, 0, x, y, haloSize);
      halo.addColorStop(0, layer.light);
      halo.addColorStop(.3, layer.accent + "85");
      halo.addColorStop(1, layer.accent + "00");
      c.globalAlpha = power;
      spark(x, y, haloSize, halo);
      spark(x, y, scene.compact ? 1.45 : 2.05, "#fff");
    }
    let time = 0;
    const stop = motion.watch(canvas, dt => {
      time += dt;
      c.clearRect(0, 0, width, height);
      c.globalCompositeOperation = "lighter";
      scene.layers.forEach((layer, j) => {
        if (layer.ink.classList.contains("is-muted")) return;
        const lit = layer.ink.classList.contains("is-lit");
        layer.trails.forEach((track, k) => {
          // Lift a few particles through the area under each trace.
          for (let i = 9; i < track.length; i += scene.compact ? 17 : 11) {
            const [x, y] = track[i];
            if (bottom - y < 9) continue;
            const seed = i * 1.71 + k * 5 + j * .57;
            const phase = (time * (.28 + .1 * Math.sin(seed)) + seed) % 1;
            c.globalAlpha = Math.sin(phase * Math.PI) * (lit ? .96 : .63);
            spark(x, bottom - phase * (bottom - y), .85 + .32 * Math.sin(seed * 7), layer.light);
          }
          const offset = (time * (57 + j * 5) + 37 + 46 * j + 97 * k) % stride;
          for (let at = offset; at < track.length; at += stride) {
            streak(track, at, layer, lit ? 1 : scene.compact ? .58 : .77);
          }
        });
        layer.peaks.forEach(({ cx, cy }, k) => {
          const phase = (time / 2.4 + .17 * j + .31 * k) % 1;
          c.globalAlpha = (1 - phase) ** 2 * .9;
          c.strokeStyle = layer.accent;
          c.lineWidth = 1;
          c.beginPath();
          c.arc(cx, cy, scene.radius * (1 + 1.9 * phase), 0, Math.PI * 2);
          c.stroke();
          const motes = scene.compact ? 7 : 11;
          for (let i = 0; i < motes; i++) {
            const t = (phase + i * .38) % 1;
            const angle = i * 2.4 + j * 1.53 + t * .45;
            const r = scene.radius * (1.45 + t * 3.4);
            c.globalAlpha = Math.sin(t * Math.PI) * .86;
            spark(cx + r * Math.cos(angle), cy + .68 * r * Math.sin(angle), 1.03 - .5 * t, layer.light);
          }
        });
      });
      // Keep the ring segments legible as a light passes the summit.
      c.globalCompositeOperation = "destination-out";
      c.globalAlpha = 1;
      for (const { cx, cy } of scene.peakPoints.values()) spark(cx, cy, scene.radius + 1, "#000");
    });
    return () => { stop(); canvas.remove(); };
  };

  const renderPlot = typeof AI_STACK_GRAPH_ONLY === "undefined" && function renderPlot(frame, chart, metric) {
    const width = Math.max(220, frame.clientWidth);
    const height = frame.clientHeight || 220;
    const left = 32, right = width - 12, top = 28, bottom = height - 32;
    const step = (right - left) / chart.totals.length;
    const x = (i) => left + (i + 0.5) * step;
    const y = (v) => bottom - (bottom - top) * v / chart.ceiling;
    const group = frame.querySelector("svg");
    group.replaceChildren();
    group.setAttribute("viewBox", `0 0 ${width} ${height}`);
    const defs = svg(group, "defs", {});
    const prefix = "kw-" + ++paintId;
    const hatch = svg(defs, "pattern", { id: prefix + "-gap", width: 6, height: 6, patternUnits: "userSpaceOnUse" });
    svg(hatch, "path", { d: "M0,6 L6,0", stroke: "#91b1cb", "stroke-width": .7, opacity: .21 });
    const middle = x(chart.span - .5);
    const dots = svg(defs, "pattern", { id: prefix + "-dots", width: 12, height: 12, patternUnits: "userSpaceOnUse" });
    svg(dots, "circle", { cx: 6, cy: 6, r: .65, fill: "#87b6e4", opacity: .22 });
    svg(group, "rect", { x: left, y: top, width: right - left, height: bottom - top, fill: `url(#${prefix}-dots)` });
    const wash = ramp(defs, prefix + "-band", { x1: 0, x2: 0, y1: 0, y2: 1 },
      [[0, "#30edce", .076], [.55, "#3085ed", .028], [1, "#497cf8", .06]]);
    svg(group, "rect", { x: middle, y: top, width: right - middle, height: bottom - top, fill: wash });
    chart.totals.forEach((volume, i) => {
      if (!volume) svg(group, "rect", {
        x: x(i) - step / 2, y: top, width: step + .1, height: bottom - top, fill: `url(#${prefix}-gap)`,
      });
    });
    for (let i = 0; i <= 4; i++) {
      const value = i * chart.ceiling / 4;
      svg(group, "line", { x1: left, x2: right, y1: y(value), y2: y(value), class: i ? "kw-grid-y" : "kw-floor" });
      svg(group, "line", { x1: left - 3, x2: left + 1, y1: y(value), y2: y(value), class: "kw-tick" });
      svg(group, "text", { x: left - 9, y: y(value) + 3.5, "text-anchor": "end" }, value);
    }
    const ticks = width < 305 ? 3 : width < 480 ? 4 : width < 740 ? 6 : 8;
    for (let i = 0; i <= ticks; i++) {
      const index = Math.round((chart.totals.length - 1) * i / ticks);
      const px = x(index);
      if (Math.abs(px - middle) > step) svg(group, "line", {
        x1: px, x2: px, y1: top, y2: bottom, class: "kw-grid-x",
      });
      svg(group, "line", { x1: px, x2: px, y1: bottom + 1, y2: bottom + 5, class: "kw-tick" });
      if (i > 0 && i < ticks) {
        for (let j = 1; j <= 4; j++) {
          svg(group, "circle", { cx: px, cy: y(j * chart.ceiling / 4), r: 1, fill: "#90caff", opacity: .34 });
        }
      }
      svg(group, "text", { x: px, y: height - 8,
        "text-anchor": i === ticks ? "end" : i ? "middle" : "start" },
      day(chart.start + index * chart.size, chart.hourly));
    }
    svg(group, "line", { x1: middle, x2: middle, y1: top - 6, y2: bottom, class: "kw-divider" });
    svg(group, "path", { d: `M${middle - 3},${top - 8}h6l-3,4Z`, fill: "#60e2cf" });
    svg(group, "text", { x: left, y: 14 }, "上期");
    svg(group, "text", { x: middle + 8, y: 14, class: "kw-current" }, "本期");
    const scene = drawTraces(group, defs, chart, { left, right, top, bottom, x, y, step, prefix });
    const cursor = svg(group, "g", { class: "kw-cursor" });
    const beam = ramp(defs, prefix + "-guide", { x1: 0, x2: 1, y1: 0, y2: 0 },
      [[0, "#54ffe5", .02], [.5, "#83ffeb", .23], [1, "#54ffe5", .02]]);
    const stop = animateTraces(frame, scene, { width, height, top, bottom });
    return { left, step, x, y, top, bottom, cursor, metric, width, height, stop, beam };
  };

  const boardRules = {
    new: "上期未出现，本期至少 3 条。首见优先。",
    rising: "按同渠道占比增幅排序，单位为百分点。",
    popular: "按本期去重事件数取前 20 个词，机构与品牌单列。",
    watch: "样本或覆盖不足，仅列线索。首见优先。",
    brands: "只看机构与品牌，按本期去重事件数排序。",
    all: "含技术主题、标题专名及品牌。右侧为上期 → 本期去重事件数。",
  };

  function mountMatrix(root) {
    const bar = root.querySelector("[data-matrix-words]");
    if (!bar) return null;
    const kinds = new Map(Object.entries(JSON.parse(bar.dataset.kinds)));
    const subjects = JSON.parse(bar.dataset.subjects);
    const peers = bar.querySelector("[data-matrix-peers]");
    const open = bar.querySelector("[data-words-open]");
    const dialog = bar.querySelector("dialog");
    const list = dialog.querySelector("[data-words-list]");
    const tabs = [...dialog.querySelectorAll("[data-board]")];
    let data, center, traces, signal, selection;

    function compareLink(name, comparison) {
      const params = new URLSearchParams({ window: data.window });
      params.append("word", name);
      const others = (comparison || (center ? [center.topic] : [])).filter((word) => word !== name);
      for (const word of others) params.append("word", word);
      const link = node("a", "");
      link.href = bar.dataset.base + "?" + params.toString() + "#kw-heading";
      link.title = others.length ? "与 " + others.join("、") + " 对比趋势" : "查看趋势与证据";
      return link;
    }

    function render(group) {
      const entries = ranking(data.discovery, group, kinds);
      tabs.forEach((tab) => tab.setAttribute("aria-pressed", String(tab.dataset.board === group)));
      dialog.querySelector("[data-words-rule]").textContent = boardRules[group];
      list.replaceChildren();
      if (!entries.length) list.append(node("li", "kw-no-results", "本期没有达到条件的词。"));
      function appendEntry(entry, i, lead = false) {
        const row = node("li", "");
        const link = compareLink(entry.name);
        const kind = kinds.get(entry.name);
        const status = { emerging: "档案首见", returning: "再现", watch: "线索",
          rising: "上升", steady: "稳定", cooling: "降温" }[entry.state];
        const name = node("span", "matrix-word-name");
        name.append(node("strong", "", entry.name), node("small", "",
          [kind, status, entry.sources + " 个渠道"].filter(Boolean).join(" · ")));
        const detail = node("span", "matrix-word-change");
        detail.append(node("b", "", countPair(entry, data.basis) + " 条"));
        if (entry.delta_pp !== null && entry.state !== "watch") {
          detail.append(node("small", "", signed(entry.delta_pp) + " 个百分点"));
        }
        link.append(node("span", "matrix-word-rank", lead || group === "all" ? "·" : String(i + 1).padStart(2, "0")), name);
        miniPlot(link, traces.get(entry.name));
        link.append(detail, node("span", "matrix-word-arrow", "↗"));
        row.append(link);
        list.append(row);
      }
      entries.forEach((entry, i) => appendEntry(entry, i));
      const leads = earlyLeads(data, group, entries.length, kinds);
      if (leads.length) {
        list.append(node("li", "kw-leads", "首见线索 · 本期少于 3 条"));
        leads.forEach((entry, i) => appendEntry(entry, i, true));
      }
      list.scrollTop = 0;
    }

    function show(next, ranking, model) {
      if (!next?.discovery.length || !model.wordTraces || (!ranking.center && !ranking.candidates.length)) {
        if (dialog.open) dialog.close();
        bar.hidden = true;
        data = center = traces = null;
        peers.replaceChildren();
        list.replaceChildren();
        return;
      }
      signal = model.state.brands || isBrand(ranking.center?.topic, kinds) ? "brands" : model.state.signal;
      const key = JSON.stringify([model.state.query, model.state.words]);
      if (data === next && center === ranking.center && traces === model.wordTraces && selection === key) return;
      if (dialog.open) dialog.close();
      list.replaceChildren();
      selection = key;
      data = next;
      center = ranking.center;
      traces = model.wordTraces;
      bar.hidden = false;
      const related = model.related?.get(center?.id) || [];
      const entries = related.length ? related : ranking.candidates;
      if (peers.childElementCount) peers.scrollLeft = 0;
      peers.replaceChildren();
      // Keep explicit comparisons visible even when a user-entered term has
      // no ranked topic. A count here is the whole period, never a co-hit.
      if (model.state.words?.length && !model.state.query) {
        const choices = [...new Set([...model.wordRows.flatMap((row) => row.terms), ...subjects])];
        const words = canonicalWords(model.state.words, choices);
        const chart = series(model.wordRows, words, data.basis.as_of, data.window, "count", subjects);
        peers.append(node("span", "", "对比词"));
        for (const line of chart.lines) {
          const link = compareLink(line.name, words);
          link.style.setProperty("--word-color", line.color);
          link.append(node("strong", "", line.name), node("small", "", countPair(line, data.basis)));
          peers.append(link);
        }
      }
      const label = related.length ? "同现 / 本期" : model.state.query ? "匹配词" : data.trends.length ? "本期词榜" : "本期线索";
      if (entries.length) peers.append(node("span", "", label));
      for (const entry of entries.slice(0, 4)) {
        const link = compareLink(entry.name);
        const value = related.length ? `${entry.count} / ${entry.current}` : `${entry.current} 条`;
        link.append(node("strong", "", entry.name), node("small", "", value));
        if (related.length) link.title += ` · 与${center.topic}同现 ${entry.count} 条，本期共 ${entry.current} 条`;
        link.setAttribute("aria-label", `${entry.name}，${link.title}`);
        peers.append(link);
      }
      open.textContent = `词榜 ${data.discovery.length} ↗`;
    }

    open.onclick = () => {
      const groups = [signal, "new", "rising", "watch", "popular", "brands"].filter((g) => g !== "all" && boardRules[g]);
      const group = groups.find((g) => ranking(data.discovery, g, kinds).length) || "all";
      const period = data.window === "24h" ? "24 小时" : parseInt(data.window, 10) + " 天";
      dialog.querySelector("[data-words-note]").textContent =
        `近 ${period} · ${data.discovery.length} 个候选词 · ${data.trends.length} 个上榜主题。`
        + (center ? `选词和「${center.topic}」对比。` : "选词查看趋势与证据。");
      render(group);
      dialog.showModal();
    };
    for (const tab of tabs) tab.onclick = () => render(tab.dataset.board);
    dialog.querySelector("[data-words-close]").onclick = () => dialog.close();
    dialog.onclick = (event) => {
      if (event.target === dialog || event.target.closest("a")) dialog.close();
    };
    return { kinds, show };
  }

  const mount = typeof AI_STACK_GRAPH_ONLY === "undefined" && function mount(panel, { history, onWords, onHistory, href, formatSourceName }) {
    const get = (key) => panel.querySelector("[data-kw-" + key + "]");
    const status = get("status"), body = get("body"), plot = get("plot"), tip = get("tip");
    const brief = panel.querySelector("[data-first-signals]");
    const input = get("input"), form = get("form"), picker = get("picker");
    const evidence = get("evidence"), note = get("note"), highlights = get("highlights");
    let version = 0, data, rows, words, suggestions, chart, axes, selected = null;
    let defaults, traces;
    let metric = "index", activeGroup, focused, cursor = 0;
    const tabs = [...panel.querySelectorAll("[data-kw-group]")];
    const formatTime = (stamp) => day(stamp) + " " + day(stamp, true);
    const glossary = new Map(Object.entries(JSON.parse(panel.dataset.kwGlossary || "{}")));
    const kinds = new Map([...glossary].map(([name, entry]) => [name, entry.kind]));
    const subjects = [...glossary].filter(([, entry]) => entry.slug).map(([name]) => name);
    function definition(name) {
      const entry = glossary.get(name);
      if (!entry) return null;
      const path = /^[a-z0-9-]+$/u.test(entry.slug || "") ? panel.dataset.kwRoot + entry.slug + "/" : "";
      return { intro: entry.intro, kind: entry.kind, path };
    }
    function explain(line) {
      const wrap = get("intro");
      const entry = definition(line.name);
      const term = node(entry?.path ? "a" : "strong", "", line.name + (entry?.path ? " ↗" : ""));
      if (entry?.path) term.href = entry.path;
      wrap.style.setProperty("--line-color", line.color);
      wrap.replaceChildren(term);
      if (entry) {
        wrap.append(node("span", "", entry.intro));
      } else {
        const latest = line.evidence.slice(chart.span).flat().at(-1);
        if (latest) {
          const sample = node("a", "kw-example", formatSourceName(latest.source) + " · " + latest.title);
          sample.href = href(latest.url, words);
          wrap.append(node("span", "", "本期例文"), sample);
        } else {
          wrap.append(node("span", "", line.custom ? "按标题匹配，本期没有命中记录。" : "本期没有相关记录。"));
        }
      }
    }

    function clear() {
      version++;
      axes?.stop?.();
      axes = null;
      chart = null;
      selected = null;
      tip.hidden = true;
      body.hidden = true;
      highlights.hidden = true;
      status.hidden = false;
      status.textContent = "正在核对趋势数据…";
      evidence.open = false;
    }
    function error() {
      clear();
      brief?.remove();
      status.textContent = "暂时无法读取词趋势。请重试或切换时间窗口。";
    }
    function contextFor(line, records) {
      const context = get("context");
      context.replaceChildren();
      if (!records.length) return;
      const item = data.discovery.find((entry) => entry.name === line.name);
      const bySource = new Map(), related = new Map();
      for (const record of records) {
        bySource.set(record.source, (bySource.get(record.source) || 0) + 1);
        for (const name of record.terms) {
          if (!words.includes(name)) related.set(name, (related.get(name) || 0) + 1);
        }
      }
      const sorted = (map) => [...map].sort((a, b) => b[1] - a[1] || a[0].localeCompare(b[0], "zh-CN"));
      const sources = sorted(bySource).map(([name, n]) => formatSourceName(name) + " " + n + " 条");
      const headlines = records.filter((row) => row.kind === "title").length;
      if (item) {
        const first = new Date(Date.parse(item.first) + HOUR * 8).toISOString().slice(0, 10);
        context.append(node("span", "", "档案首次命中 " + first));
      }
      context.append(node("span", "", sources.join(" · ")));
      if (headlines) context.append(node("span", "kw-limited", `${headlines} 条仅有标题`));
      const peers = sorted(related).filter(([, count]) => count >= 2)
        .sort(([a], [b]) => Number(isBrand(a, kinds)) - Number(isBrand(b, kinds))).slice(0, 4);
      if (peers.length && words.length < 4) {
        const wrap = node("div", "kw-peers", "同时出现");
        for (const [name, count] of peers) {
          const button = node("button", "", `+ ${name} · ${count} 条`);
          button.type = "button";
          button.setAttribute("aria-label", `加入对比 ${name}，与 ${line.name} 共同出现 ${count} 条`);
          button.onclick = () => add(name);
          wrap.append(button);
        }
        context.append(wrap);
      }
    }
    function updateEvidence() {
      const line = chart.lines.find((item) => item.name === focused) || chart.lines[0];
      explain(line);
      const records = (selected === null
        ? line.evidence.slice(chart.span).flat()
        : line.evidence[selected]).slice().reverse();
      const observed = selected === null ? data.basis.current.total : chart.totals[selected];
      const period = selected === null ? "本期" : formatTime(chart.start + chart.size * selected);
      const result = observed ? `${records.length} 条${line.custom ? "标题匹配" : "证据"}` : "无收录";
      get("evidence-title").textContent = `${line.name} · ${period} · ${result}`;
      get("only").hidden = words.length === 1;
      get("only").onclick = () => compare([line.name]);
      contextFor(line, records);
      const links = get("links");
      links.replaceChildren();
      if (!records.length) links.append(node("p", "", !observed
        ? "这段时间没有收录记录。" : "未命中。可以切换对比词或选择其他日期。"));
      let offset = 0;
      function more() {
        records.slice(offset, offset + 6).forEach((row) => {
          const a = node("a", "kw-article");
          a.href = href(row.url, words);
          a.append(node("span", "", row.title), node("small", "",
            [KINDS[row.kind], formatSourceName(row.source), formatTime(Date.parse(row.at))].join(" · ")));
          links.append(a);
        });
        offset += 6;
        get("more").hidden = offset >= records.length;
      }
      get("more").onclick = more;
      more();
      get("reset-day").hidden = selected === null;
    }
    function inspect(i) {
      const next = Math.max(0, Math.min(chart.totals.length - 1, i));
      if (!tip.hidden && next === cursor) return;
      cursor = next;
      const when = chart.start + cursor * chart.size;
      const n = chart.totals[cursor];
      const pos = axes.x(cursor);
      axes.cursor.replaceChildren();
      const width = Math.min(axes.step, 36);
      svg(axes.cursor, "rect", {
        x: pos - width / 2, y: axes.top, width, height: axes.bottom - axes.top, fill: axes.beam,
      });
      for (const y of [axes.top, axes.bottom]) {
        svg(axes.cursor, "path", { d: `M${pos - width / 2},${y}h${width}`, stroke: "#9fffe9", "stroke-width": 1.5 });
      }
      svg(axes.cursor, "line", {
        x1: pos, x2: pos, y1: axes.top - 3, y2: axes.bottom, stroke: "#ccf9ff", opacity: .78,
        "stroke-width": 1, "stroke-dasharray": "2 3",
      });
      tip.replaceChildren(node("b", "", formatTime(when) + " – " + formatTime(when + chart.size)));
      tip.append(node("small", "", n ? `收录 ${n} 个事件${n < 5 ? " · 小样本" : ""}` : "无收录记录"));
      const points = new Map();
      if (n) chart.lines.forEach((line, index) => {
        const value = line.values[cursor];
        const row = node("div", "kw-tip-line");
        row.style.color = line.color;
        row.append(node("span", "", line.name), node("strong", "", metric === "count"
          ? value + " 条" : value + " · " + line.counts[cursor] + " 条"));
        tip.append(row);
        addPoint(points, pos, axes.y(value), index);
      });
      for (const point of points.values()) ring(axes.cursor, point, 5.25);
      tip.hidden = false;
      tip.style.left = Math.max(0, Math.min(plot.clientWidth - tip.offsetWidth,
        pos > plot.clientWidth / 2 ? pos - tip.offsetWidth - 12 : pos + 12)) + "px";
      plot.setAttribute("aria-valuenow", String(cursor));
      plot.setAttribute("aria-valuetext", tip.innerText.replace(/\n/g, " "));
    }
    function endInspect() {
      tip.hidden = true;
      axes?.cursor.replaceChildren();
    }
    function pickDay() {
      selected = cursor;
      const hit = chart.lines.find((line) => line.name === focused && line.counts[cursor])
        || chart.lines.find((line) => line.counts[cursor]);
      if (hit) focused = hit.name;
      updateEvidence();
      evidence.open = true;
    }
    const indexAt = (event) => Math.floor((event.clientX - plot.getBoundingClientRect().left - axes.left) / axes.step);
    plot.addEventListener("pointermove", (event) => { if (chart) inspect(indexAt(event)); });
    plot.addEventListener("pointerleave", endInspect);
    plot.addEventListener("pointercancel", endInspect);
    plot.addEventListener("blur", endInspect);
    plot.addEventListener("focus", () => { if (chart) inspect(cursor); });
    plot.addEventListener("click", (event) => {
      if (!chart) return;
      inspect(indexAt(event));
      pickDay();
      if (event.pointerType === "touch") endInspect();
    });
    plot.addEventListener("keydown", (event) => {
      if (!chart) return;
      const positions = { ArrowLeft: cursor - 1, ArrowRight: cursor + 1, Home: 0, End: chart.totals.length - 1 };
      if (Object.hasOwn(positions, event.key)) inspect(positions[event.key]);
      else if (event.key === "Enter" || event.key === " ") pickDay();
      else if (event.key === "Escape") endInspect();
      else return;
      event.preventDefault();
    });
    get("reset-day").onclick = () => { selected = null; updateEvidence(); };

    function redraw() {
      if (!chart) return;
      endInspect();
      axes?.stop?.();
      axes = renderPlot(plot, chart, metric);
      plot.setAttribute("aria-valuemax", String(chart.totals.length - 1));
      plot.setAttribute("aria-valuenow", String(cursor));
      plot.setAttribute("aria-valuetext", formatTime(chart.start + cursor * chart.size));
    }
    // The initial ResizeObserver notification follows our synchronous
    // render. A height change outside the plot does not change its axes.
    const observer = new ResizeObserver(([{ contentRect }]) => {
      if (!chart || !contentRect.width || !contentRect.height) return;
      if (axes?.width !== Math.max(220, plot.clientWidth) || axes.height !== plot.clientHeight) redraw();
    });
    observer.observe(plot);

    function previewLine(button, index) {
      if (index < 0) return;
      const highlight = (active) => {
        for (const el of plot.querySelectorAll("[data-curve]")) {
          const match = Number(el.dataset.curve) === index;
          el.classList.toggle("is-lit", active && match);
          el.classList.toggle("is-muted", active && !match);
        }
      };
      button.addEventListener("pointerenter", (event) => {
        if (event.pointerType !== "touch") highlight(true);
      });
      button.addEventListener("pointerleave", () => highlight(false));
      button.addEventListener("focus", () => highlight(button.matches(":focus-visible")));
      button.addEventListener("blur", () => highlight(false));
    }

    function compare(names) {
      words = names;
      input.value = "";
      note.textContent = "";
      selected = null;
      focused = words[0];
      evidence.open = false;
      render();
      onWords(words === defaults ? [] : words);
    }
    get("restore").onclick = () => compare(defaults);

    function summarize(fresh, rising) {
      highlights.replaceChildren();
      const show = (items, label, group, value) => {
        const button = node("button", "kw-highlight");
        button.type = "button";
        button.title = "对比" + (group === "new" ? "新出现" : "快速上升") + "榜中靠前的技术词";
        button.append(node("span", "", label), node("b", "", items[0].name), node("small", "", value));
        button.onclick = () => {
          activeGroup = group;
          compare(items.slice(0, 3).map((item) => item.name));
        };
        highlights.append(button);
      };
      if (fresh.length) show(fresh, fresh[0].state === "emerging" ? "档案首见" : "再次出现",
        "new", `0 → ${fresh[0].current} 条`);
      if (rising.length) show(rising, "技术词升幅", "rising", signed(rising[0].delta_pp) + " 个百分点");
      if (!highlights.childElementCount) {
        const { previous, current } = data.basis;
        highlights.textContent = Math.min(previous.total, current.total) < 12
          ? "样本不足，仅展示观测记录" : "暂无达到首见、再现或上升条件的技术词";
      }
      highlights.hidden = false;
    }

    function renderRanking() {
      const list = get("ranking");
      list.replaceChildren();
      tabs.forEach((tab) => tab.setAttribute("aria-pressed", String(tab.dataset.kwGroup === activeGroup)));
      const entries = ranking(data.discovery, activeGroup, kinds);
      get("rule").textContent = boardRules[activeGroup];
      if (!entries.length) list.append(node("li", "kw-no-results", activeGroup === "brands"
        ? "本期没有机构或品牌词。" : data.basis.current.total < 12 || data.basis.previous.total < 12
        ? "本期或上期不足 12 个事件，暂不判断趋势。" : "该窗口没有达到条件的词。"));
      function appendItem(item, index, isLead = false) {
        const li = node("li");
        const btn = node("button", "kw-row");
        btn.type = "button";
        const isSelected = words.includes(item.name);
        const first = Date.parse(item.first);
        const firstHere = first >= chart.start + chart.size * chart.span;
        const source = item.sources === 1 ? "单一渠道" : item.sources + " 个渠道";
        const operation = isSelected ? "查看证据 " : "加入对比 ";
        btn.title = operation + item.name + " · 档案首见 " + new Date(first + 8 * HOUR).toISOString().slice(0, 10);
        const entry = definition(item.name);
        if (entry) btn.title += "\n" + entry.intro;
        const name = node("span", "kw-name");
        name.append(node("strong", "", item.name), node("small", "",
          [firstHere && activeGroup === "watch" && "首见", entry?.kind, source, item.current + " 条"]
            .filter(Boolean).join(" · ")));
        const value = isLead ? "待观察" : activeGroup === "new" ? (item.state === "emerging" ? "首见" : "再现")
          : activeGroup === "rising" ? signed(item.delta_pp) : countPair(item, data.basis);
        btn.setAttribute("aria-label", operation + item.name + "，" + name.lastChild.textContent + "，" +
          value + (activeGroup === "rising" ? " 个百分点" : ""));
        btn.dataset.state = item.state;
        btn.append(node("span", "kw-rank", isLead ? "·" : String(index + 1).padStart(2, "0")), name);
        miniPlot(btn, traces.get(item.name));
        btn.append(node("span", "kw-change", value), node("span", "kw-add", isSelected ? "✓" : "+"));
        if (isSelected) btn.style.setProperty("--line-color", COLORS[words.indexOf(item.name)]);
        previewLine(btn, words.indexOf(item.name));
        btn.addEventListener("click", () => add(item.name));
        li.append(btn);
        list.append(li);
      }
      entries.forEach((item, index) => appendItem(item, index));
      const leads = earlyLeads(data, activeGroup, entries.length, kinds);
      if (leads.length) {
        list.append(node("li", "kw-leads", "首见线索 · 本期少于 3 条"));
        leads.forEach((item, index) => appendItem(item, index, true));
      }
      list.scrollTop = 0;
    }
    tabs.forEach((tab) => tab.addEventListener("click", () => {
      activeGroup = tab.dataset.kwGroup;
      renderRanking();
    }));

    function render() {
      const chips = get("chips");
      chips.replaceChildren();
      chart = series(rows, words, data.basis.as_of, data.window, metric, subjects);
      get("restore").hidden = !defaults.length || defaults.join("\n") === words.join("\n");
      cursor = chart.totals.length - 1;
      chart.lines.forEach((line, index) => {
        const chip = node("div", "kw-chip");
        chip.style.setProperty("--line-color", line.color);
        const button = node("button", "kw-focus");
        previewLine(button, index);
        button.type = "button";
        button.title = line.name + " · " + (line.custom ? "标题匹配" : "主题或标题词") + " · 查看证据";
        button.append(node("span", "", line.name), node("small", "", countPair(line, data.basis)));
        button.onclick = () => add(line.name);
        chip.append(button);
        if (words.length > 1) {
          const remove = node("button", "kw-remove", "×");
          remove.type = "button";
          remove.setAttribute("aria-label", "移除 " + line.name);
          remove.onclick = () => {
            words = words.filter((term) => term !== line.name);
            focused = words[0];
            selected = null;
            note.textContent = "";
            render();
            onWords(words);
            input.focus();
          };
          chip.append(remove);
        }
        chips.append(chip);
      });
      picker.replaceChildren();
      if (document.activeElement === input) fillPicker();
      get("legend").textContent = metric === "index" ? "相对热度 · 共同峰值 100" : "去重事件数 · 条";
      const basis = data.basis;
      const active = chart.totals.slice(chart.span).filter(Boolean).length;
      const volume = (period) => period.total ? period.total + " 条" : "无收录";
      get("coverage").textContent = `上期 ${volume(basis.previous)} → 本期 ${volume(basis.current)} · 覆盖 ${active}/${chart.span} ${chart.hourly ? "小时" : "天"}`;
      get("span").textContent = `趋势截止 ${formatTime(Date.parse(basis.as_of))} · 北京时间`;
      get("period").textContent = `${formatTime(chart.start)} – ${formatTime(chart.start + chart.span * chart.size)} 对比 ${formatTime(chart.start + chart.span * chart.size)} – ${formatTime(Date.parse(basis.as_of))}。本期有记录的日段为 ${basis.current.active_days}/${chart.hourly ? 1 : chart.span}。`;
      const details = get("deep");
      if (details) {
        const link = new URL(details.href);
        link.search = "";
        link.searchParams.set("window", data.window);
        words.forEach((word) => link.searchParams.append("word", word));
        details.href = link.href;
      }
      redraw();
      renderRanking();
      updateEvidence();
    }

    function fillPicker() {
      if (!chart || picker.childElementCount) return;
      const options = suggestions.filter((name) => !words.includes(name)).slice(0, 160);
      picker.replaceChildren(...options.map((name) => {
        const option = node("option");
        option.value = name;
        return option;
      }));
    }
    input.addEventListener("focus", fillPicker);

    function add(term) {
      const value = term.trim();
      if (!value || /[<>\u0000-\u001f\u007f]/u.test(value) || value.length > 60) {
        note.textContent = "请输入 1 至 60 个字符的关键词。";
        return;
      }
      const matches = suggestions.filter((word) => norm(word) === norm(value));
      const name = matches.includes(value) ? value : matches.length === 1 ? matches[0] : value;
      note.textContent = "";
      if (words.includes(name)) {
        focused = name;
        selected = null;
        updateEvidence();
        evidence.open = true;
        return;
      }
      if (words.length >= 4) {
        note.textContent = "最多同时比较 4 个词，请先移除一个词。";
        return;
      }
      words = [...words, name];
      focused = name;
      selected = null;
      input.value = "";
      render();
      const line = chart.lines.at(-1);
      if (line.current + line.previous === 0) note.textContent = "两期均未匹配该词，可尝试其他拼写。";
      else if (line.custom) note.textContent = "自定义词按标题匹配，英文忽略大小写。";
      onWords(words);
    }
    form.addEventListener("submit", (event) => {
      event.preventDefault();
      if (chart) add(input.value);
    });
    panel.querySelectorAll("[data-kw-metric]").forEach((button) => {
      button.addEventListener("click", () => {
        metric = button.dataset.kwMetric;
        panel.querySelectorAll("[data-kw-metric]").forEach((other) => {
          other.setAttribute("aria-pressed", String(button === other));
        });
        render();
      });
    });
    async function show(index, windowData, requested) {
      clear();
      const snapshot = get("snapshot");
      if (snapshot) snapshot.hidden = windowData.window !== "30d";
      const seq = version;
      if (!index.history || !windowData.basis) {
        brief?.remove();
        status.textContent = "当前快照没有词趋势明细。";
        return;
      }
      try {
        const chunks = await history(index);
        if (seq !== version) return;
        brief?.remove();
        data = windowData;
        if (chunks.some((chunk) => chunk.as_of !== data.basis.as_of)) throw new Error("cutoff");
        rows = chunks.flatMap((chunk) => chunk.rows);
        const items = data.discovery;
        suggestions = [...new Set([...items.map((item) => item.name), ...rows.flatMap((row) => row.terms)])];
        const first = ranking(items, "new", kinds);
        const growing = ranking(items, "rising", kinds);
        activeGroup = ["new", "rising", "watch", "popular", "brands"].find((g) => ranking(items, g, kinds).length) || "watch";
        const technical = (row) => !isBrand(row.name, kinds);
        const preferred = [...first.slice(0, 1), ...growing.slice(0, 2), ...items.filter(technical)];
        defaults = [...new Set(preferred.map((row) => row.name))].slice(0, 3);
        if (!defaults.length) defaults = suggestions.filter((name) => technical({ name })).slice(0, 2);
        if (!defaults.length) defaults = suggestions.slice(0, 2);
        suggestions = [...new Set([...suggestions, ...subjects])]
          .sort((a, b) => Number(isBrand(a, kinds)) - Number(isBrand(b, kinds)));
        words = requested?.length ? canonicalWords(requested, suggestions) : defaults;
        traces = checkedTraces(rows, data);
        onHistory?.(rows, data, traces);
        if (!words.length) {
          status.textContent = "暂无可比较的词，请切换时间窗口。";
          return;
        }
        focused = words[0];
        input.value = "";
        note.textContent = "";
        body.hidden = false;
        status.hidden = true;
        summarize(first, growing);
        render();
      } catch {
        if (seq === version) error();
      }
    }
    return { show, clear, error, definition, destroy() { version++; axes?.stop?.(); observer.disconnect(); } };
  };
  if (typeof AI_STACK_HOME_ONLY !== "undefined") return { mount };
  return { series, checkedTraces, countPair, ranking, relatedWords, trace, miniPlot, mount, mountMatrix,
    evidenceKind: (kind) => KINDS[kind] };
});

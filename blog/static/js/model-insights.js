/* Radar charts never borrow a sibling model's measurements or rescore the board. */
(function (root) {
  "use strict";

  const labels = Object.freeze({ all: "全部", open: "开源许可", weights: "开放权重", closed: "闭源", unknown: "待核实" });
  const fields = Object.keys(labels);
  const evidenceBase = "https://huggingface.co/datasets/lmarena-ai/leaderboard-dataset/tree/";
  const archives = { arena: "text_style_control", "arena-zh": "text_style_control", vision: "vision_style_control",
    image: "text_to_image", "image-edit": "image_edit", webdev: "webdev" };
  const weightTerms = /^(?:open|opensource|gemma(?:license)?|llama(?:[234](?:\d+)?)?(?:community)?|ccby(?:nc)?(?:sa)?(?:40)?|noncommercial|openrailm|mistralresearch|mrl|nvidiaopen(?:model)?|openmdw11|jambaopen|deepseek(?:license)?|qwenresearch|tencenthunyuancommunity|mistralecosystemopenweight5|amazonergoopenweightslicense|ideogramopenmodel|modifiedmit|qianwenlicense|(?:minimax|ltx|kimi|krea|flux|qwen|granite|glm|falcon|yi|dbrx|tencent)[\da-z]*(?:license|licenseagreement|community|community10))$/;
  const osi = /^(?:apache20|apache2|mit|bsd[23]clause|gpl[23]0(?:only|orlater)?|lgpl(?:21|30)|agpl30|mpl20|isc|unlicense)$/;
  const blank = () => ({ all: 0, open: 0, weights: 0, closed: 0, unknown: 0 });
  function add(counts, state) { counts.all++; counts[state]++; }
  function licenseFilter(params) {
    const state = params.get("license");
    return Object.hasOwn(labels, state) && state !== "all" ? state : "";
  }
  function access(raw, card, source, repository) {
    const [weightLicense, gate, sha] = card || [];
    const verified = typeof sha === "string" && /^[0-9a-f]{40}$/.test(sha) &&
      /^https:\/\/huggingface\.co\/[\w~-]+\/[\w.~-]+$/.test(repository || "");
    const label = (verified && weightLicense) || raw || "";
    const normalized = label.toLowerCase().replace(/[\s._-]+/g, "");
    let state = "unknown";
    if (osi.test(normalized)) state = "open";
    else if (normalized === "proprietary" && !verified) state = "closed";
    else if (verified || weightTerms.test(normalized)) state = "weights";
    const reference = verified ? repository + "/tree/" + sha : source;
    const terms = label === "other" ? "许可见模型卡" : label === "open_source" ? "原榜标为开放模型" :
      label === "non_open" ? "原榜未标为开放模型" : !label || label === "-" ? "" : label;
    const condition = !verified || !gate ? "" : gate === "manual" ? "需申请访问" : "需同意访问条件";
    const note = [labels[state], terms, condition].filter(Boolean).join(" · ");
    return { state, label: labels[state], note, reference, verified, condition };
  }
  function catalogAccess(row) {
    // The route's open-weight flag is not a license. Never use it to label
    // the model as OSI licensed, or to overwrite a publisher's own card.
    if (row.offer && typeof row.offer.open_weight === "boolean") {
      const open = row.offer.open_weight;
      const label = open ? "开放权重" : "未开放权重";
      return { state: open ? "weights" : "closed", label, note: label + " · 平台标注",
        reference: row.link, verified: false };
    }
    return access("", row.weights, row.link, row.link);
  }
  function profile(task, board, row, index) {
    const breakdown = board.breakdown;
    const item = breakdown?.rows[index];
    const source = breakdown ? evidenceBase + breakdown.revision +
      (archives[task.key] ? "/" + archives[task.key] : "") : task.url;
    // TorchVision publishes the actual weights listed in its weights table.
    // A package license alone cannot establish the license of its checkpoints.
    const licensed = ["imagenet", "detection", "kinetics"].includes(task.key) ? "Open" : row.license;
    return {
      row, index, source, asOf: breakdown?.as_of || board.as_of,
      values: item ? item.slice(2) : row.facets || [],
      access: access(item?.[1] || licensed, row.weights, source, row.url),
    };
  }

  // Use mid-ranks for ties. One or zero comparable systems cannot establish
  // a relative position. A missing metric is kept separate from a real zero.
  function percentiles(numbers, lower) {
    const valid = numbers.filter(Number.isFinite).sort((a, b) => a - b);
    const positions = new Map();
    if (valid.length >= 2) {
      for (let start = 0; start < valid.length;) {
        let end = start + 1;
        while (end < valid.length && valid[end] === valid[start]) end++;
        const rank = (start + end - 1) / 2 / (valid.length - 1);
        positions.set(valid[start], lower ? 1 - rank : rank);
        start = end;
      }
    }
    return { positions, count: valid.length };
  }
  function panelsOf(data, key) {
    const group = data[key];
    const definitions = typeof group === "string" ? data[group] : group;
    let offset = 0;
    return (definitions || []).map(panel => ({ ...panel, axes: panel.axes.map(
      ([title, name, unit, lower = false]) => ({ title, name, unit, lower, at: offset++ })
    ) }));
  }
  const records = new WeakMap();
  const known = new WeakMap();
  function register(tasks, boards) {
    if (known.has(boards)) return;
    for (const task of tasks) {
      const board = boards[task.key];
      if (!board) continue;
      board.rows.forEach((row, i) => records.set(row, profile(task, board, row, i)));
    }
    known.set(boards, true);
  }
  const accessOf = row => records.get(row)?.access;
  const matches = (row, selected) => !selected || accessOf(row)?.state === selected;
  const reading = (entry, axis) => axis.cost ? entry?.row.p50_usd : entry?.values[axis.at];
  function costAxis(board) {
    if (!board.cost_unit || !board.breakdown) return null;
    const denom = { task: "次", image: "张", video: "条" }[board.cost_unit];
    const stats = percentiles(board.rows.map(row => row.p50_usd), true);
    if (!denom || stats.count < 2) return null;
    return { ...stats, cost: true, lower: true, title: "成本", name: "P50 成本 · 美元/" + denom, unit: "" };
  }
  const indexes = new WeakMap();
  function metrics(key, board, definitions) {
    if (indexes.has(board)) return indexes.get(board);
    const panels = panelsOf(definitions, key);
    for (const group of panels) for (const axis of group.axes) {
      Object.assign(axis, percentiles(board.rows.map(row => records.get(row)?.values[axis.at]), axis.lower));
    }
    indexes.set(board, panels);
    return panels;
  }
  const measured = (group, entry) => group.axes.flatMap(axis =>
    Number.isFinite(reading(entry, axis)) ? [axis] : []);
  const comparable = (group, entry) => measured(group, entry).filter(axis => axis.count >= 2);
  function rankMotion(old, now) {
    return Number.isInteger(old) && Number.isInteger(now) && now >= 1 &&
      (old === 0 ? now <= 3 : old > 10 && now <= 10 && old - now >= 5);
  }
  function breakout(indexed, previous) {
    if (!previous || previous.rows.length < 10 || indexed.length < 10) return;
    return indexed.find(r => rankMotion(r.movement?.from, r.position));
  }
  if (typeof AI_STACK_BROWSER === "undefined" && typeof module === "object" && module.exports) {
    module.exports = { access, profile, percentiles, panelsOf, metrics, register, accessOf, matches,
      licenseFilter, blank, add, comparable, measured, rankMotion, breakout, costAxis, catalogAccess, labels };
    return;
  }
  const el = (tag, cls, text) => {
    const node = document.createElement(tag);
    if (cls) node.className = cls;
    if (text != null) node.textContent = text;
    return node;
  };
  const action = (cls, name, run) => {
    const b = el("button", cls, name);
    b.type = "button";
    b.onclick = run;
    return b;
  };
  function badge(info, link = false) {
    const tag = el(link && info.reference ? "a" : "span", "model-permit",
      link ? info.note + (info.reference ? " ↗" : "") : info.label);
    tag.dataset.access = info.state;
    tag.title = info.note;
    if (link && info.reference) tag.href = info.reference;
    return tag;
  }

  // Tabs and even entire cards can be replaced on navigation. Capture the
  // outgoing border box and remeasure the new one after horizontal scrolling.
  const frames = [
    ["#rank-controls", "a[aria-current]"],
    ["#rank-options", ".rank-task[data-active=true], :scope > button[aria-pressed=true]"],
    ["#rank-periods", "button[aria-pressed=true]"],
    ["#rank-year-view", "button[aria-pressed=true]"],
    [".price-types", "a[aria-current]"],
    [".updates-types", "button[aria-pressed=true]"],
    [".ability-tabs", "button[aria-pressed=true]"],
    [".access-matrix", "button[aria-pressed=true]"],
    ["#rank-filters", "button[aria-pressed=true]"],
    ["#rank-sort", "button[aria-pressed=true]"],
  ];
  let flight, version = 0;
  function clearFrame() {
    ++version;
    flight?.cancel();
    flight = null;
  }
  const reduced = matchMedia("(prefers-reduced-motion: reduce)");
  const canFly = () => root.AIStackMotion?.enabled && !reduced.matches && !document.hidden;
  root.addEventListener("ai-stack:motion", clearFrame);
  root.addEventListener("resize", clearFrame);
  root.addEventListener("scroll", clearFrame, { passive: true });
  document.addEventListener("click", event => {
    if (!canFly() || event.ctrlKey || event.metaKey || event.shiftKey || event.altKey || event.button) return;
    const control = event.target.closest("a,button");
    if (!control || !control.animate || control.matches(".rank-task a")) return;
    for (const [selector, active] of frames) {
      const group = control.closest(selector);
      if (!group) continue;
      const old = group.querySelector(active);
      if (!old || old.contains(control)) return;
      const start = old.getBoundingClientRect();
      clearFrame();
      const ticket = version;
      requestAnimationFrame(() => requestAnimationFrame(() => {
        if (ticket !== version || !canFly()) return;
        const current = group.querySelector(active);
        if (!current || !current.isConnected) return;
        const dest = current.getBoundingClientRect();
        if (!dest.width || !dest.height || !start.width || !start.height) return;
        const dx = start.left - dest.left, dy = start.top - dest.top;
        if (Math.abs(dx) + Math.abs(dy) < 1) return;
        const box = el("span", "choice-flight");
        const style = getComputedStyle(current);
        box.setAttribute("aria-hidden", "true");
        Object.assign(box.style, {
          left: dest.left + "px", top: dest.top + "px", width: dest.width + "px", height: dest.height + "px",
          color: style.getPropertyValue("--rank-ink") || "#5bffe3", borderRadius: style.borderRadius,
        });
        document.body.append(box);
        const origin = "translate(" + dx + "px," + dy + "px) scale(" + start.width / dest.width + "," + start.height / dest.height + ")";
        const animation = flight = box.animate([
          { transform: origin, opacity: .78 }, { transform: "none", opacity: 1, offset: .74 }, { transform: "none", opacity: 0 },
        ], { duration: 390, easing: "cubic-bezier(.23,.6,.4,1)" });
        animation.onfinish = animation.oncancel = () => {
          box.remove();
          if (flight === animation) flight = null;
        };
      }));
      return;
    }
  }, true);

  function matrix(host, rows, active, state, choose, catalog = false) {
    host.hidden = false;
    const focused = host.contains(document.activeElement) ? document.activeElement.dataset.slot : null;
    const previous = host.querySelector("details")?.open;
    const head = el("div", "matrix-title");
    const guide = el("details", "matrix-guide");
    guide.open = !!previous;
    const columns = catalog ? { ...labels, closed: "未开放" } : labels;
    guide.append(el("summary", "", "许可说明"), el("p", "",
      "开源许可表示权重采用 Apache 2.0、MIT 等许可，训练数据与训练代码的开放情况需另查。开放权重包括需申请、限非商用或许可未明确的公开模型。证据不足时标为待核实。" +
      (catalog ? "平台条目按 OpenRouter 的权重标记归类。未开放仅指平台标记未开放权重，许可请查发布方模型卡。" :
        "原榜明确标为专有模型时才显示闭源。")));
    head.append(el("strong", "", catalog ? "规模与开放程度" : "评测与开放程度"), guide);
    const grid = el("div", "access-grid");
    grid.setAttribute("role", "group");
    grid.setAttribute("aria-label", catalog ? "按总参数和开放程度筛选" : "按评测和开放程度筛选");
    const heading = el("div", "access-line access-head");
    heading.append(el("span", "", catalog ? "总参数" : "评测"));
    for (const key of fields) {
      const text = el("span", "", columns[key]);
      text.dataset.access = key;
      heading.append(text);
    }
    grid.append(heading);
    const peak = Math.max(1, ...rows.map(r => r.counts.all));
    for (const row of rows) {
      const line = el("div", "access-line");
      line.dataset.current = String(row.key === active);
      const name = el("span", "matrix-name", row.name);
      name.title = row.full || row.name;
      line.append(name);
      for (const key of fields) {
        const value = row.counts[key], code = key === "all" ? "" : key;
        const selected = active === row.key && code === state;
        const cell = action("matrix-cell", value.toLocaleString("en"), () => choose(row.key, code));
        cell.dataset.slot = row.key + "-" + key;
        cell.dataset.access = key;
        if (catalog && !code && row.key) cell.dataset.band = row.key;
        cell.setAttribute("aria-pressed", String(selected));
        cell.setAttribute("aria-label", (row.full || row.name) + " · " + columns[key] + " · " + value + " 项");
        cell.title = cell.getAttribute("aria-label");
        cell.disabled = !value && !selected && !(!code && active === row.key);
        cell.style.setProperty("--strength", (Math.sqrt(value / peak) * .25 + .04).toFixed(3));
        line.append(cell);
      }
      grid.append(line);
    }
    host.replaceChildren(head, grid);
    if (focused) [...grid.querySelectorAll("button")].find(b => b.dataset.slot === focused)?.focus({ preventScroll: true });
  }

  const ns = "http://www.w3.org/2000/svg";
  function svg(tag, attrs, text) {
    const node = document.createElementNS(ns, tag);
    for (const [key, value] of Object.entries(attrs)) node.setAttribute(key, String(value));
    if (text != null) node.textContent = text;
    return node;
  }
  const fmt = new Intl.NumberFormat("en-US", { maximumFractionDigits: 4 });
  const currency = new Intl.NumberFormat("en-US", { maximumFractionDigits: 8 });
  const raw = (axis, x) => Number.isFinite(x) ? (axis.cost ? "$" + currency.format(x) : fmt.format(x) + axis.unit) : "—";
  const radius = 108, cx = 180, cy = 149;
  const coordinate = (angle, r) => [cx + Math.sin(angle) * r, cy - Math.cos(angle) * r]
    .map(n => Math.round(n * 100) / 100);
  function radar(axes, current, peer, readout) {
    const chart = svg("svg", { viewBox: "0 0 360 302", class: "ability-web", role: "slider",
      tabindex: 0, "aria-valuemin": 1, "aria-valuemax": axes.length,
      "aria-label": "选择雷达分项，方向键切换，详细数值见原始分项" });
    const defs = svg("defs", {});
    const fill = svg("radialGradient", { id: "ability-area" });
    fill.append(svg("stop", { offset: "0", "stop-color": "#3ca5ff", "stop-opacity": ".05" }),
      svg("stop", { offset: "1", "stop-color": "#49ffe4", "stop-opacity": ".35" }));
    defs.append(fill);
    chart.append(defs);
    const step = 2 * Math.PI / axes.length;
    const shape = ratio => axes.map((_, i) => coordinate(i * step, ratio * radius).join(",")).join(" ");
    for (const level of [.25, .5, .75, 1]) {
      chart.append(svg("polygon", { points: shape(level), class: "web-ring", "data-level": level }));
    }
    const spokes = axes.map((axis, i) => {
      const angle = step * i;
      const [x, y] = coordinate(angle, radius);
      const [tx, ty] = coordinate(angle, radius + (axis.title.length > 2 ? 32 : 25));
      chart.append(svg("line", { x1: cx, y1: cy, x2: x, y2: y, class: "web-axis" }));
      return { axis, i, angle, tx, ty };
    });
    for (const person of [peer, current]) {
      if (!person) continue;
      const className = person === current ? "web-main" : "web-peer";
      const group = svg("g", { class: className });
      const points = spokes.map(({ axis, angle }) => {
        const rank = axis.positions.get(reading(person, axis));
        return rank == null ? null : coordinate(angle, radius * rank);
      });
      if (points.every(Boolean)) {
        group.append(svg("polygon", { points: points.map(p => p.join(",")).join(" "), class: "web-shape" }));
      } else {
        // A gap is not a point at the origin. Never bridge absent observations.
        points.forEach((p, i) => {
          const next = points[(i + 1) % points.length];
          if (p && next) group.append(svg("line", { x1: p[0], y1: p[1], x2: next[0], y2: next[1], class: "web-gap" }));
        });
      }
      points.forEach((p, i) => {
        if (p) group.append(svg("circle", { cx: p[0], cy: p[1], r: 3.2, class: "web-dot", "data-axis": i }));
      });
      chart.append(group);
    }
    let selected = -1;
    function inspect(index) {
      if (selected === index) return;
      selected = index;
      const axis = axes[index];
      const a = reading(current, axis), b = reading(peer, axis);
      chart.setAttribute("aria-valuenow", index + 1);
      chart.setAttribute("aria-valuetext", axis.name + (axis.lower ? "，越低越好，" : "，越高越好，") +
        describe(current) + " " + raw(axis, a) +
        (peer ? "，" + describe(peer) + " " + (Number.isFinite(b) ? raw(axis, b) : "缺测") : ""));
      const result = el("span", "ability-result", raw(axis, a));
      readout.replaceChildren(el("span", "", axis.name + (axis.lower ? " ↓" : " ↑")), result);
      if (peer) readout.append(el("span", "ability-peer", raw(axis, b)));
      else readout.append(el("span", "ability-percentile", "P" + Math.round(axis.positions.get(a) * 100)));
      for (const dot of chart.querySelectorAll("[data-axis]")) {
        dot.classList.toggle("lit", Number(dot.dataset.axis) === index);
      }
    }
    chart.onkeydown = event => {
      const position = { ArrowRight: selected + 1, ArrowUp: selected + 1, ArrowLeft: selected - 1,
        ArrowDown: selected - 1, Home: 0, End: axes.length - 1 }[event.key];
      if (!Number.isInteger(position)) return;
      event.preventDefault();
      inspect(Math.max(0, Math.min(axes.length - 1, position)));
    };
    for (const { axis, tx, ty, i, angle } of spokes) {
      const text = svg("text", { x: tx, y: ty, "text-anchor": "middle", dy: ".34em", "data-axis": i }, axis.title);
      const [h, j] = coordinate(angle - step / 2, 160), [u, v] = coordinate(angle + step / 2, 160);
      const hit = svg("path", { d: "M" + cx + "," + cy + "L" + h + "," + j + "A160,160 0 0 1 " +
        u + "," + v + "Z", class: "web-hit" });
      hit.append(svg("title", {}, axis.name + " · " + raw(axis, reading(current, axis)) +
        (peer ? " / " + raw(axis, reading(peer, axis)) : "")));
      hit.onpointerenter = hit.onpointerdown = () => inspect(i);
      chart.append(text, hit);
    }
    inspect(0);
    return chart;
  }
  function tableOf(group, current, peer, plain) {
    const table = el("table", "ability-table");
    const header = table.createTHead().insertRow();
    for (const title of ["分项", "当前", peer ? "对照" : "百分位", "样本"]) {
      header.append(el("th", "", title));
    }
    const list = table.createTBody();
    for (const axis of group.axes) {
      const a = reading(current, axis), b = reading(peer, axis), p = axis.positions.get(a);
      const line = list.insertRow();
      const key = el("th", "", axis.name + (axis.lower ? " ↓" : " ↑"));
      key.scope = "row";
      const result = el("td", "ability-result", raw(axis, a));
      const value = peer ? raw(axis, b) : p == null ? "—" : "P" + Math.round(100 * p);
      line.append(key, result, el("td", peer ? "ability-peer" : "", value), el("td", "", axis.count));
      if (Number.isFinite(a)) result.title = String(a) + axis.unit;
      if (plain && p != null) line.style.setProperty("--percent", (p * 100).toFixed(2) + "%");
    }
    return table;
  }
  function describe(entry) {
    return entry.row.name + (entry.row.record ? " · " + entry.row.record.split("-").at(-1) : "");
  }
  let definitions;
  const exactId = entry => entry.row.record || entry.row.name;
  let shared = {};
  function share(params) {
    for (const [key, value] of Object.entries(shared)) if (value) params.set(key, value);
  }
  function draw(host, board, task, item, onChange) {
    shared = {};
    host.replaceChildren();
    host.hidden = !task;
    if (!task) return;
    definitions ||= JSON.parse(document.getElementById("rank-board").dataset.radar);
    const panels = metrics(task.key, board, definitions);
    const current = records.get(item);
    const heading = el("div", "ability-heading");
    const title = el("h3", "", "能力雷达");
    heading.append(title, el("span", "", "同榜百分位"));
    const accessLine = el("div", "ability-access");
    accessLine.append(badge(current.access, true));
    if (item.card_day && item.card_day < board.checked) {
      accessLine.append(el("span", "", "许可沿用 " + item.card_day));
    }
    host.append(accessLine, heading);
    if (!panels.length || !panels.some(panel => measured(panel, current).length)) {
      heading.remove();
      host.append(el("p", "ability-caption", item.record ?
        "同名版本无法唯一对应，暂不匹配分项。" : "这条记录尚无可核验的分项成绩。"));
      return;
    }
    const body = el("div", "ability-body");
    const tabs = el("div", "ability-tabs");
    tabs.setAttribute("role", "group");
    tabs.setAttribute("aria-label", "选择能力维度");
    const choices = el("select", "ability-choice");
    choices.setAttribute("aria-label", "在同一评测中选择对照模型");
    const available = panels.map(p => measured(p, current).length);
    const query = new URLSearchParams(location.search);
    let peerName = query.get("peer");
    const cost = Number.isFinite(item.p50_usd) ? costAxis(board) : null;
    // Two measured axes and one published cost make a useful trade-off view.
    // Respect an explicit opt-out without turning the cost into a capability.
    let costMode = cost ? query.get("p50") : null;
    const tools = el("div", "ability-tools");
    const price = action("ability-cost", "＋ 对比成本", () => {
      costMode = price.getAttribute("aria-pressed") === "true" ? "0" : "1";
      paint();
      onChange();
    });
    price.hidden = !cost;
    tools.append(choices, price);
    let panelIndex = panels.findIndex(p => p.id === query.get("radar"));
    if (!available[panelIndex]) panelIndex = available.findIndex(n => n);
    function paint() {
      const base = panels[panelIndex];
      const priced = !!cost && (costMode === "1" ||
        (costMode !== "0" && comparable(base, current).length === 2));
      price.setAttribute("aria-pressed", String(priced));
      const group = priced ? { ...base, axes: [...base.axes, cost] } : base;
      price.textContent = priced ? "− 移除成本" : "＋ 对比成本";
      const peer = choices.value === "" ? null : records.get(board.rows[Number(choices.value)]);
      shared = { radar: panelIndex > 0 ? base.id : null, peer: peer && exactId(peer),
        p50: costMode === "0" || costMode === "1" ? costMode : null };
      const axes = comparable(group, current);
      const useRadar = axes.length >= 3;
      title.textContent = priced ? "表现与成本" :
        task.key === "mmmu" ? "跨集表现" : useRadar ? "能力雷达" : "能力分项";
      heading.lastChild.textContent = useRadar ? "同榜百分位 · 越外越好" : measured(group, current).length + " 项实测";
      body.replaceChildren();
      const legend = el("div", "ability-legend");
      if (peer) {
        legend.append(el("span", "ability-result", describe(current)), el("span", "ability-peer", describe(peer)));
        body.append(legend);
      }
      if (useRadar) {
        const readout = el("div", "ability-readout");
        body.append(radar(axes, current, peer, readout), readout);
      }
      if (priced) {
        const cite = el("a", "ability-caption", "Arena 成本中位数 ↗");
        cite.href = task.url;
        const foot = el("p", "ability-caption");
        foot.append(cite, " · " + (board.retained ? "沿用 " : "核验 ") + board.checked + " · 越低越好");
        body.append(foot);
      }
      if (task.key === "mmmu" && current.values.slice(2).some(Number.isFinite)) {
        body.append(el("p", "ability-caption", "验证集和测试集轴取自作者提交的原版 MMMU 成绩。"));
      }
      const info = el("details", "ability-info");
      const count = measured(group, current).length;
      const missing = group.axes.length - count;
      const number = count + "/" + group.axes.length;
      const caption = el("summary", "", (useRadar ? "原始分项 " + number + " · " : "") + "计算说明");
      info.append(caption);
      const table = tableOf(group, current, peer, !useRadar);
      if (useRadar) info.append(table);
      else body.append(table);
      if (missing || axes.length < count || !useRadar) {
        const notice = [missing ? "缺测 " + missing + " 项" : "", axes.length < count ? "单样本分项不计算百分位" : "",
          useRadar ? "仅绘制有可比分数的轴" : "不足三项可比分数，保留原值"].filter(Boolean).join(" · ");
        body.append(el("p", "ability-caption", notice));
      }
      const method = "每个分项只与同榜有数值的记录比较。从最差到最好等距标为 P0 至 P100，并列取平均位置。错误率、费用等越低越好的指标反向计算。筛选不改变参照范围。";
      info.append(el("p", "", method));
      if (group.note) info.append(el("p", "", group.note));
      const source = el("a", "ability-source", "分项来源 ↗");
      source.href = current.source;
      const refs = el("div", "ability-foot");
      refs.append(info, source);
      body.append(refs);
    }
    function select(index) {
      panelIndex = index;
      [...tabs.children].forEach((b, i) => b.setAttribute("aria-pressed", String(i === index)));
      const candidates = board.rows.map(row => records.get(row)).filter(entry => entry !== current &&
        measured(panels[index], entry).some(axis => reading(current, axis) != null));
      choices.replaceChildren(new Option("＋ 选择同榜模型对照", ""),
        ...candidates.map(entry => new Option(describe(entry), String(entry.index))));
      choices.hidden = !candidates.length;
      const same = candidates.filter(entry => exactId(entry) === peerName);
      if (same.length === 1) choices.value = String(same[0].index);
      paint();
    }
    panels.forEach((panel, index) => {
      const button = action("", panel.name, () => { select(index); onChange(); });
      button.disabled = !available[index];
      tabs.append(button);
    });
    choices.onchange = () => {
      peerName = choices.value === "" ? null : exactId(records.get(board.rows[Number(choices.value)]));
      paint();
      onChange();
    };
    tabs.hidden = panels.length < 2;
    host.append(tabs, tools, body);
    select(panelIndex);
  }
  root.AIStackInsights = Object.freeze({ register, draw, share, matches, badge, access, accessOf,
    matrix, blank, add, labels, licenseFilter, rankMotion, breakout, catalogAccess });
})(globalThis);

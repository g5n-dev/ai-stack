/* Cytoscape owns topology, picking, selection and the viewport. Project the
 * visible nodes to the same glow, contours and light paths as the trend matrix. */
(() => {
  "use strict";
  const T = window.AIStackTrends;
  if (!T) return;
  const muted = Object.freeze({ color: "#94b6cb", rgb: "148,182,203", rings: 4, glow: .13 });
  const amber = Object.freeze({ color: "#ffc260", rgb: "255,184,81", rings: 6, glow: .31 });
  const clamp = (n, low, high) => Math.max(low, Math.min(high, n));

  // An exact canonical tag may annotate a technology with its matching
  // subject. Community names are leaders, never evidence for an entire group.
  function subjectId(data) {
    if (data.layer === "community") return "";
    if (data.id === "tech:rag" || data.id === "tech:rag_scene") return "tag:RAG";
    return data.layer === "tag" ? data.id : "tag:" + data.name;
  }

  function drawMember(g, node) {
    const { x, y, r, heat, item, hot } = node;
    const rgb = heat.rgb;
    const aura = g.createRadialGradient(x, y, 0, x, y, r * 3.8);
    aura.addColorStop(0, `rgba(${rgb},${hot ? .96 : item ? .69 : .38})`);
    aura.addColorStop(.42, `rgba(${rgb},${item || hot ? .2 : .08})`);
    aura.addColorStop(1, `rgba(${rgb},0)`);
    g.fillStyle = aura;
    g.fillRect(x - r * 4, y - r * 4, r * 8, r * 8);
    g.beginPath();
    g.arc(x, y, r, 0, Math.PI * 2);
    g.strokeStyle = `rgba(${rgb},${item || hot ? 1 : .75})`;
    g.lineWidth = hot ? 1.35 : .8;
    g.stroke();
    g.beginPath();
    g.arc(x, y, Math.max(1.1, r * .38), 0, Math.PI * 2);
    g.fillStyle = hot ? "#fff" : heat.color;
    g.fill();
  }

  function badgeCopy(node) {
    const { data, hub, item, hot } = node;
    const name = data.name || data.id;
    const rank = item ? String(node.rank).padStart(2, "0") + "  " : "";
    const signal = item && T.trendCardScoreCopy(item);
    const change = signal && `${signal.status} · ${node.hasPrevious ? item.counts.previous : "—"} → ${signal.evidence} 条`;
    if (data.layer === "community") {
      return [name, `${hub.isCenter ? "展开中 · " : ""}${data.node_count} 个标签`];
    }
    if (hub?.scene === "overview") {
      const coverage = data.article_count ? `全期关联 ${data.article_count} 篇次` : "分类参考 · 暂无文章";
      return [data.overviewLayerName + " · " + hub.memberCount + " 项", name,
        signal ? `上期 ${node.hasPrevious ? item.counts.previous : "—"} → 本期 ${signal.evidence} 条` : coverage];
    }
    if (hub || hot) {
      const meta = change || (data.article_count ? `全期 · ${data.article_count} 篇` : data.layerName);
      return [rank + name, meta].filter(Boolean);
    }
    return [item ? `${name} · ${signal.evidence} 条` : name];
  }

  function overlaps(a, b, pad = 4) {
    return a.left < b.right + pad && a.right + pad > b.left
      && a.top < b.bottom + pad && a.bottom + pad > b.top;
  }

  // Reserve both actual node discs and controls before assigning badges.
  // Lower-priority labels yield to the selected topic and to group titles.
  function place(g, node, lines, width, height, taken, measure) {
    const { x, y, r, hub } = node;
    const main = lines.length > 1;
    const h = main ? 8 + lines.length * 17 : 21;
    const maxWidth = width < 550 ? Math.max(138, width * .43) : width < 810 ? 169 : 212;
    const w = Math.ceil(Math.min(maxWidth, Math.max(...lines.map((line, i) =>
      measure(g, line, i ? T.canvasFont(11) : T.canvasFont(main ? 13 : 11, 600, "sans")) + (main ? 29 : 17)))));
    const dy = hub ? hub.cellRadiusY + 5 : r + 5;
    const dx = hub ? hub.cellRadiusX + 4 : r + 6;
    const right = [x + dx, y - h / 2], left = [x - dx - w, y - h / 2];
    const sides = x < width / 2 ? [left, right] : [right, left];
    const above = [x - w / 2, y - h - dy], below = [x - w / 2, y + dy];
    const variants = hub ? [above, below, ...sides] : [...sides, below, above];
    if (main) {
      for (const d of [r + 10, dy * .75, dy + 18, dy + 36]) {
        for (const a of [0, -.65, .65]) variants.push([x - w / 2 + a * w, y - h - d], [x - w / 2 + a * w, y + d]);
      }
    }
    for (const [u, v] of variants) {
      const bx = Math.round(clamp(u, 7, width - w - 7));
      const by = Math.round(clamp(v, 7, height - h - 7));
      const box = { left: bx, top: by, right: bx + w, bottom: by + h, width: w, height: h };
      if (taken.some((other) => overlaps(box, other, other.disc ? 2 : 5))) continue;
      return box;
    }
    return null;
  }

  function mount(engine, layer) {
    const labels = document.createElement("div");
    labels.className = "graph-badges";
    const stage = engine.container.parentElement;
    stage.append(labels);
    const lights = window.AIStackMatrixLight?.(layer);
    const buttons = new Map();
    // The badge font is independent of zoom. Panning and hover must not
    // remeasure the same labels, especially on CJK fallback font stacks.
    const widths = new Map();
    function measure(g, text, font) {
      const key = font + "\n" + text;
      if (!widths.has(key)) {
        g.font = font;
        if (widths.size >= 512) widths.clear();
        widths.set(key, g.measureText(text).width);
      }
      return widths.get(key);
    }
    function activate(event) {
      const key = event.target.closest("[data-graph-id]")?.dataset.graphId;
      if (key) engine.cy?.getElementById(key).emit("tap");
    }
    labels.addEventListener("click", activate);

    function paint(g, width, height, descriptors, routes, signalMap, windowName) {
      const zoom = engine.cy.zoom();
      const byNode = new Map(descriptors.map((d) => [d.nodeId, d]));
      const nodes = [], hubs = [], paths = [], badges = [], taken = [];
      const anchorById = new Map();
      const selected = engine.selectedNodeId;
      const hovered = engine.hoveredNode?.id();
      T.drawStarfield(g, width, height);
      engine.cy.nodes(":visible").forEach((cyNode) => {
        const data = cyNode.data();
        const { id } = data;
        const { x, y } = cyNode.renderedPosition();
        const descriptor = byNode.get(id);
        if (!descriptor && (x < -48 || y < -48 || x > width + 48 || y > height + 48)) return;
        const hot = hovered === id || selected === id;
        const match = signalMap.get(subjectId(data));
        const item = match?.item;
        const rank = match?.rank;
        const heat = item ? T.heatVisual(item.score) : descriptor?.anchor || hot ? amber : muted;
        const r = descriptor ? clamp(cyNode.renderedWidth() * .53, 7, 24)
          : clamp(cyNode.renderedWidth() * .34, 2.5, 10) + (hot ? 1.8 : 0);
        const priority = hovered === id ? 10 : selected === id ? 9 : descriptor?.anchor ? 8
          : descriptor ? 7 : data.focusSceneRole === "inner" ? 6 : cyNode.hasClass("community-hotspot") ? 5
          : cyNode.hasClass("overview-key") ? 4 : item ? 3 : 0;
        const member = { data, id, x, y, r, item, rank, heat, hot, priority, hasPrevious: match?.hasPrevious };
        if (descriptor) {
          const radius = descriptor.scene === "overview"
            ? descriptor.radius + descriptor.contourStep * 3.3
            : (descriptor.radius + (descriptor.anchor ? 26 : 13)) * zoom;
          const cellRadiusX = Math.max(32, radius);
          const hub = {
            id, x, y, heat, radius: r, rank: rank || descriptor.rank, topic: data.name,
            isCenter: descriptor.anchor, scene: descriptor.scene, layer: descriptor.layer, hot,
            memberCount: descriptor.memberCount,
            cellRadiusX, cellRadiusY: Math.max(28, radius * .77),
            viewportWidth: width, viewportHeight: height, current: item?.counts.current || 0,
          };
          member.hub = hub;
          hubs.push(hub);
          anchorById.set(descriptor.id, hub);
        }
        nodes.push(member);
        const pad = r + (descriptor ? 8 : 1);
        taken.push({ left: x - pad, top: y - pad, right: x + pad, bottom: y + pad, disc: true });
      });
      routes.forEach(({ source, target, count, style }, i) => {
        const from = anchorById.get(source.id), to = anchorById.get(target.id);
        if (!from || !to || !count || Math.hypot(to.x - from.x, to.y - from.y) < 28) return;
        const path = T.drawTopologyRoute(g, from, { ...to, shared: count }, i, style);
        if (path) paths.push(path);
      });
      hubs.forEach((hub) => {
        const contours = hub.heat === muted ? { ...hub, heat: { ...muted, glow: .23, rings: 5 } } : hub;
        T.drawCellContours(g, contours, hub.isCenter, hub.id === hovered);
        T.drawHub(g, hub, hub.isCenter, hub.id === hovered);
      });
      for (const node of nodes) {
        if (!node.hub) drawMember(g, node);
      }

      const used = new Set();
      const bounds = stage.getBoundingClientRect();
      const reserved = ".graph-toolbar, .graph-capacity, .graph-stage__mode-chip, .graph-stage__meta, #graph-detail";
      for (const control of stage.parentElement.querySelectorAll(reserved)) {
        const box = control.getBoundingClientRect();
        if (!box.width || !box.height || getComputedStyle(control).opacity === "0") continue;
        taken.push({ left: box.left - bounds.left, right: box.right - bounds.left,
          top: box.top - bounds.top, bottom: box.bottom - bounds.top });
      }
      g.save();
      nodes.sort((a, b) => b.priority - a.priority || (a.rank || Infinity) - (b.rank || Infinity));
      for (const node of nodes) {
        if (!node.priority && zoom < 1.3) continue;
        if (zoom < .72 && !node.hot && !node.hub) continue;
        if (node.x < 0 || node.y < 0 || node.x > width || node.y > height) continue;
        const full = badgeCopy(node);
        const overview = node.hub?.scene === "overview";
        const compact = overview && (width < 380 || height < 465);
        const brief = overview && full[0].replaceAll(" ", "");
        let lines = compact ? [full[0], full[1] + (node.item ? " " + node.item.unique_events + " 条" : "")] : full;
        if (overview && !compact && width < 550 && node.item)
          lines = [full[0], full[1], full[2].replace("上期 ", "上期").replace("本期 ", "本期")];
        if (overview && height < 190) lines = [brief];
        let box = place(g, node, lines, width, height, taken, measure);
        if (!box && overview && lines.length > 1) {
          lines = [brief];
          box = place(g, node, lines, width, height, taken, measure);
        }
        if (!box) continue;
        taken.push(box);
        badges.push(box);
        used.add(node.id);
        let button = buttons.get(node.id);
        if (!button) {
          button = document.createElement("button");
          button.type = "button";
          button.dataset.graphId = node.id;
          if (overview && node.data.overviewColor)
            button.style.setProperty("--layer-color", node.data.overviewColor);
          labels.append(button);
          buttons.set(node.id, button);
        }
        const code = full.join("\n") + (node.item ? "\n" + windowName + "趋势" : "");
        const caption = lines.join("\n");
        if (button.title !== code || button.dataset.caption !== caption) {
          button.dataset.caption = caption;
          button.title = code;
          button.setAttribute("aria-label", code.replaceAll("\n", "，"));
          button.replaceChildren(...lines.map((line) => {
            const span = document.createElement("span");
            span.textContent = line;
            return span;
          }));
        }
        const css = "graph-badge" + (node.hot || node.hub?.isCenter ? " is-active" : "")
          + (lines.length === 1 ? (overview ? " is-condensed" : " is-small") : "");
        if (button.className !== css) button.className = css;
        button.style.transform = `translate(${box.left}px,${box.top}px)`;
        button.style.width = box.width + "px";
        button.style.height = box.height + "px";
      }
      g.restore();
      for (const [key, button] of buttons) {
        if (!used.has(key)) {
          button.remove();
          buttons.delete(key);
        }
      }
      lights?.show(width, height, hubs, paths, hovered, badges);
    }

    function pause() { lights?.clear(); }
    function destroy() {
      pause();
      // A retained button (focus, browser tools) should not hold on to
      // the other labels, their click handler or the entire previous graph.
      labels.removeEventListener("click", activate);
      labels.replaceChildren();
      labels.remove();
      buttons.clear();
      widths.clear();
    }
    return { paint, pause, destroy };
  }

  window.AIStackGraphField = Object.freeze({ mount, subjectId });
})();

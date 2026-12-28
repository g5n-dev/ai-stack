/* Windowed signals for the graph. Scores, evidence, paths and hit targets
 * are shared with /trends/. The archive graph never contributes to a rank. */
(() => {
  "use strict";
  const T = window.AIStackTrends;
  const keywords = window.AIStackKeywords;

  function mount(root, { focus, refresh }) {
    const get = (id) => document.getElementById(id);
    const base = root.dataset.basePath;
    const source = T.createTrendSource(root.dataset.trendsIndexUrl);
    const elements = {
      list: get("signal-list"),
      matrix: get("trend-matrix"),
      matrixPanel: get("trend-matrix-panel"),
      matrixTooltip: get("trend-matrix-tooltip"),
    };
    const lights = window.AIStackMatrixLight?.(elements.matrixPanel.querySelector(".trend-matrix-light"));
    const query = get("signal-query");
    const toggle = get("signal-list-toggle");
    const guide = get("signal-guide");
    const glossary = new Map([...get("signal-fallback").querySelectorAll("[data-signal-id]")].map((row) =>
      [row.dataset.signalId, { intro: row.querySelector("p")?.textContent, href: row.querySelector("a").href }]));
    const windows = [...root.querySelectorAll("[data-graph-window]")];
    const filters = [...root.querySelectorAll("[data-signal-filter]")];
    const lifecycle = new AbortController();
    const listen = (element, type, handler) => element.addEventListener(type, handler, { signal: lifecycle.signal });
    const model = { state: {}, index: null, windowData: null, points: [], hoveredId: "", keyboardId: "" };
    model.wordPanel = keywords.mountMatrix(root);
    let active = false, current = [], selected = null, request, ranking;
    let phase = "loading", historyError = false;

    function snapshotLabel() {
      return model.windowData ? T.freshnessStatus(model.index.data_as_of).label
        : phase === "error" ? "趋势载入失败" : "同步中";
    }

    function persist(push = false) {
      const url = new URL(location.href);
      const params = new URLSearchParams(T.serializeState(model.state));
      for (const name of ["mode", "node", "return_to"]) {
        if (url.searchParams.has(name)) params.set(name, url.searchParams.get(name));
      }
      url.search = params;
      if (url.href !== location.href) history[push ? "pushState" : "replaceState"]({}, "", url);
      T.syncNavigation(document, base, "/trends/", model.state);
    }

    function listOpen(open) {
      toggle.setAttribute("aria-expanded", String(open));
      toggle.textContent = open ? "收起" : "榜单";
      root.classList.toggle("show-signal-list", open);
    }

    function message(title, detail, retry = "") {
      get("signal-message").hidden = !title;
      get("signal-message-title").textContent = title;
      get("signal-message-text").textContent = detail;
      get("signal-retry").hidden = !retry;
      get("signal-retry").textContent = retry || "重新加载";
      if (title) get("signal-status").textContent = title + "。" + detail;
    }

    function paint() {
      if (active) T.renderTrendMatrix(elements, model, lights, ranking);
    }

    function renderSelection() {
      const data = model.windowData;
      selected = ranking.center || null;
      get("signal-selection").hidden = !selected;
      const entry = glossary.get(selected?.id);
      const intro = get("signal-intro");
      intro.hidden = !entry?.intro;
      intro.textContent = intro.title = entry?.intro || "";
      if (entry?.intro) intro.href = entry.href;
      else intro.removeAttribute("href");
      for (const button of elements.list.querySelectorAll("[data-topic-id]")) {
        button.setAttribute("aria-pressed", String(button.dataset.topicId === selected?.id));
        button.classList.remove("is-linked");
      }
      if (!selected) {
        get("signal-topic").textContent = "";
        get("signal-summary").textContent = "";
        get("signal-change").textContent = "";
        get("signal-trend").removeAttribute("href");
        get("signal-focus").removeAttribute("aria-label");
        return;
      }
      const copy = T.trendCardScoreCopy(selected);
      const shared = model.overlaps?.get(selected.topic);
      const change = T.trendRowText(selected, data);
      const rank = ranking.ranks.get(selected.id);
      get("signal-topic").textContent = selected.topic;
      get("signal-change").textContent = change;
      const summary = [model.wordPanel?.kinds.get(selected.topic), copy.heat + " · " + copy.score + " 分",
        copy.sources + " 个来源"].filter(Boolean);
      if (shared) summary.push("与 " + shared.size + " 个主题共现");
      if (historyError) summary.push("共现与曲线暂不可用");
      get("signal-summary").textContent = summary.join("　");
      get("signal-trend").href = T.withBasePath("/trends/", base)
        + T.serializeState({ ...model.state, topic: selected.id }) + "#trend-detail";
      get("signal-status").textContent = ranking.label + "第 " + rank + " 名，" + selected.topic + "，" + change + "。" + summary.join("，");
      get("signal-focus").setAttribute("aria-label", "进入 " + selected.topic + " 节点邻域");
    }

    function highlightReset() {
      model.hoveredId = "";
      model.keyboardId = "";
      elements.matrix.style.cursor = "default";
      elements.matrixTooltip.hidden = true;
      elements.matrixTooltip.setAttribute("aria-hidden", "true");
    }

    function select(id) {
      if (!current.some((item) => item.id === id)) return;
      model.state.topic = id;
      ranking = T.matrixRanking(model.windowData, model.state);
      persist(true);
      listOpen(false);
      highlightReset();
      renderSelection();
      paint();
      const button = elements.list.querySelector('[aria-pressed="true"]');
      if (button && !button.matches(":focus")) button.scrollIntoView({ block: "nearest" });
      if (toggle.offsetWidth) elements.matrix.focus({ preventScroll: true });
    }

    function renderRows() {
      const data = model.windowData;
      elements.list.replaceChildren();
      for (const item of current) {
        const row = document.createElement("li");
        const button = document.createElement("button");
        button.type = "button";
        button.dataset.topicId = item.id;
        const visual = T.heatVisual(item.score);
        button.style.setProperty("--trend-card-heat", visual.rgb);
        const rank = document.createElement("span");
        rank.className = "signal-rank";
        rank.textContent = String(ranking.ranks.get(item.id)).padStart(2, "0");
        const name = document.createElement("strong");
        name.textContent = item.topic;
        const change = document.createElement("small");
        change.textContent = T.trendRowText(item, data);
        const trace = document.createElement("span");
        trace.className = "trend-card__trace";
        trace.dataset.traceId = item.id;
        button.append(rank, name, change, trace);
        row.append(button);
        elements.list.append(row);
      }
      fillTraces();
    }

    function fillTraces() {
      for (const slot of elements.list.querySelectorAll("[data-trace-id]")) {
        const counts = model.traces?.get(slot.dataset.traceId);
        if (counts && !slot.childElementCount) {
          slot.title = T.traceLabel(counts, model.windowData);
          keywords.miniPlot(slot, counts, 96, 28);
        }
      }
    }

    function render() {
      const data = model.windowData;
      if (data) {
        const facets = T.reconcileFacetState(model.state, data.facets);
        model.state = facets.state;
        if (facets.changed && active) persist();
      }
      const state = model.state;
      const label = T.WINDOW_LABELS[state.window];
      ranking = T.matrixRanking(data, state);
      current = ranking.trends;
      if (state.topic && data && !current.some((item) => item.id === state.topic)) {
        state.topic = "";
        if (active) persist();
      }
      for (const button of windows) {
        button.setAttribute("aria-pressed", String(button.dataset.graphWindow === state.window));
      }
      root.dataset.signalState = phase;
      T.syncNavigation(document, base, "/trends/", state);
      refresh();
      if (!active) return;
      root.classList.toggle("is-ready", phase === "ready");
      get("graph-live-state").textContent = snapshotLabel();
      get("signal-as-of").dateTime = data?.data_as_of || "";
      get("signal-as-of").textContent = data ? "数据截止 " + T.formatTimestamp(data.data_as_of) : "";
      const stats = model.index?.stats.windows[state.window];
      const conditions = T.filterLabels(state);
      const matching = conditions.length ? "匹配 " + current.length + " / " : "";
      get("signal-stats").textContent = data ? [label, matching + stats.trend_count + " 个主题",
        stats.trend_count ? stats.source_count + " 个来源" : "",
        data.basis && data.basis.current.total + " 条去重事件"].filter(Boolean).join(" · ") : label;
      for (const button of filters) {
        const signal = button.dataset.signalFilter;
        const count = T.filterTrends(data?.trends, { ...state, signal }).length;
        const pressed = state.signal === signal;
        button.setAttribute("aria-pressed", String(pressed));
        button.disabled = !data || (!count && !pressed && signal !== "all");
        button.querySelector("span").textContent = data ? String(count) : "";
      }
      const context = get("signal-context");
      context.hidden = !(state.source || state.scenario || !filters.some((b) => b.dataset.signalFilter === state.signal));
      context.title = context.textContent = conditions.join(" / ");
      get("signal-clear").hidden = !conditions.length;
      query.disabled = !data;
      highlightReset();
      elements.matrixPanel.hidden = !current.length;
      renderRows();
      renderSelection();
      paint();
      if (phase === "error") message("暂时无法载入" + label + "趋势", "本期数据未通过加载或校验，已清除上期结果。", "重新加载");
      else if (!data) message("正在载入" + label + "趋势", "正在核对主题与去重事件。");
      else if (!data.trends.length) message("近 " + label + " 暂无上榜主题",
        (data.basis ? "本期收录 " + data.basis.current.total + " 条去重事件。" : "")
        + "单个主题至少需要 " + data.minimum_unique_events + " 条独立证据。可以切换时间窗口。");
      else if (!current.length && state.query && ranking.candidates.length && model.wordTraces) {
        message("找到 " + ranking.candidates.length + " 个匹配词",
          "当前筛选下没有对应的上榜主题。点击下方词名查看两期曲线和证据。", "清除筛选");
      } else if (!current.length) message("没有匹配的主题", "换个关键词，或清除来自趋势页的筛选。", "清除筛选");
      else message("", "");
    }

    async function load(name) {
      request?.abort();
      const controller = new AbortController();
      request = controller;
      model.state.window = name;
      model.windowData = model.traces = model.overlaps = model.wordTraces = model.related = model.wordRows = null;
      model.wordPanel?.show(null);
      model.points = [];
      historyError = false;
      phase = "loading";
      render();
      const timeout = setTimeout(() => controller.abort(), 15000);
      try {
        const index = model.index || await source.manifest(controller.signal);
        if (request !== controller) return;
        model.index = index;
        const data = await source.loadWindow(index, name, controller.signal);
        if (request !== controller) return;
        model.windowData = data;
        phase = "ready";
      } catch {
        if (request !== controller) return;
        phase = "error";
        model.index = model.windowData = null;
        render();
        return;
      } finally {
        clearTimeout(timeout);
      }
      render();
      const data = model.windowData;
      if (!model.index.history || !data.basis) return;
      try {
        const chunks = await source.history(model.index);
        if (request !== controller) return;
        if (chunks.some((chunk) => chunk.as_of !== data.basis.as_of)) throw new Error("history cutoff");
        const rows = chunks.flatMap((chunk) => chunk.rows);
        model.wordTraces = keywords.checkedTraces(rows, data);
        model.wordRows = rows;
        Object.assign(model, T.topicTraces(rows, data, keywords, model.wordPanel?.kinds));
      } catch {
        if (request !== controller) return;
        historyError = true;
      }
      if (active) {
        if (!current.length) return render();
        fillTraces();
        renderSelection();
        paint();
      }
      refresh();
    }

    function restore(show, search) {
      active = show;
      listOpen(false);
      if (!active) {
        highlightReset();
        model.wordPanel?.show(null);
        model.points = [];
        lights?.clear();
      }
      const params = new URLSearchParams(search);
      const back = T.safeInternalUrl(params.get("return_to"));
      // Restore only known trend fields from a same-site return path. A
      // changed window or a new selection must override the older context.
      if (back !== "#") {
        const url = new URL(back, location.href);
        if (url.pathname === T.withBasePath("/trends/", base)) {
          for (const key of new Set(url.searchParams.keys())) {
            if (!params.has(key) && key !== "mode" && key !== "node") {
              url.searchParams.getAll(key).forEach((value) => params.append(key, value));
            }
          }
        }
      }
      if (!show && params.get("mode") === "focus" && params.get("node")?.startsWith("tag:")) {
        params.set("topic", params.get("node"));
      }
      const state = T.parseState(params.toString());
      model.state = state;
      query.value = state.query;
      if (model.windowData?.window === state.window) render();
      else load(state.window);
    }

    function topicState(topic) {
      const state = { ...model.state, topic };
      if (T.filterTrends(model.windowData?.trends, state).some((row) => row.id === topic)) return state;
      return { window: state.window, topic, words: state.words };
    }

    function clearFilters() {
      Object.assign(model.state, { query: "", source: "", scenario: "", signal: "all" });
      query.value = "";
      persist();
      render();
    }

    for (const button of windows) listen(button, "click", () => {
      const name = button.dataset.graphWindow;
      if (name === model.state.window && phase !== "error") return;
      model.state.window = name;
      persist(true);
      load(name);
    });
    for (const button of filters) listen(button, "click", () => {
      const signal = button.dataset.signalFilter;
      if (signal === model.state.signal) return;
      model.state.signal = signal;
      persist(true);
      render();
      elements.list.scrollTop = 0;
    });
    listen(toggle, "click", () => listOpen(toggle.getAttribute("aria-expanded") !== "true"));
    listen(document, "pointerdown", (event) => {
      if (!guide.contains(event.target)) guide.open = false;
    });
    listen(query, "input", () => {
      model.state.query = query.value.trim().slice(0, 100);
      persist();
      render();
    });
    listen(query, "keydown", (event) => {
      if (event.key === "Enter" && !event.isComposing && current.length) select(current[0].id);
    });
    listen(get("signal-clear"), "click", clearFilters);
    listen(get("signal-retry"), "click", () => phase === "error" ? load(model.state.window) : clearFilters());
    listen(get("signal-focus"), "click", () => { if (selected) focus(selected.graph_node_id); });
    listen(elements.list, "click", (event) => {
      const button = event.target.closest("[data-topic-id]");
      if (button) select(button.dataset.topicId);
    });
    listen(document, "keydown", (event) => {
      if (!active || root.querySelector(".matrix-word-dialog[open]")) return;
      if ((event.metaKey || event.ctrlKey) && event.key.toLowerCase() === "k") {
        event.preventDefault();
        if (toggle.offsetWidth) listOpen(true);
        query.select();
      } else if (event.key === "Escape") {
        listOpen(false);
        guide.open = false;
      }
    });
    T.bindMatrixInteractions({
      document, elements, model, lights, listen, onSelect: select,
      isReady: () => active && phase === "ready",
    });
    const observer = new ResizeObserver(paint);
    observer.observe(elements.matrix);
    return {
      restore, source, model, topicState,
      get selected() { return selected; },
      get phase() { return phase; },
      get snapshotLabel() { return snapshotLabel(); },
      destroy() {
        lifecycle.abort();
        observer.disconnect();
        request?.abort();
        request = null;
        lights?.clear();
      },
    };
  }

  window.AIStackGraphSignals = Object.freeze({ mount });
})();

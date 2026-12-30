/* Windowed signals for the graph. Scores, evidence, paths and hit targets
 * are shared with /trends/. The archive graph never contributes to a rank. */
(() => {
  "use strict";
  const T = window.AIStackTrends;
  const keywords = window.AIStackKeywords;
  const R = window.AIStackGraphRelations;
  const get = (id) => document.getElementById(id);

  function mountEvidence(base, listen) {
    const proof = get("signal-proof"), events = get("signal-events");
    const more = get("signal-more"), peer = get("signal-peer"), compare = get("signal-compare");
    let rows = [], facets, leads;
    const labels = { ask: "待核实", note: "导读", writer: "模型导读", prompt: "阅读提示", intro: "要点解读" };
    const shown = new Set();

    function appendBatch() {
      const start = events.childElementCount;
      for (const row of rows.slice(start, start + 5)) {
        const li = document.createElement("li");
        const link = document.createElement("a");
        link.href = T.withBasePath(row.url, base);
        const meta = document.createElement("small");
        meta.textContent = [T.formatTimestamp(row.at).slice(5, 10), T.formatSourceName(row.source),
          keywords.evidenceKind(row.kind)].join(" · ");
        const title = document.createElement("span");
        title.textContent = row.title;
        link.title = row.title;
        link.append(meta);
        const hint = leads?.get(row);
        if (hint && !shown.has(hint.text)) {
          const lead = document.createElement(hint.type === "note" ? "strong" : "b");
          lead.dataset.kind = hint.type;
          lead.textContent = hint.text;
          meta.textContent += " · " + labels[hint.type];
          link.append(lead);
          shown.add(hint.text);
        }
        link.append(title);
        const terms = facets(row);
        if (terms.length) {
          const context = document.createElement("em");
          context.textContent = terms.join(" · ");
          link.append(context);
        }
        li.append(link);
        events.append(li);
      }
      const left = rows.length - events.childElementCount;
      more.hidden = !left;
      more.textContent = "再看 " + Math.min(left, 5) + " 条（剩余 " + left + "）";
      if (start) events.children[start]?.firstElementChild.focus({ preventScroll: true });
    }
    listen(more, "click", appendBatch);

    return (model, ranking, error) => {
      const { center, neighbours, pair } = ranking;
      const kinds = model.wordPanel.kinds;
      const data = model.windowData;
      proof.hidden = !center || (!model.hits && !error);
      if (rows.length) proof.scrollTop = 0;
      rows = [];
      shown.clear();
      leads = model.leads;
      events.replaceChildren();
      peer.replaceChildren();
      get("signal-relation").hidden = !pair;
      get("signal-history-retry").hidden = !error;
      more.hidden = true;
      compare.hidden = !pair;
      compare.removeAttribute("href");
      get("signal-center").textContent = "";
      get("signal-totals").textContent = "";
      get("signal-detail").textContent = "";
      if (proof.hidden) return;
      get("signal-proof-heading").textContent = pair ? "共同事件" : "主题证据";
      get("signal-center").textContent = [kinds.get(center.topic), center.topic].filter(Boolean).join(" · ");
      if (error) {
        get("signal-detail").textContent = "未能核对事件记录，暂时隐藏关联、曲线与文章。";
        return;
      }
      if (pair) {
        for (const { target, count, kind } of neighbours) {
          const label = [kind, target.topic, count + " 条"].filter(Boolean).join(" · ");
          peer.add(new Option(label, target.id));
        }
        peer.value = pair.target.id;
        compare.href = T.withBasePath("/trends/", base) + T.serializeState({
          window: data.window, words: [center.topic, pair.target.topic],
        }) + "#kw-heading";
      }
      const result = R.evidence(model.hits, center, pair);
      facets = (row) => row.terms.filter((term) => term !== center.topic && term !== pair?.target.topic
        && ["场景", "方法", "架构", "工艺", "协议"].includes(kinds.get(term))).slice(0, 2);
      rows = result.current;
      const previous = data.basis.previous.total ? result.previous + " 条" : "无数据";
      get("signal-totals").textContent = "本期 " + rows.length + " 条　上期 " + previous;
      const titles = rows.filter((row) => row.kind === "title").length;
      const supported = rows.length - titles;
      get("signal-detail").textContent = [
        pair && "占中心主题 " + center.counts.current + " 条事件的 " + Math.round(100 * rows.length / center.counts.current) + "%",
        supported && supported + " 条有摘要、节选或正文",
        titles && titles + " 条仅有标题",
      ].filter(Boolean).join(" · ");
      appendBatch();
    };
  }

  function mount(root, { focus, refresh }) {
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
    const compact = window.matchMedia("(max-width: 900px)");
    const guide = get("signal-guide");
    const brief = root.querySelector("[data-first-signals]");
    const glossary = new Map([...get("signal-fallback").querySelectorAll("[data-signal-id]")].map((row) =>
      [row.dataset.signalId, { intro: row.querySelector("p")?.textContent, href: row.querySelector("a").href }]));
    const windows = [...root.querySelectorAll("[data-graph-window]")];
    const filters = [...root.querySelectorAll("[data-signal-filter]")];
    const lifecycle = new AbortController();
    const listen = (element, type, handler) => element.addEventListener(type, handler, { signal: lifecycle.signal });
    const model = { state: {}, index: null, windowData: null, points: [], hoveredId: "", keyboardId: "" };
    model.wordPanel = keywords.mountMatrix(root);
    const kinds = model.wordPanel.kinds;
    const showEvidence = mountEvidence(base, listen);
    const orbit = T.eventOrbit(root, window);
    const cached = new Map();
    let pendingHistory = null;
    let active = false, current = [], selected = null, request, ranking;
    let phase = "loading", historyError = false;

    function snapshotLabel() {
      return model.windowData ? T.freshnessStatus(model.index.refresh_as_of || model.index.data_as_of).label
        : phase === "error" ? "趋势载入失败" : "同步中";
    }

    function serialize(state) {
      const params = new URLSearchParams(T.serializeState(state));
      if (state.brands) params.set("scope", "brands");
      if (state.peer) params.set("peer", state.peer);
      return params;
    }

    function persist(push = false) {
      const url = new URL(location.href);
      const params = serialize(model.state);
      for (const name of ["mode", "node", "return_to"]) {
        if (url.searchParams.has(name)) params.set(name, url.searchParams.get(name));
      }
      url.search = params;
      if (url.href !== location.href) history[push ? "pushState" : "replaceState"]({}, "", url);
      T.syncNavigation(document, base, "/trends/", model.state);
    }

    function listOpen(open) {
      toggle.setAttribute("aria-expanded", String(open));
      toggle.textContent = open ? "收起" : root.classList.contains("is-event-day") ? "线索" : "榜单";
      root.classList.toggle("show-signal-list", open);
      if (open && active) fillTraces();
    }
    listen(compact, "change", () => { if (active) fillTraces(); });

    function message(title, detail, retry = "") {
      get("signal-message").hidden = !title;
      get("signal-message-title").textContent = title;
      get("signal-message-text").textContent = detail;
      get("signal-retry").hidden = !retry;
      get("signal-retry").textContent = retry || "重新加载";
      if (title) get("signal-status").textContent = title + "。" + detail;
    }

    let paintedWidth, paintedHeight;
    function paint() {
      if (!active) return;
      T.renderTrendMatrix(elements, model, lights, ranking);
      paintedWidth = model.points[0]?.viewportWidth || 0;
      paintedHeight = model.points[0]?.viewportHeight || 0;
    }

    function project() {
      const state = model.state;
      const board = T.matrixRanking(model.windowData, state, keywords, kinds);
      return R.project(board, model.relations, state);
    }

    function renderSelection() {
      const data = model.windowData;
      selected = ranking.center || null;
      showEvidence(model, ranking, historyError);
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
      const shared = ranking.neighbours;
      const change = T.trendRowText(selected, data);
      const rank = ranking.ranks.get(selected.id);
      get("signal-topic").textContent = selected.topic;
      get("signal-change").textContent = change;
      const summary = [model.wordPanel?.kinds.get(selected.topic), copy.heat + " · " + copy.score + " 分",
        copy.sources + " 个来源"].filter(Boolean);
      if (model.hits) summary.push("与 " + shared.length + " 个技术主题共现");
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
      const target = model.windowData?.trends.find((item) => item.id === id);
      if (!target) return;
      const outside = !current.includes(target);
      if (outside) {
        Object.assign(model.state, { query: "", source: "", scenario: "", signal: "all",
          brands: R.isBrand(target.topic, kinds) });
        query.value = "";
      }
      // Following an edge reverses the pair, provided the previous centre
      // is itself a technical neighbour of the new one.
      if (selected?.id !== id) {
        model.state.peer = model.relations.links.get(id)?.some((link) => link.target === selected)
          ? selected.id : "";
      }
      model.state.topic = id;
      persist(true);
      listOpen(false);
      if (outside) render();
      else {
        ranking = project();
        highlightReset();
        renderSelection();
        paint();
      }
      const button = elements.list.querySelector('[aria-pressed="true"]');
      if (button && !button.matches(":focus")) button.scrollIntoView({ block: "nearest" });
      if (toggle.offsetWidth) elements.matrix.focus({ preventScroll: true });
    }

    function renderRows(day) {
      const data = model.windowData;
      elements.list.replaceChildren();
      if (day) {
        for (const item of data.discovery) {
          if (R.isBrand(item.name, kinds) !== Boolean(model.state.brands)) continue;
          const row = document.createElement("li");
          const button = document.createElement("button");
          button.type = "button";
          button.dataset.clue = item.name;
          button.setAttribute("aria-pressed", String(model.state.query === item.name));
          const name = document.createElement("strong"), count = document.createElement("small");
          name.textContent = item.name;
          count.textContent = [kinds.get(item.name), item.current + " 条事件"].filter(Boolean).join(" · ");
          button.append(name, count);
          row.append(button);
          elements.list.append(row);
        }
        return;
      }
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
      // Keep accessible buttons and counts. A phone's closed ranking has
      // no visible plots, so defer their geometry until it opens.
      if (compact.matches && toggle.getAttribute("aria-expanded") !== "true") return;
      for (const slot of elements.list.querySelectorAll("[data-trace-id]")) {
        const counts = model.traces?.get(slot.dataset.traceId);
        if (counts && !slot.childElementCount) {
          slot.title = T.traceLabel(counts, model.windowData);
          keywords.miniPlot(slot, counts, 96, 28);
        }
      }
    }

    function clockTopics(data) {
      if (data?.window !== "24h" || model.state.brands) return data?.trends;
      // While history loads, the verified counts arrive before the relations.
      return data === model.windowData ? model.relations.subjects
        : data.trends.filter(item => !R.isBrand(item.topic, kinds));
    }

    function render() {
      const data = model.windowData;
      if (data) {
        const facets = T.reconcileFacetState(model.state, data.facets);
        model.state = facets.state;
        const clearStatus = T.isSparseDay(data, clockTopics(data)) && model.state.signal !== "all";
        if (clearStatus) model.state.signal = "all";
        if ((facets.changed || clearStatus) && active) persist();
      }
      const state = model.state;
      const label = T.WINDOW_LABELS[state.window];
      const { subjects, brands } = model.relations;
      const requested = data?.trends.find((item) => item.id === state.topic);
      const previousScope = state.brands;
      const board = T.matrixRanking(data, state, keywords, kinds);
      if (requested) state.brands = R.isBrand(requested.topic, kinds);
      else if (state.query && data) state.brands = R.searchBrands(board, kinds, state.brands);
      ranking = R.project(board, model.relations, state);
      current = ranking.trends;
      if (data && active) {
        let changed = state.brands !== previousScope;
        if (state.topic && !current.some((item) => item.id === state.topic)) {
          state.topic = "";
          changed = true;
        }
        if (!historyError && state.peer && ranking.pair?.target.id !== state.peer) {
          state.peer = "";
          changed = true;
        }
        if (changed) persist();
      }
      for (const button of windows) {
        button.setAttribute("aria-pressed", String(button.dataset.graphWindow === state.window));
      }
      root.dataset.signalState = phase;
      if (phase !== "loading" || !active || state.window !== "30d" || state.query || state.topic || state.brands) {
        brief?.remove();
      }
      T.syncNavigation(document, base, "/trends/", state);
      refresh();
      if (!active) return;
      root.classList.toggle("is-ready", phase === "ready");
      const windowData = data || pendingHistory?.data;
      const topics = clockTopics(windowData);
      const day = T.dayEvents(data, model.wordRows, state, kinds, topics);
      const notice = orbit?.show(model, day, windowData, topics);
      const clock = Boolean(day || notice);
      root.classList.toggle("is-event-day", clock);
      if (toggle.getAttribute("aria-expanded") !== "true") toggle.textContent = clock ? "线索" : "榜单";
      get("graph-live-state").textContent = snapshotLabel();
      const stamp = get("signal-as-of");
      const refreshed = data && model.index.refresh_as_of;
      stamp.dateTime = refreshed || data?.data_as_of || "";
      stamp.textContent = data ? (refreshed ? "最近采集 " : "数据截止 ") + T.formatTimestamp(stamp.dateTime) : "";
      stamp.title = data ? "事件数据截止 " + T.formatTimestamp(data.data_as_of) + "（北京时间）" : "";
      const conditions = T.filterLabels(state);
      const matching = conditions.length ? "匹配 " + current.length + " / " : "";
      get("signal-title").textContent = clock ? "事件时钟" : state.brands ? "品牌关联" : "技术关联";
      get("signal-stats").textContent = clock ? label + " · " + (day?.length ?? windowData.basis.current.total) + " 条事件" : data ? [label, matching + (state.brands
        ? brands.length + " 个品牌" : subjects.length + " 个技术主题"),
        data.basis && data.basis.current.total + " 条去重事件"].filter(Boolean).join(" · ") : label;
      for (const button of filters) {
        const signal = button.dataset.signalFilter;
        const brand = signal === "brands";
        const count = clock && !(brand && brands.length) ? (signal === "all" || brand
          ? windowData.discovery.filter(d => R.isBrand(d.name, kinds) === brand).length : 0)
          : T.filterTrends(brand ? brands : subjects, { ...state, signal: brand ? "all" : signal }).length;
        const pressed = state.brands ? brand : state.signal === signal;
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
      get("signal-explorer").hidden = clock || (!current.length && !(data?.discovery.length && model.wordTraces && ranking.candidates.length));
      // The loading message occupies the same flex column as the canvas.
      // Remove it before measuring, or the first graph is drawn twice.
      if (current.length || day?.length || notice) message("", "");
      renderRows(day);
      renderSelection();
      paint();
      if (phase === "error") message("暂时无法载入" + label + "趋势", "本期数据未通过加载或校验，已清除上期结果。", "重新加载");
      else if (notice) get("signal-status").textContent = notice;
      else if (!data) message("正在载入" + label + "趋势", "正在核对主题与去重事件。");
      else if (day?.length) get("signal-status").textContent = "24 小时内 " + day.length + " 条去重事件，按时间查看。";
      else if (day) message("没有匹配的事件", "换个关键词，或查看这一天的全部收录。", "清除筛选");
      else if (!data.trends.length) message("近 " + label + " 暂无上榜主题",
        (data.basis ? "本期收录 " + data.basis.current.total + " 条去重事件。" : "")
        + "单个主题至少需要 " + data.minimum_unique_events + " 条独立证据。可以切换时间窗口。");
      else if (!current.length && state.query && ranking.candidates.length && model.wordTraces) {
        message("找到 " + ranking.candidates.length + " 个匹配词",
          "当前筛选下没有对应的上榜主题。点击下方词名查看两期曲线和证据。", "清除筛选");
      } else if (!current.length) message("没有匹配的主题", "换个关键词，或清除来自趋势页的筛选。", "清除筛选");
    }

    function derive(data, chunks) {
      if (!chunks || chunks.some((part) => part.as_of !== data.basis.as_of)) throw new Error("history cutoff");
      const wordRows = chunks.flatMap((part) => part.rows);
      const wordTraces = keywords.checkedTraces(wordRows, data);
      const hits = R.indexEvidence(wordRows, T.windowRange(data), data.trends);
      const projection = T.topicTraces(wordRows, data, keywords, kinds);
      for (const [id, words] of projection.related) {
        const details = new Set(projection.details.get(id).map((item) => item.name));
        const technical = words.filter((item) => !R.isBrand(item.name, kinds));
        technical.sort((a, b) => Number(details.has(b.name)) - Number(details.has(a.name)) || b.count - a.count);
        projection.related.set(id, technical);
      }
      const leads = R.matchLeads(chunks, model.index.history, get("signal-events").dataset.leads);
      return { ...projection, wordRows, wordTraces, hits, leads };
    }

    function accept(data, chunks) {
      const result = { windowData: data };
      if (model.index.history && data.basis) {
        try {
          Object.assign(result, derive(data, chunks));
        } catch {
          historyError = true;
        }
      }
      result.relations = R.buildIndex(data.trends, result.overlaps, kinds, result.hits);
      if (!historyError) cached.set(data.window, result);
      Object.assign(model, result);
      phase = "ready";
    }

    // The archive draws its labels from a checked window alone. Only a
    // detail chart or the relations view needs individual historical events.
    async function showHistory() {
      if (!pendingHistory || pendingHistory.started) return;
      const pending = pendingHistory;
      pending.started = true;
      const chunks = await (pending.history || source.history(model.index).catch(() => null));
      if (pending !== pendingHistory || !request) return;
      pendingHistory = null;
      accept(pending.data, chunks);
      render();
    }

    async function load(name) {
      request?.abort();
      pendingHistory = null;
      const controller = new AbortController();
      request = controller;
      model.state.window = name;
      historyError = false;
      model.windowData = model.traces = model.overlaps = model.wordTraces = model.related = model.wordRows = null;
      model.hits = model.details = model.leads = null;
      model.relations = R.buildIndex([], null, kinds);
      model.wordPanel.show(null);
      model.points = [];
      if (cached.has(name)) {
        Object.assign(model, cached.get(name));
        phase = "ready";
        render();
        return;
      }
      phase = "loading";
      const timeout = setTimeout(() => controller.abort(), 15000);
      try {
        // Start fetching before the loading state performs any layout work.
        const manifest = model.index || source.manifest(controller.signal);
        render();
        const index = await manifest;
        if (request !== controller) return;
        model.index = index;
        // Both are immutable, hash-checked references from this manifest.
        // An unavailable history must never leave yesterday's edges visible.
        const windowData = source.loadWindow(index, name, controller.signal);
        const history = active && index.history ? source.history(index).catch(() => null) : null;
        const data = await windowData;
        if (request !== controller) return;
        if (index.history && data.basis) {
          pendingHistory = { data, history };
          if (active) {
            if (T.isSparseDay(data, clockTopics(data))) render();
            return showHistory();
          }
          model.windowData = data;
          phase = "ready";
        } else accept(data, null);
      } catch {
        if (request !== controller) return;
        phase = "error";
        model.index = model.windowData = null;
        cached.clear();
      } finally {
        clearTimeout(timeout);
      }
      render();
    }

    function restore(show, search) {
      active = show;
      listOpen(false);
      if (!active) {
        orbit?.clear();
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
      state.brands = params.get("scope") === "brands";
      state.peer = T.parseState(new URLSearchParams({ topic: params.get("peer") || "" }).toString()).topic;
      model.state = state;
      query.value = state.query;
      if (pendingHistory?.data.window === state.window) {
        // Switching back to a structural view while the matrix is loading
        // should immediately restore the already-verified window.
        model.windowData = active ? null : pendingHistory.data;
        phase = active ? "loading" : "ready";
        if (active) showHistory();
        render();
      } else if (model.windowData?.window !== state.window) load(state.window);
      else render();
    }

    function topicState(topic) {
      const state = { ...model.state, topic };
      if (T.filterTrends(model.windowData?.trends, state).some((row) => row.id === topic)) return state;
      return { window: state.window, topic, words: state.words };
    }

    function clearFilters() {
      Object.assign(model.state, { query: "", source: "", scenario: "", signal: "all",
        topic: "", peer: "", brands: false });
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
      if (button.getAttribute("aria-pressed") === "true") return;
      model.state.brands = signal === "brands";
      model.state.signal = model.state.brands ? "all" : signal;
      model.state.peer = model.state.topic = "";
      // A vendor-only query would immediately force the brand view back on
      // when the user explicitly returns to the technical overview.
      if (signal === "all" && model.state.query && !T.filterTrends(model.relations.subjects, model.state).length) {
        query.value = model.state.query = "";
      }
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
      model.state.peer = model.state.topic = "";
      if (!model.state.query) model.state.brands = false;
      persist();
      render();
    });
    listen(query, "keydown", (event) => {
      if (event.key === "Enter" && !event.isComposing && current.length) select(current[0].id);
    });
    function choosePeer(id) {
      if (!selected || !ranking.neighbours.some((link) => link.target.id === id)) return;
      model.state.topic = selected.id;
      model.state.peer = id;
      ranking = project();
      persist(true);
      highlightReset();
      renderSelection();
      paint();
    }
    listen(get("signal-peer"), "change", (event) => choosePeer(event.target.value));
    listen(get("signal-history-retry"), "click", () => {
      model.index = null;
      cached.clear();
      load(model.state.window);
    });
    listen(get("signal-clear"), "click", clearFilters);
    listen(get("signal-retry"), "click", () => phase === "error" ? load(model.state.window) : clearFilters());
    listen(get("signal-focus"), "click", () => { if (selected) focus(selected.graph_node_id); });
    listen(elements.list, "click", (event) => {
      const clue = event.target.closest("[data-clue]");
      if (clue) {
        query.value = model.state.query = model.state.query === clue.dataset.clue ? "" : clue.dataset.clue;
        persist(true);
        listOpen(false);
        render();
        return;
      }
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
      document, elements, model, lights, listen, onSelect: select, onLink: choosePeer,
      isReady: () => active && phase === "ready",
    });
    const observer = new ResizeObserver(([entry]) => {
      if (!active || !model.points.length) return;
      const { width, height } = entry.contentRect;
      if (paintedWidth !== Math.round(width) || paintedHeight !== Math.round(height)) paint();
    });
    observer.observe(elements.matrix);
    return {
      restore, source, model, topicState, serialize, showHistory,
      get selected() { return selected; },
      get phase() { return phase; },
      get snapshotLabel() { return snapshotLabel(); },
      destroy() {
        lifecycle.abort();
        observer.disconnect();
        request?.abort();
        request = null;
        orbit?.destroy();
        lights?.clear();
      },
    };
  }

  window.AIStackGraphSignals = Object.freeze({ mount });
})();

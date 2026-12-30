/**
 * AI Stack graph page bootstrap.
 * Keeps Hugo markup declarative and owns page-level lifecycle and deep links.
 */
(function graphWorkbenchModule(root, factory) {
  const api = factory();
  if (typeof AI_STACK_BROWSER === "undefined" && typeof module === "object" && module.exports) {
    module.exports = api;
    return;
  }

  root.AIStackGraphWorkbench = Object.freeze(api);
  api.bindGraphWorkbench(root.document, root);
}(typeof globalThis !== "undefined" ? globalThis : this, function createGraphWorkbenchApi() {
  "use strict";

  const READY_CLASS = "is-ready";
  const MODES = new Set(["overview", "community", "focus"]);
  const NODE_ID = /^(?:tech|tag|concept|community):[^\u0000-\u001f\u007f<>]{1,220}$/u;

  function parseGraphRequest(search = "") {
    const params = new URLSearchParams(typeof search === "string" ? search : "");
    const mode = String(params.get("mode") || "overview").toLowerCase();
    if (!MODES.has(mode)) return { mode: "overview", node: "" };
    if (mode !== "focus") return { mode, node: "" };
    const node = params.get("node") || "";
    if (!NODE_ID.test(node) || node !== node.trim()) return { mode: "overview", node: "" };
    return { mode: "focus", node };
  }

  async function focusSelectedNode(engine, nodeId) {
    const request = parseGraphRequest(`?mode=focus&node=${encodeURIComponent(nodeId || "")}`);
    if (request.mode !== "focus" || !request.node) {
      throw new Error("A valid graph node id is required");
    }
    await Promise.resolve(engine?.ready);
    if (!engine || typeof engine.focusNode !== "function") {
      throw new Error("Graph focus API is unavailable");
    }
    return engine.focusNode(request.node);
  }

  function focusRequestUrl(currentUrl, nodeId) {
    const request = parseGraphRequest(`?mode=focus&node=${encodeURIComponent(nodeId || "")}`);
    if (request.mode !== "focus" || !request.node) {
      throw new Error("A valid graph node id is required");
    }
    const url = new URL(currentUrl, "https://ai-stack.site");
    url.searchParams.set("mode", "focus");
    url.searchParams.set("node", request.node);
    return `${url.pathname}${url.search}${url.hash}`;
  }

  function modeRequestUrl(currentUrl, mode) {
    const request = parseGraphRequest(`?mode=${encodeURIComponent(mode || "overview")}`);
    const url = new URL(currentUrl, "https://ai-stack.site");
    url.searchParams.delete("node");
    if (mode === "trends") url.searchParams.delete("mode");
    else url.searchParams.set("mode", request.mode);
    return `${url.pathname}${url.search}${url.hash}`;
  }

  async function applyGraphRequest(engine, request) {
    await Promise.resolve(engine.ready);
    const safeRequest = request?.mode === "focus"
      ? parseGraphRequest(`?mode=focus&node=${encodeURIComponent(request.node || "")}`)
      : parseGraphRequest(`?mode=${encodeURIComponent(request?.mode || "overview")}`);
    try {
      if (safeRequest.mode === "focus") {
        // focusNode owns the focus-mode transition and neighborhood load. Calling
        // setMode("focus") first asks the engine to resolve its current/default
        // node, which can render the wrong core before the deep link is applied.
        await engine.focusNode(safeRequest.node);
      } else if (engine.mode !== safeRequest.mode) {
        await engine.setMode(safeRequest.mode);
      }
      return {
        applied: true,
        mode: safeRequest.mode,
        node: safeRequest.node,
      };
    } catch (error) {
      try {
        await engine.setMode("overview");
      } catch (fallbackError) {
        return {
          applied: false,
          mode: "overview",
          node: "",
          message: `${error?.message || error}; ${fallbackError?.message || fallbackError}`,
        };
      }
      return {
        applied: false,
        mode: "overview",
        node: "",
        message: error?.message || String(error),
      };
    }
  }

  function setText(document, id, value) {
    const element = document.getElementById(id);
    if (element) element.textContent = String(value ?? "");
  }

  function showError(document, error) {
    const loading = document.getElementById("graph-loading");
    const panel = document.getElementById("graph-error");
    if (loading) loading.hidden = true;
    if (panel) panel.hidden = false;
    setText(document, "graph-error-message", error?.message || error || "数据暂时不可用。");
    setText(document, "graph-live-state", "连接失败");
  }

  function showReady(document, root, snapshotLabel) {
    const loading = document.getElementById("graph-loading");
    const panel = document.getElementById("graph-error");
    if (loading) loading.hidden = true;
    if (panel) panel.hidden = true;
    root.classList.add(READY_CLASS);
    setText(document, "graph-live-state", snapshotLabel || "图谱已就绪");
  }

  function destroyCurrent(global) {
    if (global.graphRenderer && typeof global.graphRenderer.destroy === "function") {
      global.graphRenderer.destroy();
    }
    if (global.graphEngine && typeof global.graphEngine.destroy === "function") {
      global.graphEngine.destroy();
    }
    global.graphRenderer = null;
    global.graphEngine = null;
  }

  // Only structural views need these scripts. The smaller engine can start
  // its worker while the larger rendering library is still in flight.
  const runtimeScripts = new Map();
  async function loadArchiveRuntime(document, vendor) {
    const runtime = document.getElementById("graph-archive-runtime");
    if (!runtime) return;
    const selector = vendor ? "script[data-vendor]" : "script[src]:not([data-vendor])";
    await Promise.all([...runtime.content.querySelectorAll(selector)].map((entry) => {
      const path = entry.getAttribute("src");
      if (runtimeScripts.has(path)) return runtimeScripts.get(path);
      const pending = new Promise((resolve, reject) => {
        const script = document.createElement("script");
        script.async = true;
        script.src = path;
        script.onload = resolve;
        script.onerror = () => {
          runtimeScripts.delete(path);
          script.remove();
          reject(new Error("图谱组件未能载入，请重新连接。"));
        };
        document.head.append(script);
      });
      runtimeScripts.set(path, pending);
      return pending;
    }));
  }

  async function initialiseGraphWorkbench(document, global, search = global.location?.search || "") {
    const root = document.getElementById("graph-workbench");
    const container = document.getElementById("graph-container");
    if (!root || !container) return null;

    destroyCurrent(global);
    const sequence = root._archiveSequence = (root._archiveSequence || 0) + 1;
    // Consume a rejection even if the user has already left this view.
    const vendor = loadArchiveRuntime(document, true).catch(error => error);
    try {
      await loadArchiveRuntime(document, false);
    } catch (error) {
      if (root._archiveSequence === sequence) showError(document, error);
      return null;
    }
    if (root._archiveSequence !== sequence || root.dataset.view === "trends") return null;

    if (typeof global.CytoscapeGraphEngine !== "function") {
      showError(document, new Error("图谱引擎未加载。"));
      return null;
    }

    let engine;
    try {
      const request = parseGraphRequest(search);
      engine = new global.CytoscapeGraphEngine(container, {
        indexUrl: root.dataset.indexUrl,
        workerUrl: root.dataset.workerUrl,
        vendor,
        initialMode: request.mode,
      });
      global.graphEngine = engine;

      if (typeof global.CytoscapeGraphRenderer === "function") {
        global.graphRenderer = new global.CytoscapeGraphRenderer(engine);
      }

      const outcome = await applyGraphRequest(engine, request);
      if (global.graphEngine !== engine) return null;
      showReady(document, root, global.graphSignals?.snapshotLabel);
      if (!outcome.applied) {
        setText(document, "graph-live-state", "已回到总览");
        setText(document, "graph-search-status", `无法聚焦请求节点，已返回技术总览：${outcome.message}`);
        global.console?.warn("Graph deep link fallback", outcome.message);
      }
      return engine;
    } catch (error) {
      if (engine && global.graphEngine !== engine) return null;
      showError(document, error);
      global.console?.error("Graph bootstrap failed", error);
      return null;
    }
  }

  // Mount just the visible renderer. The archive worker and its shards are
  // only needed once someone requests a structural view or follows a node.
  function mountViews(document, global) {
    const root = document.getElementById("graph-workbench");
    if (!root) return;
    if (!global.AIStackGraphSignals || !global.AIStackTrends) {
      root.dataset.view = "archive";
      initialiseGraphWorkbench(document, global);
      return;
    }
    const buttons = [...root.querySelectorAll("[data-graph-mode]")];
    const layers = document.getElementById("graph-layers-toggle");
    const showLayers = (open) => {
      layers.setAttribute("aria-expanded", String(open));
      root.classList.toggle("show-layers", open);
      if (open) document.getElementById("graph-layers").open = true;
    };
    layers.addEventListener("click", () => showLayers(layers.getAttribute("aria-expanded") !== "true"));
    document.addEventListener("pointerdown", (event) => {
      if (!event.target.closest("#graph-layers, #graph-layers-toggle")) showLayers(false);
    });
    document.addEventListener("keydown", (event) => {
      if (event.key === "Escape") showLayers(false);
    });
    const atlas = global.graphSignals = global.AIStackGraphSignals.mount(root, {
      focus: (id) => navigate("focus", id),
      refresh: () => global.graphRenderer?.refreshSignals?.(),
    });

    function navigate(mode, node = "") {
      const url = new URL(global.location.href);
      const state = atlas.model.state;
      const topic = mode === "trends" ? global.graphRenderer?.trendTopicId?.() || state.topic : node || state.topic;
      url.search = atlas.serialize(topic ? atlas.topicState(topic) : state);
      const path = mode === "focus" && node
        ? focusRequestUrl(url, node)
        : modeRequestUrl(url, mode === "focus" ? "overview" : mode);
      global.history.pushState({}, "", path);
      restore(mode === "focus" && !node);
    }

    async function restore(defaultFocus = false) {
      const { search } = global.location;
      const requested = new URLSearchParams(search).get("mode");
      const signals = !requested || requested === "trends";
      const mode = signals ? "trends" : parseGraphRequest(search).mode;
      root.dataset.view = signals ? "trends" : "archive";
      root.classList.remove(READY_CLASS, "is-mode-overview", "is-mode-community", "is-mode-focus");
      destroyCurrent(global);
      for (const button of buttons) {
        const active = button.dataset.graphMode === mode;
        button.disabled = false;
        button.classList.toggle("is-active", active);
        button.setAttribute("aria-pressed", String(active));
      }
      atlas.restore(signals, search);
      if (signals) return;
      document.getElementById("graph-loading").hidden = false;
      document.getElementById("graph-error").hidden = true;
      const engine = await initialiseGraphWorkbench(document, global, search);
      if (defaultFocus && engine) buttons.find((button) => button.dataset.graphMode === "focus").click();
    }

    for (const button of buttons) {
      button.addEventListener("click", () => {
        const mode = button.dataset.graphMode;
        if (mode === "trends") {
          if (root.dataset.view !== "trends") navigate(mode);
        } else if (!global.graphRenderer) navigate(mode, atlas.selected?.graph_node_id);
      });
    }
    global.addEventListener("popstate", () => restore());
    restore();
    // Keep the two control rows in the first layout, but only make them
    // reachable once the handlers and initial URL state are in place.
    for (const group of root.querySelectorAll(".mode-switcher, .graph-window")) {
      group.removeAttribute("inert");
    }
  }

  function bindGraphWorkbench(document, global) {
    if (!document || document.documentElement?.dataset.graphWorkbenchBound === "true") return;
    if (document.documentElement) document.documentElement.dataset.graphWorkbenchBound = "true";

    // With defer the entire document is already parsed. Do not wait for
    // unrelated deferred scripts (e.g. the site clock) to start the graph.
    const start = () => mountViews(document, global);
    if (document.readyState === "interactive" || document.readyState === "complete") start();
    else document.addEventListener("DOMContentLoaded", start, { once: true });

    document.addEventListener("visibilitychange", () => {
      const engine = global.graphEngine;
      if (!engine) return;
      if (document.hidden) engine.pause?.();
      else engine.resume?.();
    });

    global.addEventListener("pagehide", (event) => {
      if (event.persisted) {
        global.graphEngine?.pause?.();
        return;
      }
      destroyCurrent(global);
      global.graphSignals?.destroy();
    });

    global.addEventListener("pageshow", (event) => {
      if (!event.persisted) return;
      if (document.getElementById("graph-workbench")?.dataset.view === "trends") return;
      if (global.graphEngine && !global.graphEngine.isDestroyed) {
        global.graphEngine.resume?.();
        return;
      }
      initialiseGraphWorkbench(document, global);
    });

    document.addEventListener("click", (event) => {
      if (event.target?.id === "graph-retry") initialiseGraphWorkbench(document, global);
    });
  }

  return {
    applyGraphRequest,
    bindGraphWorkbench,
    destroyCurrent,
    focusRequestUrl,
    focusSelectedNode,
    initialiseGraphWorkbench,
    modeRequestUrl,
    parseGraphRequest,
  };
}));

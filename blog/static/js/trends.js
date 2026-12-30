(function trendsModule(root, factory) {
  const api = factory();
  if (typeof AI_STACK_BROWSER === "undefined" && typeof module === "object" && module.exports) {
    module.exports = api;
    return;
  }

  root.AIStackTrends = Object.freeze(api);
  if (root.document && (api.initializeTrendsPage || api.initializeKeywordHome)) {
    const start = () => {
      api.initializeTrendsPage?.(root.document, root);
      api.initializeKeywordHome?.(root.document);
    };
    if (root.document.readyState === "loading") {
      root.document.addEventListener("DOMContentLoaded", start, { once: true });
    } else {
      start();
    }
  }
}(typeof globalThis !== "undefined" ? globalThis : this, function createTrendsApi() {
  "use strict";

  const INDEX_SCHEMA_V1 = "stack_trends_index_v1";
  const WINDOW_SCHEMA_V1 = "stack_trends_window_v1";
  const TOPIC_SCHEMA_V1 = "stack_trends_topic_v1";
  const INDEX_SCHEMA_V2 = "stack_trends_index_v2";
  const WINDOW_SCHEMA_V2 = "stack_trends_window_v2";
  const TOPIC_SCHEMA_V2 = "stack_trends_topic_v2";
  const WINDOWS = Object.freeze(["24h", "7d", "30d"]);
  const SIGNALS = Object.freeze(["all", "new", "rising", "steady", "cooling", "insufficient"]);
  const VIEWS = Object.freeze(["matrix", "list"]);
  const COMPONENTS = Object.freeze([
    "quantity",
    "growth",
    "acceleration",
    "source_diversity",
    "novelty",
    "source_weight",
  ]);
  const COMPONENT_LABELS = Object.freeze({
    quantity: "证据数量",
    growth: "增长幅度",
    acceleration: "增长加速度",
    source_diversity: "来源多样性",
    novelty: "主题新颖度",
    source_weight: "来源权重",
  });
  const COMPONENT_WEIGHTS = Object.freeze({
    quantity: 0.25,
    growth: 0.25,
    acceleration: 0.15,
    source_diversity: 0.15,
    novelty: 0.10,
    source_weight: 0.10,
  });
  const STATE_LABELS = Object.freeze({
    new: "新出现",
    rising: "上升",
    steady: "稳定",
    cooling: "降温",
    insufficient: "样本不足",
  });
  const STATE_GLYPHS = Object.freeze({ new: "✦", rising: "↑", steady: "•", cooling: "↓", insufficient: "–" });
  const HEAT_VISUALS = Object.freeze([
    Object.freeze({ key: "cold", label: "低热", minimum: 0, color: "#75818d", rgb: "117,129,141", rings: 2, glow: 0.08 }),
    Object.freeze({ key: "watch", label: "观察", minimum: 50, color: "#7fb0c9", rgb: "127,176,201", rings: 3, glow: 0.14 }),
    Object.freeze({ key: "active", label: "活跃", minimum: 60, color: "#4db6ac", rgb: "77,182,172", rings: 4, glow: 0.2 }),
    Object.freeze({ key: "hot", label: "高热", minimum: 67, color: "#5adacf", rgb: "90,218,207", rings: 5, glow: 0.3 }),
    Object.freeze({ key: "signal", label: "强信号", minimum: 70, color: "#f3a948", rgb: "243,169,72", rings: 7, glow: 0.42 }),
  ]);
  const COMPARISON_NOTICES = Object.freeze({
    sample: "至少一期少于 12 个去重事件，暂不判断涨跌。",
    coverage: "至少一期的收录天数不足一半，暂不判断涨跌。",
    support: "本期在可比渠道的命中少于 3 条，暂不判断涨跌。",
    overlap: "两期可比渠道的样本权重不足 12，暂不判断涨跌。",
  });
  const percentagePoints = (value) => (value > 0 ? "+" : "") + value.toFixed(1) + " 个百分点";
  const WINDOW_LABELS = Object.freeze({ "24h": "24 小时", "7d": "7 天", "30d": "30 天" });
  const WINDOW_BUCKETS = Object.freeze({
    "24h": Object.freeze({ span: 24, unit: "小时" }),
    "7d": Object.freeze({ span: 7, unit: "天" }),
    "30d": Object.freeze({ span: 30, unit: "天" }),
  });
  const SOURCE_LABELS = Object.freeze({
    blogs_podcasts: "博客与播客",
    hacker_news: "Hacker News",
    juejin: "掘金",
    arxiv: "arXiv",
    github_trending: "GitHub Trending",
  });
  const MAX_TOPOLOGY_CELLS = 11;
  // Irregular clearings leave room for tall labels and the centre's
  // captions. Coordinates are deterministic so a selected link stays put.
  const TOPOLOGY_SLOTS = Object.freeze([
    [.217, .217], [.477, .147], [.753, .206], [.91, .375], [.85, .659],
    [.704, .872], [.442, .827], [.214, .895], [.115, .646], [.087, .429],
  ].map(Object.freeze));
  const MAX_INDEX_BYTES = 64 * 1024;
  const MAX_WINDOW_BYTES = 128 * 1024;
  const MAX_TOPIC_BYTES = 96 * 1024;
  const WINDOW_REQUEST_TIMEOUT_MS = 12 * 1000;
  const MAX_MATRIX_PIXELS = 8 * 1024 * 1024;
  const MAX_TOPICS = 100;
  const MAX_TRENDS = 31; // Up to 27 technical subjects and four brands per window.
  const MAX_EVIDENCE = 30;
  const MAX_FACETS = 100;
  const MAX_TEXT = 400;
  const SHA256 = /^[0-9a-f]{64}$/u;
  const ISO_TIMESTAMP = /^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z$/u;
  const TOPIC_ID = /^tag:[^\u0000-\u001f\u007f<>]{1,200}$/u;
  const LINEAGE_ID = /^(?:obs|evt)_[0-9a-f]{64}$/u;
  const LINEAGE_RELATIONS = Object.freeze([
    "original", "exact_copy", "syndicated", "derivative", "same_event", "related_only",
  ]);
  const SAFE_PATH = /^(?:windows|topics)\/[a-z0-9][a-z0-9._/-]{0,220}\.json$/u;
  const CANONICAL_ORIGIN = "https://ai-stack.site";
  const GRAPH_ROUTE = "/scenarios/";
  const FALLBACK_FONT_FAMILIES = Object.freeze({
    sans: "system-ui, sans-serif",
    mono: "monospace",
  });
  let resolvedFontFamilies = null;

  function readCssFontFamily(propertyName, fallback) {
    const documentRef = globalThis.document;
    const view = documentRef?.defaultView || globalThis;
    if (!documentRef?.documentElement || typeof view.getComputedStyle !== "function") {
      return fallback;
    }
    const value = view.getComputedStyle(documentRef.documentElement)
      .getPropertyValue(propertyName)
      .trim();
    return value || fallback;
  }

  function canvasFont(size, weight = 400, role = "mono") {
    if (!resolvedFontFamilies) {
      resolvedFontFamilies = Object.freeze({
        sans: readCssFontFamily("--site-font-sans", FALLBACK_FONT_FAMILIES.sans),
        mono: readCssFontFamily("--site-font-mono", FALLBACK_FONT_FAMILIES.mono),
      });
    }
    const family = resolvedFontFamilies[role] || resolvedFontFamilies.mono;
    return `${weight} ${size}px ${family}`;
  }

  class TrendDataError extends Error {
    constructor(message = "invalid trend data") {
      super(message);
      this.name = "TrendDataError";
    }
  }

  function fail(reason) {
    throw new TrendDataError(`invalid trend data: ${reason}`);
  }

  function isPlainObject(value) {
    if (value === null || typeof value !== "object" || Array.isArray(value)) return false;
    const prototype = Object.getPrototypeOf(value);
    return prototype === Object.prototype || prototype === null;
  }

  function hasExactFields(value, fields) {
    if (!isPlainObject(value)) return false;
    const actual = Object.keys(value).sort();
    const expected = [...fields].sort();
    return actual.length === expected.length
      && actual.every((field, index) => field === expected[index]);
  }

  function assertExactFields(value, fields, context) {
    if (!hasExactFields(value, fields)) fail(`${context} fields`);
  }

  function finiteNumber(value, context, minimum = 0, maximum = Number.MAX_SAFE_INTEGER) {
    if (
      typeof value !== "number"
      || !Number.isFinite(value)
      || value < minimum
      || value > maximum
    ) fail(context);
    return value;
  }

  function safeInteger(value, context, minimum = 0, maximum = Number.MAX_SAFE_INTEGER) {
    if (!Number.isSafeInteger(value) || value < minimum || value > maximum) fail(context);
    return value;
  }

  function canonicalText(value, context, maximum = MAX_TEXT, allowEmpty = false) {
    if (typeof value !== "string" || Array.from(value).length > maximum) fail(context);
    const normalized = value.normalize("NFKC").trim().replace(/\s+/gu, " ");
    if ((!allowEmpty && !normalized) || /[\u0000-\u001f\u007f<>]/u.test(normalized)) fail(context);
    return normalized;
  }

  function timestamp(value, context) {
    if (typeof value !== "string" || !ISO_TIMESTAMP.test(value) || !Number.isFinite(Date.parse(value))) {
      fail(context);
    }
    return value;
  }

  function topicId(value, context = "topic id") {
    if (typeof value !== "string" || !TOPIC_ID.test(value) || value !== value.trim()) fail(context);
    return value;
  }

  function safeAssetPath(value, context = "asset path") {
    if (
      typeof value !== "string"
      || !SAFE_PATH.test(value)
      || value.includes("..")
      || value.includes("//")
      || value.includes("\\")
    ) fail(context);
    return value;
  }

  function validateRef(value, context, maximumBytes) {
    assertExactFields(value, ["path", "sha256", "bytes"], context);
    const path = safeAssetPath(value.path, `${context} path`);
    if (!SHA256.test(value.sha256 || "")) fail(`${context} sha256`);
    const bytes = safeInteger(value.bytes, `${context} bytes`, 2, maximumBytes);
    return Object.freeze({ path, sha256: value.sha256, bytes });
  }

  function validateWindowRef(value, context) {
    assertExactFields(value, ["path", "sha256", "bytes", "trend_count"], context);
    const ref = validateRef(
      { path: value.path, sha256: value.sha256, bytes: value.bytes },
      context,
      MAX_WINDOW_BYTES,
    );
    const trendCount = safeInteger(value.trend_count, `${context} trend_count`, 0, MAX_TRENDS);
    return Object.freeze({ ...ref, trend_count: trendCount });
  }

  function validateNormalization(value) {
    assertExactFields(value, [
      "quantity_target_unique_events",
      "growth_neutral",
      "acceleration_neutral",
      "component_range",
      "score_range",
    ], "normalization");
    safeInteger(value.quantity_target_unique_events, "normalization quantity target", 1, 1000);
    finiteNumber(value.growth_neutral, "normalization growth neutral", 0, 1);
    finiteNumber(value.acceleration_neutral, "normalization acceleration neutral", 0, 1);
    if (
      !Array.isArray(value.component_range)
      || value.component_range.length !== 2
      || value.component_range[0] !== 0
      || value.component_range[1] !== 1
      || !Array.isArray(value.score_range)
      || value.score_range.length !== 2
      || value.score_range[0] !== 0
      || value.score_range[1] !== 100
    ) fail("normalization ranges");
    return Object.freeze({
      quantity_target_unique_events: value.quantity_target_unique_events,
      growth_neutral: value.growth_neutral,
      acceleration_neutral: value.acceleration_neutral,
      component_range: Object.freeze([0, 1]),
      score_range: Object.freeze([0, 100]),
    });
  }

  function validateStatsWindow(value, context, v2 = false) {
    assertExactFields(value, v2
      ? ["trend_count", "evidence_articles", "unique_events", "redundant_observations", "source_count"]
      : ["trend_count", "evidence_articles", "source_count"], context);
    const result = {
      trend_count: safeInteger(value.trend_count, `${context} trend_count`, 0, MAX_TRENDS),
      evidence_articles: safeInteger(value.evidence_articles, `${context} evidence_articles`, 0, 100000),
      source_count: safeInteger(value.source_count, `${context} source_count`, 0, 10000),
    };
    if (v2) {
      result.unique_events = safeInteger(value.unique_events, `${context} unique_events`, 0, 100000);
      result.redundant_observations = safeInteger(
        value.redundant_observations,
        `${context} redundant_observations`,
        0,
        100000,
      );
      if (result.evidence_articles !== result.unique_events + result.redundant_observations) {
        fail(`${context} observation accounting`);
      }
    }
    return Object.freeze(result);
  }

  function validateStats(value, v2 = false) {
    const v2Fields = [
      "eligible_articles",
      "unique_events",
      "redundant_observations",
      "topic_count",
      "source_count",
      "windows",
    ];
    const hasPromotionCounter = v2
      && Object.prototype.hasOwnProperty.call(value || {}, "promoted_same_event_pairs");
    assertExactFields(value, v2
      ? (hasPromotionCounter ? [...v2Fields, "promoted_same_event_pairs"] : v2Fields)
      : ["eligible_articles", "topic_count", "source_count", "windows"], "stats");
    assertExactFields(value.windows, WINDOWS, "stats windows");
    const result = {
      eligible_articles: safeInteger(value.eligible_articles, "stats eligible_articles", 0, 100000),
      topic_count: safeInteger(value.topic_count, "stats topic_count", 0, MAX_TOPICS),
      source_count: safeInteger(value.source_count, "stats source_count", 0, 10000),
      windows: Object.freeze(Object.fromEntries(
        WINDOWS.map((name) => [name, validateStatsWindow(value.windows[name], `stats ${name}`, v2)]),
      )),
    };
    if (v2) {
      result.unique_events = safeInteger(value.unique_events, "stats unique_events", 0, 100000);
      result.redundant_observations = safeInteger(
        value.redundant_observations,
        "stats redundant_observations",
        0,
        100000,
      );
      result.promoted_same_event_pairs = hasPromotionCounter
        ? safeInteger(
          value.promoted_same_event_pairs,
          "stats promoted_same_event_pairs",
          0,
          100000,
        )
        : 0;
      if (result.eligible_articles !== result.unique_events + result.redundant_observations) {
        fail("stats observation accounting");
      }
      if (result.promoted_same_event_pairs > result.redundant_observations) {
        fail("stats promoted same event accounting");
      }
    }
    return Object.freeze(result);
  }

  function validateIndex(value) {
    const v2 = value?.schema_version === INDEX_SCHEMA_V2;
    if (!v2 && value?.schema_version !== INDEX_SCHEMA_V1) fail("index schema");
    const fields = [
      "schema_version",
      "generated_at",
      "data_as_of",
      "realtime",
      "timezone",
      "default_window",
      "disclaimer",
      "formula",
      "normalization",
      "stats",
      "windows",
      "topics",
    ];
    if (v2) fields.push("lineage_mode");
    const hasHistory = v2 && Object.hasOwn(value, "history");
    if (hasHistory) fields.push("history");
    const hasRefresh = hasHistory && Object.hasOwn(value, "refresh_as_of");
    if (hasRefresh) fields.push("refresh_as_of");
    assertExactFields(value, fields, "index");
    if (hasHistory && (!Array.isArray(value.history) || value.history.length > 100)) fail("history");
    const history = (value.history || []).map((ref) => validateRef(ref, "history", MAX_WINDOW_BYTES));
    if (history.reduce((total, ref) => total + ref.bytes, 0) > 2 * 1024 * 1024) fail("history size");
    const generatedAt = timestamp(value.generated_at, "index generated_at");
    const dataAsOf = timestamp(value.data_as_of, "index data_as_of");
    if (generatedAt !== dataAsOf || value.realtime !== false) fail("index cutoff");
    if (value.timezone !== "Asia/Shanghai" || value.default_window !== "30d") fail("index defaults");
    const disclaimer = canonicalText(value.disclaimer, "index disclaimer", 240);
    const formula = canonicalText(value.formula, "index formula", 500);
    const normalization = validateNormalization(value.normalization);
    const stats = validateStats(value.stats, v2);
    const lineageMode = v2
      ? canonicalText(value.lineage_mode, "index lineage mode", 40)
      : "url_fallback";
    if (v2 && !["lineage_index_v1", "url_fallback"].includes(lineageMode)) fail("index lineage mode");
    const refreshed = hasRefresh ? timestamp(value.refresh_as_of, "refresh cutoff") : null;
    if (refreshed && (lineageMode !== "lineage_index_v1" || Date.parse(refreshed) < Date.parse(dataAsOf))) {
      fail("index refresh clock");
    }
    assertExactFields(value.windows, WINDOWS, "index windows");
    const windows = Object.freeze(Object.fromEntries(
      WINDOWS.map((name) => [name, validateWindowRef(value.windows[name], `index ${name}`)]),
    ));
    if (!isPlainObject(value.topics)) fail("index topics");
    const topicEntries = Object.entries(value.topics);
    // No topic can clear the minimum in a legitimate evidence-shortage state.
    if (topicEntries.length > MAX_TOPICS) fail("index topics count");
    const topics = Object.create(null);
    for (const [id, ref] of topicEntries) {
      topicId(id, "index topic id");
      topics[id] = validateRef(ref, `index topic ${id}`, MAX_TOPIC_BYTES);
    }
    if (topicEntries.length !== stats.topic_count) fail("index topic count mismatch");
    return Object.freeze({
      schema_version: value.schema_version,
      generated_at: generatedAt,
      data_as_of: dataAsOf,
      ...(refreshed ? { refresh_as_of: refreshed } : {}),
      realtime: false,
      lineage_mode: lineageMode,
      timezone: value.timezone,
      default_window: value.default_window,
      disclaimer,
      formula,
      normalization,
      stats,
      windows,
      topics: Object.freeze(topics),
      ...(hasHistory ? { history: Object.freeze(history) } : {}),
    });
  }

  function validateFacet(value, context) {
    assertExactFields(value, ["name", "count"], context);
    return Object.freeze({
      name: canonicalText(value.name, `${context} name`, 160),
      count: safeInteger(value.count, `${context} count`, 1, 100000),
    });
  }

  function validateFacetArray(value, context, maximum = MAX_FACETS) {
    if (!Array.isArray(value) || value.length > maximum) fail(context);
    const seen = new Set();
    const result = value.map((item, index) => {
      const facet = validateFacet(item, `${context}[${index}]`);
      const key = facet.name.normalize("NFKC").toLocaleLowerCase("zh-CN");
      if (seen.has(key)) fail(`${context} duplicate`);
      seen.add(key);
      return facet;
    });
    return Object.freeze(result);
  }

  function validateCounts(value, context) {
    assertExactFields(value, ["current", "previous", "pre_previous"], context);
    return Object.freeze({
      current: safeInteger(value.current, `${context} current`, 0, 100000),
      previous: safeInteger(value.previous, `${context} previous`, 0, 100000),
      pre_previous: safeInteger(value.pre_previous, `${context} pre_previous`, 0, 100000),
    });
  }

  function validateComponents(value, context) {
    assertExactFields(value, COMPONENTS, context);
    return Object.freeze(Object.fromEntries(
      COMPONENTS.map((name) => [name, finiteNumber(value[name], `${context} ${name}`, 0, 1)]),
    ));
  }

  function validateSparkline(value, context) {
    if (!Array.isArray(value) || value.length !== 12) fail(context);
    return Object.freeze(value.map((count, index) => (
      safeInteger(count, `${context}[${index}]`, 0, 100000)
    )));
  }

  function validateSignal(value, context) {
    if (!SIGNALS.slice(1).includes(value)) fail(context);
    return value;
  }

  function validateConfidence(value, context) {
    if (!["high", "medium"].includes(value)) fail(context);
    return value;
  }

  function validateComparison(value) {
    assertExactFields(value, ["state", "reason", "current_pct", "previous_pct", "delta_pp", "threshold_pp", "channels"], "comparison");
    const state = validateSignal(value.state, "comparison state");
    const matched = state !== "insufficient";
    if (!["sample", "coverage", "support", "overlap", "matched"].includes(value.reason)
        || matched !== (value.reason === "matched")) fail("comparison reason");
    for (const key of ["current_pct", "previous_pct", "delta_pp", "threshold_pp"]) {
      if (matched) finiteNumber(value[key], key, key === "delta_pp" ? -100 : 0, 100);
      else if (value[key] !== null) fail("comparison gap");
    }
    if (!Array.isArray(value.channels) || value.channels.length > MAX_FACETS) fail("channels");
    value.channels.forEach((row) => {
      assertExactFields(row, ["name", "current", "previous", "current_total", "previous_total"], "channel");
      canonicalText(row.name, "channel name", 160);
      for (const key of ["current", "previous"]) {
        const total = safeInteger(row[key + "_total"], "channel volume", 3, 100000);
        safeInteger(row[key], "channel hits", 0, total);
      }
    });
    return Object.freeze(value);
  }

  function validateBasis(value, windowName) {
    assertExactFields(value, ["as_of", "current", "previous"], "basis");
    timestamp(value.as_of, "basis cutoff");
    for (const period of [value.current, value.previous]) {
      assertExactFields(period, ["total", "active_days"], "basis period");
      safeInteger(period.total, "period total", 0, 100000);
      safeInteger(period.active_days, "period coverage", 0, windowName === "24h" ? 1 : parseInt(windowName, 10));
    }
    return Object.freeze(value);
  }

  function validateDiscovery(rows) {
    if (!Array.isArray(rows) || rows.length > 100) fail("keyword rows");
    const names = new Set();
    for (const row of rows) {
      assertExactFields(row, ["name", "first", "state", "current", "previous", "sources", "delta_pp"], "keyword");
      canonicalText(row.name, "keyword", 200);
      if (names.has(row.name)) fail("duplicate keyword");
      names.add(row.name);
      timestamp(row.first, "keyword first");
      if (!["emerging", "rising", "returning", "cooling", "steady", "watch"].includes(row.state)) fail("keyword state");
      safeInteger(row.current, "keyword events", 1, 100000);
      safeInteger(row.previous, "keyword previous", 0, 100000);
      safeInteger(row.sources, "keyword channels", 1, row.current);
      if (row.delta_pp !== null) finiteNumber(row.delta_pp, "keyword delta", -100, 100);
    }
    return Object.freeze(rows);
  }

  function validateTrend(value, context, v2 = false) {
    const fields = [
      "id",
      "topic",
      "graph_node_id",
      "score",
      "state",
      "confidence",
      "unique_events",
      "observations",
      "unique_sources",
      "duplicate_rate",
      "counts",
      "components",
      "sparkline",
      "sources",
      "scenarios",
      "detail_path",
    ];
    if (v2) fields.push("redundant_observations", "source_diversity");
    const comparison = v2 && Object.hasOwn(value, "comparison") ? validateComparison(value.comparison) : null;
    if (comparison) fields.push("comparison");
    assertExactFields(value, fields, context);
    const id = topicId(value.id, `${context} id`);
    if (value.graph_node_id !== id) fail(`${context} graph node`);
    const uniqueEvents = safeInteger(value.unique_events, `${context} unique_events`, 3, 100000);
    const observations = safeInteger(value.observations, `${context} observations`, 3, 1000000);
    const redundant = v2
      ? safeInteger(value.redundant_observations, `${context} redundant_observations`, 0, 1000000)
      : Math.max(0, observations - uniqueEvents);
    if (observations < uniqueEvents || redundant !== observations - uniqueEvents) {
      fail(`${context} observation accounting`);
    }
    return Object.freeze({
      id,
      topic: canonicalText(value.topic, `${context} topic`, 200),
      graph_node_id: id,
      score: finiteNumber(value.score, `${context} score`, 0, 100),
      countState: validateSignal(value.state, `${context} state`),
      state: comparison?.state || value.state,
      comparison,
      confidence: validateConfidence(value.confidence, `${context} confidence`),
      unique_events: uniqueEvents,
      observations,
      redundant_observations: redundant,
      source_diversity: v2
        ? safeInteger(value.source_diversity, `${context} source_diversity`, 1, 10000)
        : safeInteger(value.unique_sources, `${context} unique_sources`, 1, 10000),
      unique_sources: safeInteger(value.unique_sources, `${context} unique_sources`, 1, 10000),
      duplicate_rate: finiteNumber(value.duplicate_rate, `${context} duplicate_rate`, 0, 1),
      counts: validateCounts(value.counts, `${context} counts`),
      components: validateComponents(value.components, `${context} components`),
      sparkline: validateSparkline(value.sparkline, `${context} sparkline`),
      sources: validateFacetArray(value.sources, `${context} sources`),
      scenarios: validateFacetArray(value.scenarios, `${context} scenarios`),
      detail_path: safeAssetPath(value.detail_path, `${context} detail_path`),
    });
  }

  function validateWindow(value, expectedWindow, index) {
    const enhanced = value?.schema_version === WINDOW_SCHEMA_V2 && Object.hasOwn(value, "basis");
    assertExactFields(value, [
      ...(enhanced ? ["basis", "discovery"] : []),
      "schema_version",
      "window",
      "data_as_of",
      "minimum_unique_events",
      "formula",
      "sample_notice",
      "facets",
      "trends",
    ], "window");
    const v2 = value.schema_version === WINDOW_SCHEMA_V2;
    if (
      (!v2 && value.schema_version !== WINDOW_SCHEMA_V1)
      || value.window !== expectedWindow
      || !WINDOWS.includes(value.window)
      || (index && v2 !== (index.schema_version === INDEX_SCHEMA_V2))
    ) {
      fail("window schema");
    }
    const dataAsOf = timestamp(value.data_as_of, "window data_as_of");
    if (index && (dataAsOf !== index.data_as_of || value.formula !== index.formula)) fail("window basis");
    const formula = canonicalText(value.formula, "window formula", 500);
    if (value.sample_notice !== null && typeof value.sample_notice !== "string") fail("window sample_notice");
    const sampleNotice = value.sample_notice === null
      ? null
      : canonicalText(value.sample_notice, "window sample_notice", 240);
    assertExactFields(value.facets, ["sources", "scenarios"], "window facets");
    if (!Array.isArray(value.trends) || value.trends.length > MAX_TRENDS) fail("window trends");
    const discovery = enhanced ? validateDiscovery(value.discovery) : [];
    const basis = enhanced ? validateBasis(value.basis, value.window) : null;
    if (index?.refresh_as_of && !basis) fail("missing refreshed keyword basis");
    if (basis && basis.as_of !== (index?.refresh_as_of || dataAsOf)) fail("keyword cutoff");
    const words = new Map(discovery.map((word) => [word.name, word]));
    const trends = value.trends.map((item, position) => {
      const topic = validateTrend(item, `trend[${position}]`, v2);
      const word = words.get(topic.topic);
      if (!word) return topic;
      const state = { emerging: "new", returning: "new", watch: "insufficient" }[word.state] || word.state;
      if (word.current !== topic.counts.current || word.previous !== topic.counts.previous
          || word.sources !== topic.unique_sources || (topic.comparison
            && (topic.state !== state || word.delta_pp !== topic.comparison.delta_pp))) fail("keyword comparison");
      return Object.freeze({ ...topic, novelty: word.state });
    });
    const seen = new Set();
    let previousScore = Number.POSITIVE_INFINITY;
    for (const item of trends) {
      if (seen.has(item.id) || item.score > previousScore) fail("window trend order");
      seen.add(item.id);
      previousScore = item.score;
      if (index) {
        const ref = index.topics[item.id];
        if (!ref || ref.path !== item.detail_path) fail("window detail reference");
      }
    }
    if (index && trends.length !== index.windows[expectedWindow].trend_count) fail("window trend count");
    return Object.freeze({
      schema_version: value.schema_version,
      window: value.window,
      basis,
      discovery,
      data_as_of: dataAsOf,
      minimum_unique_events: safeInteger(value.minimum_unique_events, "window minimum", 1, 100),
      formula,
      sample_notice: sampleNotice,
      facets: Object.freeze({
        sources: validateFacetArray(value.facets.sources, "window source facets"),
        scenarios: validateFacetArray(value.facets.scenarios, "window scenario facets"),
      }),
      trends: Object.freeze(trends),
    });
  }

  function validateTopicWindow(value, context, v2 = false) {
    if (value === null) return null;
    const fields = [
      "score",
      "state",
      "confidence",
      "unique_events",
      "unique_sources",
      "counts",
      "sparkline",
    ];
    if (v2) fields.push("observations", "redundant_observations", "source_diversity");
    assertExactFields(value, fields, context);
    const uniqueEvents = safeInteger(value.unique_events, `${context} events`, 3, 100000);
    const observations = v2
      ? safeInteger(value.observations, `${context} observations`, 3, 1000000)
      : uniqueEvents;
    const redundant = v2
      ? safeInteger(value.redundant_observations, `${context} redundant`, 0, 1000000)
      : 0;
    if (observations < uniqueEvents || redundant !== observations - uniqueEvents) {
      fail(`${context} observation accounting`);
    }
    return Object.freeze({
      score: finiteNumber(value.score, `${context} score`, 0, 100),
      state: validateSignal(value.state, `${context} state`),
      confidence: validateConfidence(value.confidence, `${context} confidence`),
      unique_events: uniqueEvents,
      observations,
      redundant_observations: redundant,
      unique_sources: safeInteger(value.unique_sources, `${context} sources`, 1, 10000),
      source_diversity: v2
        ? safeInteger(value.source_diversity, `${context} source diversity`, 1, 10000)
        : safeInteger(value.unique_sources, `${context} sources`, 1, 10000),
      counts: validateCounts(value.counts, `${context} counts`),
      sparkline: validateSparkline(value.sparkline, `${context} sparkline`),
    });
  }

  function validateRelatedTopic(value, context) {
    assertExactFields(value, [
      "id",
      "topic",
      "graph_node_id",
      "cooccurrence",
      "jaccard",
    ], context);
    const id = topicId(value.id, `${context} id`);
    if (value.graph_node_id !== id) fail(`${context} graph node`);
    return Object.freeze({
      id,
      topic: canonicalText(value.topic, `${context} topic`, 200),
      graph_node_id: id,
      cooccurrence: safeInteger(value.cooccurrence, `${context} cooccurrence`, 2, 100000),
      jaccard: finiteNumber(value.jaccard, `${context} jaccard`, 0, 1),
    });
  }

  function safeInternalUrl(value) {
    if (typeof value !== "string" || value.length > 2048 || /[\u0000-\u001f\u007f<>]/u.test(value)) return "#";
    try {
      const parsed = new URL(value, CANONICAL_ORIGIN);
      if (parsed.origin !== CANONICAL_ORIGIN || !["http:", "https:"].includes(parsed.protocol)) return "#";
      return `${parsed.pathname}${parsed.search}${parsed.hash}`;
    } catch (error) {
      return "#";
    }
  }

  function withBasePath(value, basePath = "/") {
    const path = safeInternalUrl(value);
    if (path === "#") return "#";
    const normalizedBase = typeof basePath === "string" && basePath.startsWith("/")
      ? `${basePath.replace(/\/+$/u, "")}/`
      : "/";
    if (normalizedBase === "/" || path.startsWith(normalizedBase)) return path;
    return `${normalizedBase.slice(0, -1)}${path}`;
  }

  function evidenceAssociationCopy(value, basePath = "/") {
    const associated = Number(value?.associated_observations);
    const count = Number.isSafeInteger(associated) ? associated - 1 : 0;
    if (count <= 0) return null;
    const target = withBasePath(value?.internal_url, basePath);
    if (target === "#") return null;
    const parsed = new URL(target, CANONICAL_ORIGIN);
    parsed.hash = "intelligence-lineage";
    return Object.freeze({
      count,
      label: `另有 ${count} 条关联报道`,
      href: `${parsed.pathname}${parsed.search}${parsed.hash}`,
    });
  }

  function validateEvidenceReport(value, context) {
    assertExactFields(value, [
      "observation_id", "title", "source", "published_at", "internal_url", "relation",
    ], context);
    if (!LINEAGE_ID.test(value.observation_id || "") || !LINEAGE_RELATIONS.includes(value.relation)) {
      fail(`${context} lineage identity`);
    }
    const internalUrl = safeInternalUrl(value.internal_url);
    if (internalUrl === "#") fail(`${context} internal url`);
    return Object.freeze({
      observation_id: value.observation_id,
      title: canonicalText(value.title, `${context} title`, 300),
      source: canonicalText(value.source, `${context} source`, 160),
      published_at: timestamp(value.published_at, `${context} published_at`),
      internal_url: internalUrl,
      relation: value.relation,
    });
  }

  function validateEvidence(value, context, v2 = false) {
    const fields = ["id", "title", "summary", "source", "published_at", "internal_url"];
    if (v2) fields.push(
      "observation_id", "relation", "associated_observations", "related_reports",
    );
    assertExactFields(value, fields, context);
    const internalUrl = safeInternalUrl(value.internal_url);
    if (internalUrl === "#") fail(`${context} internal url`);
    const relatedReports = v2
      ? (() => {
        if (!Array.isArray(value.related_reports) || value.related_reports.length > 5) {
          fail(`${context} related reports`);
        }
        return Object.freeze(value.related_reports.map((item, position) => (
          validateEvidenceReport(item, `${context} related_reports[${position}]`)
        )));
      })()
      : Object.freeze([]);
    const associated = v2
      ? safeInteger(value.associated_observations, `${context} associated observations`, 1, 100000)
      : 1;
    if (associated < relatedReports.length + 1) fail(`${context} associated observations`);
    if (v2 && (!LINEAGE_ID.test(value.observation_id || "") || !LINEAGE_RELATIONS.includes(value.relation))) {
      fail(`${context} lineage identity`);
    }
    return Object.freeze({
      id: canonicalText(value.id, `${context} id`, 200),
      observation_id: v2 ? value.observation_id : "",
      title: canonicalText(value.title, `${context} title`, 300),
      summary: canonicalText(value.summary, `${context} summary`, 500, true),
      source: canonicalText(value.source, `${context} source`, 160),
      published_at: timestamp(value.published_at, `${context} published_at`),
      internal_url: internalUrl,
      relation: v2 ? value.relation : "original",
      associated_observations: associated,
      related_reports: relatedReports,
    });
  }

  function validateTopic(value, expectedId, index) {
    assertExactFields(value, [
      "schema_version",
      "id",
      "topic",
      "graph_node_id",
      "data_as_of",
      "description",
      "windows",
      "related_topics",
      "sources",
      "scenarios",
      "categories",
      "evidence",
    ], "topic");
    const v2 = value.schema_version === TOPIC_SCHEMA_V2;
    if (
      (!v2 && value.schema_version !== TOPIC_SCHEMA_V1)
      || (index && v2 !== (index.schema_version === INDEX_SCHEMA_V2))
    ) fail("topic schema");
    const id = topicId(value.id, "topic id");
    if (id !== expectedId || value.graph_node_id !== id) fail("topic identity");
    const dataAsOf = timestamp(value.data_as_of, "topic data_as_of");
    if (index && dataAsOf !== index.data_as_of) fail("topic cutoff");
    assertExactFields(value.windows, WINDOWS, "topic windows");
    if (!Array.isArray(value.related_topics) || value.related_topics.length > 12) fail("related topics");
    if (!Array.isArray(value.evidence) || value.evidence.length > MAX_EVIDENCE) fail("topic evidence");
    const relatedTopics = value.related_topics.map((item, position) => (
      validateRelatedTopic(item, `related_topics[${position}]`)
    ));
    return Object.freeze({
      schema_version: value.schema_version,
      id,
      topic: canonicalText(value.topic, "topic label", 200),
      graph_node_id: id,
      data_as_of: dataAsOf,
      description: canonicalText(value.description, "topic description", 600, true),
      windows: Object.freeze(Object.fromEntries(
        WINDOWS.map((name) => [name, validateTopicWindow(value.windows[name], `topic ${name}`, v2)]),
      )),
      related_topics: Object.freeze(relatedTopics),
      sources: validateFacetArray(value.sources, "topic sources"),
      scenarios: validateFacetArray(value.scenarios, "topic scenarios"),
      categories: validateFacetArray(value.categories, "topic categories"),
      evidence: Object.freeze(value.evidence.map((item, position) => (
        validateEvidence(item, `evidence[${position}]`, v2)
      ))),
    });
  }

  function normalizeStateText(value, maximum = 100) {
    if (typeof value !== "string") return "";
    const normalized = value.normalize("NFKC").trim().replace(/\s+/gu, " ");
    if (!normalized || Array.from(normalized).length > maximum || /[\u0000-\u001f\u007f<>]/u.test(normalized)) {
      return "";
    }
    return normalized;
  }

  function compareWords(values) {
    return [...new Set((values || []).filter((word) => typeof word === "string"
      && word.length <= 60 && !/[<>\u0000-\u001f\u007f]/u.test(word))
      .map((word) => word.trim()).filter(Boolean))].slice(0, 4);
  }

  function parseState(search = "") {
    const params = new URLSearchParams(typeof search === "string" ? search : "");
    const windowName = params.get("window");
    const signal = params.get("signal");
    const view = params.get("view");
    const rawTopic = params.get("topic") || "";
    const words = compareWords(params.getAll("word"));
    return {
      ...(words.length ? { words } : {}),
      ...(view === "matrix" ? { explicitMatrix: true } : {}),
      window: WINDOWS.includes(windowName) ? windowName : "30d",
      signal: SIGNALS.includes(signal) ? signal : "all",
      source: normalizeStateText(params.get("source") || "", 160),
      scenario: normalizeStateText(params.get("scenario") || "", 160),
      query: normalizeStateText(params.get("query") || "", 100),
      topic: TOPIC_ID.test(rawTopic) && rawTopic === rawTopic.trim() ? rawTopic : "",
      view: VIEWS.includes(view) ? view : "matrix",
    };
  }

  function serializeState(input) {
    const state = { ...parseState(""), ...input };
    const params = new URLSearchParams();
    params.set("window", WINDOWS.includes(state.window) ? state.window : "30d");
    if (SIGNALS.includes(state.signal) && state.signal !== "all") params.set("signal", state.signal);
    if (normalizeStateText(state.source, 160)) params.set("source", normalizeStateText(state.source, 160));
    if (normalizeStateText(state.scenario, 160)) params.set("scenario", normalizeStateText(state.scenario, 160));
    if (normalizeStateText(state.query, 100)) params.set("query", normalizeStateText(state.query, 100));
    if (TOPIC_ID.test(state.topic || "")) params.set("topic", state.topic);
    if (state.view === "list") params.set("view", "list");
    else if (state.explicitMatrix) params.set("view", "matrix");
    compareWords(state.words).forEach((word) => params.append("word", word));
    return `?${params.toString()}`;
  }

  function buildTrendReturnUrl(pathname = "/trends/", state = {}) {
    const safePath = safeInternalUrl(pathname);
    if (safePath === "#") return "#";
    const parsed = new URL(safePath, CANONICAL_ORIGIN);
    return `${parsed.pathname}${serializeState(state)}`;
  }

  function syncNavigation(document, base, route, state) {
    const path = withBasePath(route, base);
    for (const anchor of document.querySelectorAll(".site-header__nav a")) {
      if (anchor.pathname === path) anchor.href = path + serializeState(state);
    }
  }

  function appendReturnContext(value, returnTo = "") {
    const target = safeInternalUrl(value);
    if (target === "#") return "#";
    const safeReturn = safeInternalUrl(returnTo);
    if (safeReturn === "#" || !returnTo) return target;
    const parsed = new URL(target, CANONICAL_ORIGIN);
    parsed.searchParams.set("return_to", safeReturn);
    return `${parsed.pathname}${parsed.search}${parsed.hash}`;
  }

  function adaptStateForViewport(state, compact) {
    return compact && !state.explicitMatrix ? { ...state, view: "list" } : { ...state };
  }

  function shouldRenderMatrix(view, hidden) {
    return view === "matrix" && !hidden;
  }

  function shouldDestroyOnPageHide(event) {
    return event?.persisted !== true;
  }

  function resolveWindowSignal(current, topicWindows, windowName) {
    if (current && typeof current === "object") return current;
    if (!WINDOWS.includes(windowName) || !topicWindows || typeof topicWindows !== "object") return null;
    const signal = topicWindows[windowName];
    return signal && typeof signal === "object" ? signal : null;
  }

  function freshnessStatus(dataAsOf, now = Date.now()) {
    const cutoff = Date.parse(dataAsOf);
    if (!Number.isFinite(cutoff) || !Number.isFinite(now)) {
      return Object.freeze({ key: "stale", label: "数据过期" });
    }
    const ageHours = Math.max(0, now - cutoff) / 3600000;
    if (ageHours <= 12) return Object.freeze({ key: "fresh", label: "静态快照" });
    if (ageHours <= 48) return Object.freeze({ key: "delayed", label: "数据延迟" });
    return Object.freeze({ key: "stale", label: "数据过期" });
  }

  function normalizeCompare(value) {
    return String(value || "").normalize("NFKC").trim().toLocaleLowerCase("zh-CN");
  }

  function filterLabels(state) {
    const labels = [];
    if (state.signal !== "all") labels.push(`状态 ${STATE_LABELS[state.signal]}`);
    if (state.source) labels.push(`来源 ${formatSourceName(state.source)}`);
    if (state.scenario) labels.push(`场景 ${state.scenario}`);
    if (state.query) labels.push(`主题 “${state.query}”`);
    return labels;
  }

  function filterTrends(trends, state = {}) {
    if (!Array.isArray(trends)) return [];
    const query = normalizeCompare(state.query);
    const source = normalizeCompare(state.source);
    const scenario = normalizeCompare(state.scenario);
    const signal = SIGNALS.includes(state.signal) ? state.signal : "all";
    const filtered = trends.filter((trend) => {
      if (!trend || typeof trend !== "object") return false;
      if (signal !== "all" && trend.state !== signal) return false;
      if (query && !normalizeCompare(trend.topic).includes(query)) return false;
      if (source && !(trend.sources || []).some((item) => normalizeCompare(item.name) === source)) return false;
      if (scenario && !(trend.scenarios || []).some((item) => normalizeCompare(item.name) === scenario)) return false;
      return true;
    });
    if (!source && !scenario) return filtered;

    function facetCount(items, target) {
      if (!target) return 0;
      return (items || []).find((item) => normalizeCompare(item.name) === target)?.count || 0;
    }

    return filtered.sort((left, right) => {
      const scenarioDelta = facetCount(right.scenarios, scenario) - facetCount(left.scenarios, scenario);
      if (scenarioDelta) return scenarioDelta;
      const sourceDelta = facetCount(right.sources, source) - facetCount(left.sources, source);
      if (sourceDelta) return sourceDelta;
      return right.score - left.score || normalizeCompare(left.topic).localeCompare(normalizeCompare(right.topic));
    });
  }

  function countFacetTopics(trends, key, name) {
    if (!Array.isArray(trends) || !["sources", "scenarios"].includes(key)) return 0;
    const target = normalizeCompare(name);
    if (!target) return 0;
    return trends.reduce((total, trend) => (
      (trend?.[key] || []).some((facet) => normalizeCompare(facet.name) === target)
        ? total + 1
        : total
    ), 0);
  }

  function reconcileFacetState(state = {}, facets = {}) {
    function canonicalFacet(items, value) {
      const target = normalizeCompare(value);
      if (!target) return "";
      return (Array.isArray(items) ? items : [])
        .find((facet) => normalizeCompare(facet?.name) === target)?.name || "";
    }

    const source = canonicalFacet(facets.sources, state.source);
    const scenario = canonicalFacet(facets.scenarios, state.scenario);
    return Object.freeze({
      state: { ...state, source, scenario },
      changed: source !== (state.source || "") || scenario !== (state.scenario || ""),
    });
  }

  function stableHash(value) {
    let hash = 2166136261;
    for (const character of String(value)) {
      hash ^= character.codePointAt(0);
      hash = Math.imul(hash, 16777619) >>> 0;
    }
    return hash;
  }

  function resolveCanvasPixelRatio(width, height, requestedRatio = 1) {
    const safeWidth = Math.max(1, Number(width) || 1);
    const safeHeight = Math.max(1, Number(height) || 1);
    const requested = Math.min(2, Math.max(1, Number(requestedRatio) || 1));
    const budgetRatio = Math.sqrt(MAX_MATRIX_PIXELS / (safeWidth * safeHeight));
    return Math.max(0.25, Math.min(requested, budgetRatio));
  }

  function resizeCanvasBackingStore(canvas, context, width, height, requestedRatio = 1) {
    const pixelRatio = resolveCanvasPixelRatio(width, height, requestedRatio);
    const targetWidth = Math.max(1, Math.round(width * pixelRatio));
    const targetHeight = Math.max(1, Math.round(height * pixelRatio));
    let resized = false;
    if (canvas.width !== targetWidth) {
      canvas.width = targetWidth;
      resized = true;
    }
    if (canvas.height !== targetHeight) {
      canvas.height = targetHeight;
      resized = true;
    }
    context.setTransform(pixelRatio, 0, 0, pixelRatio, 0, 0);
    return Object.freeze({ pixelRatio, targetWidth, targetHeight, resized });
  }

  function invalidateTopicLoad(model) {
    model.topicController?.abort?.();
    model.topicController = null;
    model.topicSequence = (Number.isSafeInteger(model.topicSequence) ? model.topicSequence : 0) + 1;
    return model.topicSequence;
  }

  function heatVisual(score) {
    const value = Math.max(0, Math.min(100, Number(score) || 0));
    for (let index = HEAT_VISUALS.length - 1; index >= 0; index -= 1) {
      if (value >= HEAT_VISUALS[index].minimum) return HEAT_VISUALS[index];
    }
    return HEAT_VISUALS[0];
  }

  function heatTier(score) {
    return heatVisual(score).key;
  }

  function changeLabel(value) {
    const novelty = { emerging: "档案首见", returning: "再现" }[value?.novelty];
    const state = novelty || STATE_LABELS[value?.state] || String(value?.state || "");
    return `${STATE_GLYPHS[value?.state] || "•"} ${state}`.trim();
  }

  function trendCardScoreCopy(value) {
    const visual = value?.heat || heatVisual(value?.score);
    const evidence = Number.isFinite(Number(value?.current))
      ? Number(value.current)
      : Number(value?.counts?.current ?? value?.unique_events);
    const sources = Number.isFinite(Number(value?.sourceCount))
      ? Number(value.sourceCount)
      : Number(value?.unique_sources);
    return Object.freeze({
      status: changeLabel(value),
      heat: visual.label,
      score: String(Math.round(Number(value?.score) || 0)),
      evidence: String(Math.max(0, evidence || 0)),
      sources: String(Math.max(0, sources || 0)),
    });
  }

  function trendRowText(item, data) {
    const change = item.comparison;
    const novelty = item.novelty || data.discovery.find((entry) => entry.name === item.topic)?.state;
    const status = changeLabel({ state: item.state, novelty });
    return change ? [
      status,
      `${data.basis?.previous?.total ? item.counts.previous : "—"} → ${item.counts.current} 条`,
      change.delta_pp === null ? "" : percentagePoints(change.delta_pp),
    ].filter(Boolean).join(" · ") : status;
  }

  // Preserve the rank of a term in its full board even if a search hides
  // earlier rows. Discovery can also contain named terms without graph nodes.
  function matrixRanking(data, state, keywords = globalThis.AIStackKeywords, kinds) {
    const trends = filterTrends(data?.trends, state);
    const byWord = ["new", "rising"].includes(state.signal) && data?.discovery?.length;
    const board = byWord ? keywords?.ranking(data.discovery, state.signal) || [] : [];
    // New/rising word boards give every technical candidate its own rank.
    // The full trend list keeps institutions too, grouped after those terms.
    if (kinds && board.length) {
      const brand = (entry) => Number(["机构", "品牌"].includes(kinds.get(entry.name)));
      board.sort((a, b) => brand(a) - brand(b));
    }
    const positions = new Map(board.map((entry, i) => [entry.name, i + 1]));
    const ranks = new Map();
    for (const item of data?.trends || []) {
      if (board.length && item.state !== state.signal) continue;
      if (!positions.has(item.topic)) positions.set(item.topic, positions.size + 1);
      ranks.set(item.id, positions.get(item.topic));
    }
    if (board.length) trends.sort((a, b) => ranks.get(a.id) - ranks.get(b.id));
    // Group the default list without rewriting scores or global rank numbers.
    // Facets, explicit searches and the new/rising boards use their own order.
    const technicalFirst = kinds && (!state.signal || state.signal === "all")
      && !state.query && !state.source && !state.scenario;
    if (technicalFirst) {
      const isBrand = (item) => Number(["机构", "品牌"].includes(kinds.get(item.topic)));
      trends.sort((a, b) => isBrand(a) - isBrand(b));
    }
    const ranked = [...trends].sort((a, b) => ranks.get(a.id) - ranks.get(b.id));
    const preferred = compareWords(state.words).map((word) =>
      ranked.find((item) => normalizeCompare(item.topic) === normalizeCompare(word))).filter(Boolean);
    const center = trends.find((item) => item.id === state.topic) || preferred[0]
      || (technicalFirst ? trends[0] : ranked[0]);
    const label = board.length ? state.signal === "new" ? "新出现榜" : "升幅榜" : "综合热度";
    const query = normalizeCompare(state.query);
    const candidates = (data?.discovery || []).filter((item) => normalizeCompare(item.name).includes(query));
    return { trends, ranks, center, preferred, label, candidates };
  }

  // The full heat order belongs to the list. By default, reserve the
  // diagram for technical topics, retaining their actual published ranks.
  // Search, explicit comparisons and deep links can still request a brand.
  function matrixSubjects(ranking, kinds, state) {
    if (!ranking || ranking.matrix || !kinds || state.query) return ranking;
    const visible = ranking.trends.filter((item) =>
      !["机构", "品牌"].includes(kinds.get(item.topic))
      || item.id === state.topic || ranking.preferred.includes(item));
    if (!visible.length || visible.length === ranking.trends.length) return ranking;
    const center = visible.includes(ranking.center) ? ranking.center : visible[0];
    return { ...ranking, trends: visible, center };
  }

  function scoreExplanation(signal, windowName = "30d", formula = "") {
    const resolvedWindow = WINDOWS.includes(windowName) ? windowName : "30d";
    const bucket = WINDOW_BUCKETS[resolvedWindow];
    const formatOffset = (multiple) => `${bucket.span * multiple} ${bucket.unit}`;
    const components = signal?.components || {};
    const weightedSubtotal = COMPONENTS.reduce((total, name) => (
      total + ((Number(components[name]) || 0) * COMPONENT_WEIGHTS[name])
    ), 0);
    const uniqueEvents = Math.max(0, Number(signal?.unique_events) || 0);
    const observations = Math.max(uniqueEvents, Number(signal?.observations) || uniqueEvents);
    const inferredRate = observations > 0 ? (observations - uniqueEvents) / observations : 0;
    const duplicateRate = Math.max(0, Math.min(
      1,
      Number.isFinite(Number(signal?.duplicate_rate)) ? Number(signal.duplicate_rate) : inferredRate,
    ));
    const duplicateMultiplier = 1 - (0.5 * duplicateRate);
    const round = (value) => Math.round(value * 1000000) / 1000000;
    return Object.freeze({
      formula: String(formula || ""),
      windowLabel: WINDOW_LABELS[resolvedWindow],
      ranges: Object.freeze([
        `当前：[截止−${formatOffset(1)}, 截止]`,
        `上一周期：[截止−${formatOffset(2)}, 截止−${formatOffset(1)})`,
        `前两周期：[截止−${formatOffset(3)}, 截止−${formatOffset(2)})`,
      ]),
      growthDefinition: "growth = clamp(0.5 + 0.5 × (current−previous) / max(current, previous, 1), 0, 1)",
      accelerationDefinition: "acceleration = clamp(0.5 + 0.5 × ((current−previous)−(previous−pre_previous)) / max(current, previous, pre_previous, 1), 0, 1)",
      uniqueEvents,
      observations,
      duplicateCount: Math.max(0, Math.round(observations - uniqueEvents)),
      duplicateRate: round(duplicateRate),
      duplicateMultiplier: round(duplicateMultiplier),
      weightedSubtotal: round(weightedSubtotal),
      recomputedScore: round(100 * weightedSubtotal * duplicateMultiplier),
    });
  }

  function topologyNodeVisual(point, active = false) {
    const visual = point?.heat || heatVisual(point?.score);
    return Object.freeze({
      ...visual,
      color: active ? "#f3a948" : "#5adacf",
      rgb: active ? "243,169,72" : "90,218,207",
    });
  }

  function matrixBadgeCopy(point, active = Boolean(point?.isCenter)) {
    const rank = String(Number(point?.rank) || 0).padStart(2, "0");
    const topic = truncateLabel(point?.topic, active ? 18 : 14);
    return Object.freeze({
      title: `${point?.showShared ? point.kind || "主题" : rank}  ${topic}`,
      status: point?.showShared ? `同现 ${point.shared}` : changeLabel(point),
    });
  }

  function matrixTooltipCopy(point) {
    const badge = matrixBadgeCopy(point);
    const scoreCopy = trendCardScoreCopy(point);
    return Object.freeze({
      topic: String(point?.topic || ""),
      rank: String(Number(point?.rank) || 0).padStart(2, "0"),
      status: badge.status,
      heat: scoreCopy.heat,
      score: scoreCopy.score,
      evidence: scoreCopy.evidence,
      sources: scoreCopy.sources,
    });
  }

  function terminalBadgeBounds(point) {
    const width = Math.round(Math.max(240, Number(point?.viewportWidth) || 900));
    const height = Math.round(Math.max(220, Number(point?.viewportHeight) || 430));
    const active = Boolean(point?.isCenter);
    const copy = matrixBadgeCopy(point, active);
    const titleSize = width >= 900 ? 13 : 12;
    const showTrace = (width >= 820 || active) && Boolean(point.trace?.length);
    const showKind = !point.showShared && (width >= 820 || active) && Boolean(point.kind);
    const counts = point.showShared ? `共 ${point.current} 条`
      : `${point.hasPrevious === false ? "—" : point.previous} → ${point.current}`;
    const estimateTextWidth = (value, size) => [...String(value || "")]
      .reduce((total, character) => total + (/[\u2E80-\u9FFF\uF900-\uFAFF]/u.test(character) ? size : size * 0.62), 0);
    const badgeWidth = Math.min(
      width - 16,
      active ? width - 16 : width < 520 ? width / 2 - 14 : width < 680 ? width * .3 : width * .2,
      Math.ceil(Math.max(
        estimateTextWidth(copy.title, titleSize) + (showKind ? 31 : 0),
        estimateTextWidth(copy.status + "  " + counts, 11) + (showTrace ? 46 : 0),
      )) + 16,
    );
    const badgeHeight = width >= 900 ? 42 : 38;
    const rawTop = point.y - point.cellRadiusY - badgeHeight - 4;
    const left = Math.max(8, Math.min(width - badgeWidth - 8, point.x - (badgeWidth / 2)));
    const top = Math.max(8, Math.min(height - badgeHeight - 8, rawTop));
    return Object.freeze({
      id: point.id,
      left,
      right: left + badgeWidth,
      top,
      bottom: top + badgeHeight,
      width: badgeWidth,
      showTrace, showKind, counts,
      height: badgeHeight,
    });
  }

  function nodeGlowVisual(point, active = false, hovered = false) {
    const visual = point?.heat || heatVisual(point?.score);
    const activeBoost = active ? 8 : 0;
    const hoverBoost = hovered ? 6 : 0;
    return Object.freeze({
      blur: 16 + (visual.glow * 32) + activeBoost + hoverBoost,
      facetBlur: Math.min(18, 8 + (visual.glow * 16) + (hovered ? 4 : 0)),
      haloAlpha: Math.min(0.86, 0.26 + (visual.glow * 0.9) + (active ? 0.08 : 0) + (hovered ? 0.1 : 0)),
      haloRadius: 5 + (visual.glow * 8) + (active ? 2 : 0),
      haloWidth: 0.6 + (visual.glow * 0.95) + (active ? 0.15 : 0),
      auraAlpha: Math.min(0.38, 0.1 + (visual.glow * 0.42) + (active ? 0.04 : 0) + (hovered ? 0.04 : 0)),
      coreAlpha: Math.min(0.82, 0.34 + (visual.glow * 0.76) + (active ? 0.06 : 0)),
    });
  }

  function heatRgba(visual, alpha) {
    return `rgba(${visual.rgb},${Math.max(0, Math.min(1, alpha))})`;
  }

  function traceLabel(counts, data) {
    const unit = data.window === "24h" ? "小时" : "日";
    return `本期每${unit}去重事件 · 峰值 ${Math.max(...counts)} 条`;
  }

  function windowRange(data) {
    const end = Date.parse(data.basis.as_of);
    const start = end - (data.window === "24h" ? 1 : parseInt(data.window, 10)) * 86400000;
    return { start, end };
  }

  function windowEvidence(entries, data) {
    if (!data?.basis) return entries;
    const { start, end } = windowRange(data);
    return entries.filter((entry) => {
      const at = Date.parse(entry.published_at);
      return at >= start && at <= end;
    });
  }

  function topicOverlap(rows, data) {
    const { start, end } = windowRange(data);
    const counts = new Map(data.trends.map((item) => [item.topic, new Map()]));
    for (const row of rows) {
      const at = Date.parse(row.at);
      if (at < start || at > end) continue;
      const names = [...new Set(row.terms.filter((term) => counts.has(term)))];
      for (const name of names) {
        const hits = counts.get(name);
        for (const other of names) {
          if (other !== name) hits.set(other, (hits.get(other) || 0) + 1);
        }
      }
    }
    return counts;
  }

  function topicTraces(rows, data, keywords, kinds = new Map()) {
    const terms = data.trends.map((item) => item.topic);
    const chart = keywords.series(rows, terms, data.basis.as_of, data.window, "count", terms);
    const traces = new Map(), related = new Map(), details = new Map();
    const roles = new Set(["场景", "方法", "协议", "架构", "工艺"]);
    const compareNames = new Intl.Collator("en").compare;
    chart.lines.forEach((line, i) => {
      const { counts, id } = data.trends[i];
      if (line.current === counts.current && line.previous === counts.previous) {
        traces.set(id, line.values.slice(chart.span));
        const events = line.evidence.slice(chart.span).flat();
        related.set(id, keywords.relatedWords(events, line.name, data.discovery || [], kinds));
        // Inner satellites describe what was done or how. Only terms from
        // the same event qualify, even if they are too rare to rank.
        const hits = new Map();
        for (const event of events) {
          for (const name of new Set(event.terms)) {
            if (name !== line.name && roles.has(kinds.get(name))) {
              hits.set(name, (hits.get(name) || 0) + 1);
            }
          }
        }
        details.set(id, [...hits].map(([name, count]) => ({ name, count, role: kinds.get(name) }))
          .sort((a, b) => b.count - a.count || compareNames(a.name, b.name)));
      }
    });
    return { traces, overlaps: topicOverlap(rows, data), related, details };
  }

  function layoutMatrix(trends, width, height, selectedId = "", rankById = null, overlaps = null, preferred = [], details = null) {
    const safeWidth = Math.round(Math.max(240, Number(width) || 0));
    const safeHeight = Math.round(Math.max(220, Number(height) || 0));
    const source = Array.isArray(trends) ? trends : [];
    const resolvedRanks = new Map(source.map((item, index) => {
      const supplied = Number(rankById?.get?.(item?.id));
      const embedded = Number(item?.rank);
      const rank = Number.isSafeInteger(supplied) && supplied > 0
        ? supplied
        : (Number.isSafeInteger(embedded) && embedded > 0 ? embedded : index + 1);
      return [item?.id, rank];
    }));
    const ranked = [...source]
      .sort((left, right) => (
        (resolvedRanks.get(left?.id) || Number.MAX_SAFE_INTEGER)
        - (resolvedRanks.get(right?.id) || Number.MAX_SAFE_INTEGER)
        || (Number(right?.score) || 0) - (Number(left?.score) || 0)
        || String(left?.id || "").localeCompare(String(right?.id || ""))
      ));
    if (!ranked.length) return [];

    const selected = ranked.find((item) => item.id === selectedId) || ranked[0];
    // Reserve the middle strip for the selected topic and its technical labels.
    // Keep every rank in the list even where the canvas has room for fewer.
    const narrow = safeWidth < 520;
    const compact = safeWidth < 680;
    const capacity = narrow ? 5 : compact ? 7 : MAX_TOPOLOGY_CELLS;
    const visible = [...new Set([selected, ...preferred, ...ranked])].slice(0, capacity);
    const visibleNames = new Set(visible.map((item) => item.topic));
    const maxEvents = Math.max(1, ...visible.map((item) => Number(item.counts?.current) || 0));
    const maxLog = Math.log1p(maxEvents);
    const quantitativeLeft = 28;
    const quantitativeRight = safeWidth - 28;
    const quantitativeTop = 24;
    const quantitativeBottom = safeHeight - 24;
    const outerCount = Math.max(0, visible.length - 1);
    const slotFor = (index) => {
      if (compact) {
        const short = safeHeight < 540;
        const up = short ? .195 : .16;
        const down = short ? .872 : .897;
        const ul = [.245, up], ur = [.738, short ? .227 : .25];
        const ll = [.264, short ? .829 : .793], lr = [.748, down];
        if (outerCount === 1) return [.38, up];
        if (outerCount === 2) return [ul, lr][index];
        if (outerCount === 3) return [ul, ur, [.56, down]][index];
        if (outerCount === 4) return [ul, ur, lr, ll][index];
        const top = [[.173, .267], [.475, up], [.817, .228]];
        if (outerCount === 5) return [...top, lr, ll][index];
        return [...top, [.845, .776], [.516, down], [.178, .818]][index];
      }
      if (outerCount >= 8) {
        const [x, y] = TOPOLOGY_SLOTS[index] || TOPOLOGY_SLOTS.at(-1);
        return [x, Math.max(y, Math.min(.205, 98 / safeHeight))];
      }
      const angle = (-Math.PI / 2) + ((Math.PI * 2 * index) / Math.max(1, outerCount));
      const shift = .088 * Math.sin(1.9 + index * 7.6);
      return [.5 + Math.cos(angle + shift) * (.38 + shift / 3),
        .523 + Math.sin(angle + shift) * (.345 - shift / 4)];
    };

    return visible.map((item, index) => {
      const current = Number(item.counts?.current) || 0;
      const previous = Number(item.counts?.previous) || 0;
      const prePrevious = Number(item.counts?.pre_previous) || 0;
      const direction = (current - previous) / Math.max(current, previous, 1);
      const previousDirection = (previous - prePrevious) / Math.max(previous, prePrevious, 1);
      const normalizedEvidence = maxLog === 0 ? 0 : Math.log1p(current) / maxLog;
      const previousEvidence = maxLog === 0 ? 0 : Math.log1p(previous) / maxLog;
      const sourceCount = Math.max(1, Number(item.unique_sources) || 1);
      const isCenter = index === 0;
      const slot = isCenter ? [0.5, 0.51] : slotFor(index - 1);
      const cellRadiusX = isCenter
        ? Math.max(78, Math.min(safeWidth * 0.19, safeHeight * 0.25))
        : Math.max(43, Math.min(
          safeWidth * (0.066 + (normalizedEvidence * 0.018)),
          safeHeight * 0.14,
        ));
      // Leave space for the two caption lines and upper satellites on short screens.
      const room = Math.max(58, safeHeight * (compact ? .33 : .36) - 67);
      const cellRadiusY = isCenter
        ? Math.min(room, Math.max(72, Math.min(safeHeight * 0.2, safeWidth * 0.18)))
        : Math.max(39, Math.min(
          safeHeight * (0.062 + (normalizedEvidence * 0.016)),
          safeWidth * 0.105,
        ));
      const facets = (details?.get(item.id) || [])
        .filter((facet) => !visibleNames.has(facet.name))
        .slice(0, isCenter ? 3 : 5);
      const normalizedX = Math.max(0, Math.min(1, 0.5 + (direction * 0.43)));
      const previousNormalizedX = Math.max(0, Math.min(1, 0.5 + (previousDirection * 0.43)));
      const rank = resolvedRanks.get(item.id) || (ranked.findIndex((candidate) => candidate.id === item.id) + 1);
      return Object.freeze({
        id: item.id,
        topic: item.topic,
        state: item.state,
        novelty: item.novelty,
        delta: item.comparison?.delta_pp,
        shared: !isCenter && overlaps ? overlaps.get(selected.topic)?.get(item.topic) || 0 : null,
        score: Number(item.score) || 0,
        heat: heatVisual(item.score),
        rank,
        x: Math.round(safeWidth * slot[0] * 1000) / 1000,
        y: Math.round(safeHeight * slot[1] * 1000) / 1000,
        radius: Math.round((isCenter ? 20 : 12 + (Math.sqrt(sourceCount) * 1.5)) * 1000) / 1000,
        cellRadiusX: Math.round(cellRadiusX * 1000) / 1000,
        cellRadiusY: Math.round(cellRadiusY * 1000) / 1000,
        anchorX: Math.round((quantitativeLeft + ((quantitativeRight - quantitativeLeft) * normalizedX)) * 1000) / 1000,
        anchorY: Math.round((quantitativeBottom - ((quantitativeBottom - quantitativeTop) * normalizedEvidence)) * 1000) / 1000,
        previousX: Math.round((quantitativeLeft + ((quantitativeRight - quantitativeLeft) * previousNormalizedX)) * 1000) / 1000,
        previousY: Math.round((quantitativeBottom - ((quantitativeBottom - quantitativeTop) * previousEvidence)) * 1000) / 1000,
        current,
        previous,
        prePrevious,
        growth: Math.round(direction * 1000000) / 1000000,
        sourceCount,
        isCenter,
        isSelected: item.id === selectedId,
        facets: Object.freeze(facets),
        visibleCount: visible.length,
        totalCount: ranked.length,
        viewportWidth: safeWidth,
        viewportHeight: safeHeight,
      });
    });
  }

  function labeledPointIds(points, selectedId = "", hoveredId = "", limit = 8) {
    const ranked = [...(points || [])]
      .sort((left, right) => right.score - left.score || String(left.id).localeCompare(String(right.id)))
      .slice(0, Math.max(0, limit));
    const ids = new Set(ranked.map((point) => point.id));
    if (selectedId) ids.add(selectedId);
    if (hoveredId) ids.add(hoveredId);
    return ids;
  }

  function layoutPointLabels(points, selectedId = "", hoveredId = "", width = 900, height = 430, limit = 8) {
    const labels = labeledPointIds(points, selectedId, hoveredId, limit);
    const candidates = (points || [])
      .filter((point) => labels.has(point.id))
      .sort((left, right) => left.y - right.y || right.score - left.score || String(left.id).localeCompare(String(right.id)));
    const lanes = { left: [], right: [] };
    candidates.forEach((point, index) => {
      const side = index % 2 === 0 ? "right" : "left";
      lanes[side].push({ point, side });
    });
    const minimumY = 18;
    const maximumY = Math.max(minimumY, height - 18);
    const gap = 18;
    const result = [];
    for (const side of ["left", "right"]) {
      let nextY = minimumY;
      const lane = lanes[side].map(({ point }) => {
        const y = Math.max(nextY, Math.min(maximumY, point.y));
        nextY = y + gap;
        return {
          id: point.id,
          topic: point.topic,
          pointX: point.x,
          pointY: point.y,
          radius: point.radius,
          side,
          x: side === "right"
            ? (width < 680
              ? Math.min(width - 96, Math.max(width * 0.74, point.x + point.radius + 15))
              : Math.min(width - 8, point.x + point.radius + 15))
            : (width < 680
              ? Math.max(96, Math.min(width * 0.66, point.x - point.radius - 15))
              : Math.max(8, point.x - point.radius - 15)),
          y,
          align: side === "right" ? "left" : "right",
        };
      });
      const overflow = lane.length ? Math.max(0, lane[lane.length - 1].y - maximumY) : 0;
      lane.forEach((annotation) => {
        annotation.y = Math.max(minimumY, annotation.y - overflow);
        result.push(Object.freeze(annotation));
      });
    }
    return result.sort((left, right) => left.pointY - right.pointY || left.id.localeCompare(right.id));
  }

  function formatSourceName(value) {
    const name = String(value || "");
    return SOURCE_LABELS[name.toLocaleLowerCase("en-US")] || name;
  }

  function hitTestMatrix(points, x, y) {
    const source = [...(points || [])];
    const center = source.find((point) => point.isCenter);
    const badgeDrawOrder = [
      ...source.filter((point) => point !== center),
      ...(center ? [center] : []),
    ];
    const topmostFirst = badgeDrawOrder.reverse();
    const badgeMatch = topmostFirst
      .find((point) => {
        const bounds = terminalBadgeBounds(point);
        return x >= bounds.left && x <= bounds.right && y >= bounds.top && y <= bounds.bottom;
      });
    if (badgeMatch) return badgeMatch;
    return topmostFirst
      .find((point) => {
        const radiusX = Math.max(point.radius + 5, Number(point.cellRadiusX) || 0);
        const radiusY = Math.max(point.radius + 5, Number(point.cellRadiusY) || 0);
        const normalizedX = (point.x - x) / radiusX;
        const normalizedY = (point.y - y) / radiusY;
        return ((normalizedX * normalizedX) + (normalizedY * normalizedY)) <= 1;
      }) || null;
  }

  function matrixColor(state) {
    if (state === "new") return { solid: "#f3a948", glow: "rgba(243,169,72,0.28)" };
    if (state === "steady") return { solid: "#7fb0c9", glow: "rgba(127,176,201,0.25)" };
    if (state === "cooling") return { solid: "#75818d", glow: "rgba(117,129,141,0.2)" };
    return { solid: "#4db6ac", glow: "rgba(77,182,172,0.28)" };
  }

  function hashUnit(seed, index) {
    return (stableHash(`${seed}:${index}`) % 10000) / 9999;
  }

  function traceOrganicContour(context, point, scale, seedOffset = 0) {
    const segments = 22;
    const coordinates = [];
    for (let index = 0; index < segments; index += 1) {
      const angle = (Math.PI * 2 * index) / segments;
      const ripple = .095 * Math.sin(3 * angle + hashUnit(point.id, 9) * 6.28)
        + .052 * Math.cos(5 * angle - seedOffset * .4);
      const perturbation = .92 + ripple + hashUnit(point.id, (seedOffset * 31) + index) * .13;
      coordinates.push({
        x: point.x + (Math.cos(angle) * point.cellRadiusX * scale * perturbation),
        y: point.y + (Math.sin(angle) * point.cellRadiusY * scale * perturbation),
      });
    }
    const first = coordinates[0];
    const last = coordinates[coordinates.length - 1];
    context.beginPath();
    context.moveTo((last.x + first.x) / 2, (last.y + first.y) / 2);
    coordinates.forEach((current, index) => {
      const next = coordinates[(index + 1) % coordinates.length];
      context.quadraticCurveTo(current.x, current.y, (current.x + next.x) / 2, (current.y + next.y) / 2);
    });
    context.closePath();
  }

  function drawStarfield(context, width, height) {
    const count = Math.max(84, Math.min(190, Math.round((width * height) / 4200)));
    context.save();
    for (let index = 0; index < count; index += 1) {
      const x = hashUnit("trend-star-x", index) * width;
      const y = hashUnit("trend-star-y", index) * height;
      const bright = hashUnit("trend-star-a", index);
      const radius = 0.4 + (hashUnit("trend-star-r", index) * 0.8);
      context.fillStyle = bright > 0.9
        ? `rgba(127,176,201,${0.18 + (bright * 0.32)})`
        : `rgba(209,213,219,${0.055 + (bright * 0.13)})`;
      context.beginPath();
      context.arc(x, y, radius, 0, Math.PI * 2);
      context.fill();
    }
    context.restore();
  }

  function ellipseBoundary(point, toward) {
    const dx = toward.x - point.x, dy = toward.y - point.y;
    const scale = .86 / (Math.hypot(dx / point.cellRadiusX, dy / point.cellRadiusY) || 1);
    return { x: point.x + dx * scale, y: point.y + dy * scale };
  }

  function topologyRoute(center, point, index) {
    if (!point.shared) return null;
    const above = point.y < center.y;
    const lower = above ? center : point, upper = above ? point : center;
    const caption = terminalBadgeBounds(lower);
    const dx = upper.x - lower.x, dy = lower.y - upper.y;
    const direction = Math.sign(dx) || (index % 2 ? -1 : 1);
    const direct = Math.abs(dx) * lower.cellRadiusY > (caption.width / 2 + 10) * dy;
    const start = ellipseBoundary(center, point);
    const end = ellipseBoundary(point, center);
    let firstControl, secondControl;
    if (!direct) {
      // Approach the lower hub from the side, leaving the caption readable.
      const foot = above ? start : end;
      foot.x = lower.x + direction * lower.cellRadiusX * .78;
      foot.y = lower.y - lower.cellRadiusY * .37;
      const outside = lower.x + direction * Math.max(caption.width / 2 + 39, lower.cellRadiusX * .92);
      const x = Math.max(8, Math.min(lower.viewportWidth - 8, outside));
      firstControl = { x, y: start.y + (end.y - start.y) * .35 };
      secondControl = { x, y: start.y + (end.y - start.y) * .72 };
    } else {
      const vx = end.x - start.x, vy = end.y - start.y;
      const bend = (index % 2 ? -1 : 1) * Math.min(.12, 42 / (Math.hypot(vx, vy) || 1));
      firstControl = { x: start.x + vx * .34 - vy * bend, y: start.y + vy * .34 + vx * bend };
      secondControl = { x: start.x + vx * .7 - vy * bend * .55, y: start.y + vy * .7 + vx * bend * .55 };
    }
    return { id: point.id, start, firstControl, secondControl, end,
      length: Math.hypot(end.x - start.x, end.y - start.y) || 1 };
  }

  function drawTopologyRoute(context, center, point, index, style = null) {
    const route = topologyRoute(center, point, index);
    if (!route) return null;
    const { start, firstControl, secondControl, end } = route;
    const visual = topologyNodeVisual(point, false);
    context.save();
    const opacity = style?.opacity ?? 0.4 + visual.glow * .66;
    const ink = context.createLinearGradient(start.x, start.y, end.x, end.y);
    ink.addColorStop(0, heatRgba(topologyNodeVisual(center, center.isCenter), opacity));
    ink.addColorStop(.46, "rgba(148,194,255,.35)");
    ink.addColorStop(1, heatRgba(visual, opacity));
    context.strokeStyle = ink;
    context.lineWidth = style?.width ?? .72 + Math.min(.72, Math.log1p(point.shared) / 4);
    context.setLineDash(style?.dash || [2, 4]);
    context.lineCap = "round";
    context.beginPath();
    context.moveTo(start.x, start.y);
    context.bezierCurveTo(
      firstControl.x,
      firstControl.y,
      secondControl.x,
      secondControl.y,
      end.x,
      end.y,
    );
    context.stroke();
    context.restore();
    return route;
  }

  function drawCellContours(context, point, active = false, hovered = false) {
    const visual = topologyNodeVisual(point, active);
    context.save();
    context.fillStyle = heatRgba(visual, 0.014 + (visual.glow * (active ? 0.09 : 0.05)));
    context.beginPath();
    context.ellipse(point.x, point.y, point.cellRadiusX * 0.82, point.cellRadiusY * 0.8, 0, 0, Math.PI * 2);
    context.fill();
    const rings = visual.rings;
    for (let ring = 0; ring < rings; ring += 1) {
      const scale = 0.7 + (ring * (rings > 5 ? 0.065 : 0.078));
      traceOrganicContour(context, point, scale, ring);
      const alpha = Math.max(0.08, 0.17 + visual.glow * .88 + (hovered ? 0.2 : 0) - ring * .047);
      context.strokeStyle = heatRgba(visual, alpha);
      context.lineCap = "round";
      context.setLineDash(ring === 0 ? [] : [.3, 2.5 + ring * .22]);
      context.lineWidth = ring === 0 ? .75 : 1;
      context.stroke();
    }
    context.restore();
  }

  function drawHub(context, point, active = false, hovered = false) {
    const visual = topologyNodeVisual(point, active);
    const heat = point.heat || heatVisual(point.score);
    const glow = nodeGlowVisual(point, active, hovered);
    const radius = point.radius + (hovered ? 2 : 0);
    context.save();
    const auraRadius = Math.min(74, radius + glow.haloRadius + glow.blur);
    const aura = context.createRadialGradient(
      point.x,
      point.y,
      Math.max(1, radius * 0.38),
      point.x,
      point.y,
      auraRadius,
    );
    aura.addColorStop(0, heatRgba(heat, glow.auraAlpha * 1.7));
    aura.addColorStop(0.31, heatRgba(heat, glow.auraAlpha * 1.05));
    aura.addColorStop(0.65, heatRgba(visual, glow.auraAlpha * 0.32));
    aura.addColorStop(1, heatRgba(visual, 0));
    context.fillStyle = aura;
    context.beginPath();
    context.arc(point.x, point.y, auraRadius, 0, Math.PI * 2);
    context.fill();
    context.shadowColor = heatRgba(visual, 0.56 + (visual.glow * 0.72));
    context.shadowBlur = glow.blur * .43;
    const core = context.createRadialGradient(point.x, point.y, 0, point.x, point.y, radius);
    core.addColorStop(0, heatRgba(heat, .88));
    core.addColorStop(.32, heatRgba(heat, .28));
    core.addColorStop(.75, "#08121ff5");
    core.addColorStop(1, "#08121fbb");
    context.fillStyle = core;
    const rim = context.createLinearGradient(point.x - radius, point.y - radius, point.x + radius, point.y + radius);
    rim.addColorStop(0, "#ddfaff");
    rim.addColorStop(.34, visual.color);
    rim.addColorStop(.76, heatRgba(visual, .55));
    rim.addColorStop(1, visual.color);
    context.strokeStyle = rim;
    context.lineWidth = 1.1 + visual.glow * .8 + (active ? .22 : 0);
    context.beginPath();
    context.arc(point.x, point.y, radius, 0, Math.PI * 2);
    context.fill();
    context.stroke();
    context.strokeStyle = heatRgba(visual, glow.haloAlpha);
    context.lineWidth = glow.haloWidth;
    context.beginPath();
    context.arc(point.x, point.y, radius + glow.haloRadius, 0, Math.PI * 2);
    context.stroke();
    context.shadowBlur = 0;
    context.strokeStyle = heatRgba(heat, .88);
    context.lineWidth = 1;
    context.beginPath();
    context.arc(point.x, point.y, Math.max(5, radius * 0.56), 0, Math.PI * 2);
    context.stroke();
    context.beginPath();
    for (let i = 0; i < 4; i++) {
      const a = i * Math.PI / 2;
      const dx = Math.cos(a), dy = Math.sin(a);
      context.moveTo(point.x + dx * (radius - 3), point.y + dy * (radius - 3));
      context.lineTo(point.x + dx * (radius + 3), point.y + dy * (radius + 3));
    }
    context.stroke();
    context.shadowBlur = 9;
    context.shadowColor = heat.color;
    context.fillStyle = heat.color;
    context.beginPath();
    context.arc(point.x, point.y, active ? 3.3 : 2.3, 0, Math.PI * 2);
    context.fill();
    context.fillStyle = "#efffff";
    context.beginPath();
    context.arc(point.x, point.y, active ? 1.5 : 1, 0, Math.PI * 2);
    context.fill();
    if (active) {
      context.strokeStyle = heatRgba(visual, 0.42 + (visual.glow * 0.55));
      context.lineWidth = .85;
      context.setLineDash([.6, 2.6]);
      context.beginPath();
      context.arc(point.x, point.y, radius + 6, 0, Math.PI * 2);
      context.stroke();
    }
    context.restore();
  }

  function truncateLabel(value, maximum) {
    const characters = Array.from(String(value || ""));
    return characters.length <= maximum ? characters.join("") : `${characters.slice(0, maximum).join("")}…`;
  }

  function drawOuterNetwork(context, point, hovered = false) {
    const visual = topologyNodeVisual(point, false);
    drawCellContours(context, point, false, hovered);
    const facets = point.facets || [];
    facets.forEach((facet, index) => {
      const angle = ((Math.PI * 2 * index) / Math.max(1, facets.length))
        + ((stableHash(point.id) % 31) / 90);
      const radial = 0.48 + (hashUnit(point.id, index + 70) * 0.18);
      const nodeX = point.x + (Math.cos(angle) * point.cellRadiusX * radial);
      const nodeY = point.y + (Math.sin(angle) * point.cellRadiusY * radial);
      context.strokeStyle = heatRgba(visual, 0.2 + (visual.glow * 0.45));
      context.lineWidth = .75;
      context.beginPath();
      context.moveTo(point.x, point.y);
      context.lineTo(nodeX, nodeY);
      context.stroke();
      context.lineWidth = .85;
      const glow = nodeGlowVisual(point, false, hovered);
      context.save();
      context.fillStyle = heatRgba(visual, 0.12 + (visual.glow * 0.34));
      context.strokeStyle = heatRgba(visual, Math.min(0.98, 0.78 + (visual.glow * 0.42)));
      context.shadowColor = heatRgba(visual, 0.9);
      context.shadowBlur = glow.facetBlur;
      context.beginPath();
      const nodeRadius = 2.2 + Math.min(1.85, Math.sqrt(Math.max(0, facet.count)) * .5);
      context.arc(nodeX, nodeY, nodeRadius, 0, Math.PI * 2);
      context.fill();
      context.stroke();
      context.shadowBlur = 0;
      context.fillStyle = heatRgba(visual, glow.coreAlpha);
      context.beginPath();
      context.arc(nodeX, nodeY, Math.max(1.1, nodeRadius * 0.28), 0, Math.PI * 2);
      context.fill();
      context.restore();
    });
    drawHub(context, point, false, hovered);
  }

  function drawCentralNetwork(context, point, hovered, masks) {
    const visual = topologyNodeVisual(point, true);
    drawCellContours(context, point, true, hovered);
    const slots = [
      [0, -0.59], [0.36, -0.48], [0.61, -0.24], [0.65, 0.1], [0.47, 0.41],
      [0.13, 0.58], [-0.27, 0.54], [-0.54, 0.33], [-0.64, -0.03], [-0.43, -0.4],
    ];
    const facets = point.facets || [];
    const nodes = facets.map((facet, index) => {
      const slot = slots[Math.floor(index * slots.length / facets.length)];
      return {
        facet,
        x: point.x + slot[0] * point.cellRadiusX,
        y: point.y + slot[1] * point.cellRadiusY,
      };
    });
    nodes.forEach((node) => {
      context.strokeStyle = heatRgba(visual, 0.3 + (visual.glow * 0.42));
      context.lineWidth = .85;
      context.beginPath();
      context.moveTo(point.x, point.y);
      context.lineTo(node.x, node.y);
      context.stroke();
    });
    nodes.forEach((node) => {
      const radius = 3 + Math.min(2.5, Math.sqrt(Math.max(0, node.facet.count)) * .6);
      const glow = nodeGlowVisual(point, true, hovered);
      context.fillStyle = heatRgba(visual, glow.coreAlpha * 0.74);
      context.strokeStyle = heatRgba(visual, 0.9);
      context.lineWidth = .9;
      context.save();
      context.shadowColor = heatRgba(visual, 0.94);
      context.shadowBlur = glow.facetBlur;
      context.beginPath();
      context.arc(node.x, node.y, radius, 0, Math.PI * 2);
      context.fill();
      context.stroke();
      context.shadowBlur = 0;
      context.fillStyle = heatRgba(visual, glow.coreAlpha);
      context.beginPath();
      context.arc(node.x, node.y, Math.max(1.2, radius * 0.26), 0, Math.PI * 2);
      context.fill();
      context.restore();
      const label = truncateLabel(node.facet.name, point.viewportWidth < 350 ? 8 : 14);
      const deltaX = node.x - point.x;
      const centered = Math.abs(deltaX) < point.cellRadiusX * 0.14
        && (node.y < point.y || point.viewportHeight >= 460);
      const alignRight = deltaX < 0;
      context.save();
      context.font = canvasFont(12, 500, "sans");
      context.textAlign = centered ? "center" : (alignRight ? "right" : "left");
      context.textBaseline = "middle";
      context.fillStyle = "#e1edfc";
      context.shadowColor = "#030b19";
      context.shadowBlur = 4;
      const x = centered ? node.x : node.x + (alignRight ? -9 : 9);
      const y = centered ? node.y + (node.y < point.y ? -13 : 13) : node.y;
      const max = Math.min(118, centered ? point.viewportWidth : point.viewportWidth / 2 - Math.abs(deltaX) - 17);
      context.fillText(label, x, y, max);
      const width = Math.min(max, context.measureText(label).width);
      const left = centered ? x - width / 2 : alignRight ? x - width : x;
      masks.push({ left: left - 3, top: y - 8, width: width + 6, height: 16 });
      context.restore();
    });
    drawHub(context, point, true, hovered);
  }

  function drawBadgeTrace(context, values, x, y, width, color) {
    const top = Math.max(1, ...values);
    const line = globalThis.AIStackKeywords?.trace(values,
      (i) => x + (i + .5) * width / values.length, (value) => y - value * 12 / top, y);
    if (!line) return;
    const ink = context.createLinearGradient(0, y, 0, y - 12);
    ink.addColorStop(0, color + "80");
    ink.addColorStop(.6, color);
    ink.addColorStop(1, "#edffff");
    context.save();
    context.strokeStyle = ink;
    context.shadowColor = color;
    context.shadowBlur = 3;
    context.lineWidth = 1;
    context.lineCap = "round";
    context.lineJoin = "round";
    if (line.stroke) context.stroke(new Path2D(line.stroke));
    for (const { cx, cy, peak, lone } of line.markers) {
      if (!peak && !lone) continue;
      context.fillStyle = peak ? "#f0ffff" : color;
      context.beginPath();
      context.arc(cx, cy, peak ? 1 : .7, 0, Math.PI * 2);
      context.fill();
    }
    context.restore();
  }

  function drawTerminalBadge(context, point, active, hovered) {
    const bounds = terminalBadgeBounds(point);
    const { left, top, width, right, height, counts } = bounds;
    const accent = active ? "#ffc473" : point.isPair ? "#9be5ff" : "#64ebda";
    const wide = point.viewportWidth >= 900;
    const first = top + (wide ? 16 : 15), second = top + height - 8;
    context.save();
    // Open captions share the graph's hairline accent. No border crosses
    // the starfield and the whole label remains a single hit target.
    const wash = context.createLinearGradient(left, top, right, top);
    wash.addColorStop(0, hovered ? "#173743" : active ? "#251e16" : point.isPair ? "#14425c" : "#0e2031");
    wash.addColorStop(.78, "#081321dc");
    wash.addColorStop(1, "#08132120");
    context.fillStyle = wash;
    context.fillRect(left, top, width, height);
    const pin = context.createLinearGradient(left, top, left, top + height);
    pin.addColorStop(0, accent + "00");
    pin.addColorStop(.34, accent);
    pin.addColorStop(1, accent + "14");
    context.fillStyle = pin;
    context.fillRect(Math.round(left), top, active || hovered ? 1.6 : 1, height);

    context.textAlign = "left";
    context.textBaseline = "alphabetic";
    context.font = canvasFont(11, 400, "mono");
    context.fillStyle = accent;
    const prefix = point.showShared ? point.kind || "主题" : String(point.rank).padStart(2, "0");
    const prefixWidth = point.showShared ? Math.min(context.measureText(prefix).width, 31) : 13;
    context.fillText(prefix, left + 7, first, prefixWidth);
    context.font = canvasFont(wide ? 13 : 12, 600, "sans");
    // Keep the distinguishing suffix of model and product names on narrow
    // screens. The optional category yields first to the full name.
    let title = point.topic;
    const kind = bounds.showKind && width >= 130 && context.measureText(title).width <= width - 60
      ? point.kind : "";
    if (kind) {
      context.save();
      context.font = canvasFont(10, 400, "sans");
      context.fillStyle = active ? "#e5b57f" : "#97adc5";
      context.fillText(kind, right - 27, first, 23);
      context.restore();
    }
    context.fillStyle = active ? "#ffd18c" : "#e5f3ff";
    const limit = width - 19 - prefixWidth;
    if (context.measureText(title).width > limit) {
      const words = title.split(/\s+/);
      if (words.length > 2) {
        const short = words[0] + "…" + words.at(-1);
        if (context.measureText(short).width <= limit) title = short;
      }
    }
    if (context.measureText(title).width > limit) {
      const letters = Array.from(title);
      let keep = letters.length;
      do {
        const tail = Math.floor(--keep / 2);
        title = letters.slice(0, keep - tail).join("").trimEnd() + "…"
          + letters.slice(letters.length - tail).join("").trimStart();
      } while (keep > 1 && context.measureText(title).width > limit);
    }
    context.fillText(title, left + 13 + prefixWidth, first, limit);
    const status = matrixBadgeCopy(point).status.replace("档案首见", "首见");
    context.font = canvasFont(11, 400, "mono");
    const statusWidth = context.measureText(status).width;
    const available = width - statusWidth - 20;
    const pair = context.measureText(counts).width > available ? counts.replaceAll(" ", "") : counts;
    const countWidth = Math.min(available, context.measureText(pair).width);
    const graphWidth = width - statusWidth - countWidth - 30;
    const mini = bounds.showTrace && graphWidth >= 30;
    context.fillStyle = accent;
    context.fillText(status, left + 7, second);
    const countX = mini ? left + statusWidth + 15 : right - countWidth - 7;
    context.fillStyle = "#c1d3e5";
    context.fillText(pair, countX, second, countWidth);
    if (mini) drawBadgeTrace(context, point.trace, countX + countWidth + 8, second, graphWidth, accent);
    context.restore();
    return bounds;
  }

  function renderMatrixTooltip(document, tooltip, point) {
    if (!tooltip) return;
    tooltip.replaceChildren();
    if (!point) {
      tooltip.hidden = true;
      tooltip.setAttribute("aria-hidden", "true");
      delete tooltip.dataset.heat;
      return;
    }
    const copy = matrixTooltipCopy(point);
    tooltip.dataset.heat = point.heat?.key || heatTier(point.score);
    const header = document.createElement("div");
    header.className = "trend-matrix-tooltip__header";
    appendText(document, header, "span", "trend-matrix-tooltip__rank",
      point.showShared ? point.kind || "主题" : copy.rank);
    appendText(document, header, "strong", "trend-matrix-tooltip__topic", copy.topic);
    const change = [copy.status, `${point.hasPrevious === false ? "—" : point.previous} → ${copy.evidence} 条`,
      Number.isFinite(point.delta) && percentagePoints(point.delta)].filter(Boolean);
    appendText(document, header, "span", "trend-matrix-tooltip__state", change.join(" · "));
    const metrics = document.createElement("dl");
    metrics.className = "trend-matrix-tooltip__metrics";
    [
      ["综合得分", copy.score],
      ["证据", copy.evidence],
      ["来源", copy.sources],
    ].forEach(([label, value]) => {
      const cell = document.createElement("div");
      appendText(document, cell, "dt", "", label);
      appendText(document, cell, "dd", "", value);
      metrics.append(cell);
    });
    tooltip.append(header);
    const context = [!point.showShared && point.kind, point.rankLabel, copy.heat,
      !point.showShared && point.shared !== null && `与中心共现 ${point.shared} 条`].filter(Boolean);
    appendText(document, tooltip, "small", "trend-matrix-tooltip__heat", context.join(" · "));
    tooltip.append(metrics);
    if (point.related?.length) {
      const peers = point.related.slice(0, 3).map((item) => `${item.name} ${item.count} 条`);
      appendText(document, tooltip, "small", "trend-matrix-tooltip__peers", "同现词　" + peers.join(" · "));
    }
    tooltip.hidden = false;
    tooltip.setAttribute("aria-hidden", "false");
  }

  function positionMatrixTooltip(tooltip, panel, clientX, clientY) {
    if (!tooltip || tooltip.hidden || !panel) return;
    const rect = panel.getBoundingClientRect();
    const gap = 14;
    const inset = 8;
    const tooltipWidth = tooltip.offsetWidth || 216;
    const tooltipHeight = tooltip.offsetHeight || 98;
    const pointerX = clientX - rect.left;
    const pointerY = clientY - rect.top;
    let left = pointerX + gap;
    let top = pointerY + gap;
    if (left + tooltipWidth > rect.width - inset) left = pointerX - tooltipWidth - gap;
    if (top + tooltipHeight > rect.height - inset) top = pointerY - tooltipHeight - gap;
    tooltip.style.left = `${Math.max(inset, Math.min(rect.width - tooltipWidth - inset, left))}px`;
    tooltip.style.top = `${Math.max(inset, Math.min(rect.height - tooltipHeight - inset, top))}px`;
  }

  function drawMatrix(canvas, points, selectedId = "", hoveredId = "", lights = null) {
    if (!canvas || typeof canvas.getContext !== "function") return;
    const width = Math.max(240, Math.round(canvas.clientWidth || canvas.width || 900));
    const height = Math.max(220, Math.round(canvas.clientHeight || canvas.height || 430));
    const context = canvas.getContext("2d");
    if (!context) return;
    resizeCanvasBackingStore(
      canvas,
      context,
      width,
      height,
      Number(globalThis.devicePixelRatio) || 1,
    );
    context.clearRect(0, 0, width, height);
    if (!lights) {
      context.fillStyle = "rgb(7,14,25)";
      context.fillRect(0, 0, width, height);
    }
    drawStarfield(context, width, height);

    const center = (points || []).find((point) => point.isCenter) || points?.[0];
    if (!center) {
      lights?.clear();
      return;
    }
    const outer = points.filter((point) => point !== center);
    const routes = outer.map((point, index) => drawTopologyRoute(context, center, point, index,
      point.isPair ? { width: 2, opacity: 1, dash: [] } : null)).filter(Boolean);
    outer.forEach((point) => drawOuterNetwork(context, point, point.id === hoveredId));
    const masks = [];
    drawCentralNetwork(context, center, center.id === hoveredId, masks);
    for (const point of [...outer, center]) {
      masks.push(drawTerminalBadge(context, point, point === center, point.id === hoveredId));
    }

    context.save();
    context.textBaseline = "middle";
    const budget = `${center.rankLabel || "综合热度"} · ${points.length} / ${center.totalCount} 个主题`;
    context.font = canvasFont(11, 400, "mono");
    context.textAlign = "left";
    context.fillStyle = "#91a9c2";
    context.fillText(budget, 14, height - 15);
    masks.push({ left: 10, top: height - 24, width: 8 + context.measureText(budget).width, height: 18 });
    if (width >= 500) {
      context.textAlign = "right";
      const hint = center.graphMode ?
        (width >= 590 ? "← → 选点    Enter 换中心    Shift + Enter 看连线" : "← → 选点    Enter 换中心")
        : "← → 切换主题    Enter 查看详情";
      context.fillText(hint, width - 14, height - 15);
      const span = 8 + context.measureText(hint).width;
      masks.push({ left: width - span - 10, top: height - 24, width: span, height: 18 });
    }
    context.restore();
    lights?.show(width, height, points, routes, hoveredId, masks);
  }

  function drawSparkline(canvas, values, state) {
    if (!canvas || typeof canvas.getContext !== "function" || !Array.isArray(values)) return;
    const width = Math.max(220, Math.round(canvas.clientWidth || 280));
    const height = Math.max(68, Math.round(canvas.clientHeight || 74));
    const context = canvas.getContext("2d");
    if (!context) return;
    resizeCanvasBackingStore(
      canvas,
      context,
      width,
      height,
      Number(globalThis.devicePixelRatio) || 1,
    );
    context.clearRect(0, 0, width, height);
    if (!values.length) return;
    const floor = height - 12, maximum = Math.max(1, ...values);
    const x = (i) => 5 + (width - 10) * i / Math.max(1, values.length - 1);
    const y = (v) => floor - (height - 24) * v / maximum;
    const palette = matrixColor(state);
    const line = globalThis.AIStackKeywords?.trace?.(values, x, y, floor);
    // Old snapshots can load without the keyword explorer.
    const fallback = values.map((value, i) => `${i ? "L" : "M"}${x(i)},${y(value)}`).join("");
    const outline = new Path2D(line?.stroke || fallback);
    const ink = context.createLinearGradient(0, floor, 0, 12);
    ink.addColorStop(0, palette.glow);
    ink.addColorStop(.24, palette.solid);
    ink.addColorStop(.8, palette.solid);
    ink.addColorStop(1, "#e5fcff");
    context.save();
    if (line?.area) {
      const wash = context.createLinearGradient(0, 12, 0, floor);
      wash.addColorStop(0, palette.glow);
      wash.addColorStop(1, "transparent");
      context.fillStyle = wash;
      context.fill(new Path2D(line.area));
    }
    context.lineCap = "round";
    context.lineJoin = "round";
    context.strokeStyle = ink;
    context.shadowColor = palette.solid;
    context.shadowBlur = 6;
    context.lineWidth = 1.45;
    context.stroke(outline);
    values.forEach((value, index) => {
      context.fillStyle = value === maximum ? "#e5fcff" : palette.solid;
      context.beginPath();
      context.arc(x(index), y(value), value === maximum ? 2.4 : 1.6, 0, Math.PI * 2);
      context.fill();
    });
    context.restore();
  }

  function buildGraphUrl(id, basePath = "/", returnTo = "", windowName = "") {
    if (typeof id !== "string" || !TOPIC_ID.test(id)) return "#";
    const normalizedBase = typeof basePath === "string" && basePath.startsWith("/")
      ? `${basePath.replace(/\/+$/u, "")}/`
      : "/";
    const path = `${normalizedBase === "//" ? "/" : normalizedBase}${GRAPH_ROUTE.slice(1)}`.replace(/\/+/gu, "/");
    const params = new URLSearchParams({ mode: "focus", node: id });
    const safeReturn = safeInternalUrl(returnTo);
    if (WINDOWS.includes(windowName)) params.set("window", windowName);
    if (returnTo && safeReturn !== "#") params.set("return_to", safeReturn);
    return `${path}?${params.toString()}`;
  }

  function toggleWatchlistTopic(store, topic) {
    if (!store || typeof store.load !== "function" || typeof store.save !== "function") {
      throw new TypeError("watchlist store is required");
    }
    const normalized = normalizeStateText(topic, 200);
    if (!normalized) throw new TypeError("topic is required");
    const current = store.load();
    const match = normalizeCompare(normalized);
    const tags = current.rules.tags.filter((tag) => normalizeCompare(tag) !== match);
    const active = tags.length === current.rules.tags.length;
    if (active) tags.push(normalized);
    const saved = store.save({
      ...current,
      rules: { ...current.rules, tags },
    });
    return Object.freeze({ active, watchlist: saved });
  }

  function appendText(document, parent, tagName, className, value) {
    const element = document.createElement(tagName);
    if (className) element.className = className;
    element.textContent = value === undefined || value === null ? "" : String(value);
    parent.append(element);
    return element;
  }

  function formatNumber(value) {
    return new Intl.NumberFormat("zh-CN").format(Number(value) || 0);
  }

  let timestampFormatter, dateFormatter;
  function formatTimestamp(value) {
    try {
      timestampFormatter ||= new Intl.DateTimeFormat("zh-CN", {
        timeZone: "Asia/Shanghai",
        year: "numeric",
        month: "2-digit",
        day: "2-digit",
        hour: "2-digit",
        minute: "2-digit",
        hour12: false,
      });
      return timestampFormatter.format(new Date(value));
    } catch (error) {
      return value;
    }
  }

  function formatDate(value) {
    try {
      dateFormatter ||= new Intl.DateTimeFormat("zh-CN", {
        timeZone: "Asia/Shanghai",
        year: "numeric",
        month: "2-digit",
        day: "2-digit",
      });
      return dateFormatter.format(new Date(value));
    } catch (error) {
      return value.slice(0, 10);
    }
  }

  function resolveAssetUrl(indexUrl, path, windowObject) {
    safeAssetPath(path);
    const base = new URL(indexUrl, windowObject.location.href);
    const resolved = new URL(path, base);
    if (resolved.origin !== base.origin || !resolved.pathname.startsWith(base.pathname.replace(/\/[^/]*$/u, "/"))) {
      fail("asset origin");
    }
    return resolved.href;
  }

  async function sha256Hex(bytes, windowObject) {
    if (!windowObject.crypto?.subtle) throw new TrendDataError("趋势数据完整性检查不可用。");
    const digest = await windowObject.crypto.subtle.digest("SHA-256", bytes);
    return Array.from(new Uint8Array(digest), (byte) => byte.toString(16).padStart(2, "0")).join("");
  }

  async function fetchJson(url, options, windowObject) {
    const response = await windowObject.fetch(url, {
      signal: options.signal,
      cache: options.cache || "force-cache",
      credentials: "same-origin",
    });
    if (!response.ok) throw new TrendDataError(`趋势数据请求失败（${response.status}）。`);
    const declared = Number(response.headers.get("content-length"));
    if (Number.isFinite(declared) && declared > options.maximumBytes) {
      throw new TrendDataError("趋势数据超过安全体积限制。");
    }
    const bytes = await response.arrayBuffer();
    if (bytes.byteLength > options.maximumBytes) throw new TrendDataError("趋势数据超过安全体积限制。");
    if (options.expectedBytes && bytes.byteLength !== options.expectedBytes) {
      throw new TrendDataError("趋势数据体积校验失败。");
    }
    if (options.expectedSha256) {
      const actual = await sha256Hex(bytes, windowObject);
      if (actual !== options.expectedSha256) throw new TrendDataError("趋势数据摘要校验失败。");
    }
    let value;
    try {
      value = JSON.parse(new TextDecoder("utf-8", { fatal: true }).decode(bytes));
    } catch (error) {
      throw new TrendDataError("趋势数据格式无效。");
    }
    return value;
  }

  // Hugo defines AI_STACK_GRAPH_ONLY for /scenarios/. Drop page-specific
  // UI at build time while keeping the same data and matrix code.
  const createTrendSelect = typeof AI_STACK_HOME_ONLY === "undefined" && typeof AI_STACK_GRAPH_ONLY === "undefined" && function createTrendSelect(document, select, windowObject = globalThis) {
    const host = select?.closest?.("[data-trend-select]");
    if (!host || host.dataset.enhanced === "true" || !document.body) return null;

    const listId = `${select.id}-listbox`;
    const triggerId = `${select.id}-trigger`;
    const label = document.querySelector(`label[for="${select.id}"]`);
    const previousTabIndex = select.getAttribute("tabindex");
    const previousHidden = select.hidden;
    const trigger = document.createElement("button");
    const value = document.createElement("span");
    const list = document.createElement("div");
    let activeIndex = Math.max(0, select.selectedIndex);
    let typeahead = "";
    let typeaheadTimer = 0;
    let positionFrame = 0;
    let positionScheduled = false;
    let destroyed = false;

    trigger.id = triggerId;
    trigger.type = "button";
    trigger.className = "trend-select__trigger";
    trigger.setAttribute("role", "combobox");
    trigger.setAttribute("aria-haspopup", "listbox");
    trigger.setAttribute("aria-expanded", "false");
    trigger.setAttribute("aria-controls", listId);
    trigger.setAttribute("aria-autocomplete", "none");
    trigger.setAttribute("aria-labelledby", label?.id ? `${label.id} ${triggerId}` : triggerId);

    value.className = "trend-select__value";
    trigger.append(value);

    list.id = listId;
    list.className = "trend-select__list";
    list.setAttribute("role", "listbox");
    list.setAttribute("aria-labelledby", label?.id || triggerId);
    list.hidden = true;

    host.append(trigger);
    document.body.append(list);
    select.tabIndex = -1;
    select.setAttribute("aria-hidden", "true");
    select.hidden = true;
    host.dataset.enhanced = "true";
    host.dataset.open = "false";

    function optionParts(option) {
      const text = String(option?.textContent || "").trim();
      const match = text.match(/^(.*?)(?:\s+·\s+(.+))$/u);
      return match ? { label: match[1], meta: match[2] } : { label: text, meta: "" };
    }

    function optionNodes() {
      return Array.from(list.querySelectorAll('[role="option"]'));
    }

    function syncSelection() {
      const options = Array.from(select.options || []);
      const selectedIndex = Math.max(0, options.findIndex((option) => option.value === select.value));
      activeIndex = Math.min(Math.max(0, activeIndex), Math.max(0, options.length - 1));
      optionNodes().forEach((node, index) => {
        node.setAttribute("aria-selected", String(index === selectedIndex));
        node.dataset.active = String(index === activeIndex);
      });
      value.textContent = optionParts(options[selectedIndex] || options[0]).label || "请选择";
    }

    function setActive(index, scroll = true) {
      const nodes = optionNodes();
      if (!nodes.length) return;
      activeIndex = Math.max(0, Math.min(nodes.length - 1, index));
      nodes.forEach((node, position) => {
        node.dataset.active = String(position === activeIndex);
      });
      trigger.setAttribute("aria-activedescendant", nodes[activeIndex].id);
      if (scroll) nodes[activeIndex].scrollIntoView?.({ block: "nearest" });
    }

    function refresh() {
      if (destroyed) return;
      trigger.disabled = Boolean(select.disabled);
      if (trigger.disabled && !list.hidden) close(false);
      const options = Array.from(select.options || []);
      list.replaceChildren();
      options.forEach((option, index) => {
        const item = document.createElement("button");
        const copy = optionParts(option);
        const itemLabel = document.createElement("span");
        item.id = `${listId}-option-${index}`;
        item.type = "button";
        item.setAttribute("role", "option");
        item.tabIndex = -1;
        item.dataset.value = option.value;
        itemLabel.className = "trend-select__option-label";
        itemLabel.textContent = copy.label;
        item.append(itemLabel);
        if (copy.meta) {
          const meta = document.createElement("span");
          meta.className = "trend-select__option-meta";
          meta.textContent = copy.meta;
          item.append(meta);
        }
        list.append(item);
      });
      activeIndex = Math.max(0, select.selectedIndex);
      syncSelection();
      if (!list.hidden) schedulePosition();
    }

    function positionList() {
      if (list.hidden) return;
      const rect = trigger.getBoundingClientRect();
      const viewportWidth = Math.max(320, windowObject.innerWidth || document.documentElement.clientWidth || 0);
      const viewportHeight = Math.max(320, windowObject.innerHeight || document.documentElement.clientHeight || 0);
      const width = Math.max(180, Math.min(rect.width, viewportWidth - 16));
      const left = Math.max(8, Math.min(viewportWidth - width - 8, rect.left));
      list.style.width = `${Math.round(width)}px`;
      list.style.left = `${Math.round(left)}px`;
      const menuHeight = Math.min(286, list.scrollHeight || 0);
      const below = viewportHeight - rect.bottom - 8;
      const above = rect.top - 8;
      const openAbove = below < Math.min(menuHeight, 220) && above > below;
      const top = openAbove
        ? Math.max(8, rect.top - menuHeight - 6)
        : Math.min(viewportHeight - menuHeight - 8, rect.bottom + 6);
      list.style.top = `${Math.max(8, Math.round(top))}px`;
      list.dataset.placement = openAbove ? "top" : "bottom";
    }

    function close(focus = false) {
      if (destroyed || list.hidden) return;
      list.hidden = true;
      host.dataset.open = "false";
      trigger.setAttribute("aria-expanded", "false");
      trigger.removeAttribute("aria-activedescendant");
      typeahead = "";
      if (focus) trigger.focus();
    }

    function cancelScheduledPosition() {
      if (!positionScheduled) return;
      windowObject.clearTimeout(positionFrame);
      positionFrame = 0;
      positionScheduled = false;
    }

    function schedulePosition() {
      if (destroyed || list.hidden || positionScheduled) return;
      positionScheduled = true;
      const update = () => {
        positionScheduled = false;
        positionFrame = 0;
        if (!destroyed && !list.hidden) positionList();
      };
      positionFrame = windowObject.setTimeout(update, 16);
    }

    function open() {
      if (destroyed || !list.hidden) return;
      refresh();
      list.hidden = false;
      host.dataset.open = "true";
      trigger.setAttribute("aria-expanded", "true");
      activeIndex = Math.max(0, select.selectedIndex);
      setActive(activeIndex, false);
      positionList();
      optionNodes()[activeIndex]?.scrollIntoView?.({ block: "nearest" });
    }

    function choose(index) {
      const options = Array.from(select.options || []);
      const option = options[index];
      if (!option) return;
      const changed = select.value !== option.value;
      select.value = option.value;
      activeIndex = index;
      syncSelection();
      close(true);
      if (changed) {
        const EventConstructor = windowObject.Event || globalThis.Event;
        select.dispatchEvent(new EventConstructor("change", { bubbles: true }));
      }
    }

    function move(delta) {
      const length = select.options?.length || 0;
      if (!length) return;
      if (list.hidden) open();
      setActive((activeIndex + delta + length) % length);
    }

    function onTriggerClick() {
      if (list.hidden) open();
      else close(false);
    }

    function onTriggerKeydown(event) {
      if (event.key === "ArrowDown" || event.key === "ArrowUp") {
        event.preventDefault();
        move(event.key === "ArrowDown" ? 1 : -1);
        return;
      }
      if (event.key === "Home" || event.key === "End") {
        event.preventDefault();
        if (list.hidden) open();
        setActive(event.key === "Home" ? 0 : Math.max(0, select.options.length - 1));
        return;
      }
      if (event.key === "Enter" || event.key === " ") {
        event.preventDefault();
        if (list.hidden) open();
        else choose(activeIndex);
        return;
      }
      if (event.key === "Escape") {
        if (!list.hidden) {
          event.preventDefault();
          event.stopPropagation();
          close(true);
        }
        return;
      }
      if (event.key === "Tab") {
        close(false);
        return;
      }
      if (event.key.length !== 1 || event.ctrlKey || event.metaKey || event.altKey) return;
      typeahead += event.key.toLocaleLowerCase("zh-CN");
      windowObject.clearTimeout(typeaheadTimer);
      typeaheadTimer = windowObject.setTimeout(() => { typeahead = ""; }, 560);
      const options = Array.from(select.options || []);
      const index = options.findIndex((option) => (
        optionParts(option).label.toLocaleLowerCase("zh-CN").startsWith(typeahead)
      ));
      if (index >= 0) {
        event.preventDefault();
        if (list.hidden) open();
        setActive(index);
      }
    }

    function onListClick(event) {
      const option = event.target.closest?.('[role="option"]');
      if (!option || !list.contains(option)) return;
      choose(optionNodes().indexOf(option));
    }

    function onListPointerDown(event) {
      if (event.pointerType === "mouse") event.preventDefault();
    }

    function onPointerDown(event) {
      if (host.contains(event.target) || list.contains(event.target)) return;
      close(false);
    }

    function onLabelClick(event) {
      event.preventDefault();
      trigger.focus();
    }

    function onViewportChange(event) {
      if (event?.type === "scroll" && list.contains(event.target)) return;
      schedulePosition();
    }

    trigger.addEventListener("click", onTriggerClick);
    trigger.addEventListener("keydown", onTriggerKeydown);
    list.addEventListener("click", onListClick);
    list.addEventListener("pointerdown", onListPointerDown);
    select.addEventListener("change", syncSelection);
    label?.addEventListener("click", onLabelClick);
    document.addEventListener("pointerdown", onPointerDown);
    windowObject.addEventListener?.("resize", onViewportChange);
    windowObject.addEventListener?.("scroll", onViewportChange, true);
    refresh();

    return Object.freeze({
      close,
      refresh,
      trigger,
      destroy() {
        if (destroyed) return;
        destroyed = true;
        windowObject.clearTimeout(typeaheadTimer);
        cancelScheduledPosition();
        trigger.removeEventListener("click", onTriggerClick);
        trigger.removeEventListener("keydown", onTriggerKeydown);
        list.removeEventListener("click", onListClick);
        list.removeEventListener("pointerdown", onListPointerDown);
        select.removeEventListener("change", syncSelection);
        label?.removeEventListener("click", onLabelClick);
        document.removeEventListener("pointerdown", onPointerDown);
        windowObject.removeEventListener?.("resize", onViewportChange);
        windowObject.removeEventListener?.("scroll", onViewportChange, true);
        list.remove();
        trigger.remove();
        host.removeAttribute("data-enhanced");
        host.removeAttribute("data-open");
        select.removeAttribute("aria-hidden");
        select.hidden = previousHidden;
        if (previousTabIndex === null) select.removeAttribute("tabindex");
        else select.setAttribute("tabindex", previousTabIndex);
      },
    });
  };

  class LruCache {
    constructor(limit = 8) {
      this.limit = limit;
      this.values = new Map();
    }

    get(key) {
      if (!this.values.has(key)) return undefined;
      const value = this.values.get(key);
      this.values.delete(key);
      this.values.set(key, value);
      return value;
    }

    set(key, value) {
      if (this.values.has(key)) this.values.delete(key);
      this.values.set(key, value);
      while (this.values.size > this.limit) this.values.delete(this.values.keys().next().value);
    }
  }

  // Home, trends and the graph must resolve every shard from the same snapshot.
  function createTrendSource(indexUrl, windowObject = globalThis) {
    async function manifest(signal) {
      return validateIndex(await fetchJson(indexUrl, {
        maximumBytes: MAX_INDEX_BYTES, cache: "no-cache", signal,
      }, windowObject));
    }

    async function read(ref, maximumBytes, signal) {
      return fetchJson(resolveAssetUrl(indexUrl, ref.path, windowObject), {
        maximumBytes, expectedSha256: ref.sha256, expectedBytes: ref.bytes, signal,
      }, windowObject);
    }

    async function loadWindow(index, name, signal) {
      if (!WINDOWS.includes(name)) fail("window");
      return validateWindow(await read(index.windows[name], MAX_WINDOW_BYTES, signal), name, index);
    }

    async function loadTopic(index, id, signal) {
      if (!TOPIC_ID.test(id) || !index.topics[id]) fail("topic");
      return validateTopic(await read(index.topics[id], MAX_TOPIC_BYTES, signal), id, index);
    }

    const histories = new WeakMap();
    function history(index) {
      if (histories.has(index)) return histories.get(index);
      const pending = Promise.all(index.history.map(async (ref) => {
        const raw = await read(ref, MAX_WINDOW_BYTES, windowObject.AbortSignal.timeout(WINDOW_REQUEST_TIMEOUT_MS));
        assertExactFields(raw, ["schema_version", "as_of", "rows"], "history");
        if (raw.schema_version !== "stack_keyword_history_v1" || !Array.isArray(raw.rows)) fail("history data");
        timestamp(raw.as_of, "history cutoff");
        if (index.refresh_as_of && raw.as_of !== index.refresh_as_of) fail("history refresh cutoff");
        for (const row of raw.rows) {
          assertExactFields(row, ["at", "title", "url", "source", "terms", "kind"], "history row");
          if (!["title", "excerpt", "abstract", "analysis", "rewrite", "article"].includes(row.kind)) fail("evidence kind");
          timestamp(row.at, "history date");
          canonicalText(row.title, "history title", 300);
          canonicalText(row.source, "history source", 160);
          if (safeInternalUrl(row.url) === "#" || !Array.isArray(row.terms) || row.terms.length > 20) fail("history row");
          row.terms.forEach((word) => canonicalText(word, "term", 200));
        }
        return raw;
      })).catch((error) => { histories.delete(index); throw error; });
      histories.set(index, pending);
      return pending;
    }

    return Object.freeze({ manifest, loadWindow, loadTopic, history });
  }

  function keywordPanel(root, windowObject, source, options) {
    const panel = root.querySelector("[data-keyword-panel]");
    if (!panel || !windowObject.AIStackKeywords) return null;
    return windowObject.AIStackKeywords.mount(panel, {
      ...options, history: source.history, formatSourceName,
      href(path, words) {
        const target = withBasePath(path, root.dataset.basePath || "/");
        const { pathname, search } = windowObject.location;
        const back = buildTrendReturnUrl(pathname, { ...parseState(search), words });
        return appendReturnContext(target, back);
      },
    });
  }

  const initializeKeywordHome = typeof AI_STACK_GRAPH_ONLY === "undefined" && async function initializeKeywordHome(document, windowObject = globalThis) {
    const root = document.getElementById("home-dashboard");
    if (!root) return;
    const state = parseState(windowObject.location.search);
    const update = () => windowObject.history.replaceState({}, "", serializeState(state));
    const source = createTrendSource(root.dataset.indexUrl, windowObject);
    const panel = keywordPanel(root, windowObject, source, {
      onWords(words) { state.words = words; update(); },
    });
    if (!panel) return;
    let index;
    const controls = root.querySelectorAll("[data-word-window]");
    async function load(name) {
      controls.forEach((button) => {
        button.disabled = true;
        button.setAttribute("aria-pressed", String(button.dataset.wordWindow === name));
      });
      panel.clear();
      try {
        index ||= await source.manifest();
        const data = await source.loadWindow(index, name, windowObject.AbortSignal.timeout(WINDOW_REQUEST_TIMEOUT_MS));
        state.window = name;
        panel.show(index, data, state.words);
      } catch {
        panel.error();
      } finally {
        controls.forEach((button) => { button.disabled = false; });
      }
    }
    controls.forEach((button) => button.addEventListener("click", async () => {
      await load(button.dataset.wordWindow);
      update();
    }));
    await load(state.window);
  };


  // A sparse day can be shown without granting ranks to one-off subjects.
  // Keep events without tags. Verify totals before any scope or query filter.
  // The graph ranks technical topics and brands separately. Use the whole
  // scope before search or status filters, so a failed search stays empty.
  function isSparseDay(data, ranked = data?.trends) {
    return data?.window === "24h" && Number.isInteger(data.basis?.current.total) && !ranked.length;
  }

  function dayEvents(data, rows, state = {}, kinds = new Map(), ranked) {
    if (!isSparseDay(data, ranked) || !rows?.length) return null;
    const { start, end } = windowRange(data);
    const events = rows.filter(row => {
      const at = Date.parse(row.at);
      return at >= start && at <= end;
    });
    if (!events.length || events.length !== data.basis.current.total ||
        new Set(events.map(row => row.url)).size !== events.length) return null;
    const term = normalizeCompare(state.query);
    const brands = t => ["机构", "品牌"].includes(kinds.get(t));
    return events.filter(row => (!term || [row.title, ...row.terms].some(t => normalizeCompare(t).includes(term))) &&
      (!state.source || row.source === state.source) && (!state.scenario || row.terms.includes(state.scenario)) &&
      (!state.brands || row.terms.some(brands))).sort((a, b) => Date.parse(b.at) - Date.parse(a.at));
  }

  function eventOrbit(root, win) {
    const panel = root.querySelector("[data-event-orbit]");
    if (!panel) return null;
    const dial = panel.querySelector(".orbit-dial"), preview = panel.querySelector(".orbit-preview");
    const pins = panel.querySelector(".orbit-times"), list = panel.querySelector("ol");
    const more = panel.querySelector("[data-orbit-more]");
    const summary = panel.querySelector(".orbit-summary");
    summary.querySelector("button").addEventListener("click", () => {
      const week = root.querySelector('[data-graph-window="7d"], [data-trend-window="7d"]');
      week?.focus();
      week?.click();
    });
    const light = win.AIStackMatrixLight?.(dial.querySelector("canvas"));
    const base = root.dataset.basePath || "/";
    let active, buckets, entries, model, last, shown = 0, painted = 0;
    const hour = row => formatTimestamp(row.at).slice(-5);
    const stamp = row => formatTimestamp(row.at).slice(5);
    const kind = row => win.AIStackKeywords.evidenceKind(row.kind);
    const link = row => withBasePath(row.url, base);
    const metadata = row => [stamp(row), formatSourceName(row.source), kind(row)].join(" · ");
    function paint(changed = false) {
      if (panel.hidden || !active) return;
      const w = dial.clientWidth;
      if (!w || (!changed && w === painted)) return;
      painted = w;
      const points = [...buckets.values()].map(({ id, x, y, rows }) => ({
        x: x * w, y: y * w, id, heat: { rgb: "50,220,206", glow: .24 },
        radius: 4, cellRadiusX: w * .086, cellRadiusY: w * .063,
        isCenter: rows.includes(active),
      }));
      light?.show(w, w, points, [], points.find(p => p.isCenter)?.id, []);
    }

    function choose(row) {
      if (active === row) return;
      active = row;
      for (const bucket of buckets.values()) {
        bucket.pin.setAttribute("aria-pressed", String(bucket.rows.includes(row)));
      }
      for (const anchor of list.querySelectorAll("a")) {
        if (anchor.getAttribute("href") === link(row)) anchor.setAttribute("aria-current", "true");
        else anchor.removeAttribute("aria-current");
      }
      preview.href = link(row);
      preview.querySelector("small").textContent = metadata(row);
      preview.querySelector("strong").textContent = row.title;
      const lead = model.leads?.get(row);
      const detail = lead?.type === "writer" ? "模型导读 · " + lead.text : lead?.text || row.terms.join(" · ");
      preview.querySelector("span").textContent = (detail ? detail + "　" : "") + "查看文章 ↗";
      paint(true);
    }

    function append() {
      for (const row of entries.slice(shown, shown + 12)) {
        const li = list.ownerDocument.createElement("li");
        const a = list.ownerDocument.createElement("a");
        a.href = link(row);
        if (row === active) a.setAttribute("aria-current", "true");
        a.title = row.title;
        appendText(list.ownerDocument, a, "small", "", metadata(row));
        appendText(list.ownerDocument, a, "span", "", row.title);
        for (const event of ["focus", "pointerenter"]) a.addEventListener(event, () => choose(row));
        li.append(a);
        list.append(li);
        shown++;
      }
      more.hidden = shown >= entries.length;
    }
    more.addEventListener("click", () => {
      const first = shown;
      append();
      list.children[first]?.firstElementChild.focus();
    });
    const observer = new win.ResizeObserver(() => paint());
    observer.observe(dial);
    function clear() {
      if (panel.hidden) return;
      light?.clear();
      panel.hidden = true;
      summary.hidden = true;
      panel.classList.remove("is-count-only");
      pins.replaceChildren();
      list.replaceChildren();
      preview.removeAttribute("href");
      for (const text of preview.children) text.textContent = "";
      painted = 0;
      active = entries = last = buckets = model = null;
    }
    function show(next, rows, data = next.windowData, ranked) {
      // The verified window has both counts. Never infer a time, title or
      // article URL until the entire event history agrees with those counts.
      // An empty *filtered* array is a search result, not a zero-event day.
      if (isSparseDay(data, ranked) && rows == null) {
        const { current, previous } = data.basis;
        const notice = current.total
          ? "本期事件明细尚未就绪，先显示两个时段的收录数。"
          : "这个时段没有新收录，可以拉长时间范围查看近期文章。";
        if (last !== data || entries) {
          clear();
          last = data;
          panel.hidden = summary.hidden = false;
          panel.classList.add("is-count-only");
          panel.querySelector(".orbit-total strong").textContent = String(current.total);
          summary.querySelector("strong").textContent = previous.total + " → " + current.total;
          summary.querySelector("p").textContent = notice;
          const { start, end } = windowRange(data);
          panel.querySelector(".orbit-foot").textContent =
            "北京时间 " + formatTimestamp(start) + " — " + formatTimestamp(end) + "，按去重事件计数。";
        }
        return notice;
      }
      if (!rows?.length) return clear();
      if (last === next.windowData && rows.length === entries?.length && rows.every((r, i) => r === entries[i])) return;
      clear();
      last = next.windowData;
      model = next;
      entries = rows;
      panel.hidden = false;
      shown = 0;
      buckets = new Map();
      for (const row of rows) {
        const slot = Math.floor(Number(hour(row).slice(0, 2)) / 2);
        if (!buckets.has(slot)) {
          const a = (slot + .5) * Math.PI / 6;
          buckets.set(slot, { id: "time-" + slot, rows: [], x: .5 + .366 * Math.sin(a), y: .5 - .366 * Math.cos(a) });
        }
        buckets.get(slot).rows.push(row);
      }
      for (const b of buckets.values()) {
        const pin = pins.ownerDocument.createElement("button");
        b.pin = pin;
        pin.type = "button";
        pin.style.left = b.x * 100 + "%";
        pin.style.top = b.y * 100 + "%";
        pin.textContent = b.rows.length === 1 ? hour(b.rows[0]) : b.rows.length + " 条";
        const label = b.rows.length > 1 ? "依次查看该时段的 " + b.rows.length + " 条事件，从 " + stamp(b.rows[0]) + " 开始"
          : "查看 " + stamp(b.rows[0]) + " " + b.rows[0].title;
        pin.setAttribute("aria-label", label);
        pin.title = label;
        pin.addEventListener("click", () => choose(b.rows[(b.rows.indexOf(active) + 1) % b.rows.length]));
        pins.append(pin);
      }
      panel.querySelector(".orbit-total strong").textContent = String(rows.length);
      const count = last.basis.current.total;
      const kept = rows.length === count ? "" : "匹配 " + rows.length + " 条。";
      panel.querySelector(".orbit-foot").textContent = "本期 " + count + " 条去重事件。" + kept +
        "每个光点对应两小时内的事件，点按可切换文章。单个主题满 " + last.minimum_unique_events + " 条独立证据才参与排名。";
      append();
      choose(rows.find(row => row.kind !== "title") || rows[0]);
    }
    return { show, clear, destroy() { clear(); observer.disconnect(); } };
  }

  function renderTrendMatrix(elements, model, lights, ranking) {
    ranking = matrixSubjects(ranking, model.wordPanel?.kinds, model.state);
    const center = ranking?.center;
    model.wordPanel?.show(ranking && model.windowData, ranking, model);
    if (!center || elements.matrixPanel.hidden) {
      model.points = [];
      lights?.clear();
      return;
    }
    const rect = elements.matrix.getBoundingClientRect();
    model.points = layoutMatrix(
      ranking.matrix || ranking.trends,
      rect.width || 900,
      rect.height || 620,
      center.id,
      ranking.ranks,
      model.overlaps,
      ranking.preferred,
      model.details,
    ).map((point) => ({
      ...point,
      kind: model.wordPanel?.kinds.get(point.topic),
      rankLabel: ranking.matrix && !point.isCenter ? "技术关联" : ranking.label,
      graphMode: Boolean(ranking.matrix),
      isPair: ranking.pair?.target.id === point.id,
      showShared: Boolean(ranking.matrix) && !point.isCenter,
      hasPrevious: model.windowData.basis?.previous.total !== 0,
      trace: model.traces?.get(point.id),
      related: model.related?.get(point.id),
    }));
    drawMatrix(elements.matrix, model.points, center.id, model.hoveredId, lights);
  }

  // The paths and badges are stationary while particles travel. Keep one
  // short polyline per visible edge until the next layout, including resizes.
  const edgeSegments = new WeakMap();
  function hitTestConnection(points, x, y, reach = 9) {
    const center = points.find((p) => p.isCenter);
    if (!center) return null;
    if (!edgeSegments.has(points)) {
      const segments = [];
      points.filter((p) => p !== center).forEach((point, i) => {
        const route = topologyRoute(center, point, i);
        if (!route) return;
        const { start: a, firstControl: b, secondControl: c, end: d } = route;
        let from = a;
        for (let step = 1; step <= 20; step++) {
          const t = step / 20, s = 1 - t;
          const at = (key) => s ** 3 * a[key] + 3 * s * s * t * b[key] + 3 * s * t * t * c[key] + t ** 3 * d[key];
          const to = { x: at("x"), y: at("y") };
          segments.push({ point, from, dx: to.x - from.x, dy: to.y - from.y });
          from = to;
        }
      });
      edgeSegments.set(points, segments);
    }
    let nearest = null, best = reach ** 2;
    for (const { point, from, dx, dy } of edgeSegments.get(points)) {
      const px = x - from.x, py = y - from.y;
      const t = Math.min(1, Math.max(0, (px * dx + py * dy) / (dx * dx + dy * dy || 1)));
      const distance = (px - t * dx) ** 2 + (py - t * dy) ** 2;
      if (distance < best) {
        best = distance;
        nearest = point;
      }
    }
    return nearest;
  }

  function bindMatrixInteractions({ document, elements, listen, model, lights, isReady, onSelect, onLink }) {
    listen(elements.matrix, "click", (event) => {
      if (!isReady()) return;
      const rect = elements.matrix.getBoundingClientRect();
      const point = hitTestMatrix(model.points, event.clientX - rect.left, event.clientY - rect.top);
      if (point) onSelect(point.id);
      else if (onLink) {
        const link = hitTestConnection(model.points, event.clientX - rect.left, event.clientY - rect.top,
          event.pointerType === "touch" ? 16 : 9);
        if (link) onLink(link.id);
      }
    });
    function highlightPoint(point, x, y) {
      const id = point?.id || "";
      const showTip = Boolean(id && Number.isFinite(x));
      if (id !== model.hoveredId) {
        model.hoveredId = id;
        for (const row of elements.list.querySelectorAll("[data-topic-id]")) {
          row.classList.toggle("is-linked", row.dataset.topicId === id);
        }
        if (model.points.length) drawMatrix(elements.matrix, model.points, model.state.topic, id, lights);
        renderMatrixTooltip(document, elements.matrixTooltip, showTip ? point : null);
      } else if (showTip === elements.matrixTooltip.hidden) {
        renderMatrixTooltip(document, elements.matrixTooltip, showTip ? point : null);
      }
      if (showTip) positionMatrixTooltip(elements.matrixTooltip, elements.matrixPanel, x, y);
    }

    function clearHighlight() {
      model.keyboardId = "";
      highlightPoint(null);
    }

    function previewCard(event) {
      if (event.pointerType === "touch" || !model.points.length) return;
      const button = event.target.closest?.("[data-topic-id]");
      if (button && button.contains(event.relatedTarget)) return;
      const id = button?.dataset.topicId;
      highlightPoint(model.points.find((point) => point.id === id));
    }

    listen(elements.list, "pointerover", previewCard);
    listen(elements.list, "pointerleave", clearHighlight);
    listen(elements.list, "focusin", previewCard);
    listen(elements.list, "focusout", clearHighlight);

    listen(elements.matrix, "keydown", (event) => {
      if (!isReady() || !model.points.length) return;
      const current = Math.max(0, model.points.findIndex((point) => point.id === model.keyboardId));
      const count = model.points.length;
      const keys = { ArrowLeft: (current + count - 1) % count, ArrowRight: (current + 1) % count,
        Home: 0, End: count - 1 };
      if (Object.hasOwn(keys, event.key)) {
        event.preventDefault();
        const point = model.points[keys[event.key]];
        const rect = elements.matrix.getBoundingClientRect();
        model.keyboardId = point.id;
        highlightPoint(point, rect.left + point.x, rect.top + point.y);
      } else if (event.key === "Escape") {
        clearHighlight();
      } else if (event.key === "Enter" || event.key === " ") {
        event.preventDefault();
        const point = model.points[current];
        if (onLink && event.shiftKey && point.shared) onLink(point.id);
        else onSelect(point.id);
      }
    });
    listen(elements.matrix, "mousemove", (event) => {
      if (!isReady()) return;
      const rect = elements.matrix.getBoundingClientRect();
      const x = event.clientX - rect.left, y = event.clientY - rect.top;
      const point = hitTestMatrix(model.points, x, y) || (onLink && hitTestConnection(model.points, x, y));
      model.keyboardId = "";
      elements.matrix.style.cursor = point ? "pointer" : "default";
      highlightPoint(point, event.clientX, event.clientY);
    });
    listen(elements.matrix, "mouseleave", () => { if (!model.keyboardId) clearHighlight(); });
    listen(elements.matrix, "blur", clearHighlight);
  }

  const initializeTrendsPage = typeof AI_STACK_HOME_ONLY === "undefined" && typeof AI_STACK_GRAPH_ONLY === "undefined" && function initializeTrendsPage(document, windowObject = globalThis) {
    const root = document.getElementById("trend-workbench");
    if (!root || root.dataset.trendsReady === "true") return null;
    root.dataset.trendsReady = "true";
    const elements = {
      query: document.getElementById("trend-query"),
      filterToggle: document.getElementById("trend-mobile-filter-toggle"),
      filterBody: document.getElementById("trend-filter-body"),
      signal: document.getElementById("trend-signal"),
      source: document.getElementById("trend-source"),
      scenario: document.getElementById("trend-scenario"),
      clear: document.getElementById("trend-clear"),
      filterSummary: document.getElementById("trend-filter-summary"),
      status: document.getElementById("trend-status"),
      dataState: document.getElementById("trend-data-state"),
      dataAsOf: document.getElementById("trend-data-as-of"),
      refreshed: document.getElementById("trend-refresh-as-of"),
      disclaimer: document.getElementById("trend-disclaimer"),
      statArticles: document.getElementById("trend-stat-articles"),
      statTopics: document.getElementById("trend-stat-topics"),
      statSources: document.getElementById("trend-stat-sources"),
      statWindow: document.getElementById("trend-stat-window"),
      resultCount: document.getElementById("trend-result-count"),
      sampleNotice: document.getElementById("trend-sample-notice"),
      matrixPanel: document.getElementById("trend-matrix-panel"),
      matrix: document.getElementById("trend-matrix"),
      matrixTooltip: document.getElementById("trend-matrix-tooltip"),
      list: document.getElementById("trend-list"),
      empty: document.getElementById("trend-empty"),
      detail: document.getElementById("trend-detail"),
    };
    if (Object.values(elements).some((element) => !element)) return null;
    const listenerCleanups = [];
    const lights = windowObject.AIStackMatrixLight?.(elements.matrixPanel.querySelector(".trend-matrix-light"));
    let destroyed = false;
    function listen(target, type, handler, options) {
      if (typeof target?.addEventListener !== "function") return;
      target.addEventListener(type, handler, options);
      listenerCleanups.push(() => target.removeEventListener(type, handler, options));
    }
    const selectMenus = [elements.signal, elements.source, elements.scenario]
      .map((select) => createTrendSelect(document, select, windowObject))
      .filter(Boolean);

    const model = {
      index: null,
      windowData: null,
      state: adaptStateForViewport(
        parseState(windowObject.location.search),
        Boolean(windowObject.matchMedia?.("(max-width: 420px)").matches),
      ),
      points: [],
      traces: null,
      windowController: null,
      topicController: null,
      windowSequence: 0,
      topicSequence: 0,
      topicCache: new LruCache(8),
      visibleEvidence: 8,
      hoveredId: "",
      keyboardId: "",
      returnTopicId: "",
      returnToStage: false,
      resizeObserver: null,
      watchlistStore: null,
    };
    const source = createTrendSource(root.dataset.indexUrl, windowObject);
    model.wordPanel = windowObject.AIStackKeywords?.mountMatrix(root);
    const explorer = keywordPanel(root, windowObject, source, {
      onWords(words) {
        model.state.words = words;
        updateHistory(true);
        renderMatrix();
      },
      onHistory(rows, data, wordTraces) {
        if (data !== model.windowData) return;
        model.wordRows = rows;
        model.wordTraces = wordTraces;
        Object.assign(model, topicTraces(rows, data, windowObject.AIStackKeywords, model.wordPanel?.kinds));
        // History and topic data may arrive in either order. Only fill empty
        // slots, preserving focus, scroll position and the opened detail.
        elements.list.querySelectorAll("[data-trend-trace]").forEach(fillTrace);
        elements.detail.querySelectorAll("[data-trend-trace]").forEach(fillTrace);
        renderMatrix();
      },
    });
    const filterMedia = windowObject.matchMedia?.("(max-width: 760px)");

    try {
      if (windowObject.AIStackWatchlist && windowObject.localStorage) {
        model.watchlistStore = windowObject.AIStackWatchlist.createStore(windowObject.localStorage);
      }
    } catch (error) {
      model.watchlistStore = null;
    }

    function setStatus(message, error = false) {
      elements.status.textContent = message;
      elements.status.classList.toggle("is-error", error);
    }

    function setLoadState(state) {
      const ready = state === "ready";
      const loading = state === "loading";
      const recoverableWindowError = state === "window-error" && Boolean(model.index);
      root.dataset.loadState = state;
      root.setAttribute("aria-busy", String(loading));
      root.querySelectorAll("[data-trend-window]").forEach((button) => {
        button.disabled = loading || (!ready && !recoverableWindowError);
      });
      root.querySelectorAll("[data-trend-view]").forEach((button) => {
        button.disabled = !ready;
      });
      [elements.query, elements.signal, elements.clear]
        .forEach((control) => { control.disabled = !ready; });
      if (isSparseDay(model.windowData)) elements.signal.disabled = true;
      // A valid observation window may have no source or scenario facets.
      // Disable a no-op selector instead of exposing only its "全部" option.
      elements.source.disabled = !ready || elements.source.options.length <= 1;
      elements.scenario.disabled = !ready || elements.scenario.options.length <= 1;
      elements.matrix.setAttribute("aria-disabled", String(!ready));
      elements.matrix.tabIndex = ready ? 0 : -1;
      if (!ready) elements.matrix.style.cursor = "default";
      selectMenus.forEach((menu) => menu.refresh());
    }

    function setFilterPanel(expanded) {
      const isExpanded = Boolean(expanded);
      elements.filterBody.hidden = !isExpanded;
      elements.filterToggle.setAttribute("aria-expanded", String(isExpanded));
      elements.filterToggle.textContent = isExpanded ? "收起筛选" : "展开筛选";
    }

    function handleFilterViewportChange(event) {
      setFilterPanel(!event.matches);
    }

    setFilterPanel(!filterMedia?.matches);
    listen(filterMedia, "change", handleFilterViewportChange);

    function updateHistory(push = false) {
      const url = buildTrendReturnUrl(windowObject.location.pathname, model.state);
      syncNavigation(document, root.dataset.basePath, "/scenarios/", model.state);
      if (push) windowObject.history.pushState({ trends: true }, "", url);
      else windowObject.history.replaceState({ trends: true }, "", url);
    }

    function setButtonStates() {
      root.dataset.view = model.state.view;
      root.dataset.detail = model.state.topic ? "open" : "closed";
      document.querySelectorAll("[data-trend-window]").forEach((button) => {
        button.setAttribute("aria-pressed", String(button.dataset.trendWindow === model.state.window));
      });
      document.querySelectorAll("[data-trend-view]").forEach((button) => {
        button.setAttribute("aria-pressed", String(button.dataset.trendView === model.state.view));
      });
      elements.query.value = model.state.query;
      elements.signal.value = model.state.signal;
      elements.source.value = model.state.source;
      elements.scenario.value = model.state.scenario;
      selectMenus.forEach((menu) => menu.refresh());
    }

    function appendOption(select, value, label) {
      const option = document.createElement("option");
      option.value = value;
      option.textContent = label;
      select.append(option);
    }

    function populateFacets() {
      const facets = model.windowData?.facets;
      if (!facets) return false;
      const reconciled = reconcileFacetState(model.state, facets);
      model.state = reconciled.state;
      const clearStatus = isSparseDay(model.windowData) && model.state.signal !== "all";
      if (clearStatus) model.state.signal = "all";
      const sourceValue = model.state.source;
      const scenarioValue = model.state.scenario;
      elements.source.replaceChildren();
      elements.scenario.replaceChildren();
      appendOption(elements.source, "", "全部来源");
      appendOption(elements.scenario, "", "全部场景");
      facets.sources.forEach((facet) => appendOption(
        elements.source,
        facet.name,
        `${formatSourceName(facet.name)} · ${formatNumber(countFacetTopics(model.windowData.trends, "sources", facet.name))} 主题 / ${formatNumber(facet.count)} 条证据`,
      ));
      facets.scenarios.forEach((facet) => appendOption(
        elements.scenario,
        facet.name,
        `${facet.name} · ${formatNumber(countFacetTopics(model.windowData.trends, "scenarios", facet.name))} 主题 / ${formatNumber(facet.count)} 条证据`,
      ));
      elements.source.value = [...elements.source.options].some((option) => option.value === sourceValue)
        ? sourceValue
        : "";
      elements.scenario.value = [...elements.scenario.options].some((option) => option.value === scenarioValue)
        ? scenarioValue
        : "";
      model.state.source = elements.source.value;
      model.state.scenario = elements.scenario.value;
      selectMenus.forEach((menu) => menu.refresh());
      return reconciled.changed || clearStatus;
    }

    function clearTopicOutsideResults(trends) {
      if (!model.state.topic || trends.some((trend) => trend.id === model.state.topic)) return false;
      invalidateTopicLoad(model);
      model.state.topic = "";
      model.returnTopicId = "";
      model.returnToStage = false;
      renderDetailPlaceholder();
      return true;
    }

    function currentTrend(id = model.state.topic) {
      return model.windowData?.trends.find((item) => item.id === id) || null;
    }

    function fillTrace(slot) {
      const counts = model.traces?.get(slot.dataset.trendTrace);
      if (!counts || !slot.hidden) return;
      const detail = slot.classList.contains("trend-detail__trace");
      const label = traceLabel(counts, model.windowData);
      if (detail) {
        appendText(document, slot, "figcaption", "", label + (counts.includes(null) ? " · 斜纹为无收录" : ""));
      } else {
        slot.title = label;
      }
      windowObject.AIStackKeywords.miniPlot(slot, counts, detail ? 300 : 96, detail ? 60 : 28);
      slot.hidden = false;
    }

    function addTraceSlot(parent, id, detail = false) {
      if (!model.windowData?.basis || !explorer) return;
      const slot = document.createElement(detail ? "figure" : "span");
      slot.className = detail ? "trend-detail__trace" : "trend-card__trace";
      slot.hidden = true;
      slot.dataset.trendTrace = id;
      parent.append(slot);
      fillTrace(slot);
    }

    function renderList({ trends, ranks }) {
      elements.list.replaceChildren();
      trends.forEach((item) => {
        const rank = ranks.get(item.id);
        const visual = heatVisual(item.score);
        const scoreCopy = trendCardScoreCopy(item);
        const status = trendRowText(item, model.windowData);
        const row = document.createElement("li");
        row.className = "trend-card";
        row.dataset.heat = visual.key;
        const button = document.createElement("button");
        button.type = "button";
        button.className = "trend-card__button";
        button.dataset.topicId = item.id;
        button.setAttribute("aria-pressed", String(model.state.topic === item.id));
        button.setAttribute(
          "aria-label",
          `查看 ${item.topic} 趋势详情，${status}，${scoreCopy.heat}，综合得分 ${scoreCopy.score}，${scoreCopy.sources} 个来源`,
        );
        appendText(document, button, "span", "trend-card__rank", String(rank).padStart(2, "0"));
        const copy = document.createElement("span");
        copy.className = "trend-card__copy";
        appendText(document, copy, "strong", "trend-card__title", item.topic);
        appendText(
          document,
          copy,
          "small",
          "trend-card__meta",
          status,
        );
        button.append(copy);
        addTraceSlot(button, item.id);
        const details = document.createElement("span");
        details.className = "trend-card__focus-details";
        details.setAttribute("aria-hidden", "true");
        appendText(document, details, "strong", "", `${scoreCopy.heat} · ${scoreCopy.score} 分`);
        appendText(
          document,
          details,
          "small",
          "",
          `${scoreCopy.evidence} 条去重事件 · ${scoreCopy.sources} 个来源`,
        );
        button.append(details);
        row.append(button);
        elements.list.append(row);
      });
    }

    function currentBoard() {
      return matrixRanking(model.windowData, model.state, windowObject.AIStackKeywords, model.wordPanel?.kinds);
    }

    const orbit = eventOrbit(root, windowObject);
    function renderMatrix(ranking = currentBoard()) {
      const day = dayEvents(model.windowData, model.wordRows, model.state, model.wordPanel?.kinds);
      const notice = orbit?.show(model, day);
      if (notice) {
        elements.empty.hidden = true;
        elements.resultCount.textContent = model.windowData.basis.current.total + " 条事件";
        elements.filterSummary.textContent = "本期与前 24 小时的全部收录";
        setStatus(notice);
      } else if (day) {
        elements.empty.hidden = day.length > 0;
        elements.resultCount.textContent = day.length + " 条事件";
        elements.filterSummary.textContent = [...filterLabels(model.state), "按北京时间查看去重事件"].join(" · ");
        setStatus(day.length ? "本期主题未达到排名门槛，显示 " + day.length + " 条去重事件。"
          : "未找到匹配的事件。请更换关键词或清除筛选。");
      }
      renderTrendMatrix(elements, model, lights, model.state.view === "matrix" ? ranking : null);
    }

    function renderResults() {
      if (!model.windowData) return;
      model.hoveredId = "";
      model.keyboardId = "";
      renderMatrixTooltip(document, elements.matrixTooltip, null);
      const ranking = currentBoard();
      const { trends } = ranking;
      elements.resultCount.textContent = `${formatNumber(trends.length)} 个主题`;
      elements.empty.hidden = trends.length !== 0;
      elements.matrixPanel.hidden = trends.length === 0;
      setButtonStates();
      renderList(ranking);
      elements.statTopics.textContent = formatNumber(model.index.stats.windows[model.state.window].trend_count);
      elements.statSources.textContent = formatNumber(model.index.stats.windows[model.state.window].source_count);
      elements.statWindow.textContent = WINDOW_LABELS[model.state.window];
      const activeFilters = filterLabels(model.state);
      elements.filterSummary.dataset.active = String(activeFilters.length > 0);
      elements.filterSummary.textContent = activeFilters.length
        ? `${activeFilters.join(" / ")} · 命中 ${trends.length} 个主题 · 编号沿用${ranking.label}排名`
        : `共 ${trends.length} 个主题，技术优先，编号为综合热度排名。`;
      const limited = trends.filter((item) => item.state === "insufficient").length;
      const coverage = limited ? `，其中 ${limited} 个样本不足，暂不判断涨跌` : "";
      const visible = model.state.view === "matrix"
        ? matrixSubjects(ranking, model.wordPanel?.kinds, model.state).trends.length : trends.length;
      const guidance = visible < trends.length
        ? `矩阵从 ${visible} 个主题中选取节点。其余 ${trends.length - visible} 个机构或品牌可在列表查看。`
        : "点击主题查看同渠道占比和证据。";
      setStatus(
        trends.length
          ? `已发现 ${trends.length} 个可解释趋势候选${coverage}。${guidance}`
          : "当前筛选没有趋势信号。",
      );
      renderMatrix(ranking);
    }

    function renderDetailPlaceholder() {
      elements.detail.replaceChildren();
      const placeholder = document.createElement("div");
      placeholder.className = "trend-detail__placeholder";
      appendText(document, placeholder, "p", "trend-panel-index", "03 / EVIDENCE DRILLDOWN");
      const heading = appendText(document, placeholder, "h2", "", "主题详情");
      heading.id = "trend-detail-title";
      appendText(document, placeholder, "p", "", "选择趋势气泡或排名条目，查看评分依据、关联主题和证据文章。");
      appendText(document, placeholder, "small", "", "站内文章在当前标签页打开；使用浏览器返回可恢复当前趋势状态。");
      elements.detail.append(placeholder);
    }

    function renderWindowState(titleText, message) {
      elements.detail.replaceChildren();
      const state = document.createElement("div");
      state.className = "trend-detail__placeholder";
      appendText(document, state, "p", "trend-panel-index", "03 / EVIDENCE DRILLDOWN");
      const title = appendText(document, state, "h2", "", titleText);
      title.id = "trend-detail-title";
      title.tabIndex = -1;
      appendText(document, state, "p", "", message);
      elements.detail.append(state);
    }

    function resetWindowPresentation(windowName) {
      explorer?.clear();
      elements.statTopics.textContent = "—";
      elements.statSources.textContent = "—";
      elements.statWindow.textContent = WINDOW_LABELS[windowName];
      elements.resultCount.textContent = "— 个主题";
      elements.filterSummary.dataset.active = "false";
      elements.filterSummary.textContent = "正在切换观察窗口，筛选暂不可用。";
      elements.sampleNotice.hidden = true;
      elements.sampleNotice.textContent = "";
      if (model.state.topic) {
        renderWindowState("正在切换观察窗口", "旧窗口详情已清除，正在确认当前主题在新窗口中的证据。");
      } else {
        renderDetailPlaceholder();
      }
    }

    function appendMetricGrid(parent, signal) {
      const metrics = document.createElement("dl");
      metrics.className = "trend-metric-grid";
      [
        ["当前证据", formatNumber(signal.unique_events)],
        ["来源覆盖", formatNumber(signal.unique_sources)],
        ["上一周期", model.windowData?.basis?.previous.total === 0 ? "无收录" : formatNumber(signal.counts.previous)],
        ["前两周期", formatNumber(signal.counts.pre_previous)],
      ].forEach(([label, value]) => {
        const cell = document.createElement("div");
        appendText(document, cell, "dt", "", label);
        appendText(document, cell, "dd", "", value);
        metrics.append(cell);
      });
      parent.append(metrics);
    }

    function appendComparison(parent, signal) {
      const change = signal.comparison;
      const basis = model.windowData?.basis;
      if (!change || !basis) return;
      const section = document.createElement("section");
      section.className = "trend-detail-section trend-comparison";
      appendText(document, section, "h3", "", "同渠道占比变化");
      if (change.reason !== "matched") {
        appendText(document, section, "p", "", COMPARISON_NOTICES[change.reason]);
      } else {
        appendText(document, section, "strong", "trend-share-change",
          `${change.previous_pct.toFixed(1)}% → ${change.current_pct.toFixed(1)}%（${percentagePoints(change.delta_pp)}）`);
        appendText(document, section, "p", "",
          `每个渠道按两期较小的事件数加权。变化超过 ${change.threshold_pp.toFixed(2)} 个百分点才考虑方向。`);
      }
      appendText(document, section, "p", "",
        `全部事件 ${basis.previous.total} → ${basis.current.total} 条，收录覆盖 ${basis.previous.active_days} → ${basis.current.active_days} 天。`);
      if (change.channels.length) {
        const table = document.createElement("table");
        table.setAttribute("aria-label", "各可比渠道命中数与该渠道全部事件数");
        const header = table.createTHead().insertRow();
        for (const title of ["渠道", "上期命中 / 总数", "本期命中 / 总数"]) {
          appendText(document, header, "th", "", title).scope = "col";
        }
        const body = table.createTBody();
        change.channels.forEach((item) => {
          const row = body.insertRow();
          appendText(document, row, "th", "", formatSourceName(item.name)).scope = "row";
          row.insertCell().textContent = `${item.previous} / ${item.previous_total}`;
          row.insertCell().textContent = `${item.current} / ${item.current_total}`;
        });
        section.append(table);
      }
      parent.append(section);
    }

    function appendComponents(parent, components) {
      if (!components) return;
      const section = document.createElement("section");
      section.className = "trend-detail-section";
      appendText(document, section, "h3", "", "综合分的组成");
      const list = document.createElement("ul");
      list.className = "trend-component-list";
      COMPONENTS.forEach((name) => {
        const row = document.createElement("li");
        row.className = "trend-component-row";
        appendText(document, row, "span", "", COMPONENT_LABELS[name]);
        const bar = document.createElement("span");
        bar.className = "trend-component-bar";
        const fill = document.createElement("span");
        fill.style.width = `${Math.round(components[name] * 100)}%`;
        bar.append(fill);
        row.append(bar);
        const output = document.createElement("output");
        output.textContent = `${Math.round(components[name] * 100)}%`;
        row.append(output);
        list.append(row);
      });
      section.append(list);
      parent.append(section);
    }

    function appendScoreExplanation(parent, signal) {
      if (!signal) return;
      const explanation = scoreExplanation(signal, model.state.window, model.index.formula);
      const section = document.createElement("section");
      section.className = "trend-detail-section trend-score-method";
      appendText(document, section, "h3", "", "评分公式与窗口语义");
      appendText(
        document,
        section,
        "p",
        "trend-score-method__window",
        `窗口采用互斥时间切片：${explanation.ranges.join("；")}。当前窗口包含起止边界，前序窗口不含右边界。`,
      );
      const formula = appendText(
        document,
        section,
        "code",
        "trend-score-method__formula",
        explanation.formula,
      );
      formula.setAttribute("aria-label", "趋势综合评分公式");
      const audit = document.createElement("dl");
      audit.className = "trend-score-method__audit";
      [
        ["加权子项", `${(explanation.weightedSubtotal * 100).toFixed(1)}%`],
        ["去重结果", `${formatNumber(explanation.uniqueEvents)} / ${formatNumber(explanation.observations)} 条观测`],
        ["重复惩罚", `${(explanation.duplicateRate * 100).toFixed(1)}% → × ${(explanation.duplicateMultiplier * 100).toFixed(1)}%`],
        ["公式复算", `${explanation.recomputedScore.toFixed(1)} 分`],
      ].forEach(([label, value]) => {
        const cell = document.createElement("div");
        appendText(document, cell, "dt", "", label);
        appendText(document, cell, "dd", "", value);
        audit.append(cell);
      });
      section.append(audit);
      appendText(
        document,
        section,
        "p",
        "trend-score-method__definition",
        `增长：${explanation.growthDefinition}；加速度：${explanation.accelerationDefinition}。两者 0.5 表示持平或无加速，所有子项限制在 0–1。`,
      );
      parent.append(section);
    }

    function appendTagSection(parent, title, facets, className, labelFormatter = (value) => value) {
      if (!facets.length) return;
      const section = document.createElement("section");
      section.className = "trend-detail-section";
      appendText(document, section, "h3", "", title);
      const tags = document.createElement("div");
      tags.className = "trend-tag-list";
      facets.slice(0, 12).forEach((facet) => {
        appendText(document, tags, "span", className, `${labelFormatter(facet.name)} · ${facet.count}`);
      });
      section.append(tags);
      parent.append(section);
    }

    function appendRelatedTopics(parent, relatedTopics) {
      const available = relatedTopics.filter((item) => model.index.topics[item.id]);
      if (!available.length) return;
      const section = document.createElement("section");
      section.className = "trend-detail-section";
      appendText(document, section, "h3", "", `关联主题（${available.length}）`);
      const list = document.createElement("ul");
      list.className = "trend-related-list";
      available.forEach((item) => {
        const row = document.createElement("li");
        const button = document.createElement("button");
        button.type = "button";
        button.className = "trend-related-button";
        button.dataset.relatedTopicId = item.id;
        appendText(document, button, "span", "", item.topic);
        appendText(document, button, "small", "", `共现 ${item.cooccurrence} · J ${item.jaccard.toFixed(2)}`);
        row.append(button);
        list.append(row);
      });
      section.append(list);
      parent.append(section);
    }

    function appendEvidence(parent, evidence, windowName = "30d", total = evidence.length) {
      if (!evidence.length) return;
      const section = document.createElement("section");
      section.className = "trend-detail-section";
      const label = windowName === "30d" ? "30 天证据文章" : WINDOW_LABELS[windowName] + "证据文章";
      appendText(document, section, "h3", "", `${label}（${total > evidence.length ? "最近 " + evidence.length + " / " + total : evidence.length}）`);
      const list = document.createElement("ol");
      list.className = "trend-evidence-list";
      evidence.slice(0, model.visibleEvidence).forEach((item) => {
        const row = document.createElement("li");
        row.className = "trend-evidence-item";
        const link = document.createElement("a");
        link.className = "trend-evidence-link";
        link.href = appendReturnContext(
          withBasePath(item.internal_url, root.dataset.basePath || "/"),
          buildTrendReturnUrl(windowObject.location.pathname, model.state),
        );
        link.dataset.articleId = item.id;
        appendText(document, link, "strong", "trend-evidence-title", item.title);
        if (item.summary) appendText(document, link, "p", "", item.summary);
        const meta = document.createElement("div");
        meta.className = "trend-evidence-meta";
        appendText(document, meta, "span", "", formatSourceName(item.source));
        const time = appendText(document, meta, "time", "", formatDate(item.published_at));
        time.dateTime = item.published_at;
        link.append(meta);
        row.append(link);
        const association = evidenceAssociationCopy(
          item,
          root.dataset.basePath || "/",
        );
        if (association) {
          const lineage = document.createElement("a");
          lineage.className = "trend-evidence-lineage";
          lineage.href = appendReturnContext(
            association.href,
            buildTrendReturnUrl(windowObject.location.pathname, model.state),
          );
          lineage.textContent = `${association.label} · 查看溯源`;
          lineage.setAttribute("aria-label", `${item.title}，${association.label}，查看情报溯源`);
          row.append(lineage);
        }
        list.append(row);
      });
      section.append(list);
      if (evidence.length > model.visibleEvidence) {
        const more = document.createElement("button");
        more.type = "button";
        more.className = "trend-button trend-button--quiet trend-load-more";
        more.dataset.loadMoreEvidence = "true";
        more.textContent = `继续查看 ${Math.min(8, evidence.length - model.visibleEvidence)} 篇`;
        section.append(more);
      }
      parent.append(section);
    }

    function isWatchlisted(topic) {
      if (!model.watchlistStore) return false;
      try {
        const match = normalizeCompare(topic);
        return model.watchlistStore.load().rules.tags.some((tag) => normalizeCompare(tag) === match);
      } catch (error) {
        return false;
      }
    }

    function renderDetail(topic) {
      elements.detail.replaceChildren();
      const trend = currentTrend(topic.id);
      const signal = resolveWindowSignal(trend, topic.windows, model.state.window);
      const heading = document.createElement("div");
      heading.className = "trend-detail__heading";
      const copy = document.createElement("div");
      appendText(document, copy, "p", "trend-panel-index", "03 / EVIDENCE DRILLDOWN");
      const title = appendText(document, copy, "h2", "", topic.topic);
      title.id = "trend-detail-title";
      title.tabIndex = -1;
      heading.append(copy);
      const close = document.createElement("button");
      close.type = "button";
      close.className = "trend-button trend-button--quiet";
      close.dataset.closeTrendDetail = "true";
      close.setAttribute("aria-label", "关闭主题详情");
      close.textContent = "关闭";
      heading.append(close);
      elements.detail.append(heading);

      if (!signal) {
        const notice = document.createElement("div");
        notice.className = "trend-window-empty";
        appendText(
          document,
          notice,
          "strong",
          "",
          `${WINDOW_LABELS[model.state.window]}窗口无有效信号`,
        );
        appendText(
          document,
          notice,
          "p",
          "",
          `该主题在当前${WINDOW_LABELS[model.state.window]}未达到趋势阈值；下方来源、场景、分类与证据为 30 天主题档案，不借用其他窗口评分。`,
        );
        elements.detail.append(notice);
      }

      if (signal) {
        const topline = document.createElement("div");
        topline.className = "trend-detail__topline";
        appendText(document, topline, "strong", "trend-detail__score", Math.round(signal.score) + " 分");
        const chips = document.createElement("div");
        chips.className = "trend-detail__chips";
        const word = model.windowData?.discovery.find((entry) => entry.name === topic.topic);
        const novelty = { emerging: "档案首见", returning: "再现" }[word?.state];
        appendText(document, chips, "span", "trend-signal-chip", novelty || STATE_LABELS[signal.state]);
        appendText(document, chips, "span", "trend-confidence-chip",
          signal.unique_sources === 1 ? "单一渠道" : `${signal.unique_sources} 个渠道`);
        topline.append(chips);
        elements.detail.append(topline);
      }

      const entry = explorer?.definition?.(topic.topic);
      if (entry) appendText(document, elements.detail, "p", "trend-detail__description", entry.intro);
      if (signal?.comparison) appendText(document, elements.detail, "p", "trend-detail__description",
        "综合分衡量主题热度。涨跌方向取决于同渠道的占比变化。");
      else if (!entry && topic.description) appendText(document, elements.detail, "p", "trend-detail__description", topic.description);

      const actions = document.createElement("div");
      actions.className = "trend-detail__actions";
      const graph = document.createElement("a");
      graph.className = "trend-link trend-link--graph";
      graph.href = buildGraphUrl(
        topic.graph_node_id,
        root.dataset.basePath || "/",
        buildTrendReturnUrl(windowObject.location.pathname, model.state),
        model.state.window,
      );
      graph.textContent = "进入知识图谱聚焦";
      actions.append(graph);
      if (entry?.path) {
        const learn = document.createElement("a");
        learn.className = "trend-link";
        learn.href = entry.path;
        learn.textContent = "主题介绍与文章";
        actions.append(learn);
      }
      if (explorer && model.windowData?.basis) {
        const compare = document.createElement("a");
        compare.className = "trend-link";
        compare.href = serializeState({ window: model.state.window, words: [topic.topic] }) + "#kw-heading";
        compare.textContent = "查看关键词曲线";
        actions.append(compare);
      }
      if (model.watchlistStore) {
        const watchlist = document.createElement("button");
        watchlist.type = "button";
        watchlist.className = "trend-button";
        watchlist.dataset.watchlistTopic = topic.topic;
        const active = isWatchlisted(topic.topic);
        watchlist.setAttribute("aria-pressed", String(active));
        watchlist.textContent = active ? "已关注主题" : "关注此主题";
        actions.append(watchlist);
      }
      elements.detail.append(actions);

      if (signal) {
        if (signal.comparison) addTraceSlot(elements.detail, topic.id, true);
        appendMetricGrid(elements.detail, signal);
        appendComparison(elements.detail, signal);
      }
      if (signal?.comparison) {
        const methods = document.createElement("details");
        methods.className = "trend-methods";
        appendText(document, methods, "summary", "", "查看综合分明细与计算公式");
        appendScoreExplanation(methods, signal);
        appendComponents(methods, signal.components);
        elements.detail.append(methods);
      } else if (signal) {
        appendScoreExplanation(elements.detail, signal);
        const seriesSection = document.createElement("section");
        seriesSection.className = "trend-detail-section";
        appendText(document, seriesSection, "h3", "", `${WINDOW_LABELS[model.state.window]}证据走势`);
        const canvas = document.createElement("canvas");
        canvas.className = "trend-series";
        canvas.setAttribute("role", "img");
        canvas.setAttribute("aria-label", `${topic.topic} 最近 12 个采样区间的证据走势`);
        seriesSection.append(canvas);
        elements.detail.append(seriesSection);
        drawSparkline(canvas, signal.sparkline, signal.state);
        appendComponents(elements.detail, signal.components);
      }

      appendTagSection(elements.detail, "30 天来源分布", topic.sources, "trend-source-tag", formatSourceName);
      appendTagSection(elements.detail, "30 天场景", topic.scenarios, "trend-category-tag");
      appendTagSection(elements.detail, "30 天内容分类", topic.categories, "trend-category-tag");
      appendRelatedTopics(elements.detail, topic.related_topics);
      if (signal && model.windowData?.basis) {
        appendEvidence(elements.detail, windowEvidence(topic.evidence, model.windowData), model.state.window, signal.unique_events);
      } else {
        appendEvidence(elements.detail, topic.evidence);
      }
    }

    function showDetailLoading() {
      elements.detail.replaceChildren();
      const state = document.createElement("div");
      state.className = "trend-detail__placeholder";
      appendText(document, state, "p", "trend-panel-index", "03 / EVIDENCE DRILLDOWN");
      const title = appendText(document, state, "h2", "", "正在装载主题证据");
      title.id = "trend-detail-title";
      title.tabIndex = -1;
      appendText(document, state, "p", "", "仅请求当前主题的静态详情分片。其他主题保持未加载。 ");
      elements.detail.append(state);
    }

    async function loadTopic(id, options = {}) {
      const sequence = invalidateTopicLoad(model);
      if (!model.index || !TOPIC_ID.test(id) || !model.index.topics[id]) {
        model.state.topic = "";
        updateHistory(Boolean(options.push));
        renderResults();
        renderDetailPlaceholder();
        return;
      }
      if (TOPIC_ID.test(options.returnTopicId || "")) {
        model.returnTopicId = options.returnTopicId;
        model.returnToStage = false;
      } else if (options.returnToStage) {
        model.returnTopicId = id;
        model.returnToStage = true;
      }
      model.visibleEvidence = 8;
      model.state.topic = id;
      updateHistory(Boolean(options.push));
      renderResults();
      const cached = model.topicCache.get(id);
      if (cached) {
        renderDetail(cached);
        completeDetailTransition(options);
        return;
      }
      const controller = new AbortController();
      model.topicController = controller;
      showDetailLoading();
      try {
        const topic = await source.loadTopic(model.index, id, controller.signal);
        if (sequence !== model.topicSequence) return;
        if (model.topicController === controller) model.topicController = null;
        model.topicCache.set(id, topic);
        renderDetail(topic);
        completeDetailTransition(options);
      } catch (error) {
        if (sequence !== model.topicSequence) return;
        if (model.topicController === controller) model.topicController = null;
        if (error?.name === "AbortError") return;
        elements.detail.replaceChildren();
        const state = document.createElement("div");
        state.className = "trend-detail__placeholder";
        const title = appendText(document, state, "h2", "", "主题详情暂不可用");
        title.id = "trend-detail-title";
        title.tabIndex = -1;
        appendText(document, state, "p", "", error?.message || "主题分片校验失败。");
        elements.detail.append(state);
        completeDetailTransition(options);
        setStatus("主题详情加载失败，趋势总览仍可使用。", true);
      }
    }

    function scrollDetailIntoView() {
      if (!windowObject.matchMedia?.("(max-width: 1439px)").matches) return;
      const reduced = windowObject.AIStackMotion
        ? !windowObject.AIStackMotion.enabled
        : windowObject.matchMedia?.("(prefers-reduced-motion: reduce)").matches;
      elements.detail.scrollIntoView({ behavior: reduced ? "auto" : "smooth", block: "start" });
    }

    function completeDetailTransition(options = {}) {
      if (options.scroll) scrollDetailIntoView();
      if (!options.focus) return;
      const title = document.getElementById("trend-detail-title");
      if (title && typeof title.focus === "function") title.focus({ preventScroll: true });
    }

    function restoreTrendOrigin(topicId, fallbackToStage = false) {
      const topicButton = Array.from(elements.list.querySelectorAll?.("[data-topic-id]") || [])
        .find((button) => button.dataset.topicId === topicId);
      if (model.state.view === "list" && topicButton && typeof topicButton.focus === "function") {
        topicButton.focus();
        return;
      }
      if (
        fallbackToStage
        && model.state.view === "matrix"
        && root.dataset.loadState === "ready"
        && typeof elements.matrix.focus === "function"
      ) {
        elements.matrix.focus();
        return;
      }
      if (topicButton && typeof topicButton.focus === "function") {
        topicButton.focus();
        return;
      }
      const activeView = root.querySelector(`[data-trend-view="${model.state.view}"]`);
      if (activeView && typeof activeView.focus === "function") {
        activeView.focus();
      }
    }

    function closeTopicDetail(restoreFocus = false) {
      const returnTopicId = model.returnTopicId;
      const returnToStage = model.returnToStage;
      invalidateTopicLoad(model);
      model.state.topic = "";
      model.returnTopicId = "";
      model.returnToStage = false;
      updateHistory(true);
      renderResults();
      renderDetailPlaceholder();
      if (!restoreFocus) return;
      restoreTrendOrigin(returnTopicId, returnToStage);
    }

    async function loadWindow(windowName, options = {}) {
      if (!model.index || !WINDOWS.includes(windowName)) return;
      model.windowController?.abort();
      invalidateTopicLoad(model);
      const controller = new AbortController();
      model.windowController = controller;
      let timedOut = false;
      const scheduleTimeout = windowObject.setTimeout?.bind(windowObject) || globalThis.setTimeout;
      const cancelTimeout = windowObject.clearTimeout?.bind(windowObject) || globalThis.clearTimeout;
      const timeoutId = scheduleTimeout(() => {
        timedOut = true;
        controller.abort();
      }, WINDOW_REQUEST_TIMEOUT_MS);
      const sequence = ++model.windowSequence;
      model.state.window = windowName;
      if (options.push !== undefined) updateHistory(Boolean(options.push));
      setButtonStates();
      model.windowData = null;
      orbit?.clear();
      model.wordPanel?.show(null);
      model.details = model.related = model.wordTraces = model.wordRows = null;
      model.overlaps = null;
      model.traces = null;
      model.points = [];
      model.hoveredId = "";
      model.keyboardId = "";
      elements.list.replaceChildren();
      elements.empty.hidden = true;
      renderMatrixTooltip(document, elements.matrixTooltip, null);
      drawMatrix(elements.matrix, [], "", "", lights);
      resetWindowPresentation(windowName);
      setLoadState("loading");
      setStatus(`正在加载${WINDOW_LABELS[windowName]}趋势分片…`);
      try {
        const data = await source.loadWindow(model.index, windowName, controller.signal);
        if (sequence !== model.windowSequence) return;
        model.windowData = data;
        explorer?.show(model.index, model.windowData, model.state.words);
        elements.sampleNotice.hidden = !model.windowData.sample_notice;
        elements.sampleNotice.textContent = model.windowData.sample_notice || "";
        const facetsChanged = populateFacets();
        const topicChanged = clearTopicOutsideResults(filterTrends(model.windowData.trends, model.state));
        if (facetsChanged || topicChanged) updateHistory(false);
        renderResults();
        setLoadState("ready");
        if (model.state.topic) await loadTopic(model.state.topic, { push: false });
        else renderDetailPlaceholder();
      } catch (error) {
        if (error?.name === "AbortError" && !timedOut) return;
        if (sequence !== model.windowSequence) return;
        model.windowData = null;
        elements.list.replaceChildren();
        elements.matrixPanel.hidden = true;
        elements.empty.hidden = false;
        elements.filterSummary.dataset.active = "false";
        elements.filterSummary.textContent = "当前窗口数据不可用；可重试当前窗口或切换观察窗口。";
        if (model.state.topic) {
          renderWindowState("观察窗口暂不可用", "旧窗口详情未被保留，请重试当前窗口或切换观察窗口。");
        }
        explorer?.error();
        setLoadState("window-error");
        setStatus(
          timedOut ? "趋势窗口加载超时，请重试当前窗口或切换观察窗口。" : (error?.message || "趋势窗口加载失败。"),
          true,
        );
      } finally {
        cancelTimeout(timeoutId);
        if (model.windowController === controller) model.windowController = null;
      }
    }

    async function initialise() {
      setButtonStates();
      try {
        model.index = await source.manifest();
        const refreshed = model.index.refresh_as_of;
        const freshness = freshnessStatus(refreshed || model.index.data_as_of, Date.now());
        elements.dataState.textContent = freshness.label;
        elements.dataState.dataset.freshness = freshness.key;
        elements.disclaimer.textContent = model.index.disclaimer;
        elements.dataAsOf.dateTime = model.index.data_as_of;
        elements.dataAsOf.textContent = `事件数据截止 ${formatTimestamp(model.index.data_as_of)}`;
        if (elements.refreshed) {
          elements.refreshed.hidden = !refreshed;
          elements.refreshed.dateTime = refreshed || "";
          elements.refreshed.textContent = refreshed ? "最近采集 " + formatTimestamp(refreshed) : "";
        }
        elements.statArticles.textContent = formatNumber(model.index.stats.eligible_articles);
        await loadWindow(model.state.window, { push: false });
      } catch (error) {
        explorer?.error();
        setLoadState("error");
        elements.dataState.textContent = "数据异常";
        elements.dataState.dataset.freshness = "error";
        elements.matrixPanel.hidden = true;
        elements.empty.hidden = false;
        setStatus(error?.message || "趋势索引加载失败。", true);
      }
    }

    function changeFilters(push = false) {
      model.state = {
        ...model.state,
        query: normalizeStateText(elements.query.value, 100),
        signal: SIGNALS.includes(elements.signal.value) ? elements.signal.value : "all",
        source: normalizeStateText(elements.source.value, 160),
        scenario: normalizeStateText(elements.scenario.value, 160),
      };
      clearTopicOutsideResults(filterTrends(model.windowData?.trends || [], model.state));
      updateHistory(push);
      renderResults();
    }

    document.querySelectorAll("[data-trend-window]").forEach((button) => {
      listen(button, "click", () => {
        const windowName = button.dataset.trendWindow;
        if (windowName !== model.state.window || !model.windowData) {
          loadWindow(windowName, { push: true });
        }
      });
    });
    listen(root.querySelector("[data-show-matrix]"), "click", (event) => {
      if (event.ctrlKey || event.metaKey || event.altKey || event.shiftKey) return;
      if (model.state.view !== "matrix" && model.windowData) {
        root.querySelector('[data-trend-view="matrix"]')?.click();
      }
    });
    document.querySelectorAll("[data-trend-view]").forEach((button) => {
      listen(button, "click", () => {
        const view = button.dataset.trendView;
        if (!VIEWS.includes(view) || view === model.state.view) return;
        model.state.view = view;
        model.state.explicitMatrix = view === "matrix";
        updateHistory(true);
        renderResults();
      });
    });
    listen(elements.query, "input", () => changeFilters(false));
    listen(elements.signal, "change", () => changeFilters(true));
    listen(elements.source, "change", () => changeFilters(true));
    listen(elements.scenario, "change", () => changeFilters(true));
    listen(elements.clear, "click", () => {
      model.state = { ...model.state, signal: "all", source: "", scenario: "", query: "" };
      setButtonStates();
      updateHistory(true);
      renderResults();
      elements.query.focus();
    });
    listen(elements.filterToggle, "click", () => {
      setFilterPanel(elements.filterToggle.getAttribute("aria-expanded") !== "true");
    });

    listen(elements.list, "click", (event) => {
      const button = event.target.closest?.("[data-topic-id]");
      if (button) loadTopic(button.dataset.topicId, {
        push: true,
        scroll: true,
        focus: true,
        returnTopicId: button.dataset.topicId,
      });
    });
    bindMatrixInteractions({
      document, elements, listen, model, lights,
      isReady: () => root.dataset.loadState === "ready",
      onSelect: (id) => loadTopic(id, { push: true, scroll: true, focus: true, returnToStage: true }),
    });
    listen(elements.detail, "click", (event) => {
      const related = event.target.closest?.("[data-related-topic-id]");
      if (related) {
        loadTopic(related.dataset.relatedTopicId, { push: true, scroll: false, focus: true });
        return;
      }
      if (event.target.closest?.("[data-close-trend-detail]")) {
        closeTopicDetail(true);
        return;
      }
      const watchlist = event.target.closest?.("[data-watchlist-topic]");
      if (watchlist && model.watchlistStore) {
        try {
          const result = toggleWatchlistTopic(model.watchlistStore, watchlist.dataset.watchlistTopic);
          watchlist.setAttribute("aria-pressed", String(result.active));
          watchlist.textContent = result.active ? "已关注主题" : "关注此主题";
          setStatus(result.active ? "已加入当前浏览器的关注列表。" : "已从当前浏览器的关注列表移除。");
        } catch (error) {
          setStatus("当前浏览器无法更新关注列表。", true);
        }
        return;
      }
      if (event.target.closest?.("[data-load-more-evidence]")) {
        const topic = model.topicCache.get(model.state.topic);
        if (topic) {
          model.visibleEvidence = Math.min(topic.evidence.length, model.visibleEvidence + 8);
          renderDetail(topic);
        }
      }
    });

    listen(windowObject, "popstate", async () => {
      const previousTopic = model.state.topic;
      const next = adaptStateForViewport(
        parseState(windowObject.location.search),
        Boolean(windowObject.matchMedia?.("(max-width: 420px)").matches),
      );
      const changedWindow = next.window !== model.state.window;
      model.state = next;
      syncNavigation(document, root.dataset.basePath, "/scenarios/", next);
      model.returnTopicId = next.topic || "";
      model.returnToStage = false;
      setButtonStates();
      if (changedWindow) {
        await loadWindow(next.window);
        if (model.state.topic) completeDetailTransition({ focus: true, scroll: true });
        else restoreTrendOrigin(previousTopic, Boolean(previousTopic));
      } else {
        if (model.windowData) explorer?.show(model.index, model.windowData, next.words);
        const reconciled = reconcileFacetState(model.state, model.windowData?.facets || {});
        if (reconciled.changed) {
          model.state = reconciled.state;
          setButtonStates();
          updateHistory(false);
        }
        renderResults();
        if (model.state.topic) await loadTopic(model.state.topic, { push: false, focus: true, scroll: true });
        else {
          renderDetailPlaceholder();
          restoreTrendOrigin(previousTopic, Boolean(previousTopic));
        }
      }
    });
    listen(document, "keydown", (event) => {
      if (event.key === "Escape" && model.state.topic) {
        closeTopicDetail(true);
      }
    });
    function destroy() {
      if (destroyed) return;
      destroyed = true;
      model.windowController?.abort();
      invalidateTopicLoad(model);
      explorer?.destroy();
      model.resizeObserver?.disconnect();
      orbit?.destroy();
      lights?.clear();
      selectMenus.forEach((menu) => menu.destroy());
      listenerCleanups.splice(0).forEach((cleanup) => cleanup());
      root.removeAttribute("data-trends-ready");
    }
    function handlePageHide(event) {
      if (!shouldDestroyOnPageHide(event)) {
        selectMenus.forEach((menu) => menu.close(false));
        return;
      }
      destroy();
    }
    listen(windowObject, "pagehide", handlePageHide);

    if (typeof windowObject.ResizeObserver === "function") {
      model.resizeObserver = new windowObject.ResizeObserver(() => {
        if (model.windowData) renderMatrix();
      });
      model.resizeObserver.observe(elements.matrix);
    } else {
      listen(windowObject, "resize", () => {
        if (model.windowData) renderMatrix();
      });
    }

    setLoadState("loading");
    initialise();
    return Object.freeze({ model, loadWindow, loadTopic, destroy });
  };

  // The home page needs the historical series and filters, not a second
  // matrix engine or the full trend explorer. Hugo removes that code.
  if (typeof AI_STACK_HOME_ONLY !== "undefined") return { initializeKeywordHome };
  return {
    TrendDataError,
    WINDOW_LABELS,
    createTrendSource,
    renderTrendMatrix,
    bindMatrixInteractions,
    topicTraces,
    traceLabel,
    trendRowText,
    windowEvidence,
    windowRange,
    dayEvents,
    isSparseDay,
    eventOrbit,
    formatTimestamp,
    adaptStateForViewport,
    appendReturnContext,
    buildGraphUrl,
    buildTrendReturnUrl,
    countFacetTopics,
    drawMatrix,
    drawCellContours,
    drawHub,
    drawStarfield,
    drawTopologyRoute,
    drawSparkline,
    filterLabels,
    filterTrends,
    evidenceAssociationCopy,
    formatSourceName,
    freshnessStatus,
    heatTier,
    heatVisual,
    hitTestMatrix,
    hitTestConnection,
    initializeKeywordHome,
    initializeTrendsPage,
    invalidateTopicLoad,
    layoutMatrix,
    layoutPointLabels,
    labeledPointIds,
    canvasFont,
    matrixBadgeCopy,
    matrixRanking,
    matrixSubjects,
    matrixTooltipCopy,
    nodeGlowVisual,
    topologyNodeVisual,
    parseState,
    resizeCanvasBackingStore,
    reconcileFacetState,
    resolveCanvasPixelRatio,
    resolveWindowSignal,
    safeAssetPath,
    safeInternalUrl,
    scoreExplanation,
    serializeState,
    syncNavigation,
    topicOverlap,
    topologyRoute,
    shouldDestroyOnPageHide,
    shouldRenderMatrix,
    toggleWatchlistTopic,
    trendCardScoreCopy,
    validateIndex,
    validateTopic,
    validateWindow,
    withBasePath,
  };
}));

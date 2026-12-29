/* Project a graph from the same verified, canonical events as the keyword
 * curves. This layer has no DOM, network or scoring side effects. */
(function (root, factory) {
  const api = factory();
  if (typeof AI_STACK_BROWSER === "undefined" && typeof module === "object" && module.exports) module.exports = api;
  else root.AIStackGraphRelations = Object.freeze(api);
})(globalThis, function () {
  "use strict";

  const contextKinds = new Set(["机构", "品牌"]);
  const specific = new Set(["方法", "协议", "架构", "工艺", "场景"]);
  const isBrand = (name, kinds) => contextKinds.has(kinds.get(name));

  // A title-only discovery might not yet be a ranked node. If a search
  // matches only one scope, it should still lead to the matching evidence.
  function searchBrands(board, kinds, current) {
    const names = board.trends.length ? board.trends.map((item) => item.topic)
      : board.candidates.map((entry) => entry.name);
    const scopes = new Set(names.map((name) => isBrand(name, kinds)));
    return scopes.size === 1 ? scopes.has(true) : current;
  }

  // A technical neighbour must itself meet the publication threshold. A
  // one-event edge is still inspectable, but ranks below repeated evidence.
  function buildIndex(trends, overlaps, kinds, hits = null) {
    const subjects = [], brands = [];
    for (const item of trends) (isBrand(item.topic, kinds) ? brands : subjects).push(item);
    const byName = new Map(subjects.map((item) => [item.topic, item]));
    const links = new Map();
    const breadth = new Map();
    for (const item of trends) {
      const neighbours = [];
      const supported = new Map();
      for (const row of hits?.get(item.topic)?.current || []) {
        if (row.kind === "title") continue;
        for (const word of new Set(row.terms)) {
          supported.set(word, (supported.get(word) || 0) + 1);
        }
      }
      let concepts = 0;
      for (const [name, count] of overlaps?.get(item.topic) || []) {
        const target = byName.get(name);
        if (!target || target === item || count < 1) continue;
        const kind = kinds.get(name);
        if (specific.has(kind) || kind === "领域") concepts++;
        neighbours.push({ target, count, kind, supported: supported.get(name) || 0 });
      }
      // Prefer recurring links and concrete tasks/methods, then the share of
      // the neighbour's events with more than a headline to inspect.
      neighbours.sort((a, b) => Number(b.count > 1) - Number(a.count > 1)
        || Number(specific.has(b.kind)) - Number(specific.has(a.kind))
        || b.supported / b.target.counts.current - a.supported / a.target.counts.current
        || b.count / b.target.counts.current - a.count / a.target.counts.current
        || b.count - a.count);
      links.set(item.id, neighbours);
      breadth.set(item.id, concepts);
    }
    subjects.sort((a, b) => breadth.get(b.id) - breadth.get(a.id)
      || links.get(b.id).length - links.get(a.id).length
      || b.counts.current - a.counts.current);
    return { subjects, brands, links, kinds };
  }

  function project(board, index, state) {
    const matching = new Set(board.trends);
    const discovery = state.signal === "new" || state.signal === "rising";
    const pool = state.brands ? index.brands : index.subjects;
    const trends = discovery
      ? board.trends.filter((item) => pool.includes(item))
      : pool.filter((item) => matching.has(item));
    const center = trends.find((item) => item.id === state.topic)
      || board.preferred.find((item) => trends.includes(item)) || trends[0];
    const neighbours = index.links.get(center?.id) || [];
    const pair = neighbours.find((link) => link.target.id === state.peer)
      || neighbours.find((link) => board.preferred.includes(link.target)) || neighbours[0];
    // Searches narrow the list of centres, never the scope of an edge.
    const ranks = new Map(index.subjects.map((item, i) => [item.id, i + 1]));
    if (state.brands) index.brands.forEach((item, i) => ranks.set(item.id, i + 1));
    if (discovery) for (const item of trends) ranks.set(item.id, board.ranks.get(item.id));
    const preferred = neighbours.map((link) => link.target);
    const candidates = board.candidates.filter((entry) => isBrand(entry.name, index.kinds) === Boolean(state.brands));
    const label = state.brands ? "品牌热度" : discovery ? board.label : "技术关联";
    return {
      ...board, trends, center, neighbours, pair, ranks, label, candidates,
      preferred: pair ? [pair.target, ...preferred.filter((entry) => entry !== pair.target)] : [],
      matrix: center ? [center, ...preferred] : [],
    };
  }

  // Index both complete windows once. Only keep references, never snippets
  // from two independently truncated lists of articles.
  function indexEvidence(rows, range, trends) {
    const { start, end } = range;
    const previousStart = start - (end - start);
    const hits = new Map(trends.map((item) => [item.topic, { current: [], previous: [] }]));
    for (const row of rows) {
      const at = Date.parse(row.at);
      if (!Number.isFinite(at)) throw new Error("event timestamp");
      if (at < previousStart || at > end) continue;
      for (const word of new Set(row.terms)) {
        const bucket = hits.get(word);
        if (bucket) (at < start ? bucket.previous : bucket.current).push(row);
      }
    }
    for (const item of trends) {
      const { current, previous } = hits.get(item.topic);
      if (current.length !== item.counts.current || previous.length !== item.counts.previous) {
        throw new Error("topic evidence totals");
      }
      current.sort((a, b) => Date.parse(b.at) - Date.parse(a.at));
    }
    return hits;
  }

  function evidence(hits, center, pair) {
    const rows = hits.get(center.topic);
    if (!pair) return { current: rows.current, previous: rows.previous.length };
    const matches = (row) => row.terms.includes(pair.target.topic);
    return { current: rows.current.filter(matches), previous: rows.previous.filter(matches).length };
  }

  // Editorial copy is optional. Never let stale HTML change evidence or
  // attach copy to another event after the history has been regenerated.
  function matchLeads(chunks, refs, encoded) {
    const result = new WeakMap();
    let leads;
    try { leads = JSON.parse(encoded || "{}"); } catch { return result; }
    chunks.forEach(({ rows }, index) => {
      const hints = leads?.[refs[index].sha256];
      if (!Array.isArray(hints) || hints.length !== rows.length) return;
      rows.forEach((row, i) => {
        const hint = hints[i];
        const title = row.kind === "title";
        const type = title ? "ask" : typeof hint === "string" ? "note"
          : hint?.writer ? "writer" : hint?.prompt ? "prompt" : row.kind === "analysis" ? "intro" : null;
        if (!type) return;
        const text = type === "note" ? hint : hint?.[type];
        if (typeof text !== "string" || !text.trim() || text.length > 280) return;
        if (title && !text.endsWith("？")) return;
        result.set(row, { type, text });
      });
    });
    return result;
  }

  return { isBrand, searchBrands, buildIndex, project, indexEvidence, evidence, matchLeads };
});

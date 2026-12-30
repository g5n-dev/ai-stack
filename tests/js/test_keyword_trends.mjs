import test from "node:test";
import assert from "node:assert/strict";
import { createRequire } from "node:module";

const require = createRequire(import.meta.url);
const Words = require("../../blog/static/js/keywords.js");
const Trends = require("../../blog/static/js/trends.js");

test("brands have their own board and never use up one of the twenty technical spots", () => {
  const names = ["机构甲", "品牌乙", ...Array.from({ length: 21 }, (_, i) => "技术" + i)];
  const kinds = new Map([["机构甲", "机构"], ["品牌乙", "品牌"]]);
  const discovery = names.map((name, i) => ({ name, current: 30 - i, sources: 1, state: "rising" }));
  const groupNames = (group) => Words.ranking(discovery, group, kinds).map((row) => row.name);
  assert.deepEqual(groupNames("brands"), names.slice(0, 2));
  assert.deepEqual(groupNames("popular"), names.slice(2, 22));
  assert.deepEqual(groupNames("rising"), names.slice(2));
  const trends = names.map((topic) => ({ topic, id: "tag:" + topic, state: "rising" }));
  const board = Trends.matrixRanking({ discovery, trends }, { signal: "rising" }, Words, kinds);
  assert.deepEqual(board.trends.map((t) => t.topic), [...names.slice(2), ...names.slice(0, 2)]);
  assert.equal(board.ranks.get("tag:技术0"), 1);
  assert.deepEqual(groupNames("all"), names);
  assert.deepEqual(trends.map((t) => t.topic), names);
});

test("new and rising share board ranks, independent of heat, titles and search filters", () => {
  const entry = (name, state, current) => ({ name, state, current, sources: 1 });
  const discovery = [entry("New title", "emerging", 3), entry("New model", "emerging", 3),
    entry("Fast", "rising", 4), entry("Large", "rising", 19),
    entry("Back", "returning", 9), entry("Early", "watch", 1)];
  const topic = (name, state) => ({ id: "tag:" + name, topic: name, state });
  const trends = [topic("Large", "rising"), topic("Back", "new"), topic("Fast", "rising"),
    topic("New model", "new")];
  const board = (signal, filters) => Trends.matrixRanking({ discovery, trends }, { signal, ...filters }, Words);
  assert.deepEqual(board("all").trends, trends);
  assert.equal(board("all", { words: ["Early", "fast"] }).center.topic, "Fast");
  assert.equal(board("all", { words: ["Fast"], topic: "tag:Back" }).center.topic, "Back");
  assert.deepEqual(board("new").trends.map((row) => row.topic), ["New model", "Back"]);
  assert.equal(board("new").ranks.get("tag:New model"), 2);
  assert.equal(board("rising").center.topic, "Fast");
  assert.equal(board("rising", { query: "Large" }).ranks.get("tag:Large"), 2);
  assert.equal(Words.ranking(discovery, "popular")[0].name, "Large");
  assert.equal(Words.ranking(discovery, "watch")[0].name, "Early");
  assert.equal(Trends.matrixBadgeCopy({ state: "new", novelty: "returning" }).status, "✦ 再现");
  assert.equal(Trends.matrixBadgeCopy({ state: "new", novelty: "emerging" }).status, "✦ 档案首见");
});

test("default trends and co-terms put brands last while preserving raw heat and direct selection", () => {
  const kinds = new Map([["OpenAI", "机构"], ["Mistral", "品牌"], ["评测", "方法"]]);
  const trends = [...kinds.keys()].map(topic => ({ topic, id: "tag:" + topic }));
  const data = { trends, discovery: trends.map(({ topic }) => ({ name: topic, current: 1 })) };
  const rank = state => Trends.matrixRanking(data, { signal: "all", ...state }, Words, kinds);
  const board = rank({});
  assert.deepEqual(board.trends, [trends[2], trends[0], trends[1]]);
  assert.equal(board.ranks.get("tag:评测"), 3);
  assert.equal(board.center, trends[2]);
  assert.equal(rank({ topic: "tag:OpenAI" }).center, trends[0]);
  assert.equal(rank({ words: ["Mistral"] }).center, trends[1]);
  assert.deepEqual(rank({ query: "OpenAI" }).trends, [trends[0]]);
  const records = [{ terms: ["OpenAI", "评测"] }, { terms: ["OpenAI", "Mistral"] }];
  assert.deepEqual(Words.relatedWords(records, "推理", data.discovery, kinds).map(t => t.name),
    ["评测", "OpenAI", "Mistral"]);
});

test("specific co-terms count only joint events, once each, within the selected window", () => {
  const data = {
    window: "7d", basis: { as_of: "2026-05-09T00:00:00Z" },
    trends: [{ id: "tag:Company", topic: "Company", counts: { current: 2, previous: 1 } }],
    discovery: ["Company", "Field", "Model 2", "Tool", "Old"].map((name, i) =>
      ({ name, current: [2, 2, 2, 1, 0][i] })),
  };
  const rows = [
    { at: "2026-05-01T12:00:00Z", terms: ["Company", "Old"] },
    { at: "2026-05-02T00:00:00Z", terms: ["Company", "Field", "Tool", "Tool"] },
    { at: "2026-05-08T00:00:00Z", terms: ["Model 2", "Other"] },
    { at: "2026-05-09T00:00:00Z", terms: ["Company", "Model 2", "Field", "Noise"] },
  ];
  const kinds = new Map([["Model 2", "版本"], ["Tool", "工具"], ["Field", "领域"]]);
  const { related, traces } = Trends.topicTraces(rows, data, Words, kinds);
  assert.deepEqual(related.get("tag:Company"), [
    { name: "Model 2", count: 1, current: 2 },
    { name: "Tool", count: 1, current: 1 },
    { name: "Field", count: 2, current: 2 },
  ]);
  assert.deepEqual(traces.get("tag:Company"), [1, null, null, null, null, null, 1]);
});

test("glowing strokes break at missing bins, preserve isolated dots and flat tops", () => {
  const draw = (values) => Words.trace(values, (i) => 3 * i, (n) => 9 - n, 9);
  const line = draw([null, 0, 8, 8, 0, null, 5, null, 3, 4]);
  assert.equal(line.stroke, "M3,9 C4,6.333 5,1 6,1 L9,1 C10,1 11,6.333 12,9M24,6 C25,5.667 26,5.333 27,5");
  assert.equal(line.area.match(/Z/g).length, 2);
  assert.deepEqual(line.markers.filter((m) => m.lone), [{ cx: 18, cy: 4, peak: false, lone: true }]);
  assert.deepEqual(line.markers.filter((m) => m.peak), [{ cx: 9, cy: 1, peak: true, lone: false }]);
  assert.deepEqual(draw([null, null]), { stroke: "", area: "", markers: [] });
  assert.equal(draw([0, 0]).markers.some((m) => m.peak), false);
});

test("light trails follow the plotted cubic without crossing gaps or moving isolated points", () => {
  const values = [null, 0, 0, null, 7, null, 0, 12, 0, null, 8, 8];
  const x = i => i * 9, y = value => 12 - value;
  const trails = [];
  const path = Words.trace(values, x, y, 12, trails);
  assert.deepEqual(path, Words.trace(values, x, y, 12));
  assert.equal(trails.length, 2);
  const [hill, flat] = trails;
  assert.deepEqual(hill[0], [54, 12]);
  assert.deepEqual(hill.at(-1), [72, 12]);
  assert.deepEqual(hill[10], [63, 0]);
  assert.equal(hill.length, 21);
  for (let i = 0; i <= 10; i++) {
    const t = i / 10, u = 1 - t;
    // First cubic uses y control points 12, 8, 0, 0. The second is its mirror.
    const expected = 12 * u ** 3 + 24 * t * u ** 2;
    assert.ok(Math.abs(hill[i][0] - (54 + t * 9)) < 1e-8);
    assert.ok(Math.abs(hill[i][1] - expected) < 1e-8);
    assert.ok(Math.abs(hill[20 - i][1] - expected) < 1e-8);
  }
  assert.ok(flat.every(([cx, cy]) => cx >= 90 && cx <= 99 && Math.abs(cy - 4) < 1e-8));
  const none = [];
  Words.trace([null, 0, 0, null, 5, null], x, y, 12, none);
  assert.deepEqual(none, []);
});

test("curve handles stay inside their two real samples for every turning direction", () => {
  const values = [0, 1, 2, 9, 100];
  for (const a of values) for (const b of values) for (const c of values) {
    const samples = [a, b, c];
    const { stroke } = Words.trace(samples, (i) => i * 3, (v) => v, 0);
    const segments = [...stroke.matchAll(/C([\d.]+),([-\d.]+) ([\d.]+),([-\d.]+) ([\d.]+),([-\d.]+)/g)];
    for (const match of segments) {
      const [x1, y1, x2, y2, x, y] = match.slice(1).map(Number);
      const start = samples[x / 3 - 1];
      assert.deepEqual([x1, x2, y], [x - 2, x - 1, samples[x / 3]]);
      for (const v of [y1, y2]) assert.ok(v >= Math.min(start, y) && v <= Math.max(start, y));
      if ((b - a) * (c - b) <= 0) assert.equal(x === 3 ? y2 : y1, b);
    }
    assert.equal(segments.length, Number(a !== b) + Number(b !== c));
  }
});

const asOf = "2026-08-03T00:00:00Z";
const hit = (ago, title, terms = []) => ({
  at: new Date(Date.parse(asOf) - ago * 3600000).toISOString(), title, terms,
  url: "/posts/test/", source: "arxiv",
});

test("all lines share a peak, gaps remain null, cutoff and rolling boundaries count once", () => {
  const rows = [hit(48, "RAG"), hit(24, "RAG"), hit(24, "other"), hit(2, "RAG"),
    hit(0, "other"), hit(0, "RAG"), hit(0, "test", ["MCP"]), hit(-1, "MCP")];
  const { lines, totals } = Words.series(rows, ["RAG", "MCP"], asOf, "24h");
  assert.equal(totals.length, 48);
  assert.equal(lines[0].current, 3);
  assert.equal(lines[0].previous, 1);
  assert.equal(lines[0].values[24], 50);
  assert.equal(lines[0].values[25], null);
  assert.equal(lines[0].values[46], 100);
  assert.equal(lines[1].values[46], 0);
  assert.equal(lines[1].values[47], 33);
});

test("registered terms match the same evidence as the rankings, custom input is literal", () => {
  const rows = [hit(1, "storage", ["RAG"]), hit(2, "understanding RAG", ["LLM"]),
    hit(3, "storage and C++"), hit(4, "C++ in production"), hit(5, "AIGC")];
  const { lines } = Words.series(rows, ["RAG", "C++", "AI", ".*"], asOf, "7d");
  assert.deepEqual(lines.map((line) => line.current), [1, 2, 0, 0]);
});

test("a dormant topic never turns into a substring query when its last event ages out", () => {
  const rows = [hit(1, "Amazon SageMaker Canvas brings visual tools", ["Amazon SageMaker Canvas"])];
  const subjects = ["Amazon SageMaker", "Amazon SageMaker Canvas"];
  const result = Words.series(rows, [...subjects, "visual tools"], asOf, "30d", "count", subjects);
  assert.deepEqual(result.lines.map((line) => line.current), [0, 1, 1]);
  assert.deepEqual(result.lines.map((line) => line.custom), [false, false, true]);
});

test("compare parameters are bounded, reversible and leave ordinary trend links alone", () => {
  const query = "?window=7d&word=Claude+Code&word=C%2B%2B&word=RAG&word=RAG&word=%3Cx%3E&word=AI&word=fifth";
  const state = Trends.parseState(query);
  assert.deepEqual(state.words, ["Claude Code", "C++", "RAG", "AI"]);
  assert.deepEqual(Trends.parseState(Trends.serializeState(state)), state);
});

test("all published keyword ranks and matrix counts agree with each time series", async () => {
  const { readFile } = await import("node:fs/promises");
  const base = new URL("../../blog/static/data/stack-trends/", import.meta.url);
  const load = async (path) => JSON.parse(await readFile(new URL(path, base), "utf8"));
  const index = Trends.validateIndex(await load("index.json"));
  const chunks = await Promise.all(index.history.map((ref) => load(ref.path)));
  const rows = chunks.flatMap((item) => item.rows);
  for (const [name, ref] of Object.entries(index.windows)) {
    const data = Trends.validateWindow(await load(ref.path), name, index);
    const traces = Words.checkedTraces(rows, data);
    assert.equal(traces.size, data.discovery.length);
    for (const topic of data.trends) {
      const [line] = Words.series(rows, [topic.topic], data.basis.as_of, name).lines;
      assert.equal(line.previous, topic.counts.previous);
      assert.equal(line.current, topic.counts.current);
      assert.equal(topic.state, topic.comparison.state);
    }
    if (data.discovery.length) {
      const broken = structuredClone(data);
      broken.discovery[0].current++;
      assert.throws(() => Words.checkedTraces(rows, broken), /keyword totals/);
    }
  }
});

test("custom titles handle standalone words, letter case, empty input and Unicode dashes", () => {
  const rows = [hit(1, "AI in practice"), hit(2, "AIGC GPT‑5.6"), hit(3, "storage"), hit(4, "aI")];
  const result = Words.series(rows, ["AI", "GPT-5.6", "", "RAG"], asOf, "24h", "count");
  assert.deepEqual(result.lines.map((line) => line.current), [2, 1, 0, 0]);
  assert.equal(result.lines[0].values[0], null);
});

test("matrix links represent shared events within the current period only", () => {
  const trends = ["LLM", "RAG", "MCP"].map((topic, idx) => ({
    topic, id: "tag:" + topic, score: 90 - idx, counts: { current: 4, previous: 0 },
  }));
  const overlap = Trends.topicOverlap([
    hit(0, "one", ["LLM", "RAG", "RAG"]), hit(24, "two", ["RAG", "LLM"]),
    hit(25, "previous", ["LLM", "MCP"]), hit(-1, "future", ["LLM", "MCP"]),
  ], { trends, window: "24h", basis: { as_of: asOf } });
  const points = Trends.layoutMatrix(trends, 920, 600, "", null, overlap);
  assert.deepEqual(points.map((point) => point.shared), [null, 2, 0]);
  const selected = Trends.layoutMatrix(trends, 920, 600, "tag:MCP", null, overlap);
  assert.deepEqual(selected.map((point) => point.shared), [null, 0, 0]);
});

test("a missing baseline and an observed zero never receive the same label", () => {
  const line = { current: 3, previous: 0 };
  assert.equal(Words.countPair(line, { previous: { total: 0 }, current: { total: 3 } }), "— → 3");
  assert.equal(Words.countPair(line, { previous: { total: 18 }, current: { total: 3 } }), "0 → 3");
});

test("a gap may leave no qualifying topics in either index format", async () => {
  const { readFile } = await import("node:fs/promises");
  const url = new URL("../../blog/static/data/stack-trends/index.json", import.meta.url);
  const raw = JSON.parse(await readFile(url, "utf8"));
  raw.topics = {};
  raw.stats.topic_count = 0;
  for (const name of ["24h", "7d", "30d"]) {
    raw.windows[name].trend_count = 0;
    raw.stats.windows[name].trend_count = 0;
  }
  assert.deepEqual(Object.keys(Trends.validateIndex(raw).topics), []);
  delete raw.history;
  // A refreshed index without its keyword history is incomplete. Older
  // snapshots had neither field and remain valid even if no topic ranks.
  assert.throws(() => Trends.validateIndex(raw), /invalid trend data/i);
  delete raw.refresh_as_of;
  assert.deepEqual(Object.keys(Trends.validateIndex(raw).topics), []);
  raw.stats.topic_count = 1;
  assert.throws(() => Trends.validateIndex(raw), /count mismatch/);
});

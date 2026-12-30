import test from "node:test";
import assert from "node:assert/strict";
import { createRequire } from "node:module";

const require = createRequire(import.meta.url);
const R = require("../../blog/static/js/graph-relations.js");
const T = require("../../blog/static/js/trends.js");

const day = 86400000;
const end = Date.parse("2026-12-22T00:00:00Z"), start = end - day;
const term = (name, current, previous = 0) =>
  ({ id: "tag:" + name, topic: name, counts: { current, previous } });
const event = (i, terms, kind = "abstract") =>
  ({ at: new Date(start + i).toISOString(), terms, kind, url: "/posts/" + i + "/" });
const kinds = new Map([
  ["机构甲", "机构"], ["品牌乙", "品牌"], ["检索", "领域"], ["编程", "场景"], ["融合", "方法"], ["数据库", "领域"],
]);
const brand = term("品牌乙", 20), vendor = term("机构甲", 12);
const center = term("检索", 7, 1), task = term("编程", 4), method = term("融合", 3, 1);
const isolated = term("数据库", 18);
const trends = [brand, vendor, isolated, task, center, method];
const board = {
  trends, candidates: trends.map((item) => ({ name: item.topic })), preferred: [],
  ranks: new Map([[center.id, 3], [method.id, 7]]), label: "升幅榜",
};
const rows = [
  event(-day - 1, ["检索", "融合"]), event(-day, ["检索", "融合"]),
  event(0, ["检索", "编程", "检索", "机构甲"], "title"),
  event(1, ["检索", "编程"], "title"), event(2, ["检索", "编程"], "title"),
  event(3, ["检索", "编程"]), event(4, ["检索", "融合", "品牌乙"]),
  event(5, ["检索", "融合"]), event(day, ["检索", "融合"]), event(day + 1, ["检索", "融合"]),
];
const hits = R.indexEvidence(rows, { start, end }, [center, task, method]);
const overlaps = new Map([
  ["机构甲", new Map([["检索", 1], ["品牌乙", 20]])],
  ["检索", new Map([["机构甲", 1], ["编程", 4], ["融合", 3], ["稀有词", 1]])],
  ["编程", new Map([["检索", 4]])], ["融合", new Map([["检索", 3]])],
]);
const index = R.buildIndex(trends, overlaps, kinds, hits);

test("only display leads for the same history bytes, order and evidence level", () => {
  const chunks = [{ rows: [rows[2], rows[5]] }, { rows: [rows[7]] }];
  const refs = [{ sha256: "two" }, { sha256: "one" }];
  const lookup = (notes) => R.matchLeads(chunks, refs, JSON.stringify(notes));
  const leads = lookup({ one: ["导读甲"], two: ["只有标题", "导读乙"] });
  assert.equal(leads.get(rows[2]), undefined);
  assert.deepEqual(lookup({ two: [{ ask: "如何核实？" }, ""] }).get(rows[2]), { type: "ask", text: "如何核实？" });
  assert.equal(lookup({ two: [{ ask: "未核实的说法" }, ""] }).get(rows[2]), undefined);
  assert.equal(lookup({ two: ["", { ask: "如何核实？" }] }).get(rows[5]), undefined);
  assert.deepEqual(leads.get(rows[5]), { type: "note", text: "导读乙" });
  assert.deepEqual(leads.get(rows[7]), { type: "note", text: "导读甲" });
  const written = lookup({ two: [{ writer: "不可用" }, { writer: "怎样做对照？" }] });
  assert.equal(written.get(rows[2]), undefined);
  assert.deepEqual(written.get(rows[5]), { type: "writer", text: "怎样做对照？" });
  const prompts = lookup({ two: [{ prompt: "误用问题？" }, { prompt: "对照方法" }], one: [{ intro: "错误类型。" }] });
  assert.equal(prompts.get(rows[2]), undefined);
  assert.deepEqual(prompts.get(rows[5]), { type: "prompt", text: "对照方法" });
  assert.equal(prompts.get(rows[7]), undefined);
  const analysis = { ...rows[7], kind: "analysis" };
  assert.deepEqual(R.matchLeads([{ rows: [analysis] }], [{ sha256: "one" }],
    JSON.stringify({ one: [{ intro: "已有解读。" }] })).get(analysis), { type: "intro", text: "已有解读。" });
  assert.equal(leads.get({ ...rows[7] }), undefined);
  for (const notes of [null, { old: ["旧"] }, { one: ["错", "位"] }, { one: [123] }, { one: ["a".repeat(281)] }]) {
    assert.equal(lookup(notes).get(rows[7]), undefined);
  }
  assert.equal(R.matchLeads(chunks, refs, "{").get(rows[7]), undefined);
});

test("a brand search can find unranked words without changing an ambiguous scope", () => {
  assert.equal(R.searchBrands({ trends: [], candidates: [{ name: "机构甲" }] }, kinds, false), true);
  assert.equal(R.searchBrands({ trends: [task], candidates: [{ name: "机构甲" }] }, kinds, true), false);
  assert.equal(R.searchBrands(board, kinds, false), false);
  assert.equal(R.searchBrands(board, kinds, true), true);
  assert.equal(R.searchBrands({ trends: [], candidates: [] }, kinds, true), true);
});

test("central concepts outrank isolated popularity and link only to supported technical neighbours", () => {
  const view = R.project(board, index, {});
  assert.deepEqual(view.trends, [center, task, method, isolated]);
  assert.deepEqual(view.matrix, [center, method, task]);
  assert.equal(view.neighbours[0].supported, 3);
  assert.equal(view.neighbours[1].supported, 1);
  assert.deepEqual(view.candidates.map((row) => row.name), ["数据库", "编程", "检索", "融合"]);
  assert.equal(view.pair.target, method);
  assert.equal(T.matrixBadgeCopy({ showShared: true, kind: "场景", topic: "编程", shared: 4 }).title, "场景  编程");
  assert.deepEqual(R.project(board, index, { topic: isolated.id }).matrix, [isolated]);
});

test("a brand can be a centre by explicit request, never a technical neighbour", () => {
  const view = R.project(board, index, { topic: vendor.id, brands: true });
  assert.deepEqual(view.trends, [brand, vendor]);
  assert.deepEqual(view.matrix, [vendor, center]);
  assert.deepEqual(view.candidates.map((row) => row.name), ["品牌乙", "机构甲"]);
  assert.equal(view.ranks.get(brand.id), 1);
  assert.equal(R.project(board, index, { topic: brand.id }).center, center);
});

test("a search filters centres only, keeping actual edges and discovery positions", () => {
  const narrowed = { ...board, trends: [center] };
  const search = R.project(narrowed, index, { peer: task.id });
  assert.equal(search.pair.target, task);
  assert.deepEqual(search.preferred, [task, method]);
  assert.deepEqual(search.trends, [center]);
  assert.equal(R.project(narrowed, index, { peer: isolated.id }).pair.target, method);
  const discovery = R.project({ ...board, trends: [method, center] }, index, { signal: "rising" });
  assert.deepEqual(discovery.trends, [method, center]);
  assert.equal(discovery.label, "升幅榜");
  assert.equal(discovery.ranks.get(method.id), 7);
  assert.equal(R.project({ ...board, trends: [] }, index, {}).matrix.length, 0);
});

test("intersection precedes pagination and uses both complete, non-overlapping intervals", () => {
  const result = R.evidence(hits, center, { target: method });
  assert.equal(result.previous, 1);
  assert.deepEqual(result.current.map((row) => row.url), [day, 5, 4].map((n) => "/posts/" + n + "/"));
  assert.deepEqual(R.evidence(hits, method, { target: center }), result);
  assert.equal(R.evidence(hits, center).current.length, 7);
  assert.equal(R.evidence(hits, center, { target: task }).current.length, 4);
  assert.throws(() => R.indexEvidence(rows, { start, end }, [term("检索", 7, 2)]), /totals/);
  assert.throws(() => R.indexEvidence(rows.slice(2), { start, end }, [center]), /totals/);
  assert.throws(() => R.indexEvidence([{ at: "bad" }], { start, end }, [center]), /timestamp/);
});

test("hit targets follow the rendered curve and exclude empty sky and zero-count edges", () => {
  const attrs = { rank: 1, viewportWidth: 800, viewportHeight: 560, cellRadiusX: 32, cellRadiusY: 26 };
  const root = { ...attrs, id: "root", topic: "检索", isCenter: true, x: 400, y: 280 };
  const next = { ...attrs, id: "edge", topic: "融合", x: 120, y: 92, shared: 1, showShared: true };
  const dots = [root, next];
  const r = T.topologyRoute(root, next, 0);
  const at = k => (r.start[k] + 3 * r.firstControl[k] + 3 * r.secondControl[k] + r.end[k]) / 8;
  assert.equal(T.hitTestConnection(dots, at("x"), at("y")), next);
  assert.equal(T.hitTestConnection(dots, 0, 0), null);
  assert.equal(T.hitTestConnection([root, { ...next, shared: 0 }], at("x"), at("y")), null);
  assert.equal(T.hitTestConnection([], 0, 0), null);
});

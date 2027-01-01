import assert from "node:assert/strict";
import test from "node:test";
import { createRequire } from "node:module";
const require = createRequire(import.meta.url);
const insights = require("../../blog/static/js/model-insights.js");
const { rankedRows } = require("../../blog/static/js/model-board.js");

test("percentiles compare measured results, give ties their middle rank and invert errors", () => {
  const values = [20, null, undefined, 10, 10, NaN, 0, Infinity, 40];
  const { positions, count } = insights.percentiles(values, false);
  assert.equal(count, 5);
  assert.deepEqual([...positions], [[0, 0], [10, .375], [20, .75], [40, 1]]);
  const lower = insights.percentiles(values, true);
  assert.deepEqual([...lower.positions], [[0, 1], [10, .625], [20, .25], [40, 0]]);
  assert.equal(insights.percentiles([null, 2, undefined], true).positions.size, 0);
  assert.equal(insights.percentiles([6, 6], true).positions.get(6), .5);
});

test("a row never takes a different release's measurements or its license", () => {
  const rows = [{ name: "Model", score: 10 }, { name: "Model", score: 9 }, { name: "Other", score: 8 }];
  const revision = "b".repeat(40);
  const board = { rows, as_of: "2026-11-15", breakdown: {
    revision, as_of: "2026-11-15", rows: [null, null, ["Lab", "MIT", 1200, 1300, null]],
  } };
  const task = { key: "arena", url: "https://arena.ai/" };
  insights.register([task], { arena: board });
  const first = insights.profile(task, board, rows[0], 0);
  const last = insights.profile(task, board, rows[2], 2);
  assert.deepEqual(first.values, []);
  assert.equal(first.access.state, "unknown");
  assert.equal(insights.accessOf(rows[1]).state, "unknown");
  assert.deepEqual(last.values, [1200, 1300, null]);
  assert.equal(last.access.state, "open");
  assert.ok(last.source.endsWith(revision + "/text_style_control"));
  const spec = { arena: [{ name: "A", axes: [["a", "A", ""], ["b", "B", ""], ["c", "C", ""]] }] };
  const [panel] = insights.metrics("arena", board, spec);
  assert.equal(insights.comparable(panel, last).length, 0);
  assert.equal(insights.measured(panel, last).length, 2);
});

test("all panel offsets remain positional and cost uses this leaderboard's own median only", () => {
  const defs = { base: [
    { name: "A", axes: [["a", "A", ""], ["b", "B", ""]] },
    { name: "B", axes: [["c", "C", "%", true]] },
  ], other: "base" };
  const panels = insights.panelsOf(defs, "other");
  assert.equal(panels[1].axes[0].at, 2);
  assert.equal(panels[1].axes[0].lower, true);
  const b = { cost_unit: "video", rows: [{ p50_usd: 2 }, { p50_usd: null }, { p50_usd: .35 }] };
  assert.equal(insights.costAxis(b), null);
  const cost = insights.costAxis({ ...b, breakdown: {} });
  assert.equal(cost.name, "P50 成本 · 美元/条");
  assert.equal(cost.count, 2);
  assert.equal(cost.positions.get(.35), 1);
  assert.equal(cost.positions.get(2), 0);
  assert.equal(cost.positions.get(null), undefined);
});

test("license evidence is distinct from weight access and from a channel's label", () => {
  const card = "https://huggingface.co/google/example", sha = "a".repeat(40);
  const open = insights.access("", ["apache-2.0", false, sha], "https://example.com", card);
  assert.equal(open.state, "open");
  assert.equal(open.reference, card + "/tree/" + sha);
  const gated = insights.access("", ["gemma", "manual", sha], "https://example.com", card);
  assert.equal(gated.state, "weights");
  assert.match(gated.note, /需申请访问/);
  assert.equal(insights.access("open_source").state, "weights");
  assert.equal(insights.access("non_open").state, "unknown");
  assert.equal(insights.access("Proprietary").state, "closed");
  assert.equal(insights.access("cc-by-nc-4.0").state, "weights");
  assert.equal(insights.access("custom").state, "unknown");
  assert.equal(insights.access("", ["mit", false, "main"], "", card).state, "unknown");
  assert.equal(insights.access("", ["mit", false, sha], "", "https://example.org").state, "unknown");
  assert.equal(insights.catalogAccess({ offer: {} }).state, "unknown");
  assert.equal(insights.catalogAccess({ offer: { open_weight: true } }).state, "weights");
  assert.equal(insights.catalogAccess({ offer: { open_weight: false } }).label, "未开放权重");
  assert.equal(insights.licenseFilter(new URLSearchParams("license=__proto__")), "");
  assert.equal(insights.licenseFilter(new URLSearchParams("license=closed")), "closed");
  assert.equal(insights.licenseFilter(new URLSearchParams("license=all")), "");
});

test("a dark horse requires two complete rosters and a real jump, never a filtered position", () => {
  for (const pair of [[0, 3], [11, 6], [15, 10]]) assert.ok(insights.rankMotion(...pair));
  for (const pair of [[0, 4], [1, 1], [17, 11], [11, 9], [10, 5], [18, 0], [null, 1]]) {
    assert.equal(insights.rankMotion(...pair), false);
  }
  const list = Array.from({ length: 15 }, (_, i) => ({ name: "M" + i, score: 1100 - i }));
  const before = { source: "archive", rows: list.map(({ name, score }) => [name, score]) };
  assert.equal(insights.breakout(rankedRows(list, "video", before), before), undefined);
  const surprise = [{ name: "New", score: 1400 }, ...list];
  const current = rankedRows(surprise, "video", before);
  assert.equal(insights.breakout(current, before).item.name, "New");
  assert.equal(insights.breakout(current, undefined), undefined);
  assert.equal(insights.breakout(current.slice(0, 9), before), undefined);
  const duplicate = rankedRows([surprise[0], ...surprise], "video", before);
  assert.equal(insights.breakout(duplicate, before), undefined);
});

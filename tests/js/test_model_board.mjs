import assert from "node:assert/strict";
import { createHash } from "node:crypto";
import { readFileSync } from "node:fs";
import { createRequire } from "node:module";
import { runInNewContext } from "node:vm";
import test from "node:test";
import { announcements, compileEvents, coverage, eventLibrary, publisher, validateEvents } from "../../scripts/model_events.mjs";
import { candidates } from "../../scripts/find_cheer_series.mjs";
import { compileReadings, timeline } from "../../scripts/build_model_links.mjs";

const require = createRequire(import.meta.url);
const { seriesFor, chartYears, raceFor, modelInfo, scenes, chapters } = require("../../blog/static/js/model-moments.js");
const { heat, articleMatch, related, modelQuery, compact, rankedRows, matchingRows, previewRows, highlights, previousWeek } =
  require("../../blog/static/js/model-board.js");
const DAY = 86400;

test("cheer series are stable across versions and reject user content", () => {
  const registry = require("../../blog/static/js/model-family.js");
  for (const [name, expected] of [
    ["openai/GPT-7.1", "GPT"], ["ChatGPT-4o-latest", "GPT"], ["chatglm3", "GLM"],
    ["豆包-1.5", "Seed"], ["Doubao Seed 3.0", "Seed"], ["Dreamina Seedance 2.8", "Seedance"],
    ["Qwen/Qwen3-ASR-0.6B", "Qwen"], ["Mistralxyz", ""],
    ["QwQ-32B-Preview", "QwQ"], ["yi-vision", "Yi"], ["Yi (34B)", "Yi"],
    ["Yi-Chia Chen @ Fields Model", ""], ["InternLM2.5 20B Chat", "InternLM"],
    ["internvl2_5-26b", "InternVL"], ["MiniCPM-V 2.6", "MiniCPM"],
    ["合成 Ling-3", ""], ["Ling-flash-2.0", "Ling"], ["Ring-flash-2.0", "Ring"],
    ["inclusionAI/Ming-3.0-tts-0.5B", "Ming"], ["CogVLM2", "CogVLM"],
    ["混元3", "Hunyuan"], ["HunyuanImage 3.0", "Hunyuan"], ["HunyuanVideo-1.5", "Hunyuan"],
    ["通义千问3.5", "Qwen"], ["可灵 3.0", "Kling"], ["通义万相2.2", "Wan"],
    ["智谱 GLM-5.3", "GLM"], ["阶跃星辰 Step-5", "Step"], ["海螺 2.3", "Hailuo"],
    ["seededit-3.0", "SeedEdit"], ["Seed-2.1", "Seed"], ["seedance-3", "Seedance"],
    ["OpenAI/o3-mini", "OpenAI o"], ["openai/gpt-oss-20b", "GPT"], ["o3D", ""],
  ]) assert.equal(registry.familyOf(name), expected);
  const names = ["vendor/Polaris-4.7", "POLARIS-5", "灵犀2.3", "GPT-7", "@user", "Unknown",
    "https://example.org/", "my model", "Spam [x](y)", "Chat", "Old-5", "Test-5", "a/b/c/NotSafe-5"];
  const rows = names.map(name => ({ name }));
  const next = candidates({ arena: { rows }, image: { rows } }, ["old"]);
  const additions = next.filter(name => !registry.families.includes(name));
  assert.deepEqual(additions, ["Polaris", "灵犀"]);
  registry.register(additions);
  registry.register(["POLARIS", "GPT"]);
  assert.equal(modelInfo("polaris-6 (Pro)").family, "Polaris");
  assert.equal(modelInfo("灵犀-4").family, "灵犀");
  assert.equal(registry.families.filter(n => n.toLowerCase() === "polaris").length, 1);
});

test("week view compares the last release of the previous Monday–Sunday week", () => {
  const past = { as_of: "2026-12-27" };
  const recent = { as_of: "2026-12-31" };
  const board = { as_of: "2027-01-01", previous: recent, past_weeks: [past] };
  assert.equal(previousWeek(board), past);
  assert.equal(previousWeek({ ...board, as_of: "2027-01-04" }), recent);
  assert.equal(previousWeek({ ...board, as_of: "2027-01-11" }), undefined);
  assert.equal(previousWeek({ ...board, past_weeks: [] }), undefined);
  assert.equal(previousWeek({ as_of: "2026-12-28", previous: past }), past);
});

test("a score-only release compares labels and never mistakes unmatched profiles for new arrivals", () => {
  const snapshot = { as_of: "2026-12-23", source: "snapshot", rows: [["m-1", 900]] };
  const board = { as_of: "2026-12-30", previous: snapshot, arena_export: { checked: "2026-12-30" } };
  assert.equal(previousWeek(board), undefined);
  assert.equal(previousWeek({ ...board, cost_unit: "task" }), snapshot);
  const archive = { ...snapshot, source: "archive", rows: [["Two", 900], ["One", 700], ["Twin", 680]] };
  assert.equal(previousWeek({ ...board, previous: archive }), archive);
  const rows = ["One", "Two", "Twin", "Twin"].map((name, i) => ({ name, score: 1020 - i }));
  assert.deepEqual(rankedRows(rows, "arena", archive).map(r => r.movement?.kind),
    ["up", "down", undefined, undefined]);
});

test("annual builds prefer a verified release over a seed on the same day", () => {
  const seed = { names: ["B"], frames: [["2025-12-28", [0, 9]], ["2026-01-02", [0, 7]]] };
  const data = {
    as_of: "2026-01-07",
    rows: [{ name: "A", url: "https://arena.ai/model/a-1", score: 8, p50_usd: 0 }],
    previous: { as_of: "2026-01-02", source: "snapshot", rows: [["a-1", 6], ["retired", 3]] },
    past_weeks: [{ as_of: "2026-01-01", source: "archive", rows: [["B", 8]] }],
  };
  const record = timeline(data, seed);
  assert.deepEqual(record.names, ["B", "A", "retired"]);
  assert.deepEqual(record.frames, [
    ["2025-12-28", [0, 9]], ["2026-01-01", [0, 8]],
    ["2026-01-02", [1, 6, 2, 3]], ["2026-01-07", [1, 8]],
  ]);
  assert.equal(seriesFor(record, "2026").dates.length, 3);
  assert.equal(seriesFor(record, "2025").dates.length, 1);
  assert.deepEqual(chartYears(record), ["2026"]);
  assert.deepEqual(chartYears({ frames: [...record.frames, ["2027-01-01"]] }), ["2026"]);
  assert.deepEqual(chartYears({ frames: [...record.frames, ["2027-01-01"], ["2027-01-02"]] }),
    ["2027", "2026"]);
  assert.throws(() => timeline(data, { ...seed, frames: [["2026-02-01", [0, 1]]] }), /date/);
  assert.throws(() => timeline(data, { ...seed, frames: [["2025-01-02", [8, 1]]] }), /model/);
  assert.throws(() => timeline(data, { ...seed, frames: [["2025-01-02", [0]]] }), /observation/);
});

test("annual rankings retain gaps, skip ambiguous names and follow each source's tie policy", () => {
  const record = {
    names: ["A", "B", "A", "C"],
    frames: [
      ["2026-02-20", [0, 8, 1, 8, 3, 7]],
      ["2026-04-30", [0, 8, 2, 7, 3, 5]],
      ["2026-05-02", [3, 9, 1, 8, 0, 7]],
    ],
  };
  const stats = seriesFor(record, "2026", true);
  const { dates, all, leaders } = stats;
  assert.equal(dates.length, 3);
  assert.equal(raceFor(stats).paths.size, 3);
  assert.deepEqual(leaders.map(r => r?.name), ["A", undefined, "C"]);
  const points = name => all.find(r => r.name === name).points.map(p => [p.tick, p.rank]);
  assert.deepEqual(points("A"), [[0, 1], [2, 3]]);
  assert.deepEqual(points("B"), [[0, 1], [2, 2]]);
  assert.deepEqual(points("C"), [[0, 3], [1, 3], [2, 1]]);
  assert.equal(seriesFor(record, "2026", false).all.find(r => r.name === "B").points[0].rank, 2);
});

test("pilot identity keeps families, variants and actual numbered lines separate", () => {
  assert.equal(modelInfo("Qwen/Qwen3-ASR-1.7B-hf").family, "Qwen");
  assert.equal(modelInfo("ChatGPT-4o Latest").family, "GPT");
  assert.equal(modelInfo("Dola Seed 2.0 Pro").family, "Seed");
  assert.equal(modelInfo("豆包 2.0").family, "Seed");
  assert.equal(modelInfo("Seedance 2").family, "Seedance");
  assert.equal(modelInfo("文心一言 5.1").family, "ERNIE");
  assert.equal(modelInfo("Dreamina Seedance 2.6").family, "Seedance");
  assert.equal(modelInfo("claude-opus-4-6-thinking").version, 406);
  assert.equal(modelInfo("GLM-5.3 (Max)").version, 503);
  assert.equal(modelInfo("glm-5v-turbo").version, null);
  assert.deepEqual(modelInfo("Gemini 3.5 Flash-Lite").tiers, ["Flash", "Lite"]);
  assert.deepEqual(modelInfo("Gemini 4 Neon (xHigh)").tiers, ["xHigh"]);
  assert.deepEqual(modelInfo("imaginary-minimum").tiers, []);
  assert.equal(modelInfo("glmfoo-4.2").family, "");
  assert.equal(modelInfo("unrecognised/long-name-2").line, "");
});

test("a release can take the baton with a lower score and retain its original rank", () => {
  const stats = seriesFor({
    names: ["DeepSeek V4", "glm-5", "glm-5.1", "glm-5.3-max", "GLM-5.3 (Max)", "glm-5.3-flash"],
    frames: [
      ["2026-01-01", [0, 12, 1, 9]],
      ["2026-02-01", [0, 12, 1, 9, 2, 8]],
      ["2026-02-03", [0, 14, 3, 11, 1, 9, 2, 8]],
      ["2026-02-09", [0, 14, 4, 11, 5, 10, 2, 8, 1, 7]],
    ],
  }, "2026", false);
  const race = raceFor(stats, { query: "ＧＬＭ-5" });
  assert.equal(race.best.rank, 2);
  assert.equal(race.lowest, 5);
  const changes = race.events.filter(e => e.kind === "relay");
  assert.deepEqual(changes.map(e => [e.donor.name, e.entry.name, e.entry.rank]), [
    ["glm-5", "glm-5.1", 3], ["glm-5.1", "glm-5.3-max", 2],
  ]);
  assert.equal(race.events.some(e => e.kind === "debut" && e.entry.name === "GLM-5.3 (Max)"), false);
  assert.equal(raceFor(stats, { query: "5.1,5.3", tier: "Flash" }).best.rank, 3);
  assert.equal(raceFor(stats, { series: "GLM", tier: "Pro" }), null);
  assert.equal(raceFor(stats, { series: "GLM", sota: true }), null);
  assert.equal(raceFor(stats, { sota: true }).best.name, "DeepSeek V4");
  assert.equal(raceFor(stats, { unique: true }).frames[3].length, 2);
  assert.equal(raceFor(stats, { limit: 2 }).events.some(e => e.entry.name === "glm-5.1"), false);
  assert.equal(raceFor(stats, { query: "GLM 5.3 flash" }).positions[3], .5);
  assert.equal(raceFor(stats, { query: "glm5.1，DeepSeek" }).paths.size, 2);
  assert.equal(race.positions[1], 31 / 39);
});

test("passes, defence and new records require evidence and respect lower-is-better scores", () => {
  const stats = seriesFor({
    names: ["A", "B", "C", "D", "E"],
    frames: [
      ["2026-01-01", [0, 3, 1, 4, 2, 7, 3, 9]],
      ["2026-01-03", [1, 2, 0, 3, 2, 6, 3, 7]],
      ["2026-01-05", [1, 2, 3, 3, 2, 6, 0, 7]],
      ["2026-01-07", [0, 1, 2, 6, 3, 7, 1, 12]],
      ["2026-05-07", [1, 2, 4, 4, 0, 5]],
    ],
  }, "2026", true, true);
  const race = raceFor(stats);
  assert.equal(race.best.score, 1);
  assert.equal(race.worst.score, 12);
  assert.deepEqual(race.events.filter(e => e.kind === "pass").map(e => [e.entry.name, e.donor.name]),
    // The last two passes are on the same day and both remain searchable.
    [["B", "A"], ["D", "A"], ["A", "B"], ["C", "B"]]);
  assert.deepEqual(race.events.filter(e => e.kind === "record").map(e => e.previous), [3, 2]);
  assert.equal(race.events.filter(e => e.kind === "defend").length, 1);
  assert.equal(race.events.find(e => e.kind === "fall").entry.name, "B");
  assert.equal(race.events.find(e => e.kind === "rise").entry.name, "A");
  assert.equal(race.events.find(e => e.kind === "debut").entry.name, "E");
  assert.equal(race.events.some(e => e.kind === "pass" && e.tick === 4), false);
  assert.ok(race.featured.length <= 8);
  assert.equal(new Set(race.featured.map(e => e.tick)).size, race.featured.length);
});

test("watching a role preserves the field and real ranks, including a slower hand-off", () => {
  const stats = seriesFor({
    names: ["Claude Opus 4", "Qwen 3", "GPT 4", "GLM-5", "GLM-5.1", "GLM-5.3", "Gemini 3"],
    frames: [
      ["2026-01-01", [0, 40, 1, 30, 2, 20, 6, 16, 3, 10]],
      ["2026-01-02", [0, 40, 1, 30, 2, 20, 6, 16, 3, 10, 4, 9]],
      ["2026-01-03", [0, 40, 2, 32, 1, 30, 6, 16, 5, 13, 3, 10, 4, 9]],
      ["2026-01-04", [0, 40, 1, 36, 2, 32, 6, 16]],
    ],
  }, "2026", false);
  const watched = raceFor(stats, { unique: true, limit: 4, follow: "GLM" });
  assert.deepEqual(watched.frames.map(f => f.map(e => e.rank)), [
    [1, 2, 3, 5], [1, 2, 5, 6], [1, 2, 5, 7], [1, 2, 3, 4],
  ]);
  assert.deepEqual(watched.events.filter(e => e.kind === "relay").map(e => e.entry.name),
    ["GLM-5.1", "GLM-5.3"]);
  assert.equal(watched.events.every(e => e.entry.row.family === "GLM" || e.donor?.family === "GLM"), true);
  assert.equal(watched.frames[3].some(p => watched.following(p.row)), false);
  assert.equal(watched.frames[1][1], stats.frames[1][1]);
  const ordinary = raceFor(stats, { unique: true });
  assert.deepEqual(ordinary.featured.filter(e => e.kind === "pass").map(e => e.entry.row.family), ["GPT", "Qwen"]);
  assert.equal(ordinary.frames[1].length, 5);
  assert.equal(raceFor(stats, { series: "GLM" }).frames[1].length, 2);
});

test("tied observations, missing opponents and separated releases never imply an overtake", () => {
  const stats = seriesFor({
    names: ["A", "B", "C"],
    frames: [
      ["2026-01-01", [0, 30, 1, 30, 2, 28]],
      ["2026-01-02", [1, 32, 0, 30, 2, 30]],
      ["2026-01-03", [2, 32, 1, 32]],
      ["2026-05-03", [1, 50, 0, 31, 2, 30]],
    ],
  }, "2026", true);
  assert.equal(raceFor(stats).events.some(e => e.kind === "pass"), false);
});


test("an announcement never turns into a synthetic score, even between snapshots", () => {
  const record = {
    names: ["GLM-5", "GLM-5.1", "GLM-5.10", "GLM-5.3-Flash", "GLM-5.3 (Max)", "Gemini 4 Argon (High)", "Gemini 4 Carbon"],
    frames: [
      ["2026-02-10", [0, 150]],
      ["2026-02-20", [0, 160]],
      ["2026-04-08", [1, 161, 0, 159]],
      ["2026-08-19", [4, 162, 1, 161, 0, 160]],
      ["2026-08-27", [4, 160, 3, 159]],
      ["2026-11-02", [5, 166, 4, 160, 2, 133]],
      ["2026-12-16", [6, 170, 5, 165]],
    ],
  };
  const raw = JSON.stringify(record);
  const articles = coverage([
    { title: "GLM-5: an introduction", url: "/posts/field-notes/", date: "2026-02-11" },
    { title: "GLM-5: syndicated", url: "/posts/field-notes-z/", date: "2026-02-11" },
    { title: "GLM: a company name", url: "/posts/vendor/", date: "2026-02-10" },
    { title: "GLM-5", url: "https://third-party.invalid/", date: "2026-02-10" },
    { title: "GLM-5", url: "/posts/future/", date: "2026-12-30" },
  ]);
  const news = compileEvents(record, eventLibrary());
  const readings = compileEvents(record, articles);
  const stats = seriesFor({ ...record, news, readings }, "2026", false);
  const race = raceFor(stats);
  assert.equal(race.readings.length, 1);
  assert.equal(scenes(race, "report", 1)[0].url, "/posts/field-notes/");
  assert.ok(scenes(race, "", 2).every(e => e.kind !== "report"));
  const { events, frames } = raceFor(stats);
  assert.equal(JSON.stringify(record), raw);
  assert.equal(frames.length, record.frames.length);
  assert.equal(events.filter(e => e.kind === "report").length, 0);
  const first = events.find(e => e.kind === "launch");
  assert.equal(first.date, "2026-02-12");
  assert.equal(stats.dates[first.tick], "2026-02-20");
  assert.equal(first.entry.row.name, "GLM-5");
  assert.ok(events.filter(e => e.url).every(e => publisher(e.url)));
  assert.deepEqual(events.filter(e => e.kind === "launch").map(e => e.entry.name),
    ["GLM-5", "GLM-5.1", "GLM-5.3 (Max)", "GLM-5.3-Flash", "Gemini 4 Argon (High)", "Gemini 4 Carbon"]);
  const transfer = events.find(e => e.kind === "transfer");
  assert.equal(transfer.donor.name, "Gemini 4 Argon (High)");
  assert.equal(transfer.entry.name, "Gemini 4 Carbon");
  assert.equal(raceFor(stats, { query: "GLM-5.10" }).events.some(e => e.url), false);
  assert.equal(raceFor(stats, { tier: "Flash" }).events.filter(e => e.url).length, 1);
  assert.equal(raceFor(stats, { follow: "GLM" }).events.some(e => e.kind === "transfer"), false);
});

test("new families reuse the same scenes with only a model name and verified event", () => {
  const data = {
    sources: { news: "https://example.org/releases" },
    events: [{ date: "2026-04-01", kind: "price", model: "Polaris-2", note: "价格下降。", source: "news" }],
  };
  const record = { names: ["Polaris-2 (High)", "Polaris-2.3", "Polaris-2 Flash", "Polaris-2 Pro"],
    frames: [["2026-03-31", [0, 4, 1, 3, 2, 2, 3, 1]], ["2026-04-01", [0, 4, 1, 3, 2, 2, 3, 1]]] };
  const valid = data => validateEvents(data, "2026");
  const news = compileEvents(record, valid(data));
  assert.deepEqual(news[0].at(-1), [0]);
  const version = model => valid({ ...data, events: [{ ...data.events[0], model }] });
  assert.deepEqual(compileEvents(record, version("Polaris-23")), []);
  assert.deepEqual(compileEvents({ ...record, names: ["claude-opus-4-6", "Claude Opus 46"] },
    version("Claude Opus 4.6"))[0].at(-1), [0]);
  const race = raceFor(seriesFor({ ...record, news }, "2026", false));
  assert.equal(scenes(race, "power", 1)[0].entry.name, "Polaris-2 (High)");
  assert.throws(() => valid({ ...data, sources: { news: "javascript:alert(1)" } }));
  assert.throws(() => valid({ ...data, events: data.events.concat(data.events) }));
  for (const input of [{ date: "2026-02-29" }, { date: "2027-01-01" }, { note: "" }, { source: "missing" },
    { kind: "rumor" }, { kind: "transfer" }, { match: [] }]) {
    assert.throws(() => valid({ ...data, events: [{ ...data.events[0], ...input }] }));
  }
});

test("chapters rotate dated highlights, stay chronological and never isolate a rider", () => {
  const events = Array.from({ length: 37 }, (_, i) => ({
    tick: Math.floor(i / 2), kind: chapters.power[i % 3], entry: { row: { name: "Test " + i } },
  }));
  const race = { events, featured: [events[2]] };
  assert.deepEqual(scenes(race, "", 1), race.featured);
  const first = scenes(race, "power", 1);
  assert.equal(first.length, 8);
  assert.equal(new Set(first.map(e => e.tick)).size, 8);
  assert.deepEqual(new Set(first.map(e => e.kind)), new Set(chapters.power));
  assert.ok(first.every((e, i) => !i || first[i - 1].tick < e.tick));
  assert.notDeepEqual(scenes(race, "power", 2), first);
  assert.equal(race.events.length, 37);
});

test("sprite sheets load once per size and recover from either missing resolution", () => {
  const requests = [], draws = [];
  const world = {
    Image: class {
      constructor() { requests.push(this); }
      ready(width) { this.complete = true; this.naturalWidth = width; this.onload(); }
    },
    document: { createElement: () => ({
      getContext: () => ({ drawImage: (image, x, y, w) => draws.push([image.src, x / w, y / w]) }),
    }) },
  };
  const runtime = new URL("../../blog/static/js/model-racers.js", import.meta.url);
  runInNewContext(readFileSync(runtime, "utf8"), world);
  const paths = Array.from({ length: 8 }, (_, i) => ({ full: "f" + (i + 1), small: "s" + (i + 1) }));
  const app = world.AIStackRacers(paths, "arena", () => {});
  const q = { id: "qwq-32b", family: "QwQ" };
  const s = { id: "seedream-5", family: "Seedream" };
  const g = { id: "gpt-5", family: "GPT" };
  assert.equal(requests.length, 0);
  assert.equal(app.get(q, 14), null);
  requests[0].onerror();
  assert.equal(app.get(q, 15), null);
  assert.equal(app.get(q, 152), null);
  requests[1].ready(456);
  assert.equal(app.get(q, 14).width, 64);
  assert.equal(app.get(q, 152).width, 152);
  app.get(s, 152);
  requests[2].onerror();
  app.get(s, 152);
  requests[3].ready(192);
  assert.equal(app.get(s, 152).width, 64);
  assert.deepEqual(requests.map(x => x.src), ["s7", "f7", "f8", "s8"]);
  assert.deepEqual(draws.at(-1), ["s8", 1, 0]);
  app.get(g, 152, "win");
  requests[4].ready(1672);
  app.get(g, 152, "win");
  assert.deepEqual(draws.at(-1), ["f6", 10, 0]);
  app.get(g, 15, "win");
  // The expression requests the running pose as a placeholder during decoding.
  assert.deepEqual(requests.slice(4).map(i => i.src), ["f6", "f1"]);
  app.destroy();
  assert.ok(requests.every(r => !r.onload && !r.onerror));
});

test("family events stay within compatible tasks even if other tasks contain the same family", () => {
  const source = { names: ["MiniCPM-V 2.6", "SkyReels V4"],
    frames: [["2026-01-02", [0, 93, 1, 80]], ["2026-12-28", [1, 94, 0, 90]]] };
  const library = eventLibrary();
  const features = board => compileEvents(source, library, board)
    .filter(row => typeof row[5] === "string").map(row => row[2]);
  assert.deepEqual(features("video"), ["SkyReels-V3"]);
  assert.ok(features("vision").includes("MiniCPM-OCR"));
  assert.deepEqual(features("arena"), []);
  assert.deepEqual(features("image"), []);
});

test("speech notices rotate even when all map to the same first measured day", () => {
  const board = {
    names: ["IndexTeam/IndexTTS-2.5", "k2-fsa/OmniVoice"],
    frames: [["2026-12-29", [0, 82, 1, 79]], ["2026-12-30", [1, 84, 0, 82]]],
  };
  const library = eventLibrary();
  const spoken = key => compileEvents(board, library, key)
    .filter(([d, kind]) => d <= "2026-08-10" && ["tempo", "fade", "pronounce"].includes(kind));
  const news = spoken("tts-zh");
  assert.deepEqual(spoken("tts-en"), news);
  assert.deepEqual(news.map(e => [e[0], e[1], e[5]]), [
    ["2026-07-06", "fade", "OmniVoice"], ["2026-07-16", "pronounce", "OmniVoice"],
    ["2026-08-10", "tempo", "IndexTTS"],
  ]);
  for (const field of ["arena", "asr-zh", "video", "vision"]) assert.deepEqual(spoken(field), []);
  const stats = seriesFor({ ...board, news }, "2026", true);
  const race = raceFor(stats, {});
  const laps = [1, 2, 3].map(lap => scenes(race, "feature", lap));
  assert.ok(laps.every(clips => clips.length === 1 && clips[0].tick === 0));
  assert.deepEqual(laps.map(([e]) => e.kind), ["fade", "tempo", "pronounce"]);
  assert.deepEqual(stats.dates, board.frames.map(f => f[0]));
  assert.deepEqual(race.frames.map(frame => frame.map(p => p.score)), [[82, 79], [84, 82]]);
  assert.ok(!raceFor(stats, { query: "IndexTTS" }).events.some(e => e.product));
});

test("a product feature uses the family pilot and never adds a score or a dated sample", () => {
  const board = {
    names: ["GPT-6.3 Astra (Max)", "GLM-5.1"],
    frames: [["2026-12-11", [0, 83, 1, 81]], ["2026-12-15", [1, 86, 0, 84]]],
  };
  const library = eventLibrary();
  const news = compileEvents(board, library, "arena");
  const stats = seriesFor({ ...board, news }, "2026", false);
  const projection = raceFor(stats, {follow: "GPT"});
  const feature = projection.events.find(e => e.kind === "guide");
  assert.equal(feature.date, "2026-12-14");
  assert.equal(feature.product, "GPT");
  assert.equal(feature.model, "ChatGPT Skydive");
  assert.equal(feature.entry.rank, 2);
  assert.equal(stats.dates[feature.tick], "2026-12-15");
  assert.deepEqual(projection.frames.map(f => f.map(e => e.score)), [[83, 81], [86, 84]]);
  assert.equal(scenes(projection, "feature", 1).some(e => e.kind === "guide"), true);
  assert.equal(news.filter(e => e[1] === "launch" && e[0] === "2026-12-11").length, 1);
  assert.equal(compileEvents(board, library, "image").some(e => e[1] === "guide"), false);
  const glm = raceFor(stats, { series: "GLM" }).events.filter(e => e.product);
  assert.ok(glm.some(e => e.kind === "vision" && e.model === "GLM-5.4 Vision"));
  assert.ok(glm.every(e => e.product === "GLM"));
  for (const filters of [{ query: "GPT-6.3" }, { query: "GLM-5.1" }, { tier: "Max" }]) {
    assert.equal(raceFor(stats, filters).events.some(e => e.product), false);
  }
});

test("a frequent publisher cannot crowd out the other families on every lap", () => {
  const entries = [], lineup = ["GPT", "GLM", "Seed", "MiMo", "Qwen", "Kimi", "DeepSeek",
    "Hunyuan", "Step", "ERNIE", "Claude", "Gemini", "MiniMax", "Grok", "Mistral"];
  const push = (tick, family, kind) => entries.push({ tick, kind, entry: { row: { family } } });
  for (let tick = 0; tick < 50; ++tick) push(tick, "GPT", tick % 2 ? "fall" : "launch");
  lineup.slice(1).forEach((family, i) => push(50 + i, family, "debut"));
  push(65, "GLM", "vision");
  push(66, "DeepSeek", "search");
  const race = { events: entries, featured: [entries[0]], end: 66 };
  const opening = scenes(race, "", 1);
  assert.equal(new Set(opening.map(e => e.entry.row.family)).size, lineup.length);
  assert.equal(new Set(opening.map(e => e.tick)).size, opening.length);
  const later = [2, 3].flatMap(lap => scenes(race, "", lap));
  assert.deepEqual(new Set(later.map(e => e.entry.row.family)), new Set(lineup));
  assert.ok(later.every(e => entries.includes(e)));
  assert.deepEqual(scenes(race, "feature", 1).map(e => e.kind), ["vision", "search"]);
});

test("a product story is limited to its field and never creates a ranked edition", () => {
  const board = {
    names: ["DeepSeek-V4-Pro", "Seed 2.0 Pro", "Kling 4.0", "Wan 3.0", "Kimi K3", "Qwen3.8-Max", "GPT-6.3 Astra"],
    frames: [["2026-01-01", [0, 95, 1, 94]], ["2026-12-28", [0, 99, 1, 96, 2, 95, 3, 93, 4, 90, 5, 89, 6, 88]]],
  };
  const library = eventLibrary();
  const news = compileEvents(board, library, "arena");
  const products = news.filter(e => typeof e[5] === "string");
  assert.ok(products.some(([,, model,,, role]) => model === "Seed 2.1" && role === "Seed"));
  assert.ok(products.some(([,, model,,, role]) => model === "Kimi Agent Swarm" && role === "Kimi"));
  assert.ok(products.some(([, kind,,,, role]) => kind === "voice" && role === "Qwen"));
  assert.ok(!products.some(([, kind]) => kind === "motion"));
  const sameDay = products.filter(([d, kind]) => d === "2026-12-14" && kind === "guide");
  assert.deepEqual(new Set(sameDay.map(e => e[5])), new Set(["DeepSeek", "GPT"]));
  const video = compileEvents(board, library, "video").filter(e => typeof e[5] === "string");
  assert.ok(video.length > 0 && video.every(([, kind]) => kind === "motion"));
  assert.deepEqual(new Set(video.map(e => e[5])), new Set(["Kling", "Wan"]));
  const stats = seriesFor({ ...board, news }, "2026", true);
  assert.equal(stats.all.length, board.names.length);
  assert.equal(stats.all.some(e => e.name === "Seed 2.1"), false);
  const filtered = raceFor(stats, { follow: "DeepSeek" }).events.filter(e => e.product);
  assert.ok(filtered.some(e => e.kind === "search"));
  assert.ok(filtered.every(e => e.product === "DeepSeek"));
});

test("going missing is not retirement; a provider's different product and API dates survive", () => {
  const data = {
    names: ["chatgpt-4o-latest-20250326", "gpt-4o", "Claude Opus 4.1", "new"],
    frames: [
      ["2026-02-09", [0, 8, 1, 7, 2, 6]],
      ["2026-02-16", [1, 7, 2, 6, 3, 5]],
      ["2026-02-20", [1, 8, 0, 7]],
      ["2026-08-07", [1, 9]],
    ],
  };
  data.news = compileEvents(data, eventLibrary());
  const stats = seriesFor(data, "2026", false);
  const events = raceFor(stats).events.filter(e => e.url);
  assert.deepEqual(events.map(({ date, kind, tick }) => [date, kind, tick]),
    [["2026-02-13", "retire", 1], ["2026-02-17", "shutdown", 2]]);
  assert.ok(events.every(e => e.entry.name.startsWith("chatgpt-4o-latest")));
  assert.equal(raceFor(stats, { query: "Claude" }).events.filter(e => e.url).length, 0);
});

test("model lookup keeps source order, original positions and the exact configuration", () => {
  const rows = [
    { name: "Other", score: 91 },
    { name: "Claude Fable 5 (High)", score: 90 },
    { name: "Claude Fable 5.2 (Max)", score: 90 },
    { name: "Claude Opus 5.6 (Max)", score: 88 },
    { name: "Claude Opus 5.6 (High)", score: 87 },
  ];
  const arena = rankedRows(rows, "arena");
  const all = () => true;
  const match = q => matchingRows(arena, compact(q), all).map(r => r.position);
  assert.deepEqual(match("Ｆａｂｌｅ"), [2, 3]);
  assert.deepEqual(match("Fable5.2"), [3]);
  assert.deepEqual(match("opus5.6"), [4, 5]);
  assert.deepEqual(match("Opus-5.6 high"), [5]);
  assert.deepEqual(match("Opus 5.7"), []);
  assert.deepEqual(rankedRows(rows, "arc2").map(r => r.position), [1, 2, 2, 4, 5]);
  const heatRows = [4, 4, 1].map((count, i) => ({ name: String(i), count }));
  assert.deepEqual(rankedRows(heatRows).map(r => r.position), [1, 1, 3]);
});

test("a full model name stays in the preview even below newer variants and tied entries", () => {
  const rows = rankedRows([
    { name: "DeepSeek-V3.2", score: 97 },
    { name: "DeepSeek-V3.1", score: 96 },
    { name: "DeepSeek-V3 (0324)", score: 95 },
    { name: "DeepSeek-V3", score: 95 },
    { name: "DeepSeek-V3", score: 95, record: "second" },
  ], "arena");
  const preview = term => previewRows(rows, compact(term), 3).map(r => r.position);
  assert.deepEqual(preview("DeepSeek"), [1, 2, 3]);
  assert.deepEqual(preview("DeepSeek V3"), [1, 4, 5]);
  assert.deepEqual(preview("DeepSeek-V3.1"), [1, 2, 3]);
  assert.deepEqual(rows.map(r => r.position), [1, 2, 3, 4, 5]);
});

test("a size filter applies to every matching configuration without changing the index", () => {
  const index = rankedRows([
    { name: "Qwen Small", active: "3B" },
    { name: "Qwen Large", active: "22B" },
    { name: "Other", active: "22B" },
  ], "webdev");
  const found = matchingRows(index, compact("Qwen"), item => item.active === "22B");
  assert.deepEqual(found.map(row => row.position), [2]);
  assert.equal(index.length, 3);
});

for (const days of [7, 30]) {
  test("model heat, bins and comparisons use the same " + days + "-day cutoff", () => {
    const end = DAY * 90, start = end - days * DAY;
    const articles = [
      { url: "expired", models: ["Claude"], at: start - days * DAY - 1 },
      { url: "outside", models: ["GPT"], at: end + 1 },
      { url: "prior", models: ["Claude", "GPT"], at: start - days * DAY },
      { url: "priorOnly", models: ["Llama", "GPT"], at: start - 1 },
      { url: "current", models: ["Claude", "Claude", "GPT"], at: start },
      { url: "current", models: ["Claude", "GPT"], at: start - 1 },
      { url: "last", models: ["Claude", "Gemini"], at: end },
    ];
    const rows = heat({ end, articles }, days);
    assert.deepEqual(rows.map(r => [r.name, r.count, r.previous]), [
      ["Claude", 2, 1], ["Gemini", 1, 0], ["GPT", 1, 2],
    ]);
    assert.deepEqual(rows[0].docs.map(d => d.url), ["last", "current"]);
    assert.equal(rows[0].bins.length, days);
    assert.equal(rows[0].bins[0], 1);
    assert.equal(rows[0].bins.at(-1), 1);
    for (const row of rows) assert.equal(row.bins.reduce((n, v) => n + v, 0), row.count);
    assert.equal(heat({ end, articles: [] }, days).length, 0);
  });
}

test("movement respects publisher order, tied metric ranks, lower-is-better and missing history", () => {
  const rows = [
    { name: "A", score: 1 }, { name: "B", score: 1 },
    { name: "C", score: 2 }, { name: "D", score: 3 },
  ];
  const old = { rows: [["B", 1], ["C", 1], ["A", 1.7], ["E", 2]] };
  const summarize = key => rankedRows(rows, key, old)
    .map(({ position, movement: m }) => [position, m.from, m.delta, m.kind]);
  assert.deepEqual(summarize("asr-zh"), [
    [1, 3, 2, "up"], [1, 1, 0, "same"], [3, 1, -2, "down"], [4, 0, 0, "new"],
  ]);
  assert.deepEqual(summarize("asr-en"), [
    [1, 3, 2, "up"], [2, 1, -1, "down"], [3, 2, -1, "down"], [4, 0, 0, "new"],
  ]);
  assert.equal(rankedRows(rows, "asr-zh", old)[0].movement.score, 1.7);
  assert.ok(rankedRows(rows, "asr-zh").every(row => !row.movement));
});

test("distinct model profiles supersede labels only when both snapshots contain stable ids", () => {
  const rows = ["aa", "bb", "cc"].map((id, i) => ({
    name: i < 2 ? "Same model" : "Other", score: 4 - i,
    p50_usd: null, url: "https://arena.ai/leaderboard/models/" + id,
  }));
  const snapshot = { source: "snapshot", rows: [["bb", 4], ["cc", 3], ["aa", 2]] };
  assert.deepEqual(rankedRows(rows, "arena", snapshot).map(r => r.movement.delta), [2, -1, -1]);
  const archive = { source: "archive", rows: [["Same model", 3], ["Other", 2], ["other", 1]] };
  assert.ok(rankedRows(rows, "arena", archive).every(row => !row.movement));
});

test("top movers use absolute changes and best place on debut without relabelling the list", () => {
  const names = ["A", "B", "N", "D", "F", "M", "C"];
  const source = names.map((name, i) => ({ name, score: 10 - i }));
  const old = { rows: ["C", "D", "F", "A", "E", "B"].map((name, i) => [name, 6 - i]) };
  const all = rankedRows(source, "mmmu", old);
  const groups = highlights(all);
  assert.deepEqual(groups.up.map(r => r.position), [2, 1]);
  assert.deepEqual(groups.down.map(r => r.position), [7, 4, 5]);
  assert.deepEqual(groups.new.map(r => r.position), [3, 6]);
  assert.deepEqual(all.map(r => r.item.name), names);
});

test("heat counts a departed leader in the prior period and does not fabricate an empty baseline", () => {
  const snapshot = { end: 90 * DAY, articles: [
    { url: "before-1", models: ["X", "A"], at: 78 * DAY },
    { url: "before-2", models: ["X"], at: 79 * DAY },
    { url: "current", models: ["A", "B"], at: 89 * DAY },
  ] };
  const now = rankedRows(heat(snapshot, 7));
  assert.deepEqual(now.map(r => [r.position, r.movement.kind, r.movement.from]),
    [[1, "up", 2], [1, "new", 0]]);
  snapshot.articles.splice(0, 2);
  assert.ok(rankedRows(heat(snapshot, 7)).every(r => !r.movement));
});

test("the build preserves article order, exact matches and continuations using only verified local records", () => {
  const docs = Array.from({ length: 9 }, (_, i) => ({
    url: i === 8 ? "/other/" : "/posts/doc-" + i + "/", summary: "example " + i,
    title: (i === 7 ? "GPT-4.1" : "GPT-4") + " test " + i, source: "arxiv", date: "2026-12-0" + (i + 1),
  }));
  const catalog = {
    schema_version: "pagefind_result_catalog_v1", summary_codepoints: 120,
    source_fragment_tree_sha256: "b".repeat(64), record_count: docs.length,
    records: Object.fromEntries(docs.map((row, i) => ["zh_111111" + i, row])),
    basis: { basis_schema_version: "repository_build_basis_v1", code_sha: "a".repeat(40), content_sha: "b".repeat(40) },
  };
  const boards = { arena: { rows: ["GPT-4", "GPT-4 (original)", "GPT-4.1"].map(name => ({ name })) } };
  const { index, pages } = compileReadings(boards, catalog);
  for (const [hash, json] of pages) assert.equal(createHash("sha256").update(json).digest("hex"), hash);
  const load = hash => JSON.parse(pages.get(hash));
  const [first, directory] = index.arena;
  const { hashes, slots } = load(directory);
  assert.deepEqual(slots, [0, 0, 1]);
  assert.equal(first, hashes[0]);
  const page = load(first);
  assert.equal(page.total, 7);
  assert.deepEqual(page.docs, docs.slice(3, 7).reverse());
  assert.deepEqual(load(page.more), docs.slice(0, 3).reverse());
  assert.deepEqual(load(hashes[1]).docs, [docs[7]]);
  assert.equal(load(hashes[1]).more, null);
  assert.throws(() => compileReadings(boards, { ...catalog, record_count: 1 }));
});

function evidence(titles, name, key = "arena") {
  return related(titles.map(title => ({ title, match: articleMatch(title) })), { name }, key);
}

test("a scientist's name does not recommend an unrelated paper for Claude", () => {
  const titles = ["Claude Shannon: Scientific Aspects of Juggling (1993) [pdf]",
    "关于CLAUDE‑SHANNON的资料", "Claude Elwood Shannon", "Claude E. Shannon and Claude Sonnet"];
  const res = evidence(titles, "Claude Opus 5.6");
  assert.equal(res.label, "同系列文章");
  assert.deepEqual(res.docs.map(row => row.title), [titles[3]]);
  assert.deepEqual(evidence(titles.slice(0, 3), "Claude").docs, []);
  assert.equal(evidence(["Claude Shannon on Qwen3"], "Qwen3").docs.length, 1);
});

test("a name takes priority over its family, with no cross-version substring match", () => {
  const res = evidence(["OpenAI", "GPT-4.1", "GPT-4o", "GPT-40", "GPT‑4. A review"], "GPT-4 (0613)");
  assert.equal(res.label, "标题含模型名");
  assert.deepEqual(res.docs.map(d => d.title), ["GPT‑4. A review"]);
  assert.equal(evidence(["Claude Opus 4.65"], "Claude Opus 4.6 (Max)").label, "同系列文章");
  assert.equal(evidence(["Qwen 3.5 VS GPT‑5.6 Sol"], "GPT-5.6 Sol w/o tools", "mmmu").docs.length, 1);
  assert.equal(evidence(["关于Gemini 3.5 Flash的发布"], "Gemini 3.5 Flash").docs.length, 1);
});

test("brand-only, unrelated tasks and generic HF model names do not imply a hit", () => {
  const result = evidence(["OpenAI", "Claude", "GPT-4o", "ASR challenge"], "openai/gpt-transcribe", "asr-en");
  assert.equal(result.label, "相关任务文章");
  assert.deepEqual(result.docs.map(d => d.title), ["ASR challenge"]);
  assert.equal(evidence(["multilingual chat"], "modulate/multilingual", "asr-zh").docs.length, 0);
  assert.equal(evidence(["model Qwen3-ASR for speech recognition"], "Qwen/Qwen3-ASR-1.7B-hf", "asr-zh").label, "同系列文章");
  assert.equal(evidence(["Text to speech synthesis"], "team/unknown", "tts-en").docs.length, 1);
  assert.equal(evidence(["多模态图文推理"], "unknown", "mmmu").docs.length, 1);
  assert.equal(evidence(["OpenAI", "Anthropic"], "Claude Opus 4.6 (High)").docs.length, 0);
});

test("search links retain version information across provider path and tool annotations", () => {
  assert.equal(modelQuery("GPT-5.6 Sol w/o tools"), "GPT-5.6 Sol");
  assert.equal(modelQuery("Qwen/Qwen3-ASR-1.7B-hf"), "Qwen3-ASR-1.7B");
  assert.equal(modelQuery("modulate/multilingual"), "modulate/multilingual");
  assert.equal(modelQuery("GPT-4o (2024-08-06)"), "GPT-4o");
});

const directory = require("../../blog/static/js/model-catalog.js");
const billing = require("../../blog/static/js/model-prices.js");

test("distinguishes model size, active weights, effective size, context, and quantization", () => {
  for (const [name, size, active] of [
    ["Qwen3.5-0.8B", "0.8B", ""],
    ["Qwen3.8-2.4T-A95B-FP8", "2.4T", "95B"],
    ["qwen4-35b-a3b:batch", "35B", "3B"],
    ["Agent-Venus-125BA6B", "125B", "6B"],
    ["Hunyuan-A13B-Instruct", "", "13B"],
    ["GLM-4-32B-0414-128K", "32B", ""],
    ["DeepSeek-V4.1-Flash-1214", "", ""],
    ["OpenELM-270M", "270M", ""],
    ["wav2vec2-xls-r-300m", "300M", ""],
    ["Eagle2-1B", "1B", ""],
    ["data2vec-audio-base-10m", "", ""],
    ["data2vec-audio-large-10m", "", ""],
    ["metaclip-b16-400m", "", ""],
    ["DFN2B-CLIP-ViT-L-14-39B", "", ""],
    ["finemath-ablation-3plus-160B", "", ""],
    ["GneissWeb.7B_ablation_model_on_350B_FineWeb.seed3", "", ""],
    ["SAE-Res-Qwen3.5-35B-A3B-Base-W128K-L0_100", "", ""],
    ["gemma-scope-2b-pt-res", "", ""],
    ["Qwen3-235B-A22B-Eagle3", "", ""],
    ["eagle3_qwen3_14b_ttt7", "", ""],
    ["dflash_qwen3_14b_block7", "", ""],
    ["dspark_gemma4_12b_block7", "", ""],
    ["LTX-2-19b-IC-LoRA-Depth-Control", "", ""],
    ["KVzap-mlp-Qwen3-32B", "", ""],
    ["Model-128K-Q4_K_M", "", ""],
    ["Flex-code-2x7B-1T", "", ""],
    ["Ling-mini-base-2.0-20T", "", ""],
    ["Emo_1b14b_130B", "", ""],
    ["OLMoE-1B-7B-0924", "", ""],
    ["T5Gemma-9B-2B", "", ""],
    ["Llama 4 Maverick 17B 128E Instruct", "", ""],
    ["Infinity-Instruct-3M-0613-Llama3-70B", "70B", ""],
    ["Qwen2.5-7B-Instruct-1M", "7B", ""],
    ["bitnet-b1.58-2B-4T", "2B", ""],
    ["GPT-5.4", "", ""],
  ]) assert.deepEqual(directory.specification(name), { size, active });
  assert.deepEqual(directory.specification("gemma-3n-E2B-it"), { size: "", active: "", effective: "2B" });
  assert.equal(directory.bandOf(""), "unknown");
  assert.equal(directory.bandOf("800M"), "small");
  assert.equal(directory.bandOf("7B"), "7");
  assert.equal(directory.bandOf("999B"), "100");
  assert.equal(directory.bandOf("1T"), "1000");
  assert.equal(directory.bandOf("1550M"), "1");
  assert.notEqual(directory.normalize("Qwen3.5B"), directory.normalize("Qwen35B"));
});

test("training corpus and host size stay out of the model's parameter filters", () => {
  const cards = require("../../blog/data/model_sizes.json");
  const ahn = "ByteDance-Seed/AHN-DN-for-Qwen-2.5-Instruct-14B";
  const repo = { items: [ahn, "ByteDance-Seed/AHN-new-for-Qwen-14B"] };
  const [module, unknown] = directory.flatten({ "ByteDance-Seed": repo }, cards);
  assert.equal(directory.label(module), "组件 51.1M");
  assert.equal(directory.label(unknown), "");
  for (const row of [module, unknown]) {
    assert.equal(row.band, "unknown");
    assert.ok(!directory.accepts(row, "size:14B"));
    assert.ok(!directory.accepts(row, "size:51.1M"));
    assert.ok(directory.accepts(row, "size:unknown"));
  }
  const resolve = directory.cardIndex(cards);
  assert.equal(resolve("finemath-ablation-3plus-160B").size, "3.21B");
  assert.equal(resolve("GneissWeb.7B_ablation_model_on_350B_FineWeb.seed3").size, "7B");
  assert.equal(resolve("other/finemath-ablation-3plus-160B").size, "");
  const image = resolve("Qwen-Image-2.1");
  assert.equal(directory.label(image), "视觉生成组件 7B");
  assert.ok(!directory.accepts(image, "size:7B"));
  const next = resolve("Qwen3.8-Flash-Next-FP8");
  assert.equal(directory.label(next), "主干 125B · 激活 6B · N-gram 嵌入 51B · MTP 4B");
  assert.ok(directory.accepts(next, "active:6B"));
  assert.ok(!directory.accepts(next, "size:125B"));
});

test("model cards override rounded sizes and never leak to similarly named editions", () => {
  const cards = require("../../blog/data/model_sizes.json");
  const resolve = directory.cardIndex(cards);
  const qwen = resolve("qwen3.5-35b-a3b");
  assert.equal(directory.label(qwen), "总量 35B · 激活 3B");
  assert.equal(directory.label(resolve("Qwen3-30B-A3B")), "总量 30.5B · 激活 3.3B");
  assert.equal(directory.label(resolve("DeepSeek R1")), "总量 671B · 激活 37B");
  assert.equal(directory.label(resolve("DeepSeek-R1 (0528)")), "");
  assert.equal(directory.label(resolve("other/DeepSeek-R1")), "");
  assert.equal(directory.label(resolve("DeepSeek-R1-Distill-Qwen-1.5B")), "标称 1.5B");
  assert.equal(directory.label(resolve("Ling-mini-base-2.0-20T")), "总量 16B · 激活 1.4B");
  assert.equal(directory.label(resolve("FlexOlmo-7x7B-1T")), "总量 33B");
  assert.equal(directory.label(resolve("OLMoE-1B-7B-0125")), "总量 7B · 激活 1B");
  assert.ok(directory.accepts(qwen, "size:35B"));
  assert.ok(directory.accepts(qwen, "active:3B"));
  assert.ok(!directory.accepts(qwen, "size:3B"));
  assert.ok(directory.accepts(resolve("DeepSeek-V4.1-Flash"), "size:unknown"));
  assert.match(directory.cardLink(qwen), /^https:\/\/huggingface.co\/Qwen\/Qwen3.5-35B-A3B\/blob\/[0-9a-f]{40}\/README\.md$/);
  assert.ok(directory.cardLink(resolve("DeepSeek-V4-Pro-Base")).includes("/DeepSeek-V4-Pro/blob/"));
  const shared = directory.cardIndex({ "org/A-2": {size: "3B"}, "other/A-2": {size: "5B"} });
  assert.equal(shared("A-2").size, "");
  assert.equal(shared("org/A-2").size, "3B");
});

test("different publisher and router IDs have separate rates and independent model card evidence", () => {
  const id = "deepseek-ai/DeepSeek-R1";
  const data = {
    "deepseek-ai": { items: [id, id + "-0528", id + "-Distill-Qwen-1.5B"] },
    OpenRouter: { items: [{id: "deepseek/deepseek-r1", input: 0.3, output: 1.2, context: 4096}] },
  };
  const rows = directory.flatten(data, { [id]: { size: "671B", active: "37B" } });
  assert.deepEqual(rows.map(r => r.size), ["671B", "", "1.5B", ""]);
  assert.ok(rows.every(row => row.org === "DeepSeek"));
  assert.equal(rows[0].link, "https://huggingface.co/" + id);
  assert.equal(rows[3].link, "https://openrouter.ai/deepseek/deepseek-r1");
  assert.equal(rows[0].offer, null);
  assert.equal(directory.priceText(rows[3].offer), "入 $0.3 · 出 $1.2");
  assert.equal(directory.priceText({ input: null, output: 0 }), "按实际路由计价");
  assert.equal(directory.priceText({ request: .04, input: 0, output: 0 }), "$0.04 / 次");
  assert.throws(() => directory.flatten({ invalid: { items: ["../outside"] } }));
});

test("uncached input length selects only one billable tier", () => {
  const tier = { basis: "qwen", input: 1, output: 2, band: "0<Token≤32K" };
  const second = { ...tier, band: "32K<Token≤1M" };
  assert.equal(billing.covers(tier, 32768), true);
  assert.equal(billing.covers(tier, 32769), false);
  assert.equal(billing.covers(second, 32768), false);
  assert.equal(billing.covers(second, 32769), true);
  assert.equal(billing.covers(second, 1048576), true);
  assert.equal(billing.covers(second, 1048577), false);
  assert.equal(billing.estimate(tier, 20000, 5000), .03);
  assert.notEqual(billing.matchName("X (720p)"), billing.matchName("X (1080p)"));
  assert.notEqual(billing.matchName("Qwen3.5-0.8B"), billing.matchName("Qwen3.5-0.8B-Base"));
});

test("API cost estimates preserve per-second, minute, token, character and image denominators", () => {
  for (const [basis, input, output, qty, billable, expected] of [
    ["qwen-asr", null, 0.000035, 10, 0, 0.021],
    ["qwen-tts", null, 0.13, 5000, 0, 0.065],
    ["live", null, 0.02, 3, 0, 0.06],
    ["wan-t2v", null, 0.15, 5, 0, 0.75],
    ["happywan-video-generation", 0.31, 0.59, 10, 0, 5.90],
    ["omni", null, 12, 10, 0, 0.69504],
    ["image", 10, 20, 2000, 1000, 0.04],
    ["qwen-image-generation-and-editing", 0.008, 0.024, 2, 4, 0.112],
  ]) {
    assert.ok(Math.abs(billing.estimate({ basis, input, output, tokens: 5792 }, qty, billable) - expected) < 1e-10, basis);
  }
  const sheets = require("../../blog/data/model_prices.json");
  for (const entry of Object.values(sheets)) for (const rate of entry.rates) {
    assert.ok(billing.types[rate.basis]);
    assert.match(billing.rateDescription(rate), /\$|免费/);
    assert.ok(Number.isFinite(billing.estimate(rate, 1, 1)));
  }
});

test("image-to-video and edit tasks prefer relevant subjects over unrelated products", () => {
  const res = evidence(["Gemini 大语言模型", "视频编辑的速度", "图生视频模型"], "Gemini Omni", "i2v");
  assert.deepEqual(res.docs.map(r => r.title), ["视频编辑的速度", "图生视频模型"]);
});

test("reviewed public model cards have a revision, no submitted prices or benchmark scores", () => {
  const card = { id: "sample-lab/speech-2B", issue: 716, checked: "2026-12-21",
    revision: "d".repeat(40), retained: false, score: 99, input: 8 };
  const flatten = item => directory.flatten({ Reviewed: { items: [item] } })[0];
  const row = flatten(card);
  assert.equal(row.link, "https://huggingface.co/sample-lab/speech-2B");
  assert.equal(row.source, "publisher");
  assert.equal(row.review.issue, 716);
  assert.equal(row.offer, null);
  assert.equal(row.score, undefined);
  assert.equal(row.checked, card.checked);
  assert.throws(() => flatten({ ...card, revision: "../release" }));
  assert.throws(() => flatten({ ...card, issue: "716/unknown" }));
});

test("the official notice index includes unranked models and blocks third-party publishers", () => {
  const updates = require("../../blog/static/js/model-updates.js");
  const notices = announcements(eventLibrary());
  assert.ok(notices.length > 300);
  assert.ok(notices.every(r => updates.kinds[r.kind] && publisher(r.url) === r.vendor));
  for (const q of ["Grok 5 Beta", "Grok5", "grok-5-beta"]) {
    const { filtered, counts } = updates.filter(notices, { q, date: "2026-12-31", type: "release" });
    assert.equal(filtered[0].url, "https://spacexsi.com/news/grok-5");
    assert.equal(filtered[0].kind, "preview");
    assert.equal(counts.release, 1);
  }
  for (const url of ["https://spacexsi.com.other/news/grok-6", "https://latent.space/p/news",
    "https://github.com/QwenLM/fan", "https://openai.com:123/release", "http://openai.com/news"]) {
    assert.throws(() => announcements([{ ...notices[0], url }]));
  }
});

test("Grok uses the high rate for every token at the exact prompt threshold", () => {
  const row = { name: "grok-5-beta", basis: "grok-api", input: 1, output: 3, beta: true,
    cached: .1, threshold: 256000, band: "short", context: 576000 };
  const upper = { ...row, band: "long", input: 2, output: 6 };
  assert.ok(billing.covers(row, 255999));
  assert.equal(billing.covers(row, 256000), false);
  assert.equal(billing.covers(upper, 255999), false);
  assert.ok(billing.covers(upper, 256000));
  assert.ok(billing.covers(upper, 574000, 2000));
  assert.equal(billing.covers(upper, 574001, 2000), false);
  assert.equal(billing.covers(row, 255999, 2000), true);
  assert.equal(billing.estimate(upper, 500000, 2000), 1.012);
  assert.equal(billing.estimate(upper, 256000, 1000), .518);
  assert.match(billing.details(row), /五折.*256,000.*576,000/);
});

test("long prompts use only explicitly covered tariffs without widening standard prices", () => {
  const base = { basis: "short" };
  const grok = { basis: "grok-api", context: 576000, threshold: 256000, band: "long" };
  const qwen = { basis: "qwen-thinking", band: "256K<Token≤1M" };
  assert.equal(billing.inputLimit([base]), 272000);
  assert.equal(billing.inputLimit([base, grok]), 576000);
  assert.equal(billing.inputLimit([base, grok, qwen]), 1048576);
  assert.equal(billing.inputLimit([qwen, { ...grok, context: 2000000 }]), 2000000);
  for (const basis of ["short", "base", "peak", "off-peak", "glm", "standard", "minimax"]) {
    assert.equal(billing.covers({ basis }, 272000), true);
    assert.equal(billing.covers({ basis }, 272001), false);
  }
  assert.equal(billing.covers(qwen, 262144), false);
  assert.equal(billing.covers(qwen, 262145), true);
  assert.equal(billing.covers(qwen, 500000), true);
  assert.equal(billing.covers({ basis: "qwen-tts" }, 500000), true);
});

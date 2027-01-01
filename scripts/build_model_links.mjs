// Resolve the exact same title/family/task matches as model-board.js once, at
// build time. The browser needs four summaries, not the full search catalogue.
import { createHash } from "node:crypto";
import { existsSync, readFileSync } from "node:fs";
import { resolve } from "node:path";
import { fileURLToPath } from "node:url";
import board from "../blog/static/js/model-board.js";
import annual from "../blog/static/js/model-moments.js";
import { announcements, compileEvents, coverage, eventLibrary } from "./model_events.mjs";
import search from "../blog/static/js/search.js";

const sha = data => createHash("sha256").update(data).digest("hex");

export function compileReadings(boards, catalog) {
  const records = Object.values(search.validateCatalog(catalog).records)
    .filter(row => /^\/posts\/[^/?#]+\/$/.test(row.url))
    .map(row => ({ ...row, match: board.articleMatch(row.title) }))
    .sort((a, b) => b.date.localeCompare(a.date));
  const pages = new Map(), index = {};
  function add(data) {
    const json = JSON.stringify(data), digest = sha(json);
    pages.set(digest, json);
    return digest;
  }
  for (const [key, { rows }] of Object.entries(boards)) {
    if (!/^[a-z0-9-]+$/.test(key)) throw Error("Invalid board id");
    const cache = new Map(), ids = new Map();
    const slots = rows.map(item => {
      const query = board.modelQuery(item.name);
      if (cache.has(query)) return cache.get(query);
      const { label, docs } = board.related(records, item, key);
      const links = docs.map(({ title, source, date, url, summary }) => ({ title, source, date, url, summary }));
      const more = links.length > 4 ? add(links.slice(4)) : null;
      const digest = add({ label, total: links.length, docs: links.slice(0, 4), more });
      if (!ids.has(digest)) ids.set(digest, ids.size);
      cache.set(query, ids.get(digest));
      return ids.get(digest);
    });
    // Show the winner with one small request. The complete lookup table is
    // necessary only when someone selects a different model or a deep link.
    const hashes = [...ids.keys()];
    index[key] = [hashes[0], add({ slots, hashes })];
  }
  // The index contains only task keys and SHA-256 digests.
  // Neither article text nor model names are interpolated into the HTML.
  return { index, pages, readings: coverage(records) };
}

// An annual file is fetched only when its chart is open. Keep every observed
// position (including equal scores and ambiguous display names) in source order.
export function timeline(data, seed = { names: [], frames: [] }) {
  const names = [...seed.names];
  const positions = new Map(names.map((name, i) => [name, i]));
  const frames = new Map(seed.frames);
  const profiles = new Map(data.rows.filter(r => "p50_usd" in r)
    .map(r => [r.url.split("/").pop(), r.name]));
  function frame(stamp, pairs, byProfile = false) {
    const values = [];
    for (const [model, score] of pairs) {
      const name = byProfile ? profiles.get(model) || model : model;
      if (!positions.has(name)) {
        positions.set(name, names.length);
        names.push(name);
      }
      values.push(positions.get(name), score);
    }
    frames.set(stamp, values);
  }
  for (const past of [...(data.past_weeks || []), data.previous]) {
    if (past) frame(past.as_of, past.rows, past.source === "snapshot");
  }
  frame(data.as_of, data.rows.map(r => [r.name, r.score]));
  const ordered = [...frames].sort(([a], [b]) => a.localeCompare(b));
  if (ordered.at(-1)[0] !== data.as_of) throw Error("Historical date exceeds current board");
  for (const [stamp, values] of ordered) {
    if (new Date(stamp).toISOString().slice(0, 10) !== stamp || values.length % 2) {
      throw Error("Invalid annual observation");
    }
    for (let i = 0; i < values.length; i += 2) {
      const id = values[i];
      if (!Number.isInteger(id) || !names[id] || !Number.isFinite(values[i + 1])) {
        throw Error("Invalid annual model or score");
      }
    }
  }
  return { names, frames: ordered };
}

function main() {
  // File access to the output directory stays in the hardened Python builder.
  const source = readFileSync(new URL("../blog/data/model_benchmarks.json", import.meta.url), "utf8");
  const boards = JSON.parse(source);
  const library = eventLibrary();
  const { index, pages, readings } = compileReadings(boards, JSON.parse(readFileSync(0, "utf8")));
  const years = {};
  for (const [key, data] of Object.entries(boards)) {
    const path = new URL("../data/model-history/2026/" + key + ".json", import.meta.url);
    const record = timeline(data, existsSync(path) ? JSON.parse(readFileSync(path, "utf8")) : undefined);
    if (!annual.chartYears(record).length) continue;
    record.news = compileEvents(record, library, key);
    record.readings = compileEvents(record, readings);
    const page = JSON.stringify(record);
    years[key] = sha(page);
    pages.set(years[key], page);
  }
  const releases = announcements(library);
  const prices = JSON.parse(readFileSync(new URL("../blog/data/model_prices.json", import.meta.url), "utf8"));
  const grok = prices["Grok API"];
  for (const entry of releases) {
    if (entry.vendor !== "SpaceXSI · xAI") continue;
    const api = entry.model.toLowerCase().replaceAll(" ", "-");
    const match = grok.rates.find(rate => rate.name === api && rate.band === "short");
    if (!match) continue;
    const high = grok.rates.find(rate => rate.name === api && rate.band === "long");
    if (!high) throw Error("Missing long-context tariff");
    entry.api = { id: api, context: match.context, beta: match.beta, source: grok.source,
      checked: grok.checked, retained: grok.retained, threshold: match.threshold,
      input: match.input, output: match.output,
      tiers: [match, high].map(({ input, cached, output }) => [input, cached, output]) };
    if (api === "grok-5-beta") entry.api.docs = "https://docs.grok.com/developers/models/grok-5-beta";
  }
  const body = JSON.stringify(releases);
  const updates = sha(body);
  pages.set(updates, body);
  const newest = releases.find(r => ["launch", "preview", "open"].includes(r.kind));
  const latest = newest && { date: newest.date, model: newest.model, kind: newest.kind };
  const basis = sha(source);
  process.stdout.write(JSON.stringify({ basis, index, years, updates, latest, pages: [...pages] }));
}

if (process.argv[1] && resolve(process.argv[1]) === fileURLToPath(import.meta.url)) main();

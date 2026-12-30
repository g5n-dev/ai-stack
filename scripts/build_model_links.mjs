// Resolve the exact same title/family/task matches as model-board.js once, at
// build time. The browser needs four summaries, not the full search catalogue.
import { createHash } from "node:crypto";
import { readFileSync } from "node:fs";
import { resolve } from "node:path";
import { fileURLToPath } from "node:url";
import board from "../blog/static/js/model-board.js";
import search from "../blog/static/js/search.js";

const sha = data => createHash("sha256").update(data).digest("hex");

export function compileReadings(boards, catalog) {
  const records = Object.values(search.validateCatalog(catalog).records)
    .filter(row => /^\/posts\/[^/?#]+\/$/.test(row.url))
    .map(row => ({ ...row, match: board.normal(row.title) }))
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
  return { index, pages };
}

function main() {
  // File access to the output directory stays in the hardened Python builder.
  const source = readFileSync(new URL("../blog/data/model_benchmarks.json", import.meta.url), "utf8");
  const { index, pages } = compileReadings(JSON.parse(source), JSON.parse(readFileSync(0, "utf8")));
  const basis = sha(source);
  process.stdout.write(JSON.stringify({ basis, index, pages: [...pages] }));
}

if (process.argv[1] && resolve(process.argv[1]) === fileURLToPath(import.meta.url)) main();

// Only the validated public benchmark rows and reviewed series registry
// are eligible. A visitor's text, article title or search is never input.
import { readFileSync } from "node:fs";
import { resolve } from "node:path";
import { fileURLToPath } from "node:url";
import model from "../blog/static/js/model-family.js";

export function candidates(boards, baseline) {
  const names = new Map(model.families.map(name => [name.toLowerCase(), name]));
  const existing = new Set(baseline);
  for (const board of Object.values(boards)) for (const { name } of board.rows) {
    if (model.familyOf(name)) continue;
    const label = model.candidate(name), key = label.toLowerCase();
    if (!label || names.has(key) || existing.has(key)) continue;
    names.set(key, label);
  }
  return [...names.values()];
}

if (process.argv[1] && resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  const read = file => JSON.parse(readFileSync(new URL(file, import.meta.url), "utf8"));
  const legacy = read("../config/model-cheer-baseline.json");
  const boards = read("../blog/data/model_benchmarks.json");
  process.stdout.write(JSON.stringify(candidates(boards, legacy.unclassified)));
}

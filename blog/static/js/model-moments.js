/* Pure projections of dated public releases. A version hand-off marks a
   first observation, not a vendor release or a claim of higher performance. */
(function (root) {
  "use strict";

  const { families, familyOf } = typeof AI_STACK_BROWSER === "undefined" &&
    typeof module === "object" && module.exports ? require("./model-family.js") : root.AIStackFamily;
  const variants = ["Flash", "Pro", "Ultra", "Max", "Turbo", "Plus", "Mini", "Lite",
    "Nano", "xHigh", "High", "Medium", "Low", "Thinking", "Fast", "Preview"];
  const palette = ["#55efdc", "#b199ff", "#ffc16b", "#68b6ff", "#ff8eb4", "#a5ed80",
    "#fe884f", "#62d8ff", "#ed9bff", "#fae686", "#a6beff", "#88f0b2", "#ff9d89"];
  const clean = s => s.normalize("NFKC").toLowerCase().replace(/[\s\-_()‑]/g, "");
  const variantRe = variants.map(v => new RegExp("(?:^|[^a-z])" + v + "(?:$|[^a-z])", "i"));
  function modelInfo(name) {
    const short = name.normalize("NFKC").replace(/^[\w.-]+\//, "").trim();
    const family = familyOf(short), tag = family.toLowerCase();
    const tiers = variants.filter((v, i) => variantRe[i].test(short));
    // The same display name can change case or punctuation. Group only
    // explicit numbered releases for events. Never join their score paths.
    const match = /^([a-z]+)(?:[- ](opus|fable|sonnet|haiku|image))?[- ]?(?:v|m)?(\d{1,2})(?:[.-](\d{1,2}))?(?=$|[^a-z0-9.])/i.exec(short);
    let line = "", version = null;
    if (match && family && match[1].toLowerCase() === tag) {
      line = family + (match[2] ? "-" + match[2].toLowerCase() : "");
      version = Number(match[3]) * 100 + Number(match[4] || 0);
    }
    return { family, tiers, line, version, search: clean(name) };
  }
  function chartYears(source) {
    const counts = new Map();
    for (const [stamp] of source.frames) {
      const year = stamp.slice(0, 4);
      counts.set(year, (counts.get(year) || 0) + 1);
    }
    return [...counts.keys()].filter(year => counts.get(year) > 1).sort().reverse();
  }
  function seriesFor(source, year, ties, lower = false) {
    const dates = [], leaders = [], models = new Map(), frames = [], records = new Map();
    const better = (a, b) => lower ? a < b : a > b;
    let record;
    for (const [date, frame] of source.frames) {
      if (!date.startsWith(year + "-")) continue;
      const tick = dates.length, seen = new Map();
      dates.push(date);
      let rank = 0;
      for (let i = 0; i < frame.length; i += 2) {
        const name = source.names[frame[i]], score = frame[i + 1];
        if (!i || !ties || score !== frame[i - 1]) rank = i / 2 + 1;
        const id = name.toLowerCase();
        seen.set(id, seen.has(id) ? null : { name, tick, rank, score });
      }
      const entries = [];
      for (const [id, point] of seen) {
        if (!point) continue;
        if (!models.has(id)) {
          const slot = models.size;
          models.set(id, {
            id, name: point.name, ...modelInfo(point.name), points: [], value: 0,
            slot, color: palette[slot % palette.length], record: false,
          });
        }
        const row = models.get(id);
        row.points.push(point);
        row.value += 1 / point.rank;
        if (!row.peak || better(point.score, row.peak.score)) row.peak = point;
        entries.push({ row, ...point });
      }
      const winner = entries.find(e => e.rank === 1);
      // Even an ambiguous leader's score sets a floor for later records.
      if (record === undefined || better(frame[1], record)) {
        if (winner && tick) {
          records.set(tick, { ...winner, previous: record });
          winner.row.record = true;
        }
        record = frame[1];
      }
      leaders.push(winner?.row);
      frames.push(entries);
    }
    const all = [...models.values()].sort((a, b) => b.value - a.value);
    const firstSeen = new Map();
    for (const row of models.values()) {
      if (!firstSeen.has(row.search)) firstSeen.set(row.search, row.points[0].tick);
      row.firstSeen = firstSeen.get(row.search);
    }
    const available = families.filter(f => all.some(r => r.family === f));
    const tiers = variants.filter(v => all.some(r => r.tiers.includes(v)));
    return { dates, all, frames, leaders, records, lower, better, families: available, tiers };
  }

  // Resolve the representative at the first observed date of each version
  // before applying a top-N clipping window. Entering that window alone
  // must never be mistaken for the launch of a new release.
  function handoffs(rows) {
    const lines = new Map(), relays = new Map();
    for (const row of rows) {
      if (!row.line) continue;
      if (!lines.has(row.line)) lines.set(row.line, new Map());
      const versions = lines.get(row.line);
      const prev = versions.get(row.version)?.points[0], point = row.points[0];
      if (!prev || prev.tick > point.tick || (prev.tick === point.tick && point.rank < prev.rank)) {
        versions.set(row.version, row);
      }
    }
    for (const versions of lines.values()) {
      const sorted = [...versions.values()].sort((a, b) => a.version - b.version);
      for (let i = 1; i < sorted.length; i++) {
        const current = sorted[i];
        for (let j = i - 1; j >= 0; j--) {
          if (sorted[j].points[0].tick < current.points[0].tick) {
            relays.set(current, sorted[j]);
            break;
          }
        }
      }
    }
    return relays;
  }
  // A rank drop, an absent sample and a provider retirement are different
  // things. These hand-checked notices are scoped to exact, dated services.
  // Preserve the announcement date, even if the next board is a week later.
  const anthropic = "https://platform.claude.com/docs/en/about-claude/model-deprecations";
  const retirements = [
    ["2026-02-13", /^chatgpt4olatest(?:20250326)?$/, "GPT-4o",
      "GPT-4o 从 ChatGPT 常规对话退场。部分工作区的自定义 GPT 仍有过渡期。",
      "https://help.openai.com/en/articles/20001051-retiring-gpt-4o-and-other-chatgpt-models", "retire"],
    ["2026-02-17", /^chatgpt4olatest(?:20250326)?$/, "chatgpt-4o-latest",
      "OpenAI 关闭这个 API 别名，其他 GPT-4o 接口各有时间表。",
      "https://developers.openai.com/api/docs/deprecations/"],
    ["2026-02-19", /^claude37sonnet20250219/, "Claude 3.7 Sonnet"],
    ["2026-04-20", /^claude3haiku20240307/, "Claude 3 Haiku"],
    ["2026-06-15", /^claudeopus420250514/, "Claude Opus 4"],
    ["2026-06-15", /^claudesonnet420250514/, "Claude Sonnet 4"],
    ["2026-08-05", /^claudeopus4120250805/, "Claude Opus 4.1"],
    ["2026-11-30", /^claudesonnet4520250929/, "Claude Sonnet 4.5"],
    ["2026-12-15", /^gemini4argon(?:high)?$/, "Gemini 4 Argon",
      "Gemini API 不再向新项目开放 Argon，原项目的调用转向 Carbon。",
      "https://ai.google.dev/gemini-api/docs/deprecations", "transfer"],
  ];
  function officialEvents(stats, eligible, first, end) {
    const events = [];
    for (const [date, pattern, model, note, url, kind = "shutdown"] of retirements) {
      if (date < stats.dates[first] || date > stats.dates[end]) continue;
      let entry;
      for (const row of eligible) {
        if (!pattern.test(row.search)) continue;
        for (const p of row.points) {
          if (stats.dates[p.tick] > date) break;
          if (!entry || entry.tick < p.tick || (entry.tick === p.tick && p.rank < entry.rank)) entry = { ...p, row };
        }
      }
      if (!entry) continue;
      const tick = stats.dates.findIndex(d => d >= date);
      const donor = kind === "transfer" ? entry.row : null;
      const receiver = donor && stats.frames[tick].find(e => /^gemini4carbon/.test(e.row.search) && eligible.has(e.row));
      events.push({ kind, weight: 90, tick, date, entry: receiver || entry,
        donor: receiver ? donor : null, model, url: url || anthropic,
        note: note || "Anthropic 在 Claude API 上退役了这个版本。" });
    }
    return events;
  }

  // Follow keeps the other competitors in the field. In a hand-off, show
  // the outgoing version only when the board actually lists it that day.
  function findDonor(frame, row) {
    const exact = frame.find(e => e.row === row);
    if (exact) return exact;
    const aliases = frame.filter(e => e.row.search === row.search);
    return aliases.length === 1 ? aliases[0] : null;
  }
  function raceFor(stats, { series = "", tier = "", query = "", limit = 20,
    sota = false, unique = false, follow = "" } = {}) {
    const terms = query.split(/[,，、]/).map(clean).filter(Boolean);
    const eligible = stats.all.filter(row => (!series || row.family === series) &&
      (!tier || row.tiers.includes(tier)) && (!sota || row.record) &&
      (!terms.length || terms.some(t => row.search.includes(t))));
    const included = new Set(eligible), relays = handoffs(eligible);
    const following = row => follow && (row.family === follow || row.id === follow);
    const frames = stats.frames.map((frame, tick) => {
      const list = [], seen = new Set();
      for (const entry of frame) {
        const { row } = entry;
        if (!included.has(row) || (unique && seen.has(row.family))) continue;
        if (row.family) seen.add(row.family);
        list.push(entry);
        if (list.length === limit) break;
      }
      if (!follow) return list;
      // Reserve at most two places, keeping the best opponent and the
      // original, possibly non-consecutive, public ranks intact.
      const group = frame.filter(e => included.has(e.row) && following(e.row));
      if (!group.length) return list;
      const incoming = group.find(e => e.row.firstSeen === tick && relays.has(e.row));
      const outgoing = incoming && findDonor(group, relays.get(incoming.row));
      const guests = new Set([incoming || group[0]]);
      if (outgoing && limit > 2) guests.add(outgoing);
      const field = list.filter(e => !guests.has(e)).slice(0, Math.max(0, limit - guests.size));
      return [...field, ...guests].sort((a, b) => a.rank - b.rank);
    });
    const first = frames.findIndex(f => f.length);
    if (first < 0) return null;
    let end = frames.length - 1;
    while (!frames[end].length) end--;
    const times = stats.dates.map(d => Date.parse(d) / 86400000);
    const span = times[end] - times[first];
    const positions = times.map(t => span ? (t - times[first]) / span : .5);
    const paths = new Map(), events = [];
    const run = new Map();
    let best, worst, lowest = 1, count = 0;
    for (let tick = first; tick <= end; tick++) {
      const frame = frames[tick];
      if (!frame.length) continue;
      count++;
      const last = frames[tick - 1] || [];
      const contiguous = tick > first && times[tick] - times[tick - 1] <= 45;
      const today = [];
      const recent = new Map((contiguous ? last : []).map(e => [e.row, e]));
      function add(kind, weight, entry, previous = null, donor = null) {
        today.push({ kind, weight, tick, entry, previous, donor });
      }
      for (const entry of frame) {
        const { row, rank, score } = entry;
        if (!paths.has(row)) paths.set(row, []);
        paths.get(row).push(entry);
        if (!best || stats.better(score, best.score)) best = entry;
        if (!worst || stats.better(worst.score, score)) worst = entry;
        lowest = Math.max(lowest, rank);
        const prior = recent.get(row);
        const record = stats.records.get(tick);
        if (record?.row === row) add("record", 100, entry, record.previous);
        if (row.firstSeen === tick && tick > 0) {
          const donor = relays.get(row);
          if (donor) {
            const observed = findDonor(stats.frames[tick], donor);
            add("relay", 94, entry, null, observed?.row || donor);
          }
          else if (!record || rank !== 1) add("debut", rank === 1 ? 84 : 64, entry);
        }
        // A measured pass can happen anywhere in the pack. Both racers
        // must be present twice with a strict score inversion. Ties and
        // merely appearing in the selected window do not imply a pass.
        // If several rivals were passed together, name the one that had
        // been furthest ahead. In particular this preserves a lead change.
        let overtaken, wasAhead = Infinity;
        if (prior && prior.rank > rank) for (const other of frame) {
          const before = recent.get(other.row);
          if (before && before.rank < wasAhead && stats.better(before.score, prior.score) &&
              stats.better(score, other.score)) {
            overtaken = other;
            wasAhead = before.rank;
          }
        }
        if (overtaken) add("pass", rank === 1 ? 93 : 88, entry, prior, overtaken.row);
        else if (entry === frame[0] && rank === 1 && contiguous && last.length &&
            last[0].row !== row && !record && row.points[0].tick < tick) add("lead", 78, entry);
        if (rank === 1) {
          const streak = prior?.rank === 1 ? (run.get(row) || 1) + 1 : 1;
          run.set(row, streak);
          if (streak === 2 || streak % 5 === 0) add("defend", 58, entry, streak);
        }
        if (prior && prior.rank - rank >= 3) add("rise", 46 + Math.min(9, prior.rank - rank), entry, prior);
        if (prior && rank - prior.rank >= 3) add("fall", 46 + Math.min(9, rank - prior.rank), entry, prior);
      }
      if (tick === first && !today.length) add("start", 70, frame[0]);
      today.sort((a, b) => Number(!!following(b.entry.row)) - Number(!!following(a.entry.row)) ||
        b.weight - a.weight || a.entry.rank - b.entry.rank);
      // Include the most important move of each type, preserving distinct
      // relays. A new name cannot stand in for a measured overtake.
      const kinds = new Set();
      for (const event of today) {
        if (!kinds.has(event.kind) || event.kind === "relay") events.push(event);
        kinds.add(event.kind);
      }
    }
    // Product notices concern a service, even when another version
    // represents its family in the leaderboard. They never add a score.
    events.push(...officialEvents(stats, included, first, end));
    events.sort((a, b) => a.tick - b.tick || b.weight - a.weight);
    // Auto-play dwells on a few moments spread across real dates. All other
    // observations remain accessible using the slider and the event log.
    const featured = [];
    const subject = follow ? events.filter(e => following(e.entry.row) || (e.donor && following(e.donor))) : [];
    const moments = follow ? subject : events;
    const ordered = [...moments].sort((a, b) => b.weight - a.weight || a.tick - b.tick);
    const reel = ["relay", "pass", "record", "shutdown", "debut", "defend", "fall"];
    // Let the audience see both sides of a genuine reversal. The pair
    // must trade places twice in the same month-long window.
    if (!series && !terms.length && !follow) {
      const passes = events.filter(e => e.kind === "pass");
      for (const a of passes) {
        const reply = passes.find(b => b.tick > a.tick && times[b.tick] - times[a.tick] <= 30 &&
          a.entry.row === b.donor && b.entry.row === a.donor);
        if (reply) { featured.push(a, reply); break; }
      }
    }
    // When watching a single lineage show each handoff, even close ones.
    if (series || terms.length || follow) {
      for (const event of follow ? subject : events) {
        if (event.kind === "relay" && featured.length < 8 && !featured.some(e => e.tick === event.tick)) featured.push(event);
      }
    }
    for (const kind of reel) {
      if (featured.length === 8) break;
      if (featured.some(e => e.kind === kind)) continue;
      const event = ordered.find(e => e.kind === kind &&
        !featured.some(p => Math.abs(positions[p.tick] - positions[e.tick]) < .065));
      if (event) featured.push(event);
    }
    for (const event of ordered) {
      if (featured.length === 8) break;
      if (!featured.some(p => Math.abs(positions[p.tick] - positions[event.tick]) < .065)) featured.push(event);
    }
    featured.sort((a, b) => a.tick - b.tick);
    return { stats, frames, first, end, best, worst, lowest, count, positions, times,
      paths, events: moments, featured, following, filtered: !!(series || tier || terms.length || sota) };
  }
  const api = { chartYears, seriesFor, raceFor, modelInfo };
  if (typeof AI_STACK_BROWSER === "undefined" && typeof module === "object" && module.exports) {
    module.exports = api;
  } else root.AIStackMoments = api;
})(globalThis);

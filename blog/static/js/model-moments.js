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
    const ids = source.names.map(n => n.toLowerCase());
    let record;
    for (const [date, frame] of source.frames) {
      if (!date.startsWith(year + "-")) continue;
      const tick = dates.length, seen = new Map();
      dates.push(date);
      let rank = 0;
      for (let i = 0; i < frame.length; i += 2) {
        const name = source.names[frame[i]], score = frame[i + 1];
        if (!i || !ties || score !== frame[i - 1]) rank = i / 2 + 1;
        const id = ids[frame[i]];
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
    const resolve = indexes => indexes.map(i => models.get(ids[i])).filter(Boolean);
    const resolveDates = entries => (entries || []).filter(([date]) => date.startsWith(year + "-") && date <= dates.at(-1))
      .map(([date, kind, model, note, url, ids, to = []]) =>
        ({ date, kind, model, note, url, product: typeof ids === "string" ? ids : "",
          rows: typeof ids === "string" ? all.filter(row => row.family === ids) : resolve(ids),
          to: resolve(to) }));
    return { dates, all, frames, leaders, records, lower, better, families: available, tiers,
      news: resolveDates(source.news), readings: resolveDates(source.readings) };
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
  // A public announcement has its own calendar date. The playhead uses
  // the next measured snapshot (or the last one in a filtered range).
  // This never adds a row, interpolates a score or infers a shutdown.
  function datedEvents(stats, included, first, end, allowProducts, items) {
    const events = [];
    for (const info of items) {
      const { date, kind, model, note, url, product } = info;
      if (product && !allowProducts) continue;
      const rows = info.rows.filter(row => included.has(row));
      if (!rows.length) continue;
      let tick = first;
      while (tick < end && stats.dates[tick] < date) tick++;
      let entry = stats.frames[tick].find(e => rows.includes(e.row));
      if (!entry) {
        // Play the announcement as a guest, outside the ranked field.
        // Keep the nearest real observation only as a drill-down target.
        let distance = Infinity;
        for (const row of rows) for (const p of row.points) {
          const d = Math.abs(tick - p.tick);
          if (d < distance) { distance = d; entry = { ...p, row }; }
        }
      }
      const receiver = info.to.length && stats.frames[tick].find(e => included.has(e.row) && info.to.includes(e.row));
      const weight = kind === "report" ? 45 : ["launch", "open", "price"].includes(kind) ? 85 : 80;
      events.push({ kind, weight, tick, date, entry: receiver || entry,
        donor: receiver ? entry.row : null, model, url, note, product });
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
    const paths = new Map(), events = [], highlights = [];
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
      // The log keeps simultaneous moves from different models. Only
      // automatic playback picks one representative of a kind per day.
      events.push(...today);
      const seen = new Set();
      for (const e of today) {
        if (!seen.has(e.kind) || e.kind === "relay") highlights.push(e);
        seen.add(e.kind);
      }
    }
    // A product-wide change must not be attributed to a specific version.
    const allowProducts = !terms.length && !tier && !sota && (!follow || stats.families.includes(follow));
    const external = datedEvents(stats, included, first, end, allowProducts, stats.news);
    events.push(...external);
    highlights.push(...external);
    const calendar = e => e.date || stats.dates[e.tick];
    const order = (a, b) => a.tick - b.tick || calendar(a).localeCompare(calendar(b)) || b.weight - a.weight;
    const subject = e => !follow || following(e.entry.row) || (e.donor && following(e.donor));
    const moments = events.filter(subject).sort(order);
    // Local headlines belong exclusively to the opt-in reading chapter.
    const readings = datedEvents(stats, included, first, end, false, stats.readings || []).filter(subject).sort(order);
    const ordered = highlights.filter(subject).sort((a, b) => b.weight - a.weight || a.tick - b.tick);
    const featured = [];
    const reel = ["relay", "pass", "open", "record", "price", "launch", "shutdown", "debut", "defend", "fall"];
    // Let the audience see both sides of a genuine reversal. The pair
    // must trade places twice in the same month-long window.
    if (!series && !terms.length && !follow) {
      const passes = highlights.filter(e => e.kind === "pass");
      for (const a of passes) {
        const reply = passes.find(b => b.tick > a.tick && times[b.tick] - times[a.tick] <= 30 &&
          a.entry.row === b.donor && b.entry.row === a.donor);
        if (reply) { featured.push(a, reply); break; }
      }
    }
    // When following a lineage prioritise handoffs, even close ones.
    if (series || terms.length || follow) {
      for (const event of moments) {
        if (event.kind === "relay" && featured.length < 8 && !featured.some(e => e.tick === event.tick)) featured.push(event);
      }
    }
    for (const kind of reel) {
      if (featured.length === 8) break;
      if (featured.some(e => e.kind === kind)) continue;
      const candidates = ordered.filter(e => e.kind === kind &&
        !featured.some(p => Math.abs(positions[p.tick] - positions[e.tick]) < .065));
      const event = candidates.find(e => owner(e) && !featured.some(p => owner(p) === owner(e))) || candidates[0];
      if (event) featured.push(event);
    }
    for (const event of ordered) {
      if (featured.length === 8) break;
      if (!featured.some(p => Math.abs(positions[p.tick] - positions[event.tick]) < .065)) featured.push(event);
    }
    featured.sort((a, b) => a.tick - b.tick);
    return { stats, frames, first, end, best, worst, lowest, count, positions, times,
      paths, events: moments, readings, featured, following, filtered: !!(series || tier || terms.length || sota) };
  }
  // Chapters change only the commentary and choreography. No recomputation
  // of the benchmark, selection or scores when the viewer changes the reel.
  const speech = ["tempo", "fade", "pronounce"];
  const chapters = {
    duel: ["pass", "lead", "defend", "record", "rise", "fall"],
    arrival: ["debut", "relay", "launch", "preview", "access"],
    power: ["boost", "open", "price"],
    feature: ["guide", "reset", "voice", ...speech, "portrait", "search", "swarm", "steer", "vision", "memory", "motion"],
    sunset: ["sunset", "transfer", "retire", "shutdown"],
    report: ["report"],
  };
  const owner = e => e.product || e.entry.row.family || "";
  function opening(race) {
    const clips = [...race.featured];
    const used = new Set(clips.map(e => e.tick)), roles = new Map();
    const count = e => roles.get(owner(e)) || 0;
    for (const e of clips) roles.set(owner(e), count(e) + 1);
    const add = e => {
      clips.push(e);
      used.add(e.tick);
      roles.set(owner(e), count(e) + 1);
    };
    // Keep a measured two-way pass together. Reserve the other scenes
    // for different series, first considering the least represented ones.
    const pair = clips.filter(e => e.kind === "pass");
    const after = pair.length === 2 && pair[1].tick < race.end / 3 ? pair[1].tick : -1;
    for (const kind of ["defend", "vision", "voice", ...speech, "search", "steer", "swarm", "guide", "motion",
      "memory", "reset", "portrait"]) {
      if (clips.some(e => e.kind === kind)) continue;
      let best;
      for (const e of race.events) {
        if (e.kind !== kind || used.has(e.tick) || e.tick <= after) continue;
        if (!best || count(e) < count(best)) best = e;
        if (!count(e)) break;
      }
      if (best) add(best);
    }
    // A family with just one result can still get a close-up. No score or
    // announcement is added to fill a slot. Cap the opening on long boards.
    for (const kind of ["open", "relay", "launch", "pass", "rise", "debut"]) {
      for (const e of race.events) {
        if (clips.length >= 18) break;
        if (e.kind === kind && owner(e) && !count(e) && !used.has(e.tick) && e.tick > after) add(e);
      }
      if (clips.length >= 18) break;
    }
    return clips.sort((a, b) => a.tick - b.tick);
  }

  function scenes(race, track, lap) {
    if (!track && lap === 1) return opening(race);
    const kinds = chapters[track] || ["launch", "boost", "transfer", "pass", "open", "defend",
      "price", "relay", "debut", "shutdown", "record", "lead", "retire", "preview", ...chapters.feature,
      "rise", "fall", "sunset", "access"];
    const rotation = lap - (track ? 1 : 2);
    const byFamily = new Map();
    // Give each family a turn before selecting a second event from one
    // publisher. A long list of deprecations must not buy more screen time.
    for (const e of track === "report" ? race.readings : race.events) {
      if (!kinds.includes(e.kind)) continue;
      const family = owner(e);
      if (!byFamily.has(family)) byFamily.set(family, []);
      byFamily.get(family).push(e);
    }
    if (!byFamily.size) return race.featured;
    const clips = [], used = new Set(), played = new Set();
    const buckets = [...byFamily.values()];
    // On sparse boards several notices can share the first observation.
    // Give those families a different starting slot after each full round.
    // A fixed stride of eight can lock a two-family reel on one notice.
    const pages = Math.ceil(buckets.length / 8);
    const turn = rotation % pages * 8 + Math.floor(rotation / pages);
    let skipped = 0;
    for (let i = 0; clips.length < 8 && skipped < buckets.length; i++) {
      const group = buckets[(turn + i) % buckets.length];
      const offset = Math.floor((turn + i) / buckets.length);
      let pick;
      for (let j = 0; j < group.length; ++j) {
        const candidate = group[(offset + j) % group.length];
        if (used.has(candidate.tick)) continue;
        if (!pick) pick = candidate;
        if (!played.has(candidate.kind)) {
          pick = candidate;
          break;
        }
      }
      if (pick) {
        skipped = 0;
        clips.push(pick);
        played.add(pick.kind);
        used.add(pick.tick);
      } else skipped++;
    }
    return clips.sort((a, b) => a.tick - b.tick);
  }
  const api = { chartYears, seriesFor, raceFor, modelInfo, chapters, scenes };
  if (typeof AI_STACK_BROWSER === "undefined" && typeof module === "object" && module.exports) {
    module.exports = api;
  } else root.AIStackMoments = api;
})(globalThis);

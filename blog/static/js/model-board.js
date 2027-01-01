/* The archive and each benchmark have their own units, cutoffs and rank order. */
(function (root) {
  "use strict";

  const DAY = 86400;
  function heat(snapshot, days) {
    const start = snapshot.end - days * DAY;
    const results = new Map(), visited = new Set();
    const sorted = [...snapshot.articles].sort((a, b) => b.at - a.at);
    for (const doc of sorted) {
      if (doc.at < start - days * DAY || doc.at > snapshot.end || visited.has(doc.url)) continue;
      visited.add(doc.url);
      for (const name of new Set(doc.models)) {
        if (!results.has(name)) {
          results.set(name, { name, count: 0, previous: 0, bins: Array(days).fill(0), docs: [] });
        }
        const item = results.get(name);
        if (doc.at < start) item.previous++;
        else {
          item.count++;
          item.docs.push(doc);
          item.bins[Math.min(days - 1, Math.floor((doc.at - start) / DAY))]++;
        }
      }
    }
    // Include series absent this period when computing last period's places.
    const previous = [...results.values()].filter(row => row.previous)
      .sort((a, b) => b.previous - a.previous);
    let rank = 0;
    previous.forEach((row, i) => {
      if (!i || row.previous !== previous[i - 1].previous) rank = i + 1;
      row.lastPlace = rank;
    });
    for (const row of results.values()) {
      if (!row.previous && previous.length) row.lastPlace = 0;
    }
    return [...results.values()].filter(item => item.count)
      .sort((a, b) => b.count - a.count || a.name.localeCompare(b.name, "en"));
  }

  // Match a version before falling back to a labelled family or topic.
  // A mention of the provider alone never identifies the model.
  function normal(text) {
    return text.normalize("NFKC").toLowerCase().replace(/[‐‑‒–—−]/g, "-")
      .replace(/([a-z])[- ](?=\d)/g, "$1").replace(/[^a-z0-9.\u4e00-\u9fff]+/g, " ").trim();
  }
  function compact(text) {
    return normal(text).replace(/\s/g, "");
  }
  // Match the same namesakes as the subject and heat projections. Do not
  // alter model queries, full-text search or the original headline.
  const namesakes = Object.values(typeof AI_STACK_BROWSER !== "undefined"
    ? AI_STACK_NAMESAKES : require("../../data/model_namesakes.json")).map(pattern => new RegExp(pattern, "gi"));
  function articleMatch(title) {
    for (const pattern of namesakes) title = title.replace(pattern, " ");
    return normal(title);
  }
  function previousWeek(board) {
    if (!board) return;
    const week = stamp => {
      const d = Date.parse(stamp) / 86400000;
      // 1970-01-01 was a Thursday. Weeks begin on Monday, including across years.
      return Math.floor((d + 3) / 7);
    };
    return [board.previous, board.past_weeks?.at(-1)].find(source =>
      source && week(board.as_of) - week(source.as_of) === 1 &&
      // Never compare profile ids from an older page with names from a score-only export.
      !(board.arena_export && !board.cost_unit && source.source === "snapshot"));
  }
  function sharedRanks(key) {
    return !key || ["asr-zh", "mmmu", "mmmu-test", "arc2", "arc3", "swe", "bert", "cmteb",
      "imagenet", "detection", "kinetics", "hear", "superb", "gemma3", "gemma4", "siglip",
      "facts", "reward", "judge", "vbench", "vbench-i2v", "vbench-long", "vbench2"].includes(key);
  }
  // Compute positions once, before filtering. Equal scores can have distinct
  // positions on publisher-ordered boards, even at the same displayed precision.
  function rankedRows(rows, key, previous) {
    const metric = key ? "score" : "count", ties = sharedRanks(key);
    // A published historical export contains names but no Arena profile ids.
    // Never invent a match between two identically named configurations.
    const old = new Map(), counts = new Map();
    const profiles = previous?.source === "snapshot" && rows.some(row => Object.hasOwn(row, "p50_usd"));
    const label = row => profiles ? row.url.split("/").pop() : row.name.toLowerCase();
    let position = 0;
    if (previous) {
      previous.rows.forEach(([name, value], i) => {
        if (!i || !ties || value !== previous.rows[i - 1][1]) position = i + 1;
        const id = profiles ? name : name.toLowerCase();
        old.set(id, old.has(id) ? null : { position, value });
      });
      for (const row of rows) counts.set(label(row), (counts.get(label(row)) || 0) + 1);
    }
    return rows.map((item, i) => {
      if (!i || !ties || item[metric] !== rows[i - 1][metric]) position = i + 1;
      const row = { item, position, match: compact(item.name) };
      let prior;
      if (!key && item.lastPlace != null) {
        prior = { position: item.lastPlace, value: item.previous };
      } else if (previous) {
        const id = label(item);
        if (counts.get(id) > 1 || old.get(id) === null) return row;
        prior = old.get(id) || { position: 0 };
      }
      if (prior) {
        const delta = prior.position ? prior.position - position : 0;
        row.movement = {
          from: prior.position, score: prior.value, delta,
          kind: !prior.position ? "new" : delta > 0 ? "up" : delta < 0 ? "down" : "same",
        };
      }
      return row;
    });
  }

  const directions = { up: "上升", down: "下降", new: "新上榜", same: "持平" };
  function highlights(indexed) {
    const groups = { up: [], down: [], new: [], same: [] };
    for (const row of indexed) {
      if (row.movement) groups[row.movement.kind].push(row);
    }
    for (const group of [groups.up, groups.down]) {
      group.sort((a, b) => Math.abs(b.movement.delta) - Math.abs(a.movement.delta));
    }
    return groups;
  }

  function matchingRows(rows, term, accepts) {
    return rows.filter(r => r.match.includes(term) && accepts(r.item));
  }
  // A base model can rank below many variants. Reserve preview places for
  // complete names, then show the chosen configurations in benchmark order.
  function previewRows(rows, term, limit) {
    if (rows.length <= limit) return rows;
    const chosen = new Set(rows.filter(r => r.match === term).slice(0, limit));
    for (const row of rows) {
      if (chosen.size === limit) break;
      chosen.add(row);
    }
    return rows.filter(row => chosen.has(row));
  }
  const categories = {
    "asr-zh": /\b(asr|speech (recognition|to text)|transcrib\w*|transcript\w*|whisper\w*)\b|语音识别|语音转写/i,
    agent: /\b(agentic|ai agents?|computer use|tool use|tool calling)\b|智能体|工具调用/i,
    swe: /\b(swe bench|automated repair|coding agents?|bug fix\w*)\b|代码修复|编程智能体/i,
    webdev: /\b(web apps?|web development|frontend|webdev|front end|react)\b|前端开发|网页生成/i,
    image: /\b(text to image|image (generation|models?|editing)|stable diffusion|diffusion models?)\b|文生图|图像生成|图像编辑/i,
    video: /\b((text|image) to video|video (models?|generation|generator|editing|diffusion))\b|文生视频|图生视频|视频生成|视频编辑|视频合成/i,
    arc2: /\b(arc agi|abstract reasoning|visual reasoning|reasoning (models?|tasks?))\b|抽象推理|推理模型/i,
    "tts-en": /\b(tts|text to speech|speech synthesis|voice synthesis)\b|语音合成|文字转语音/i,
    mmmu: /\b(mmmu|multimodal|vision language|vlms?)\b|图文推理|多模态|视觉语言/i,
    helm: /\b(helm|mmlu|gsm8k|benchmark\w*|llm evaluation)\b|模型评测|大模型评估/i,
    arena: /\b(chatbot arena|lmarena|arena|human preference|preference model)\b|人类偏好|对战评测/i,
  };
  function modelQuery(name) {
    const label = name.replace(/ w\/o tools$/i, "");
    const short = label.replace(/^[a-z0-9_-]+\//i, "");
    // Generic repository names alone would match unrelated articles.
    if (label !== short && /^[a-z]+$/i.test(short)) return label;
    return short.replace(/-hf$/i, "")
      .replace(/^(Anthropic|Meta) /i, "").replace(/ \(.*\)$/i, "").trim();
  }
  function related(articles, item, key) {
    const query = modelQuery(item.name);
    const value = normal(query);
    const alias = { "asr-en": "asr-zh", "tts-zh": "tts-en", "arena-zh": "arena", vision: "mmmu",
      arc3: "arc2", i2v: "video", "video-edit": "video", "image-edit": "image" };
    const topicKey = alias[key] || key;
    const specialist = ["asr-zh", "tts-en", "image", "video"].includes(topicKey);
    const family = /^(gpt|gemini|claude|deepseek|llama|gemma|qwen|mistral|amazon nova|kimi|grok|mimo|whisper)(?=[ \d.]|$)/.exec(value)?.[1];
    const parts = (word) => word.replace(/[.*+?^$()|[\]\\]/g, "\\$&");
    const model = new RegExp("(?:^|[^a-z0-9])" + parts(value) + "(?![a-z0-9]|\\.\\d)");
    const series = family && new RegExp("(?:^|[^a-z0-9])" + parts(family) + "(?=$|[^a-z])");
    const category = categories[topicKey];
    const direct = [], broader = [], topic = [];
    for (const article of articles) {
      if (model.test(article.match)) direct.push(article);
      else if (series?.test(article.match) && (!specialist || category?.test(article.match))) broader.push(article);
      else if (category?.test(article.match)) topic.push(article);
    }
    if (direct.length) return { label: "标题含模型名", docs: direct };
    if (broader.length) return { label: "同系列文章", docs: broader };
    return { label: "相关任务文章", docs: topic };
  }

  if (typeof AI_STACK_BROWSER === "undefined" && typeof module === "object" && module.exports) {
    module.exports = { heat, normal, articleMatch, related, modelQuery, compact, rankedRows, matchingRows, previewRows, highlights, previousWeek };
    return;
  }

  const panel = document.getElementById("rank-board");
  if (!panel) return;
  const byId = name => document.getElementById("rank-" + name);
  let snapshot;
  const seed = byId("reading").content.textContent.trim();
  const reading = seed.startsWith("{") ? JSON.parse(seed) : null;
  root.AIStackUpdates.latest(reading?.latest);
  const readingIndex = reading?.index;
  const readingCache = new Map();
  if (reading?.preview) readingCache.set(readingIndex.arena[0], Promise.resolve(reading.preview));
  let boards;
  const tasks = JSON.parse(panel.dataset.tasks);
  const controls = [...document.querySelectorAll("[data-rank-group]")];
  const options = byId("options"), detail = byId("detail");
  let list = byId("rows"), parked;
  function unpark() {
    if (!parked) return;
    parked.remove();
    // The detached list may still be in the two-page cache.
    parked.id = "rank-rows";
    parked.removeAttribute("inert");
    parked = null;
  }
  const models = {};
  const sources = { arxiv: "arXiv", hacker_news: "Hacker News", blogs_podcasts: "博客与播客",
    juejin: "掘金", github_trending: "GitHub" };
  const winners = [...byId("podium").querySelectorAll(".rank-winner")];
  const directory = root.AIStackCatalog, insights = root.AIStackInsights;
  let permission = "";
  const filter = byId("filter"), size = byId("size");
  const specs = new WeakMap();
  const indexes = new WeakMap();
  let catalog, selected, days, task, featured, movement, generation = 0;
  let cadence, currentRows = new Map();

  function comparison(key) {
    if (!key || cadence === "year") return;
    return cadence === "week" ? previousWeek(boards[key]) : boards[key].previous;
  }
  function indexFor(rows, key) {
    const prev = comparison(key), token = prev || rows;
    if (!indexes.has(token)) indexes.set(token, rankedRows(rows, key, prev));
    return indexes.get(token);
  }

  function node(tag, style, text) {
    const el = document.createElement(tag);
    if (style) el.className = style;
    if (text != null) el.textContent = text;
    return el;
  }
  function link(text, url) {
    const el = node("a", "", text);
    el.href = url;
    return el;
  }
  function subpage(path, query) {
    return path + "?" + new URLSearchParams(query).toString();
  }
  async function readingPage(hash) {
    if (!/^[a-f0-9]{64}$/.test(hash)) throw Error("Invalid reading reference");
    if (readingCache.has(hash)) return readingCache.get(hash);
    async function get() {
      const response = await fetch(panel.dataset.readingRoot + hash + ".json", {
        credentials: "same-origin", redirect: "error",
      });
      if (!response.ok) throw Error("Reading page unavailable");
      const bytes = await response.arrayBuffer();
      const digest = await crypto.subtle.digest("SHA-256", bytes);
      if (Array.from(new Uint8Array(digest), byte => byte.toString(16).padStart(2, "0")).join("") !== hash) {
        throw Error("Mismatched reading page");
      }
      return JSON.parse(new TextDecoder().decode(bytes));
    }
    const pending = get();
    readingCache.set(hash, pending);
    try {
      return await pending;
    } catch (error) {
      readingCache.delete(hash);
      throw error;
    }
  }
  async function readingFor(item, key, token) {
    if (readingIndex) {
      const [first, index] = readingIndex[key];
      const position = boards[key].rows.indexOf(item);
      if (position === 0) return readingPage(first);
      const { slots, hashes } = await readingPage(index);
      if (token !== generation) return;
      return readingPage(hashes[slots[position]]);
    }
    // Local Hugo previews may not have run the Pagefind post-build step.
    catalog ||= import(panel.dataset.catalogRuntime).then(async () => {
      const res = await fetch("/pagefind/catalog.json", { cache: "no-cache", credentials: "same-origin" });
      if (!res.ok) throw Error("Catalog unavailable");
      return Object.values(root.AIStackSearch.validateCatalog(await res.json()).records)
        .filter(row => /^\/posts\/[^/?#]+\/$/.test(row.url))
        .map(row => ({ ...row, match: articleMatch(row.title) }))
        .sort((a, b) => b.date.localeCompare(a.date));
    });
    return related(await catalog, item, key);
  }
  function docs(items, label, explanation, query, total = items.length, continuation = null) {
    byId("evidence-title").textContent = label + (total ? " · " + total + " 篇" : "");
    byId("explanation").textContent = explanation;
    byId("explanation").hidden = !explanation;
    const links = byId("links"), more = byId("more");
    links.replaceChildren();
    const search = link("全文搜索 " + query + " ↗", subpage(panel.dataset.search, { q: query }));
    more.replaceChildren(search);
    const next = node("button", "", "显示更多文章 ↓");
    next.type = "button";
    let page = 0;
    function append() {
      const first = page * 4;
      for (const article of items.slice(first, first + 4)) {
        const anchor = link("", article.url);
        const source = sources[article.source] || article.source;
        anchor.append(node("strong", "", article.title));
        if (article.excerpt) {
          const line = node("span", "rank-quote");
          line.append(node("small", "", article.rewrite ? "转写" : "原文"), article.excerpt);
          anchor.append(line);
        }
        if (article.summary && !article.summary.startsWith("仅收录标题")) {
          anchor.append(node("span", "rank-quote", article.summary));
        }
        anchor.append(node("span", "site-meta-text", source + " · " + article.date));
        const li = node("li");
        li.append(anchor);
        links.append(li);
      }
      next.hidden = ++page * 4 >= total;
      if (page > 1) links.children[first]?.firstChild.focus();
    }
    next.addEventListener("click", async () => {
      if (continuation) {
        next.disabled = true;
        try {
          const rest = await readingPage(continuation);
          if (!next.isConnected) return;
          items = items.concat(rest);
          continuation = null;
        } catch {
          next.textContent = "加载失败，重试 ↓";
          return;
        } finally {
          next.disabled = false;
        }
        next.textContent = "显示更多文章 ↓";
      }
      append();
    });
    more.prepend(next);
    append();
  }
  const decimal = new Map();
  function format(value, digits, max = 6) {
    const key = digits + ":" + max;
    if (!decimal.has(key)) decimal.set(key, new Intl.NumberFormat("en", {
      minimumFractionDigits: digits, maximumFractionDigits: max,
    }));
    return decimal.get(key).format(value);
  }
  function displayScore(item, measure = task) {
    if (!measure) return item.count + " 篇";
    const digits = !measure.unit ? 0 : ["mmmu", "swe", "arc2", "arc3"].includes(measure.key) ? 1 : 2;
    return format(item.score, digits, 4) + measure.unit;
  }
  function identity(item) {
    // A publisher can list several configurations with identical display names.
    return item.record || item.name;
  }
  function dimensions(item) {
    if (!specs.has(item)) {
      specs.set(item, item.size_b ? { size: item.size_b + "B", board: true } : directory.resolve(item.name));
    }
    return specs.get(item);
  }
  function sizeLabel(item) {
    return directory.label(dimensions(item));
  }
  const costs = {
    task: ["次", "text", "对话长度、工具和推理设置"],
    image: ["张", "picture", "图像尺寸和质量"],
    video: ["条", "video", "时长、分辨率和输入素材"],
  };
  function retainedLabel(board, compact = false) {
    if (board.arena_export && board.cost_unit) return "成本沿用 " + board.checked;
    return "沿用 " + board.checked + (compact ? "" : " 核验结果");
  }
  function costLink(item, full = false) {
    const board = boards[task.key];
    const unit = costs[board.cost_unit][0];
    const amount = item.p50_usd == null ? "—" : "$" + format(item.p50_usd, 2);
    const label = item.p50_usd == null ? "未公开成本" : "成本中位数 " + amount + " / " + unit;
    const date = (board.retained ? "沿用 " : "核验 ") + board.checked;
    const anchor = link(full ? label : amount, task.url);
    anchor.className = full ? "rank-observed" : "rank-cost";
    anchor.append(node("small", "", full ? "Arena P50 ↗ · " + date : "Arena ↗"));
    anchor.title = item.name + " · " + label + " · Arena P50 · " + date;
    anchor.setAttribute("aria-label", anchor.title);
    return anchor;
  }
  function change(item) {
    const delta = item.count - item.previous;
    return delta ? (delta > 0 ? "+" : "−") + Math.abs(delta) : "持平";
  }
  function movementText(row, compact = false) {
    const move = row?.movement;
    if (!move) return "";
    if (move.kind === "new") return compact ? "新" : "新上榜";
    if (move.kind === "same") return compact ? "—" : "名次持平";
    return compact ? (move.delta > 0 ? "↑" : "↓") + Math.abs(move.delta) :
      directions[move.kind] + " " + Math.abs(move.delta) + " 名";
  }

  function movementDetail(summary, row) {
    const move = row?.movement;
    if (!move) {
      if (comparison(task?.key)) {
        summary.append(node("p", "rank-subtitle", "历史记录中存在同名配置，无法可靠比较名次。"));
      }
      return;
    }
    const box = node("div", "rank-history");
    box.dataset.move = move.kind;
    const prev = comparison(task?.key);
    const before = task ? prev.as_of : "前 " + days + " 天";
    const after = task ? boards[task.key].as_of : "近 " + days + " 天";
    const was = move.from ? "第 " + move.from + " 名" : "未上榜";
    const now = "第 " + row.position + " 名";
    const score = move.from ? displayScore(task ? { score: move.score } : { count: move.score }) : "";
    const old = node("span", "", before), current = node("span", "", after);
    old.append(node("strong", "", was), node("span", "", score));
    current.append(node("strong", "", now), node("span", "", displayScore(row.item)));
    box.append(old, node("b", "", movementText(row)), current);
    summary.append(box);
  }

  let ownChart, chartSheet, chartToken = 0;
  function loadChartStyles() {
    chartSheet ||= new Promise((resolve, reject) => {
      const sheet = document.createElement("link");
      sheet.rel = "stylesheet";
      sheet.href = panel.dataset.yearSheet;
      sheet.onload = resolve;
      sheet.onerror = () => {
        chartSheet = null;
        sheet.remove();
        reject(Error("Annual styles unavailable"));
      };
      document.head.append(sheet);
    });
    return chartSheet;
  }
  const yearParams = ["track", "year", "series", "tier", "top", "sota", "chart", "unique", "watch", "chapter", "event"];
  async function openChart(params) {
    const hash = reading?.years?.[task.key];
    const token = ++chartToken;
    const status = byId("year-status");
    status.hidden = false;
    byId("chart").hidden = true;
    byId("chart").removeAttribute("data-phase");
    byId("annual").setAttribute("aria-busy", String(!!hash));
    status.textContent = "正在载入年度名次…";
    if (!hash) {
      status.textContent = reading ?
        "同一年内至少需要两期可比记录才能绘制走势。下方可查看本期成绩。" :
        "尚无年度索引。下方可查看本期成绩。";
      return;
    }
    try {
      const [source] = await Promise.all([readingPage(hash), import(panel.dataset.yearRuntime), loadChartStyles()]);
      if (token !== chartToken) return;
      status.hidden = true;
      byId("chart").hidden = false;
      ownChart = root.AIStackYear.mount({
        source, byId, params, ties: sharedRanks(task.key), task,
        format: score => displayScore({ score }, task),
      });
    } catch {
      if (token !== chartToken) return;
      byId("chart").hidden = true;
      status.hidden = false;
      byId("replay").hidden = true;
      status.textContent = "年度记录暂时不可用。可以重试年度走势，或先查看下方的原榜分数。";
    } finally {
      if (token === chartToken) byId("annual").setAttribute("aria-busy", "false");
    }
  }
  function choosePeriod(mode) {
    const url = new URL(location.href);
    url.searchParams.set("period", mode);
    for (const key of ["move", ...yearParams]) url.searchParams.delete(key);
    if (url.href !== location.href) history.pushState(null, "", url);
    render(url.searchParams);
    const selected = byId("periods").querySelector('[aria-pressed="true"]');
    selected?.focus({ preventScroll: true });
    if (mode === "year" || byId("movement").getBoundingClientRect().bottom > innerHeight) {
      byId("movement").scrollIntoView({ block: "start" });
    }
  }
  for (const b of byId("periods").children) b.onclick = () => choosePeriod(b.dataset.period);

  function showMovement(indexed, groups, params) {
    const section = byId("movement"), archive = byId("archive");
    const prev = comparison(task?.key);
    const annual = cadence === "year";
    byId("periods").hidden = !task;
    byId("movement-title").classList.toggle("sr-only", !!task);
    for (const b of byId("periods").children) {
      b.setAttribute("aria-pressed", String(b.dataset.period === cadence));
    }
    if (annual) {
      const template = byId("year-template");
      if (template) template.replaceWith(template.content);
      byId("annual").hidden = false;
      openChart(params);
    } else {
      const panel = byId("annual");
      if (panel) panel.hidden = true;
    }
    const period = byId("period"), quiet = byId("quiet"), lanes = byId("lanes");
    const hasSource = task ? Boolean(prev) : indexed.some(row => row.movement);
    const surprise = byId("surprise");
    const star = task && !annual && insights.breakout(indexed, prev);
    surprise.hidden = !star;
    surprise.textContent = "查看本期黑马";
    surprise.onclick = null;
    if (star) {
      const origin = star.movement.from ? "上期第 " + star.movement.from + " 名" : "上期未上榜";
      surprise.replaceChildren(byId("horse-template").content.cloneNode(true),
        node("b", "", "本期黑马"), node("strong", "", star.item.name),
        node("span", "", origin + " → 本期第 " + star.position + " 名"),
        node("span", "surprise-more", "看分项 ↘"));
      surprise.title = "两期均至少 10 项。上期未上榜、本期进入前三，或从前十以外上升至少 5 名进入前十。按本期名次展示首个符合项。";
      surprise.onclick = () => focusModel(star.item);
    }
    const changed = groups.up.length + groups.down.length + groups.new.length;
    const uncertain = indexed.length - changed - groups.same.length;
    section.hidden = !indexed.length;
    section.dataset.state = !hasSource ? "pending" : changed ? "active" : "quiet";
    const source = annual ? boards[task.key].previous : prev;
    section.dataset.cadence = cadence;
    period.textContent = annual ? "按发布日期" : !hasSource ?
      (cadence === "week" ? "暂无可比的上周记录" : "暂无可比的上期记录") :
      task ? prev.as_of + " → " + boards[task.key].as_of : "前 " + days + " 天 → 近 " + days + " 天";
    const repo = "https://github.com/g5n-dev/ai-stack/";
    archive.hidden = !source;
    if (source) {
      archive.href = annual && task.archive ? repo + "blob/main/docs/benchmarks/model-history-20261230.json" :
        source.source === "archive" ? task.archive :
          repo + "commits/main/blog/data/model_benchmarks.json";
      archive.textContent = (annual || source.source === "archive" ? "历史来源" : "站内存档") + " ↗";
      archive.title = annual ? "历史快照与来源" :
        source.edition + " · " + source.as_of + " · " + source.rows.length + " 项";
    }
    let visible = 0;
    for (const lane of lanes.children) {
      const key = lane.dataset.move, top = groups[key][0];
      lane.hidden = !top;
      if (!top) continue;
      visible++;
      const latest = key === "new", place = top.position;
      const topTen = latest && place <= 10 && indexed.length >= 10;
      const amount = latest ? "第 " + place + " 名" : movementText(top, true) + " 名";
      const path = latest ? "上期未上榜" : "第 " + top.movement.from + " → 第 " + place + " 名";
      lane.querySelector(".rank-kind").textContent = groups[key].length + " 项" + directions[key];
      const playback = lane.querySelector(".rank-playback");
      playback.firstElementChild.textContent = latest ? "上期未上榜" : "上期第 " + top.movement.from + " 名";
      playback.lastElementChild.textContent = "本期第 " + place + " 名";
      lane.querySelector("strong").textContent = top.item.name;
      lane.querySelector("b").textContent = amount;
      lane.querySelector(".rank-span").textContent = topTen ? "新晋前十" : path;
      lane.title = top.item.name + " · " + path + " · " + amount;
      lane.setAttribute("aria-label", "查看" + directions[key] + "的 " + groups[key].length +
        " 项，" + top.item.name + "，" + (latest ? amount : path));
    }
    lanes.hidden = !visible;
    lanes.style.setProperty("--lanes", String(visible || 1));
    quiet.hidden = !hasSource || (!groups.same.length && !uncertain);
    quiet.textContent = [groups.same.length ? groups.same.length + " 项持平" : "",
      uncertain ? uncertain + " 条同名配置未比较" : ""].filter(Boolean).join(" · ");
    byId("replay").hidden = !indexed.length || (annual && !reading?.years?.[task.key]);
    section.dispatchEvent(new Event("boardchange"));
  }

  async function showDetails(item) {
    const token = ++generation;
    const summary = byId("summary"), primary = byId("primary");
    summary.replaceChildren();
    const label = task ? task.title + " · " + task.label : "近 " + days + " 天 · 模型系列";
    const score = node("div", "rank-score");
    score.append(node("strong", "", displayScore(item)));
    primary.replaceChildren(node("span", "rank-subtitle", label),
      node("h2", "site-section-title", item.name), score);
    primary.querySelector("h2").id = "rank-model";
    insights.draw(byId("radar"), task && boards[task.key], task, item, () => address(true));
    movementDetail(summary, currentRows.get(item));
    const support = node("div", "model-support");
    summary.append(root.AIStackCheers.bind(node("button"), item.name, null, task ? "model" : "series"), support);
    root.AIStackCheers.support(support, item.name);
    if (!task) {
      score.append(node("span", "", "前 " + days + " 天 " + item.previous + " 篇"));
      docs(item.docs, "提及文章", "", item.name);
      return;
    }
    const key = task.key;
    if (sizeLabel(item)) summary.append(node("div", "rank-size", sizeLabel(item)));
    if (item.record) summary.append(node("div", "rank-subtitle", "榜单条目 " + item.record));
    score.append(node("span", "", task.metric + (task.lower ? " · 越低越好" : " · 越高越好")));
    if (annotation(item)) summary.append(node("strong", "rank-subtitle", annotation(item)));
    const outbound = node("div", "rank-outbound");
    outbound.append(link("官方榜单 ↗", task.url));
    outbound.append(link("官方动态 ↗", subpage(location.pathname, { board: "events", q: modelQuery(item.name) })));
    if (item.url) outbound.append(link("模型资料 ↗", item.url));
    summary.append(outbound);
    const spec = dimensions(item);
    if (spec.revision) {
      const card = link("参数来源 · 模型卡 ↗", directory.cardLink(spec));
      card.className = "rank-specs";
      summary.append(card);
    }
    const query = modelQuery(item.name);
    if (boards[key].cost_unit) summary.append(costLink(item, true));
    const rate = root.AIStackPrices.miniature(item.name);
    if (rate) summary.append(rate);
    const catalogLink = link("查找版本和参数量 ↗", subpage(location.pathname, { board: "catalog", q: spec.id || query }));
    catalogLink.className = "rank-specs";
    summary.append(catalogLink);
    docs([], "关联文章", "正在匹配站内标题…", query);
    try {
      const results = await readingFor(item, key, token);
      if (token !== generation) return;
      const note = results.docs.length === 0 ? "暂无相关标题，可以继续检索文章正文。" :
        results.label === "标题含模型名" ? "按名称匹配，文章中的版本和配置可能与评测不同。" :
          "暂无该型号的标题命中。下列文章提供背景信息。";
      docs(results.docs, results.label, note, query, results.total, results.more);
    } catch {
      catalog = null;
      if (token === generation) docs([], "关联文章", "暂时无法读取文章目录。", query);
    }
  }
  function select(item, focus) {
    selected = identity(item);
    markSelected();
    detail.hidden = false;
    detail.setAttribute("aria-labelledby", "rank-model");
    showDetails(item);
    if (focus && root.matchMedia("(max-width: 960px)").matches) {
      byId("model").tabIndex = -1;
      byId("model").focus({ preventScroll: true });
      detail.scrollIntoView({ block: "start" });
    } else if (focus && detail.getBoundingClientRect().top < 0) {
      detail.scrollIntoView({ block: "start" });
    }
  }

  let activeButton;
  function markSelected() {
    const button = selected ? list.querySelector('button[data-identity="' + CSS.escape(selected) + '"]') : null;
    if (button !== activeButton) {
      activeButton?.setAttribute("aria-pressed", "false");
      activeButton = button;
      button?.setAttribute("aria-pressed", "true");
    }
    for (const winner of winners) {
      const pressed = String(winner.dataset.identity === selected);
      if (winner.getAttribute("aria-pressed") !== pressed) winner.setAttribute("aria-pressed", pressed);
    }
  }

  function row(record, max) {
    const { item, position } = record;
    const entry = node("li");
    const button = node("button", "rank-entry");
    button.type = "button";
    button.dataset.model = item.name;
    button.dataset.identity = identity(item);
    button.dataset.position = String(position);
    if (record.movement) {
      entry.dataset.direction = record.movement.kind;
      entry.dataset.from = String(record.movement.from);
    }
    button.setAttribute("aria-controls", "rank-detail");
    const value = task ? [task.metric + " " + displayScore(item), insights.accessOf(item).label, annotation(item), sizeLabel(item),
      item.record].filter(Boolean).join("，") :
      displayScore(item) + "，较上期 " + change(item);
    const note = movementText(record);
    button.setAttribute("aria-label", "第 " + position + " 名，" + item.name + "，" + value + (note ? "，" + note : ""));
    button.setAttribute("aria-pressed", "false");
    const place = node("span", "rank-number", String(position).padStart(2, "0"));
    if (record.movement) {
      const badge = node("span", "rank-shift", movementText(record, true));
      badge.dataset.move = record.movement.kind;
      badge.title = note + (record.movement.from ? " · 上期第 " + record.movement.from + " 名" : "");
      place.append(badge);
    }
    button.append(place);
    const title = node("span", "rank-name", item.name);
    if (annotation(item)) title.append(node("small", "", annotation(item)));
    if (task && sizeLabel(item)) title.append(node("span", "rank-size", sizeLabel(item)));
    if (item.record) title.append(node("span", "rank-size", "榜单编号 " + item.record.split("-").pop()));
    if (task) title.append(insights.badge(insights.accessOf(item)));
    button.append(title);
    const chart = node("span", task ? "rank-meter" : "rank-spark");
    chart.setAttribute("aria-hidden", "true");
    if (task) {
      const fill = node("i");
      fill.style.width = 100 * item.score / max + "%";
      chart.append(fill);
    } else {
      const peak = Math.max(...item.bins);
      for (const n of item.bins) {
        const bar = node("i");
        if (n) bar.style.height = 100 * n / peak + "%";
        chart.append(bar);
      }
    }
    const displayed = node("span", "rank-value", displayScore(item));
    if (task) displayed.title = String(item.score) + task.unit;
    button.append(chart, displayed);
    if (!task) {
      const color = item.count > item.previous ? "up" : item.count < item.previous ? "down" : "";
      button.append(node("span", "rank-delta " + color, change(item)));
    }
    button.addEventListener("click", () => {
      select(item, true);
      address();
    });
    entry.append(button);
    if (task && boards[task.key].cost_unit) entry.append(costLink(item));
    return entry;
  }

  function address(replace = false) {
    const url = new URL(location.pathname, location.href);
    url.searchParams.set("board", task ? task.key : "heat");
    if (featured) url.searchParams.set("view", "featured");
    if (task) {
      const current = new URLSearchParams(location.search);
      if (current.has("period")) url.searchParams.set("period", cadence);
      if (cadence === "year") for (const k of yearParams) {
        if (current.has(k)) url.searchParams.set(k, current.get(k));
      }
    }
    if (movement) url.searchParams.set("move", movement);
    if (!task && days === 7) url.searchParams.set("days", "7");
    if (filter.value) url.searchParams.set("q", filter.value);
    if (task && permission) url.searchParams.set("license", permission);
    if (task && size.value) url.searchParams.set(...size.value.split(":"));
    if (task && byId("sort").querySelector('[data-sort="price"][aria-pressed="true"]')) url.searchParams.set("sort", "price");
    if (selected) url.searchParams.set("model", selected);
    if (selected && task) insights.share(url.searchParams);
    if (url.href !== location.href) history[replace ? "replaceState" : "pushState"](null, "", url);
  }

  function annotation(item) {
    if (item.author) return "作者报分";
    if (item.preliminary) return "初步成绩";
    if (item.team_checked) return "团队已核查";
    return "";
  }

  // Scroll only within the tab strip. scrollIntoView() here would also
  // move the document on a direct URL and interfere with browser history.
  function revealActive(strip, active) {
    if (!active || strip.scrollWidth <= strip.clientWidth) return;
    const pos = active.getBoundingClientRect(), area = strip.getBoundingClientRect();
    if (pos.left < area.left || pos.right > area.right) {
      strip.scrollLeft += pos.left + pos.width / 2 - area.left - area.width / 2;
    }
  }
  function carryPeriod(next) {
    const here = new URLSearchParams(location.search);
    if (!panel.hidden && task && here.has("period")) {
      next.set("period", cadence);
      if (cadence === "year" && here.has("chart")) next.set("chart", here.get("chart"));
    }
  }
  function renderChoices(group) {
    const choices = task ? tasks.filter(t => featured ? t.feature : t.group === group) :
      [7, 30].map(n => ({ key: n, label: n + " 天" }));
    options.replaceChildren();
    for (const choice of choices) {
      const active = choice.key === (task?.key || days);
      const button = node("button", "", choice.label);
      button.type = "button";
      button.setAttribute("aria-pressed", String(active));
      button.setAttribute("aria-controls", "rank-podium rank-rows");
      button.addEventListener("click", () => {
        if (active) return;
        const next = new URLSearchParams({ board: task ? choice.key : "heat" });
        if (featured) next.set("view", "featured");
        if (task) carryPeriod(next);
        if (!task) {
          next.set("days", String(choice.key));
          if (selected) next.set("model", selected);
        }
        if (task) {
          history.pushState(null, "", location.pathname + "?" + next);
          render(next);
        } else {
          render(next);
          address();
        }
        options.querySelector('[aria-pressed="true"]').focus({ preventScroll: true });
      });
      if (!task) {
        options.append(button);
        continue;
      }
      const frame = node("div", "rank-task");
      frame.dataset.active = String(active);
      frame.dataset.group = choice.group;
      frame.dataset.key = choice.key;
      button.title = choice.hint;
      const metric = choice.metric + (choice.lower ? " ↓" : " ↑");
      button.append(node("span", "rank-unit", metric));
      frame.append(button, node("p", "", choice.hint), link(choice.title + " ↗", choice.url));
      frame.querySelector("a").setAttribute("aria-label", choice.label + " · " + choice.title + " 官方榜单");
      const scores = boards[choice.key];
      const stamp = node("span", "rank-stamp", scores.retained ? retainedLabel(scores, true) : scores.as_of);
      if (scores.retained) stamp.classList.add("retained");
      frame.append(stamp);
      options.append(frame);
    }
  }

  function focusModel(item) {
    if (!list.querySelector('button[data-identity="' + CSS.escape(identity(item)) + '"]')) {
      const params = new URLSearchParams({ board: task?.key || "heat", model: identity(item) });
      if (!task) params.set("days", String(days));
      if (featured) params.set("view", "featured");
      if (task) params.set("period", cadence);
      history.pushState(null, "", "?" + params);
      render(params);
    } else {
      select(item, false);
      address();
    }
    byId("model").tabIndex = -1;
    byId("model").focus({ preventScroll: true });
    detail.scrollIntoView({ block: "start" });
  }

  function showPodium(rows, indexed) {
    byId("podium").hidden = rows.length === 0 || cadence === "year";
    winners.forEach((button, index) => {
      const item = rows[index];
      button.hidden = !item;
      if (!item) return;
      const place = indexed[index].position;
      const badge = annotation(item);
      button.dataset.model = item.name;
      button.dataset.identity = identity(item);
      button.dataset.medal = String(place);
      button.querySelector(".rank-medal").textContent = place;
      const name = button.querySelector(".rank-winner__name");
      name.textContent = item.name;
      button.title = item.name;
      const result = button.querySelector(".rank-winner__result");
      result.replaceChildren(node("b", "", displayScore(item)));
      const note = badge || (task ? task.metric : "较上期 " + change(item));
      result.append(node("span", "", note));
      const signal = movementText(indexed[index]);
      const move = indexed[index].movement;
      const defending = place === 1 && move?.from === 1;
      const title = place !== 1 || !move ? "" : defending ? "卫冕" :
        move.kind === "new" ? "空降榜首" : "登顶";
      button.dataset.direction = move?.kind || "none";
      button.dataset.from = String(move?.from || 0);
      button.dataset.win = defending ? "defend" : title ? "crown" : "";
      if (title) result.append(node("span", "rank-badge", title));
      if (move && move.kind !== "same" && place !== 1) {
        const token = node("span", "rank-shift", movementText(indexed[index], true));
        token.dataset.move = move.kind;
        token.title = signal;
        result.append(token);
      }
      button.setAttribute("aria-label", "第 " + place + " 名，" + item.name + "，" +
        displayScore(item) + "，" + note + (title ? "，" + title : "") + (signal ? "，" + signal : "") + "，查看资料和文章");
      button.onclick = () => focusModel(item);
    });
  }

  function otherResults(term, accepts) {
    const groups = byId("groups"), section = byId("matches"), jump = byId("jump");
    groups.replaceChildren();
    section.hidden = jump.hidden = true;
    byId("scope").hidden = !task || !term;
    if (!task || !term) return;
    byId("current").replaceChildren(link(task.title + " · " + task.label + " ↗", task.url));
    let count = 0;
    const preview = 3;
    for (const other of tasks) {
      if (other.key === task.key) continue;
      const board = boards[other.key];
      const rows = matchingRows(indexFor(board.rows, other.key), term, accepts);
      if (!rows.length) continue;
      count += rows.length;
      const params = new URLSearchParams({ board: other.key, q: filter.value });
      if (permission) params.set("license", permission);
      if (size.value) params.set(...size.value.split(":"));
      const group = node("div", "rank-group");
      group.dataset.group = other.group;
      group.dataset.key = other.key;
      group.setAttribute("role", "group");
      group.setAttribute("aria-label", other.title + " · " + other.label + " · " + other.metric);
      const header = node("div", "rank-group-heading");
      const source = link(other.title + " · " + other.label + " ↗", other.url);
      header.append(source, node("span", "", other.metric + (other.lower ? " ↓" : " ↑")),
        node("span", "rank-stamp", board.as_of));
      if (board.retained) header.append(node("span", "rank-stamp retained", retainedLabel(board)));
      if (rows.length > preview) header.append(link("查看全部 " + rows.length + " 条 →", "?" + params + "#rank-filter"));
      group.append(header);
      for (const found of previewRows(rows, term, preview)) {
        const { item, position, match } = found;
        params.set("model", identity(item));
        const entry = link("", "?" + params + "#rank-filter");
        entry.className = "rank-match";
        const name = node("span", "", item.name);
        const exact = rows.length > preview && match === term ? "完整型号匹配" : "";
        const tag = [exact, annotation(item), item.record, movementText(found)].filter(Boolean).join(" · ");
        if (tag) name.append(node("small", "", tag));
        entry.append(node("span", "", "第 " + position + " 名"), name,
          node("b", "", displayScore(item, other)), node("span", "", "→"));
        group.append(entry);
      }
      groups.append(group);
    }
    if (!count) return;
    section.hidden = jump.hidden = false;
    jump.textContent = "另有 " + groups.childElementCount + " 项评测 · " + count + " 条记录 ↓";
    byId("other-title").textContent = "其他评测中的「" + filter.value.trim() + "」";
  }

  function filterBoard(indexed, max, hasCost, params) {
    permission = task ? insights.licenseFilter(params) : "";
    const sort = byId("sort");
    const picks = byId("picks"), limit = 25;
    byId("query-label").textContent = task ? "跨评测查找模型" : "在热度榜中筛选系列";
    filter.placeholder = task ? "搜索型号，如 opus5.6" : "查找模型系列";
    filter.value = (params.get("q") || "").slice(0, filter.maxLength);
    directory.sizeOptions(size, task ? indexed.map(r => dimensions(r.item)) : [], params);
    sort.hidden = !hasCost;
    let order = hasCost && params.get("sort") === "price" ? "price" : "score", page = 0, expanded = false;
    const groups = highlights(indexed);
    showMovement(indexed, groups, params);
    const requestedMove = params.get("move");
    movement = !byId("lanes").hidden && Object.hasOwn(groups, requestedMove) &&
      groups[requestedMove].length ? requestedMove : "";
    const filters = byId("filters"), lanes = byId("lanes");
    let matched, priced, shown, lastPage, lastCount, lastExpanded;
    // Reuse two bounded pages (e.g. rank and price). A filter change drops
    // both. An expanded list is never retained after collapse.
    const recent = new Map();
    function orderRows() {
      if (order === "price") {
        priced ||= matched.slice().sort((a, b) =>
          (a.item.p50_usd ?? Infinity) - (b.item.p50_usd ?? Infinity) || a.position - b.position);
      }
      shown = order === "price" ? priced : matched;
      for (const button of sort.children) button.setAttribute("aria-pressed", String(button.dataset.sort === order));
    }
    function paginate(move = false, entrance = false) {
      const count = shown.length, pages = Math.ceil(count / limit);
      if (page !== lastPage || count !== lastCount || expanded !== lastExpanded) {
        byId("pages").hidden = count <= limit;
        byId("prev").disabled = expanded || page === 0;
        byId("next").disabled = expanded || page >= pages - 1;
        byId("all").textContent = expanded ? "分页显示" : "展开全部";
        byId("page").textContent = expanded ? "共 " + count + " 条" : (page + 1) + " / " + pages;
        lastPage = page; lastCount = count; lastExpanded = expanded;
      }
      const first = page * limit;
      const key = order + ":" + page;
      let next = expanded ? null : recent.get(key);
      if (!next) {
        const visible = expanded ? shown : shown.slice(first, first + limit);
        next = list.cloneNode(false);
        next.append(...visible.map(record => row(record, max)));
      }
      if (!expanded) {
        recent.delete(key);
        recent.set(key, next);
        if (recent.size > 2) recent.delete(recent.keys().next().value);
      }
      if (next !== list) {
        // Keep one inactive page only during a sort comparison. Switching
        // visibility avoids detaching every descendant from the document.
        if (next === parked) {
          parked = list;
          list.setAttribute("inert", "");
          list.removeAttribute("id");
          next.id = "rank-rows";
          next.removeAttribute("inert");
        } else {
          unpark();
          const other = (order === "price" ? "score:" : "price:") + page;
          if (!expanded && recent.get(other) === list) {
            parked = list;
            list.setAttribute("inert", "");
            list.removeAttribute("id");
            list.after(next);
          } else list.replaceWith(next);
        }
        list = next;
      }
      markSelected();
      byId("movement").dispatchEvent(new CustomEvent("tablepaint", {
        detail: { natural: !movement && !filter.value && !size.value && order === "score",
          animate: entrance && !filter.value && !size.value && order === "score" && !expanded },
      }));
      if (move) {
        list.querySelector("button")?.focus({ preventScroll: true });
        filter.scrollIntoView({ block: "start" });
      }
    }
    function measureMatrix(term, sizeMatches) {
      const host = byId("access");
      host.hidden = !task;
      if (!task) return;
      const choices = tasks.filter(t => featured ? t.feature : t.group === task.group);
      const cells = choices.map(t => {
        const source = indexFor(boards[t.key].rows, t.key);
        const counts = insights.blank();
        for (const r of source) {
          if (movement && r.movement?.kind !== movement) continue;
          if ((!term || r.match.includes(term)) && sizeMatches(r.item)) {
            insights.add(counts, insights.accessOf(r.item).state);
          }
        }
        return { counts, key: t.key, name: t.label, full: t.title + " · " + t.label };
      });
      insights.matrix(host, cells, task.key, permission, (key, code) => {
        if (task.key === key) {
          permission = permission === code ? "" : code;
          page = 0;
          expanded = false;
          paint(false, true);
          return;
        }
        const next = new URLSearchParams({ board: key });
        if (code) next.set("license", code);
        if (featured) next.set("view", "featured");
        if (filter.value) next.set("q", filter.value);
        if (size.value) next.set(...size.value.split(":"));
        if (movement) next.set("move", movement);
        carryPeriod(next);
        history.pushState(null, "", "?" + next);
        render(next);
        byId("access").scrollIntoView({ block: "nearest" });
      });
    }
    let previousTerm = "";
    function paint(initial = false, push = false) {
      const term = compact(filter.value);
      const sizeMatches = item => !size.value || directory.accepts(dimensions(item), size.value);
      const accepts = item => sizeMatches(item) && insights.matches(item, permission);
      measureMatrix(term, sizeMatches);
      const base = movement ? groups[movement] : indexed;
      unpark();
      recent.clear();
      matched = term || size.value || permission ? matchingRows(base, term, accepts) : base;
      priced = null;
      orderRows();
      otherResults(term, accepts);
      byId("total").textContent = (movement || term || size.value || permission ? shown.length + " / " : "共 ") + indexed.length + " 项";
      for (const b of picks.children) b.setAttribute("aria-pressed", String(compact(b.textContent) === term));
      for (const el of [filters, lanes]) {
        for (const b of el.children) b.setAttribute("aria-pressed", String(b.dataset.move === movement));
      }
      byId("unmatched").hidden = !!shown.length || !indexed.length || !!movement;
      byId("filter-empty").hidden = !movement || !!shown.length;
      const lookup = new URLSearchParams({ board: "catalog", q: filter.value });
      if (permission) lookup.set("license", permission);
      if (size.value === "size:unknown") lookup.set("band", "unknown");
      else if (size.value) lookup.set(...size.value.split(":"));
      byId("catalog-link").href = "?" + lookup;
      byId("labels").hidden = !shown.length;
      sort.firstElementChild.textContent = movement === "up" ? "升幅优先" :
        movement === "down" ? "降幅优先" : "评测名次";
      const requested = initial ? params.get("model") : selected;
      const requestedIndex = shown.findIndex(r => identity(r.item) === requested);
      const exact = task && term ? shown.findIndex(r => r.match === term) : -1;
      const preferExact = exact >= 0 && (requestedIndex < 0 || (!initial && term !== previousTerm));
      const index = preferExact ? exact : requestedIndex;
      previousTerm = term;
      if (index >= 0 && (initial || index === exact)) page = Math.floor(index / limit);
      const target = shown[index]?.item || shown[0]?.item;
      paginate(false, initial || push);
      if (target) {
        if (initial || identity(target) !== selected) select(target, false);
      } else {
        selected = null;
        generation++;
        detail.hidden = true;
        detail.removeAttribute("aria-labelledby");
        markSelected();
      }
      if (!initial) address(!push);
    }
    function resetPage() { page = 0; paint(); }
    function chooseMove(value, jump = false) {
      movement = value;
      page = 0;
      expanded = false;
      if (jump) {
        filter.value = size.value = permission = "";
        order = "score";
        selected = null;
      }
      paint(false, true);
      if (jump) {
        list.querySelector("button")?.focus({ preventScroll: true });
        filters.scrollIntoView({ block: "start" });
      }
    }
    filters.replaceChildren();
    filters.hidden = byId("lanes").hidden;
    if (!filters.hidden) {
      for (const key of ["", "up", "down", "new", "same"]) {
        if (key && !groups[key].length) continue;
        const button = node("button", "", key ? directions[key] : "全部");
        button.type = "button";
        button.dataset.move = key;
        button.setAttribute("aria-controls", "rank-rows");
        button.onclick = () => chooseMove(key);
        filters.append(button);
      }
    }
    for (const lane of lanes.children) {
      lane.onclick = () => chooseMove(movement === lane.dataset.move ? "" : lane.dataset.move, true);
    }
    byId("filter-clear").onclick = () => {
      chooseMove("");
      filters.firstElementChild?.focus();
    };
    filter.oninput = event => { if (!event.isComposing) resetPage(); };
    filter.oncompositionend = resetPage;
    size.onchange = resetPage;
    for (const button of sort.children) button.onclick = () => {
      if (button.dataset.sort === order) return;
      order = button.dataset.sort;
      orderRows();
      const exact = previousTerm ? shown.findIndex(r => r.match === previousTerm) : -1;
      page = exact > 0 ? Math.floor(exact / limit) : 0;
      paginate();
      address(true);
    };
    byId("prev").onclick = () => { page--; paginate(true); };
    byId("next").onclick = () => { page++; paginate(true); };
    byId("all").onclick = () => {
      expanded = !expanded;
      page = expanded ? 0 : Math.floor(Math.max(0, shown.findIndex(r => identity(r.item) === selected)) / limit);
      paginate(true);
    };
    picks.replaceChildren();
    const families = ["Qwen", "DeepSeek", "Kimi", "GLM", "MiniMax", "Grok", "Gemma", "Gemini", "Claude", "Opus", "Fable", "GPT", "Wan", "Kling", "Seedance", "Veo", "Whisper"];
    if (task) for (const family of families) {
      const fragment = compact(family);
      if (!indexed.some(r => r.match.includes(fragment))) continue;
      const b = node("button", "", family);
      b.type = "button";
      b.onclick = () => {
        filter.value = b.getAttribute("aria-pressed") === "true" ? "" : family;
        resetPage();
      };
      picks.append(b);
    }
    paint(true);
  }

  // Measure both tab strips together after rendering. Reading scrollWidth
  // between two DOM mutations forces a partial layout of the whole board.
  let alignFrame;
  function alignTabs() {
    alignFrame = 0;
    const nav = byId("controls");
    revealActive(nav, nav.querySelector("[aria-current]"));
    if (!panel.hidden) revealActive(options, options.querySelector("[data-active=true]"));
  }
  function render(params) {
    unpark();
    ++chartToken;
    ownChart?.destroy();
    ownChart = null;
    const requested = params.get("board");
    const view = requested === "prices" ? "API 价格" : requested === "catalog" ? "模型库" :
      requested === "events" ? "官方动态" : "";
    document.getElementById("model-updates").hidden = requested !== "events";
    panel.hidden = !!view;
    document.getElementById("price-room").hidden = requested !== "prices";
    document.getElementById("model-catalog").hidden = requested !== "catalog";
    const isHeat = requested === "heat" || (!requested && params.has("days"));
    // Heat, prices and catalogue routes don't read full benchmark tables.
    if (!view && !isHeat && !boards) {
      boards = JSON.parse(panel.dataset.scores);
      insights.register(tasks, boards);
    }
    const matching = !view && !isHeat && tasks.find(t => t.key === requested && boards[t.key]);
    featured = !isHeat && (!matching || (matching.feature && params.get("view") === "featured"));
    task = isHeat ? null : matching || tasks.find(t => t.feature);
    days = params.get("days") === "7" ? 7 : 30;
    const group = view || (featured ? "公开评测" : task?.group || "站内热度");
    for (const control of controls) {
      if (control.dataset.rankGroup === group) control.setAttribute("aria-current", "page");
      else control.removeAttribute("aria-current");
    }
    document.body.dataset.cadence = view ? requested : isHeat ? "heat" : params.get("period") === "year" ? "year" : "compare";
    if (!alignFrame) alignFrame = requestAnimationFrame(alignTabs);
    if (view) {
      generation++;
      if (requested === "prices") root.AIStackPrices.show(params);
      else if (requested === "events") root.AIStackUpdates.show(params, () => readingPage(reading?.updates));
      else root.AIStackCatalog.show(params);
      return;
    }
    const board = task && boards[task.key];
    const mode = params.get("period");
    cadence = !task ? "heat" : ["week", "recent", "year"].includes(mode) ?
      mode : previousWeek(board) ? "week" : "recent";
    if (!task && !models[days]) {
      snapshot ||= JSON.parse(panel.dataset.window);
      models[days] = heat(snapshot, days);
    }
    const rows = task ? board.rows : models[days];
    panel.dataset.mode = task ? task.key : "heat";
    panel.dataset.group = task?.group || "站内热度";
    panel.dataset.cost = board?.cost_unit || "none";
    byId("title").textContent = task ? task.title + " · " + task.label : "模型系列热度";
    const caption = byId("caption"), source = byId("source");
    renderChoices(group);
    const labels = byId("labels");
    const names = task ? ["名次", "模型", task.lower ? "错误率 ↓" : "分值 ↑", task.metric] :
      ["名次", "模型系列", "每日提及", "篇数", "较上期"];
    labels.replaceChildren(...names.map(text => node("span", "", text)));
    const costInfo = byId("cost-info");
    costInfo.hidden = !board?.cost_unit;
    if (board?.cost_unit) {
      const [unit, kind, factors] = costs[board.cost_unit];
      labels.append(node("span", "rank-cost-label", "中位成本 / " + unit));
      costInfo.replaceChildren(link("Arena 成本中位数 P50 ↗", task.url),
        " 按美元 / " + unit + " 显示，受" + factors + "影响。另见",
        link("厂商 API 价目表 ↗", subpage(location.pathname, { board: "prices", kind })));
    }
    if (task) {
      const version = board.edition.startsWith("v") ? board.edition + " · " : "";
      const dateType = { helm: "文件更新", mmmu: "最新参评", "mmmu-test": "最新参评",
        facts: "论文版本", superb: "论文版本", bert: "原表版本", hear: "文件更新",
        siglip: "首次观测", cmteb: "首次观测", reward: "首次观测", judge: "首次观测",
        imagenet: "文档更新", detection: "文档更新", kinetics: "文档更新",
        gemma3: "模型卡更新", gemma4: "模型卡更新", arc2: "最新模型", arc3: "最新模型", swe: "最新提交" };
      const publication = board.arena_export;
      const scoresOnly = publication && !board.cost_unit;
      const date = (scoresOnly ? "数据集发布" : dateType[task.key] || (version ? "版本日期" : "榜单更新")) + " " + board.as_of;
      caption.replaceChildren(node("span", "rank-direction", task.metric + (task.lower ? " ↓ 越低越好" : " ↑ 越高越好")),
        node("span", "", version + date), link("官方榜单 ↗", task.url));
      if (publication) caption.append(link("分数来源 ↗", publication.url));
      if (task.method) caption.append(link("评测方法 ↗", task.method));
      if (board.retained) caption.append(node("strong", "", retainedLabel(board)));
      const extra = board.datasets ? "官方筛选器选中 " + board.datasets + " 个数据集，按所选语言的可用结果统计。" : "";
      const order = sharedRanks(task.key) ? "按该指标重排，同分并列。" : "同分保留原榜顺序。";
      byId("explainer").textContent = task.description;
      const costNote = board.cost_unit ? " 成本按 Arena 显示精度保留两位小数，最低显示 $0.01。计价样本不足 100 个、覆盖率不到一半或缺测时显示「—」。" : "";
      const evidence = !publication ? "" : scoresOnly ?
        "本期采用 Arena 在 " + publication.as_of + " 发布的型号、名次和分数。数据集未提供逐项成本和型号链接。" :
        "分数与 " + publication.as_of + " 发布的 Arena 数据集逐项一致。成本和型号链接来自原榜页面。";
      byId("note").textContent = evidence + extra + "收录 " + rows.length + " 条记录，" + order +
        "条形从零起，长度表示数值。筛选" + (board.cost_unit ? "和成本排序" : "") + "只影响下方列表，前三席保留原排名。" +
        (board.previous ? "周榜按发布日期分周，从周一算起，与前一周最后一次发布对照。新上榜表示上期未列入，未必是新发布的模型。" : "") +
        "参数优先使用原榜规格，其次取同名模型卡或型号标称值。激活量单独筛选。" + costNote;
      source.textContent = date + (publication ? " · 分数核验 " + publication.checked : " · 最近核验 " + board.checked) + " · ";
      source.append(link(task.title + " ↗", task.url));
    } else {
      const date = snapshot.end ? new Date(snapshot.end * 1000).toLocaleString("zh-CN",
        { timeZone: "Asia/Shanghai", month: "2-digit", day: "2-digit", hour: "2-digit", minute: "2-digit" }) : "";
      caption.replaceChildren(node("span", "", "按站内提及篇数排序 · 与前 " + days + " 天比较"),
        node("span", "", date ? "截至 " + date + " 北京时间" : "暂无快照"));
      byId("explainer").textContent = "按趋势看板的事件时间，匹配文章标题和已核对的主题词。站内讨论量受收录范围影响，不能衡量模型能力。";
      byId("note").textContent = "同名产品也计入该系列。每篇每个系列只计一次，一篇可提及多个系列。同篇数并列。箭头比较名次，末列比较篇数。小图按各行峰值显示每天的篇数。";
      source.replaceChildren(link("趋势看板 ↗", panel.dataset.trends));
    }
    const max = task && task.unit === "%" && !task.lower ? 100 : Math.max(...rows.map(r => r.score || 0), 1);
    const indexed = indexFor(rows, task?.key);
    currentRows = new Map(indexed.map(r => [r.item, r]));
    showPodium(rows, indexed);
    filterBoard(indexed, max, !!board?.cost_unit, params);
    byId("empty").hidden = rows.length > 0;
  }
  byId("find").onclick = () => {
    filter.focus({ preventScroll: true });
    filter.scrollIntoView({ block: "start" });
  };
  byId("jump").onclick = () => {
    byId("other-title").focus({ preventScroll: true });
    byId("matches").scrollIntoView({ block: "start" });
  };
  byId("groups").addEventListener("click", event => {
    const anchor = event.target.closest('a[href^="?board="]');
    if (!anchor || event.button || event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
    event.preventDefault();
    const url = new URL(anchor.getAttribute("href"), location.href);
    history.pushState(null, "", url);
    render(url.searchParams);
    filter.scrollIntoView({ block: "start" });
    const target = url.searchParams.has("model") ? list.querySelector('button[aria-pressed="true"]') : null;
    (target || filter).focus({ preventScroll: true });
    target?.scrollIntoView({ block: "nearest" });
  });
  const allGroups = byId("all-groups");
  function expandGroups(show) {
    allGroups.setAttribute("aria-expanded", String(show));
    allGroups.setAttribute("aria-label", (show ? "收起" : "展开") + "所有榜单分类");
  }
  allGroups.hidden = false;
  allGroups.onclick = () => {
    const show = allGroups.getAttribute("aria-expanded") !== "true";
    expandGroups(show);
    const nav = byId("controls");
    if (!show) revealActive(nav, nav.querySelector("[aria-current]"));
  };
  for (const control of controls) {
    control.addEventListener("click", event => {
      if (event.button || event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
      event.preventDefault();
      expandGroups(false);
      const target = new URL(control.href);
      if (!["API 价格", "模型库", "官方动态", "站内热度"].includes(control.dataset.rankGroup)) carryPeriod(target.searchParams);
      if (location.href !== target.href) history.pushState(null, "", target);
      render(target.searchParams);
      const nav = byId("controls");
      if (nav.getBoundingClientRect().top < 0 || innerHeight < 800) nav.scrollIntoView({ block: "start" });
    });
  }
  root.addEventListener("popstate", () => render(new URLSearchParams(location.search)));
  render(new URLSearchParams(location.search));
})(globalThis);

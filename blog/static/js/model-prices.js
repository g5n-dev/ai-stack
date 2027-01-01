/* Vendor API pricing is separate from Arena's observed per-task median. */
(function (root) {
  "use strict";
  const kinds = {
    video: ["视频生成费用", "输出秒数", 10, 15, "只估算生成部分。输入视频、参考图和提示词可能另外计费。"],
    text: ["语言模型费用", "输入 token", 10000, 272000, "按未缓存的输入和计费输出计算。推理 token 请计入输出。"],
    audio: ["语音时长费用", "音频分钟", 10, 1440, "识别、翻译和实时对话分项计价。每分钟按 60 秒换算，待机和视频另计。"],
    tts: ["语音合成费用", "计费字符数", 10000, 1000000, "按服务商认定的字符数估算。不同语言和符号的计数规则请查看价目表。"],
    picture: ["图像生成与编辑费用", "输入张数", 0, 10000, "按图像张数和输出分辨率计费。文生图可将输入张数设为 0。"],
    image: ["图像模型费用", "输入图像 token", 1000, 272000, "按图像 token 计费，文字提示另计。图像尺寸和质量会影响实际用量。"],
  };
  const types = { output: "video", duration: "video", omni: "video", live: "audio",
    base: "text", standard: "text", short: "text", image: "image", h3: "video",
    qwen: "text", "qwen-plain": "text", "qwen-thinking": "text", glm: "text",
    "wan-t2v": "video", "wanx-i2v": "video", "happywan-video-generation": "video",
    "qwen-image-generation-and-editing": "picture", "qwen-asr": "audio", "qwen-asr-realtime": "audio",
    transcribe: "audio", translate: "audio", "qwen-tts": "tts", "qwen-tts-realtime": "tts",
    peak: "text", "off-peak": "text", minimax: "text", "grok-api": "text" };
  const context = {
    duration: "新加坡 · International，输入视频和输出视频均按秒收费",
    output: "生成的视频按秒收费，图像和视频输入另计",
    live: "实时对话 · 音频活跃时长",
    transcribe: "实时转写 · 官方估算",
    translate: "实时翻译 · 官方估算",
    "wan-t2v": "新加坡 · International · 文生视频",
    "wanx-i2v": "新加坡 · International · 图生视频，含音频",
    "happywan-video-generation": "新加坡 · International · 仅估算输出，视频输入另计",
    "qwen-image-generation-and-editing": "新加坡 · International · 生成与编辑",
    "qwen-asr": "新加坡 · International · 语音识别",
    "qwen-asr-realtime": "新加坡 · International · 实时语音识别",
    "qwen-tts": "新加坡 · International · 语音合成",
    "qwen-tts-realtime": "新加坡 · International · 实时语音合成",
    image: "标准档 · 仅图像 token",
    short: "标准档 · 输入不超过 272,000 token",
    standard: "开发者 API · 标准付费档",
    base: "基础费率 · 未缓存",
    h3: "视频输出价，输入视频和超额图片另计",
    qwen: "新加坡 · International",
    "qwen-plain": "新加坡 · International · 非思考",
    "qwen-thinking": "新加坡 · International · 思考",
    glm: "标准输入 · 未缓存",
    minimax: "基础费率 · 未缓存",
    peak: "峰时 · 北京时间周一至五 09–12 时、14–18 时，中国法定节假日除外",
    "off-peak": "谷时 · 峰时以外，含周末及中国法定节假日",
  };
  const dollars = new Intl.NumberFormat("en-US", { minimumFractionDigits: 2, maximumFractionDigits: 8 });
  function money(value) {
    return "$" + dollars.format(value);
  }
  function rateDescription(rate) {
    const kind = types[rate.basis];
    if (kind === "tts") return money(rate.output) + " / 万字符";
    if (kind === "audio" && !rate.basis.startsWith("qwen-asr")) return money(rate.output) + " / 分钟";
    if (kind === "picture" || rate.basis === "happywan-video-generation") {
      return "输入 " + money(rate.input) + " · 输出 " + money(rate.output) + (kind === "picture" ? " / 张" : " / 秒");
    }
    if (rate.basis === "glm" && rate.input === 0 && rate.output === 0) return "官网标注免费";
    if (rate.basis === "omni") return money(rate.output) + " / 百万输出 token";
    if (rate.input != null) return "输入 " + money(rate.input) + " · 输出 " + money(rate.output) + " / 百万 token";
    return money(rate.output) + " / 秒";
  }
  // A pricing tier is not a model context window. Only extend the comparison
  // beyond its standard range when the vendor gives an explicit upper bound.
  const qwenUnits = val => parseInt(val, 10) * (val.endsWith("M") ? 1024 ** 2 : 1024);
  function inputLimit(rates) {
    let limit = kinds.text[3];
    for (const rate of rates) {
      if (rate.basis === "grok-api") limit = Math.max(limit, rate.context);
      else if (types[rate.basis] === "text" && rate.band) {
        limit = Math.max(limit, qwenUnits(rate.band.split("<Token≤")[1]));
      }
    }
    return limit;
  }
  function covers(rate, count, output = 0) {
    if (rate.basis === "grok-api") return count + output <= rate.context && (rate.band === "long"
      ? count >= rate.threshold : count < rate.threshold);
    if (!rate.band) return types[rate.basis] !== "text" || count <= kinds.text[3];
    const [low, high] = rate.band.split("<Token≤");
    return count > qwenUnits(low) && count <= qwenUnits(high);
  }
  function estimate(rate, count, output) {
    if (types[rate.basis] === "picture") return rate.input * count + rate.output * output;
    if (rate.basis.startsWith("qwen-asr")) return rate.output * 60 * count;
    if (types[rate.basis] === "tts") return rate.output * count / 10000;
    if (rate.basis === "happywan-video-generation") return rate.output * count;
    if (rate.basis === "omni") return rate.output * rate.tokens * count / 1e6;
    if (rate.input != null) return (rate.input * count + rate.output * output) / 1e6;
    return rate.output * count;
  }
  function details(rate) {
    if (rate.basis === "grok-api") {
      const band = (rate.band === "short" ? "输入 < " : "输入 ≥ ") + rate.threshold.toLocaleString("en");
      const beta = rate.beta ? "受邀企业测试 · 已按五折计费 · " : "";
      return beta + band + " · 上下文 " + rate.context.toLocaleString("en") +
        " · 缓存输入 " + money(rate.cached) + " / 百万 token";
    }
    if (rate.basis === "omni") return rate.tokens.toLocaleString("en") + " token/秒 × " +
      money(rate.output) + " ÷ 1,000,000 ≈ " + money(estimate(rate, 1, 0)) + "/秒";
    return context[rate.basis] + (rate.band ? " · " + rate.band : "");
  }
  function matchName(name) {
    return name.toLowerCase().replace(/ \((?:high|medium|max|xhigh)\)$/i, "")
      .replace(/[\s-]/g, "");
  }
  if (typeof AI_STACK_BROWSER === "undefined" && typeof module === "object" && module.exports) {
    module.exports = { types, money, estimate, rateDescription, matchName, inputLimit, covers, details };
    return;
  }
  const room = document.getElementById("price-room");
  if (!room) return;
  const catalog = root.AIStackCatalog;
  const all = Object.entries(JSON.parse(room.dataset.priceSheets)).flatMap(([vendor, data]) =>
    data.rates.map(rate => ({ ...rate, vendor, spec: catalog.resolve(rate.name),
      source: data.source, checked: data.checked, retained: data.retained })));
  const byId = name => document.getElementById("price-" + name);
  const count = byId("count"), output = byId("output");
  const controls = [...room.querySelectorAll("[data-price-kind]")];
  const query = byId("query"), size = byId("size"), parameters = byId("params");
  let kind;
  function elem(tag, text) {
    const el = document.createElement(tag);
    if (text != null) el.textContent = text;
    return el;
  }
  function source(rate) {
    const a = elem("a", rate.vendor + " ↗");
    const section = { short: "text-tokens", image: "image-generation", live: "audio", duration: "wan3-0-video-generation",
      transcribe: "transcription-and-speech", translate: "transcription-and-speech" };
    let fragment = rate.vendor === "Google" ? rate.name : section[rate.basis];
    if (rate.vendor === "Alibaba Cloud" && !fragment) {
      if (rate.band) {
        const version = /^(qwen(?:4|3\.[568]))-\d/.exec(rate.name)?.[1];
        if (version) fragment = version.replace(".", "-");
        else fragment = rate.name.includes("coder") ? "qwencoder" :
          ["max", "plus", "flash"].map(label => "qwen-" + label).find(id => rate.name.includes(id.slice(4)));
      } else fragment = rate.basis;
    }
    a.href = rate.source + (fragment ? "#" + fragment : "");
    a.setAttribute("aria-label", rate.name + " · " + rate.vendor + " 官方价格");
    return a;
  }
  function sheetFor(name) {
    const matches = all.filter(rate => matchName(rate.name) === matchName(name));
    // A measured result cannot determine a vendor tier, time band or resolution.
    return matches.length === 1 ? matches[0] : null;
  }
  function checked(rate) {
    const date = elem("small", (rate.retained ? "沿用 " : "核验 ") + rate.checked);
    if (rate.retained) date.className = "retained";
    return date;
  }
  function miniature(name) {
    const rate = sheetFor(name);
    if (!rate) return null;
    const el = elem("div");
    el.className = "rank-vendor";
    const caption = elem("div");
    caption.append(source(rate), checked(rate));
    el.append(elem("strong", "API 价格 · USD"), elem("span", rate.name + (rate.resolution ? " · " + rate.resolution : "")),
      elem("span", rateDescription(rate)), elem("small", details(rate)), caption);
    return el;
  }
  // The slider snaps to distinct USD totals, not to an evenly spaced dollar
  // axis. Preserve an explicit cap when quantity, family or resolution change.
  const ceiling = byId("ceiling"), budget = byId("budget");
  let cap = null, stops = [], totals = [], displayed = 0, legend = "";
  function setBudget() {
    const rows = byId("rows").children;
    const end = cap == null ? totals.length : totals.findIndex(n => n > cap);
    const n = end < 0 ? totals.length : end;
    for (let i = Math.min(n, displayed); i < Math.max(n, displayed); i++) rows[i].hidden = i >= n;
    displayed = n;
    const current = cap == null ? stops.length : stops.indexOf(cap);
    const label = cap == null ? "全部价位" : "≤ " + money(cap);
    const count = n + " / " + totals.length + " 条";
    ceiling.value = String(current);
    ceiling.setAttribute("aria-valuetext", label + "，" + count);
    byId("limit").textContent = label;
    byId("in-range").textContent = count;
    byId("legend").textContent = !n ? "当前预算内没有匹配的报价，可以提高上限或重置预算。" : legend;
    byId("unlimited").disabled = cap == null;
    budget.style.setProperty("--level", current * 100 / stops.length + "%");
    byId("lit").style.clipPath = "inset(0 " + Math.max(0, 100 - (current + .45) * 100 / stops.length) + "% 0 0)";
  }
  function showBudget(prices, valid) {
    const counts = new Map();
    totals = valid ? prices.map(item => item.total) : [];
    for (const n of totals) counts.set(n, (counts.get(n) || 0) + 1);
    budget.hidden = !totals.length || (counts.size < 2 && cap == null);
    if (budget.hidden) return;
    if (cap != null && !counts.has(cap)) counts.set(cap, 0);
    stops = [...counts.keys()].sort((a, b) => a - b);
    ceiling.max = String(stops.length);
    byId("low").textContent = "最低 " + money(totals[0]);
    byId("high").textContent = "最高 " + money(totals[totals.length - 1]);
    const peak = Math.max(...counts.values());
    const marks = stops.map((v, i) => counts.get(v)
      ? "M" + (i * 1000 / stops.length).toFixed(1) + " 38v-" + (36 * counts.get(v) / peak).toFixed(1)
      : "").join("");
    for (const key of ["bars", "lit"]) byId(key).setAttribute("d", marks);
    displayed = prices.length;
    setBudget();
  }
  ceiling.addEventListener("input", () => {
    cap = stops[ceiling.valueAsNumber] ?? null;
    setBudget();
  });
  ceiling.addEventListener("change", save);
  byId("unlimited").addEventListener("click", () => {
    cap = null;
    setBudget();
    save();
    ceiling.focus();
  });
  // Tier labels, units and source links don't change as the estimate changes.
  // Retain at most one row per published rate in the current billing mode.
  const cards = new Map();
  function priceRow(rate) {
    if (cards.has(rate)) return cards.get(rate);
    const li = elem("li");
    li.dataset.basis = rate.basis;
    const name = elem("a", rate.name);
    name.href = room.dataset.search + "?" + new URLSearchParams({ q: rate.name });
    name.title = "搜索 " + rate.name + " 的相关文章";
    const model = elem("div"), unit = elem("div"), total = elem("div"), origin = elem("div");
    model.append(name);
    if (rate.resolution) model.append(elem("small", resolutionText(rate.resolution)));
    if (kind === "text" && catalog.label(rate.spec)) {
      const info = elem("small", catalog.label(rate.spec));
      if (rate.spec.revision) {
        const card = elem("a", "模型卡 ↗");
        card.href = catalog.cardLink(rate.spec);
        card.setAttribute("aria-label", rate.name + " 参数来源");
        info.append(" ", card);
      }
      model.append(info);
    }
    unit.append(elem("span", rateDescription(rate)), elem("small", details(rate)));
    const bar = elem("i");
    bar.setAttribute("aria-hidden", "true");
    const amount = elem("strong");
    total.append(amount, bar);
    origin.append(source(rate), checked(rate));
    li.append(model, unit, total, origin);
    const view = { li, amount, bar };
    cards.set(rate, view);
    return view;
  }
  function update() {
    const first = count.valueAsNumber, second = output.valueAsNumber;
    const two = !byId("output-label").hidden;
    const valid = Number.isInteger(first) && count.validity.valid &&
      (!two || (Number.isInteger(second) && output.validity.valid));
    const term = matchName(query.value.trim());
    const matching = all.filter(item => types[item.basis] === kind &&
      (!size.value || item.resolution === size.value) &&
      catalog.accepts(item.spec, parameters.value) &&
      (!term || matchName(item.name + " " + item.vendor).includes(term)));
    const prices = matching.filter(item => !valid || covers(item, first, second)).map(item => ({
      rate: item, total: valid ? Number(estimate(item, first, second).toFixed(8)) : null,
    }));
    prices.sort((a, b) => a.total - b.total || a.rate.name.localeCompare(b.rate.name, "en"));
    const max = Math.max(...prices.map(item => item.total || 0));
    const message = valid ? prices.length + " 条费率，按本次估算费用升序排列。点击厂商名称查看原始价目表。" :
      "请输入 " + count.min + " 至 " + count.max + " 之间的整数" + (two ? "，输出为 0 至 " + output.max + " 的整数。" : "。");
    if (valid && !prices.length) {
      const lookup = elem("a", "在模型库核对版本和平台价 ↗");
      const params = new URLSearchParams({ board: "catalog", q: query.value });
      if (parameters.value === "size:unknown") params.set("band", "unknown");
      else if (parameters.value) params.set(...parameters.value.split(":"));
      lookup.href = "?" + params;
      const same = matching.length && matching.every(row =>
        row.source === matching[0].source && row.name === matching[0].name);
      const context = matching[0]?.context;
      let reason = "没有匹配当前规格和输入量的直售报价。";
      if (context && matching.every(row => row.context === context) && first + second > context) {
        reason = "输入和输出合计 " + (first + second).toLocaleString("en") +
          " token，超过 " + context.toLocaleString("en") + " 的上下文上限。";
      } else if (kind === "text" && matching.length) {
        reason = "已核验的费率未覆盖这次输入长度。";
      }
      byId("legend").replaceChildren(reason, ...(same ? [source(matching[0]), " · "] : []), lookup);
    } else {
      const long = kind === "text" && valid && first > kinds.text[3];
      legend = message + (long ? " 仅展示能核实长输入价格的型号。" : "") +
        (kind === "text" ? " Qwen 的 K 按 1,024 计。Grok 的 k 按 1,000 计，输入达到分界点后整次请求按长上下文计费。" : "");
      byId("legend").textContent = legend;
    }
    for (const b of byId("quick").children) {
      b.setAttribute("aria-pressed", String(b.textContent === query.value));
    }
    const rows = byId("rows");
    const entries = prices.map(({ rate, total }) => {
      const { li, amount, bar } = priceRow(rate);
      const label = valid ? "估算 " + money(total) : "—";
      if (label !== amount.textContent) amount.textContent = label;
      bar.style.width = (max ? total * 100 / max : 0) + "%";
      li.hidden = false;
      return li;
    });
    if (rows.childElementCount !== entries.length || entries.some((el, i) => rows.children[i] !== el)) {
      rows.replaceChildren(...entries);
    }
    showBudget(prices, valid);
  }
  function resolutionText(v) {
    return v.includes("k") ? v.toUpperCase() : v;
  }
  function show(params) {
    cards.clear();
    const requested = params.get("kind");
    kind = Object.hasOwn(kinds, requested) ? requested : "video";
    const budgetParam = params.get("budget");
    cap = /^\d{1,12}(?:\.\d{1,8})?$/.test(budgetParam) ? Number(budgetParam) : null;
    query.value = (params.get("q") || "").slice(0, 80);
    catalog.sizeOptions(parameters, all.filter(rate => kind === "text" && types[rate.basis] === kind)
      .map(rate => rate.spec), params);
    const selections = [...new Set(all.filter(r => types[r.basis] === kind && r.resolution).map(r => r.resolution))];
    byId("size-label").hidden = !selections.length;
    size.replaceChildren(new Option("全部规格", ""));
    const pixels = word => parseInt(word, 10) * (word.includes("k") ? 1000 : 1);
    for (const v of selections.sort((a, b) => pixels(a) - pixels(b))) size.add(new Option(resolutionText(v), v));
    if (selections.includes(params.get("resolution"))) size.value = params.get("resolution");
    const quick = byId("quick");
    quick.replaceChildren();
    const picks = { text: ["Qwen", "DeepSeek", "GLM", "MiniMax", "GPT", "Claude", "Gemini", "Grok"],
      video: ["Wan", "MiniMax", "Gemini", "Grok"] };
    for (const name of (picks[kind] || [])) {
      const b = elem("button", name);
      b.type = "button";
      b.addEventListener("click", () => {
        query.value = query.value === name ? "" : name;
        size.value = "";
        update();
        save();
      });
      quick.append(b);
    }
    const [title, label, initial, limit, note] = kinds[kind];
    byId("title").textContent = title;
    byId("caption").textContent = note;
    byId("count-name").textContent = label;
    const two = ["text", "image", "picture"].includes(kind);
    count.min = kind === "image" || kind === "picture" ? "0" : "1";
    count.max = kind === "text" ? inputLimit(all) : limit;
    count.value = params.get("count") || initial;
    output.max = kind === "picture" ? 10000 : 100000;
    output.value = params.get("output") || (kind === "picture" ? 1 : 2000);
    byId("output-name").textContent = kind === "picture" ? "输出张数" : "输出 token";
    byId("output-label").hidden = !two;
    for (const link of controls) {
      if (link.dataset.priceKind === kind) link.setAttribute("aria-current", "page");
      else link.removeAttribute("aria-current");
    }
    room.hidden = false;
    update();
  }
  function save() {
    const params = new URLSearchParams({ board: "prices", kind });
    if (query.value) params.set("q", query.value);
    if (cap != null) params.set("budget", cap.toFixed(8).replace(/\.?0+$/, ""));
    if (size.value) params.set("resolution", size.value);
    if (parameters.value) params.set(...parameters.value.split(":"));
    if (count.value && count.validity.valid && count.valueAsNumber !== kinds[kind][2]) params.set("count", count.value);
    if (!byId("output-label").hidden && output.value && output.validity.valid && output.valueAsNumber !== (kind === "picture" ? 1 : 2000)) {
      params.set("output", output.value);
    }
    history.replaceState(null, "", "?" + params);
  }
  for (const control of [count, output, size, parameters, query]) control.addEventListener("input", event => {
    if (event.isComposing) return;
    update();
    save();
  });
  query.addEventListener("compositionend", () => { update(); save(); });
  for (const link of controls) {
    link.addEventListener("click", event => {
      if (event.button || event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
      event.preventDefault();
      if (link.dataset.priceKind === kind) return;
      history.pushState(null, "", link.href);
      show(new URL(link.href).searchParams);
    });
  }
  root.AIStackPrices = Object.freeze({ show, miniature });
})(globalThis);

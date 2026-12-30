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
    peak: "text", "off-peak": "text", minimax: "text" };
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
  function money(value) {
    return "$" + value.toLocaleString("en-US", { minimumFractionDigits: 2, maximumFractionDigits: 8 });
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
  function covers(rate, count) {
    if (!rate.band) return true;
    const units = val => parseInt(val, 10) * (val.endsWith("M") ? 1024 ** 2 : 1024);
    const [low, high] = rate.band.split("<Token≤");
    return count > units(low) && count <= units(high);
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
    if (rate.basis === "omni") return rate.tokens.toLocaleString("en") + " token/秒 × " +
      money(rate.output) + " ÷ 1,000,000 ≈ " + money(estimate(rate, 1, 0)) + "/秒";
    return context[rate.basis] + (rate.band ? " · " + rate.band : "");
  }
  function matchName(name) {
    return name.toLowerCase().replace(/ \((?:high|medium|max|xhigh)\)$/i, "")
      .replace(/[\s-]/g, "");
  }
  if (typeof AI_STACK_BROWSER === "undefined" && typeof module === "object" && module.exports) {
    module.exports = { types, money, estimate, rateDescription, matchName, covers };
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
  function update() {
    const first = count.valueAsNumber, second = output.valueAsNumber;
    const two = !byId("output-label").hidden;
    const valid = Number.isInteger(first) && count.validity.valid &&
      (!two || (Number.isInteger(second) && output.validity.valid));
    const term = matchName(query.value.trim());
    const prices = all.filter(item => types[item.basis] === kind &&
      (!size.value || item.resolution === size.value) &&
      catalog.accepts(item.spec, parameters.value) &&
      (!term || matchName(item.name + " " + item.vendor).includes(term)) &&
      (!valid || covers(item, first))).map(item => ({
      ...item, total: valid ? estimate(item, first, second) : null,
    }));
    prices.sort((a, b) => a.total - b.total || a.name.localeCompare(b.name, "en"));
    const max = Math.max(...prices.map(item => item.total || 0));
    const legend = valid ? prices.length + " 条费率，按本次估算费用升序排列。点击厂商名称查看原始价目表。" :
      "请输入 " + count.min + " 至 " + count.max + " 之间的整数" + (two ? "，输出为 0 至 " + output.max + " 的整数。" : "。");
    if (valid && !prices.length) {
      const lookup = elem("a", "在模型库核对版本和平台价 ↗");
      const params = new URLSearchParams({ board: "catalog", q: query.value });
      if (parameters.value === "size:unknown") params.set("band", "unknown");
      else if (parameters.value) params.set(...parameters.value.split(":"));
      lookup.href = "?" + params;
      byId("legend").replaceChildren("没有匹配当前规格和输入量的直售报价。", lookup);
    } else {
      byId("legend").textContent = legend + (kind === "text" ? " Qwen 按输入档位计算，K 按 1,024，M 按 1,024K。" : "");
    }
    for (const b of byId("quick").children) {
      b.setAttribute("aria-pressed", String(b.textContent === query.value));
    }
    const rows = byId("rows");
    rows.replaceChildren();
    for (const rate of prices) {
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
      bar.style.width = (max ? rate.total * 100 / max : 0) + "%";
      total.append(elem("strong", valid ? "估算 " + money(rate.total) : "—"), bar);
      origin.append(source(rate), checked(rate));
      li.append(model, unit, total, origin);
      rows.append(li);
    }
  }
  function resolutionText(v) {
    return v.includes("k") ? v.toUpperCase() : v;
  }
  function show(params) {
    const requested = params.get("kind");
    kind = Object.hasOwn(kinds, requested) ? requested : "video";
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
    const picks = { text: ["Qwen", "DeepSeek", "GLM", "MiniMax", "GPT", "Claude", "Gemini"],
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
    count.max = limit;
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

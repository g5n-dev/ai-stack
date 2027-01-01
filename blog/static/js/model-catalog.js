/* The model ID is the evidence for a named weight class. Never infer
   capacity, parameter count or price from another release in the family. */
(function (root) {
  "use strict";
  const aliases = {
    "xai-org": "Grok", "x-ai": "Grok", "deepseek-ai": "DeepSeek", deepseek: "DeepSeek", qwen: "Qwen", moonshotai: "Kimi",
    "z-ai": "GLM", "zai-org": "GLM", minimaxai: "MiniMax", minimax: "MiniMax", tencent: "腾讯",
    xiaomimimo: "MiMo", xiaomi: "MiMo", google: "Google", openai: "OpenAI", anthropic: "Anthropic",
    bytedance: "字节跳动", "bytedance-seed": "字节跳动", baidu: "百度", "wan-ai": "Wan",
    "stepfun-ai": "StepFun", stepfun: "StepFun", tencentarc: "腾讯", "meta-llama": "Llama",
    mistralai: "Mistral", "black-forest-labs": "Black Forest Labs",
  };
  function specification(name) {
    const unknown = { size: "", active: "" };
    if (!/\d[bmt]/i.test(name)) return unknown;
    // A checkpoint may name a host model, a training duration, or data volume.
    // Only a reviewed card can establish the weights of these artifacts.
    if (/^(?:data2vec-audio-|metaclip-|dfn\d+b-clip-|finemath-ablation-|gneissweb\.|gemma-scope-|kvzap-|ahn-)/i.test(name)) return unknown;
    if (/(?:^|[-_ ])(?:sae|(?:ic|a|q)?lora|adapter|dflash\d*|dspark|speculator|draft)(?=$|[-_ :])/i.test(name)) return unknown;
    // Eagle2-1B is a standalone VLM. EAGLE suffixes and eagle3_*_ttt
    // identifiers describe speculative decoding heads for a separate model.
    if (/[-_ ]eagle\d*(?=$|[-_ :])|^eagle\d+_.*_ttt\d+$/i.test(name)) return unknown;
    const effective = /gemma.*-e(\d+(?:\.\d+)?b)(?=$|[-_ :])/i.exec(name);
    if (effective) return { size: "", active: "", effective: effective[1].toUpperCase() };
    // Training token counts (FlexOlmo-7x7B-1T), data sets (3M),
    // component sizes and expert counts cannot establish total parameters.
    if (/\d+(?:x|×|b)\d+[bm](?=$|[-_ :])|[-_ ]\d+e(?=$|[-_ :])|(?:^|[-_ ])molmoe[-_ ]/i.test(name)) return unknown;
    // One pass, stop on conflicting totals. Avoid allocating one iterator
    // and two arrays per ID when the catalogue contains 10k+ checkpoints.
    const units = /(?:^|[-_ ])(\d+(?:\.\d+)?[bmt])(?:[-_ ]?a(\d+(?:\.\d+)?[bmt]))?(?=$|[-_ :])/ig;
    let chosen, only, count = 0, match;
    while ((match = units.exec(name))) {
      count++;
      only = match;
      if (!/b$/i.test(match[1]) && !match[2]) continue;
      if (chosen) return unknown;
      chosen = match;
    }
    if (!chosen && count === 1 && /m$/i.test(only[1])) chosen = only;
    const activeOnly = chosen?.[2] || /(?:^|[-_ ])a(\d+(?:\.\d+)?[bmt])(?=$|[-_ :])/i.exec(name)?.[1];
    return { size: chosen?.[1].toUpperCase() || "", active: activeOnly?.toUpperCase() || "" };
  }
  const bands = [
    ["small", "低于 1B", 1], ["1", "1–7B", 7], ["7", "7–14B", 14],
    ["14", "14–32B", 32], ["32", "32–70B", 70], ["70", "70–100B", 100],
    ["100", "100B–1T", 1000], ["1000", "1T 及以上", Infinity], ["unknown", "总量未标", null],
  ];
  const billions = size => parseFloat(size) * ({ M: .001, B: 1, T: 1000 })[size.slice(-1)];
  function bandOf(size) {
    if (!size) return "unknown";
    const value = billions(size);
    return bands.find(([, , end]) => value < end)[0];
  }
  const usd = new Intl.NumberFormat("en-US", { maximumFractionDigits: 8 });
  function priceText(row) {
    if (row.request != null) return "$" + row.request + " / 次";
    if (row.input == null || row.output == null) return "按实际路由计价";
    const money = value => "$" + usd.format(value);
    return "入 " + money(row.input) + " · 出 " + money(row.output);
  }
  function normalize(text) {
    return text.normalize("NFKC").toLowerCase().replace(/[\s_/‑-]/g, "");
  }
  function cardIndex(specs) {
    // Match a complete, unique model name. Preserve revisions and namespace
    // boundaries, so a benchmark of a dated release cannot inherit a base card.
    const index = new Map();
    const key = name => name.normalize("NFKC").toLowerCase().replace(/[\s_‑-]+/g, "-");
    for (const [id, card] of Object.entries(specs)) {
      for (const name of [id, id.split("/")[1]]) {
        const k = key(name);
        index.set(k, index.has(k) ? null : { ...card, id, card: card.source });
      }
    }
    return name => index.get(key(name)) || specification(name.split("/").pop());
  }
  function cardLink(spec) {
    return "https://huggingface.co/" + (spec.card || spec.id) + "/blob/" + spec.revision + "/README.md";
  }
  function label(spec) {
    if (spec.board) return "榜单规格 " + spec.size;
    if (spec.component) return (spec.visual_generation ? "视觉生成组件 " : "组件 ") + spec.component;
    if (spec.ngram) return "主干 " + spec.backbone + " · 激活 " + spec.active +
      " · N-gram 嵌入 " + spec.ngram + " · MTP " + spec.mtp;
    if (spec.backbone) return "主干 " + spec.backbone + " · 预填充激活 " + spec.prefill + " · 解码激活 " + spec.decode;
    if (spec.effective) return "有效 " + spec.effective;
    const total = spec.revision ? (spec.approximate ? "总量约 " : "总量 ") : "标称 ";
    const scope = spec.per_step ? "每步" : spec.language_decoder ? "语言解码器" : "";
    return [spec.size && total + spec.size, spec.active && scope + "激活 " + spec.active].filter(Boolean).join(" · ");
  }
  // Both public results and API prices use the same units as the directory.
  function sizeOptions(select, records, params) {
    select.replaceChildren(new Option("全部参数规格", ""));
    for (const key of ["size", "active"]) {
      const values = new Set(records.map(spec => spec[key]).filter(Boolean));
      if (!values.size) continue;
      const group = document.createElement("optgroup");
      group.label = key === "active" ? "激活参数" : "总量或榜单规格";
      for (const value of [...values].sort((a, b) => billions(a) - billions(b))) {
        const title = key === "active" ? "激活 " + value : value;
        group.append(new Option(title, key + ":" + value, false, value === params.get(key)));
      }
      select.append(group);
    }
    select.hidden = select.options.length === 1;
    if (!select.hidden && records.some(spec => !spec.size)) {
      select.add(new Option("总量未标", "size:unknown", false, params.get("size") === "unknown"));
    }
  }
  function accepts(spec, choice) {
    if (!choice) return true;
    const [key, value] = choice.split(":");
    return value === "unknown" ? !spec.size : spec[key] === value;
  }
  function flatten(data, specs = {}) {
    const records = [];
    for (const [vendor, sheet] of Object.entries(data)) {
      const channel = vendor === "OpenRouter", reviewed = vendor === "Reviewed";
      const origin = channel ? "https://openrouter.ai/" : "https://huggingface.co/";
      const source = channel ? "channel" : "publisher";
      for (const entry of sheet.items) {
        const id = channel || reviewed ? entry.id : entry;
        if (!/^[\w~-][\w.~-]*\/[\w~-][\w.:~-]*$/.test(id) || id.includes("..")) throw Error("invalid ID");
        const separator = id.indexOf("/");
        const prefix = id.slice(0, separator), name = id.slice(separator + 1);
        const lower = prefix.toLowerCase();
        const org = Object.hasOwn(aliases, lower) ? aliases[lower] : prefix;
        const card = !channel && specs[id];
        const spec = card || specification(name);
        // Keep the common row shape stable. Only reviewed cards have extra
        // metadata, and their provenance never replaces the directory source.
        const row = { id, name, org, size: spec.size, active: spec.active, band: bandOf(spec.size),
          link: origin + id, source, offer: channel ? entry : null,
          checked: sheet.checked, retained: sheet.retained, match: "" };
        if (!channel && (sheet.cards?.[id] || entry.weights)) row.weights = sheet.cards?.[id] || entry.weights;
        if (card) {
          const { source: reference, ...details } = card;
          Object.assign(row, details);
          row.checked = sheet.checked;
          if (reference) row.card = reference;
        } else if (spec.effective) row.effective = spec.effective;
        if (reviewed) {
          if (!Number.isSafeInteger(entry.issue) || entry.issue <= 0 ||
              !/^[a-f0-9]{40}$/.test(entry.revision)) throw Error("invalid review");
          row.review = entry;
          row.checked = entry.checked;
          row.retained = entry.retained;
        }
        records.push(row);
      }
    }
    return records;
  }
  if (typeof AI_STACK_BROWSER === "undefined" && typeof module === "object" && module.exports) {
    module.exports = { specification, flatten, priceText, normalize, bandOf, cardIndex, cardLink, label, accepts };
    return;
  }
  const insights = root.AIStackInsights;
  let permission = "";
  const room = document.getElementById("model-catalog");
  if (!room) return;
  const get = name => document.getElementById("catalog-" + name);
  const inputs = Object.fromEntries(["q", "org", "source", "size", "active"].map(key => [key, get(key)]));
  const specs = JSON.parse(room.dataset.specs);
  const quick = room.querySelector(".catalog-quick"), limit = 18;
  let pending, rows, page = 1, generation = 0, band = "";
  function elem(tag, text) {
    const el = document.createElement(tag);
    if (text != null) el.textContent = text;
    return el;
  }
  function entry(r) {
    const li = elem("li");
    const model = elem("a", r.id);
    model.href = room.dataset.search + "?" + new URLSearchParams({ q: r.name });
    model.title = "查看 " + r.name + " 的相关文章";
    const value = r.component || r.effective ? label(r) : r.backbone ? "主干 " + r.backbone :
      (r.approximate ? "约 " : "") + (r.size || "—");
    const params = elem("div", value);
    if (r.active) {
      const scope = r.per_step ? "每步" : r.language_decoder ? "语言解码器" : r.revision ? "" : "标称";
      params.append(elem("small", scope + "激活 " + r.active));
    }
    if (r.prefill) params.append(elem("small", "预填充激活 " + r.prefill), elem("small", "解码激活 " + r.decode));
    if (r.ngram) params.append(elem("small", "N-gram 嵌入 " + r.ngram), elem("small", "MTP " + r.mtp));
    if (r.revision) {
      const card = elem("a", "模型卡 ↗");
      card.href = cardLink(r);
      card.title = r.id + " · 参数来源 · 核验 " + specs[r.id].checked;
      card.setAttribute("aria-label", card.title);
      params.append(card);
    }
    const context = elem("span", r.offer?.context ? r.offer.context.toLocaleString("en-US") : "—");
    const offer = elem("div", r.offer ? priceText(r.offer) : "—");
    if (r.offer?.tiered) offer.append(elem("small", "分档计费 · 基础价"));
    const source = elem("div"), link = elem("a", (r.offer ? "OpenRouter" : "Hugging Face") + " ↗");
    link.href = r.link;
    link.setAttribute("aria-label", r.id + " · " + link.textContent);
    const date = elem("small", (r.retained ? "沿用 " : "核验 ") + r.checked);
    if (r.retained) date.className = "retained";
    source.append(insights.badge(r.access, true), link, date);
    if (r.review) {
      const repo = elem("a", "核验版本 ↗");
      repo.href = r.link + "/tree/" + r.review.revision;
      repo.title = r.id + " · 仓库创建于 " + r.review.created;
      const request = elem("a", "申请 #" + r.review.issue + " ↗");
      request.href = "https://github.com/g5n-dev/ai-stack/issues/" + r.review.issue;
      source.append(repo, document.createTextNode(" "), request);
      if (r.review.task) params.append(elem("small", r.review.task));
    }
    li.append(model, params, context, offer, source);
    return li;
  }
  function searchKey(row) {
    // Most visits browse by vendor or size without using the text box.
    return row.match ||= normalize(row.id) + " " + normalize(row.org);
  }
  function update(save = true) {
    if (!rows) return;
    const { q, org, source, size, active } = inputs;
    // Read the controls once. A scan of 10k releases must not cross the DOM
    // boundary several times for every record or allocate two filtered lists.
    const term = normalize(q.value), vendor = org.value, origin = source.value;
    const activeSize = active.value, totalSize = size.value;
    const counts = new Map(bands.map(([id]) => [id, insights.blank()]));
    const overall = insights.blank();
    const results = [];
    let offers = 0;
    for (const row of rows) {
      if ((vendor && row.org !== vendor) || (origin && row.source !== origin) ||
          (activeSize && row.active !== activeSize) || (term && !searchKey(row).includes(term))) continue;
      if (totalSize && row.size !== totalSize) continue;
      insights.add(counts.get(row.band), row.access.state);
      insights.add(overall, row.access.state);
      if (permission && row.access.state !== permission) continue;
      if (band && row.band !== band) continue;
      results.push(row);
      if (row.offer) offers++;
    }
    const grid = [{ key: "", name: totalSize || "全部规格", counts: overall }];
    for (const [key, name] of bands) {
      if (!totalSize) grid.push({ key, name, counts: counts.get(key) });
    }
    insights.matrix(get("bands"), grid, band, permission, (key, state) => {
      const reset = key === band && state === permission;
      band = reset ? "" : key;
      permission = reset ? "" : state;
      page = 1;
      update();
    }, true);
    const pages = Math.max(1, Math.ceil(results.length / limit));
    page = Math.min(pages, page);
    get("status").textContent = results.length ? "发布方仓库 " + (results.length - offers) +
      " 条 · OpenRouter " + offers + " 条。两类来源可能包含同一模型。" : "没有匹配的模型，可清除筛选或缩短型号。";
    get("list").replaceChildren(...results.slice((page - 1) * limit, page * limit).map(entry));
    get("page").textContent = page + " / " + pages;
    get("prev").disabled = page === 1;
    get("next").disabled = page === pages;
    get("view").hidden = !results.length;
    for (const b of quick.children) b.setAttribute("aria-pressed", String(b.textContent === vendor));
    if (save) {
      const params = new URLSearchParams({ board: "catalog" });
      if (band) params.set("band", band);
      if (permission) params.set("license", permission);
      for (const [key, input] of Object.entries(inputs)) if (input.value) params.set(key, input.value);
      if (page > 1) params.set("page", String(page));
      history.replaceState(null, "", "?" + params);
    }
  }
  function setup(data) {
    rows = flatten(data, specs);
    for (const row of rows) row.access = insights.catalogAccess(row);
    const unique = key => [...new Set(rows.map(r => r[key]).filter(Boolean))];
    const orgs = unique("org").sort((a, b) => a.localeCompare(b, "en"));
    inputs.org.append(...orgs.map(org => new Option(org, org)));
    for (const key of ["size", "active"]) {
      const sizes = unique(key).sort((a, b) => billions(a) - billions(b));
      inputs[key].append(...sizes.map(value => new Option(value, value)));
    }
    for (const family of ["Qwen", "DeepSeek", "Kimi", "GLM", "MiniMax", "MiMo", "腾讯", "字节跳动", "Google", "Grok", "OpenAI", "Anthropic"]) {
      if (!orgs.includes(family)) continue;
      const button = elem("button", family);
      button.type = "button";
      button.addEventListener("click", () => {
        inputs.org.value = inputs.org.value === family ? "" : family;
        inputs.q.value = inputs.size.value = inputs.active.value = band = "";
        page = 1;
        update();
      });
      quick.append(button);
    }
  }
  async function show(params) {
    room.hidden = false;
    const token = ++generation;
    try {
      if (!pending) pending = fetch(room.dataset.file, { credentials: "same-origin" }).then(response => {
        if (!response.ok) throw Error("catalog");
        return response.json();
      }).then(setup);
      await pending;
      if (token !== generation || room.hidden) return;
      for (const [key, input] of Object.entries(inputs)) {
        input.value = (params.get(key) || "").slice(0, 100);
        if (input.selectedIndex === -1) input.selectedIndex = 0;
      }
      permission = insights.licenseFilter(params);
      band = !inputs.size.value && bands.some(([id]) => id === params.get("band")) ? params.get("band") : "";
      page = Math.max(1, parseInt(params.get("page"), 10) || 1);
      update(false);
    } catch {
      pending = null;
      get("status").textContent = "模型库暂时无法加载。点击「模型库」重试。";
    }
  }
  for (const input of Object.values(inputs)) {
    input.addEventListener("input", event => {
      if (event.isComposing) return;
      if (input === inputs.size) band = "";
      page = 1;
      update();
    });
    input.addEventListener("compositionend", () => { page = 1; update(); });
  }
  get("clear").addEventListener("click", () => {
    for (const input of Object.values(inputs)) input.value = "";
    permission = band = "";
    page = 1;
    update();
  });
  for (const [id, change] of [["prev", -1], ["next", 1]]) {
    get(id).addEventListener("click", () => {
      page += change;
      update();
      get("list").querySelector("a")?.focus({ preventScroll: true });
      get("status").scrollIntoView({ block: "start" });
    });
  }
  root.AIStackCatalog = Object.freeze({ show, resolve: cardIndex(specs), cardLink, label, sizeOptions, accepts });
})(globalThis);

/* The model ID is the evidence for a named weight class. Never infer
   capacity, parameter count or price from another release in the family. */
(function (root) {
  "use strict";
  const aliases = {
    "deepseek-ai": "DeepSeek", deepseek: "DeepSeek", qwen: "Qwen", moonshotai: "Kimi",
    "z-ai": "GLM", "zai-org": "GLM", minimaxai: "MiniMax", minimax: "MiniMax", tencent: "腾讯",
    xiaomimimo: "MiMo", xiaomi: "MiMo", google: "Google", openai: "OpenAI", anthropic: "Anthropic",
    bytedance: "字节跳动", "bytedance-seed": "字节跳动", baidu: "百度", "wan-ai": "Wan",
    "stepfun-ai": "StepFun", stepfun: "StepFun", tencentarc: "腾讯", "meta-llama": "Llama",
    mistralai: "Mistral", "black-forest-labs": "Black Forest Labs",
  };
  function specification(name) {
    // A version (3.5), quantization (Q4) or context length (128K) is not a size.
    const hit = /(?:^|[-_ ])(\d+(?:\.\d+)?)([bmt])(?:[-_ ]?a(\d+(?:\.\d+)?)([bmt]))?(?=$|[-_ :])/i.exec(name);
    const size = hit ? hit[1] + hit[2].toUpperCase() : "";
    const activeOnly = /(?:^|[-_ ])a(\d+(?:\.\d+)?[bmt])(?=$|[-_ :])/i.exec(name);
    const active = hit?.[3] ? hit[3] + hit[4].toUpperCase() : activeOnly?.[1].toUpperCase() || "";
    const effective = /gemma.*-e(\d+(?:\.\d+)?b)(?=$|[-_ :])/i.exec(name);
    if (effective) return { size: "", active: "", effective: effective[1].toUpperCase() };
    return { size, active };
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
  function priceText(row) {
    if (row.request != null) return "$" + row.request + " / 次";
    if (row.input == null || row.output == null) return "按实际路由计价";
    const money = value => "$" + value.toLocaleString("en-US", { maximumFractionDigits: 8 });
    return "入 " + money(row.input) + " · 出 " + money(row.output);
  }
  function normalize(text) {
    return text.normalize("NFKC").toLowerCase().replace(/[\s_/‑-]/g, "");
  }
  function flatten(data, specs = {}) {
    const records = [];
    for (const [vendor, sheet] of Object.entries(data)) {
      const channel = vendor === "OpenRouter";
      for (const entry of sheet.items) {
        const id = channel ? entry.id : entry;
        if (!/^[\w~-][\w.~-]*\/[\w~-][\w.:~-]*$/.test(id) || id.includes("..")) throw Error("invalid ID");
        const [prefix, name] = id.split("/");
        const org = aliases[prefix.toLowerCase()] || prefix;
        const origin = channel ? "https://openrouter.ai/" : "https://huggingface.co/";
        const spec = { ...specification(name), ...(!channel && specs[id]) };
        if (spec.source) spec.card = spec.source;
        records.push({ id, name, org, ...spec, band: bandOf(spec.size), link: origin + id,
          source: channel ? "channel" : "publisher", offer: channel ? entry : null,
          checked: sheet.checked, retained: sheet.retained, match: normalize(id) + " " + normalize(org) });
      }
    }
    return records;
  }
  if (typeof module === "object" && module.exports) {
    module.exports = { specification, flatten, priceText, normalize, bandOf };
    return;
  }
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
    const params = elem("div", r.backbone ? "主干 " + r.backbone : r.effective ? "有效 " + r.effective :
      (r.approximate ? "约 " : "") + (r.size || "—"));
    if (r.active) {
      const scope = r.per_step ? "每步" : r.language_decoder ? "语言解码器" : r.revision ? "" : "标称";
      params.append(elem("small", scope + "激活 " + r.active));
    }
    if (r.prefill) params.append(elem("small", "预填充激活 " + r.prefill), elem("small", "解码激活 " + r.decode));
    if (r.revision) {
      const card = elem("a", "模型卡 ↗");
      card.href = "https://huggingface.co/" + (r.card || r.id) + "/blob/" + r.revision + "/README.md";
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
    source.append(link, date);
    li.append(model, params, context, offer, source);
    return li;
  }
  function update(save = true) {
    if (!rows) return;
    const { q, org, source, size, active } = inputs;
    const term = normalize(q.value);
    const subset = rows.filter(row => (!org.value || row.org === org.value) &&
      (!source.value || row.source === source.value) && (!active.value || row.active === active.value) &&
      (!term || row.match.includes(term)));
    const counts = new Map();
    for (const r of subset) counts.set(r.band, (counts.get(r.band) || 0) + 1);
    const peak = Math.max(1, ...counts.values());
    for (const button of get("bands").children) {
      const key = button.dataset.band, n = counts.get(key) || 0;
      button.setAttribute("aria-pressed", String(band === key));
      button.disabled = !n && band !== key;
      button.querySelector("b").textContent = n;
      button.querySelector("i").style.width = 100 * n / peak + "%";
    }
    const results = subset.filter(row => (!size.value || row.size === size.value) && (!band || row.band === band));
    const n = results.filter(row => row.offer).length;
    const pages = Math.max(1, Math.ceil(results.length / limit));
    page = Math.min(pages, page);
    get("status").textContent = results.length ? "发布方仓库 " + (results.length - n) +
      " 条 · OpenRouter " + n + " 条。两类来源可能包含同一模型。" : "没有匹配的模型，可清除筛选或缩短型号。";
    get("list").replaceChildren(...results.slice((page - 1) * limit, page * limit).map(entry));
    get("page").textContent = page + " / " + pages;
    get("prev").disabled = page === 1;
    get("next").disabled = page === pages;
    get("view").hidden = !results.length;
    for (const b of quick.children) b.setAttribute("aria-pressed", String(b.textContent === org.value));
    if (save) {
      const params = new URLSearchParams({ board: "catalog" });
      if (band) params.set("band", band);
      for (const [key, input] of Object.entries(inputs)) if (input.value) params.set(key, input.value);
      if (page > 1) params.set("page", String(page));
      history.replaceState(null, "", "?" + params);
    }
  }
  function setup(data) {
    rows = flatten(data, specs);
    const unique = key => [...new Set(rows.map(r => r[key]).filter(Boolean))];
    const orgs = unique("org").sort((a, b) => a.localeCompare(b, "en"));
    for (const org of orgs) inputs.org.add(new Option(org, org));
    for (const key of ["size", "active"]) {
      for (const value of unique(key).sort((a, b) => billions(a) - billions(b))) inputs[key].add(new Option(value, value));
    }
    for (const [id, label] of bands) {
      const button = elem("button");
      button.type = "button";
      button.dataset.band = id;
      button.append(elem("span", label), elem("b"), elem("i"));
      button.addEventListener("click", () => {
        band = band === id ? "" : id;
        inputs.size.value = "";
        page = 1;
        update();
      });
      get("bands").append(button);
    }
    for (const family of ["Qwen", "DeepSeek", "Kimi", "GLM", "MiniMax", "MiMo", "腾讯", "字节跳动", "OpenAI", "Anthropic"]) {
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
    band = "";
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
  root.AIStackCatalog = Object.freeze({ show, specification });
})(globalThis);

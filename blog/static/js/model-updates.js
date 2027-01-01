/* A release can be discovered before anyone benchmarks it or writes a post. */
(function (root) {
  "use strict";
  const kinds = {
    launch: "发布", preview: "预览", open: "开放权重", access: "开放使用", price: "价格",
    boost: "升级", sunset: "弃用计划", retire: "退役", shutdown: "停止服务", transfer: "迁移",
    reset: "额度", guide: "指引", voice: "语音", tempo: "语速", fade: "音效", pronounce: "发音",
    portrait: "图像", swarm: "协作", steer: "控制", search: "搜索", vision: "视觉",
    memory: "记忆", motion: "视频",
  };
  const tabs = { all: "全部", release: "新模型", access: "开放与接入", update: "产品更新",
    price: "价格", change: "迁移与下线" };
  function group(kind) {
    if (kind === "launch" || kind === "preview") return "release";
    if (kind === "open" || kind === "access") return "access";
    if (kind === "price") return "price";
    if (["sunset", "retire", "shutdown", "transfer"].includes(kind)) return "change";
    return "update";
  }
  function normalize(text) {
    return text.normalize("NFKC").toLowerCase().replace(/[\s_·‐‑–—-]+/g, "");
  }
  function matches(entry, query) {
    if (!query) return true;
    return [entry.model, entry.vendor, entry.api?.id, ...(entry.labels || [])]
      .some(value => value && normalize(value).includes(query));
  }
  function filter(rows, params) {
    const query = normalize(params.q || "");
    const counts = Object.fromEntries(Object.keys(tabs).map(name => [name, 0]));
    const filtered = rows.filter(entry => {
      if ((params.date && params.date !== entry.date) || (params.vendor && params.vendor !== entry.vendor) ||
          !matches(entry, query)) return false;
      const type = group(entry.kind);
      counts.all++;
      counts[type]++;
      return !params.type || params.type === "all" || params.type === type;
    });
    return { filtered, counts };
  }
  if (typeof AI_STACK_BROWSER === "undefined" && typeof module === "object" && module.exports) {
    module.exports = { normalize, filter, matches, group, kinds };
    return;
  }
  const id = key => document.getElementById("updates-" + key);
  const make = (tag, cls = "", label) => {
    const el = document.createElement(tag);
    if (cls) el.className = cls;
    if (label != null) el.textContent = label;
    return el;
  };
  const route = (params, path = "/models/") => path + "?" + new URLSearchParams(params);
  const anchor = (label, url, cls = "") => {
    const link = make("a", cls, label);
    link.href = url;
    return link;
  };
  const eventLink = (model, date) => route({ board: "events", q: model, ...(date && { date }) });
  function latest(info) {
    if (!info) return;
    const el = document.getElementById("latest-release");
    el.textContent = (info.kind === "preview" ? "最新预览　" : "最新发布　") + info.model + " ↗";
    el.href = eventLink(info.model, info.date);
    el.hidden = false;
  }
  function tariffs(api) {
    const panel = make("section", "update-tariffs");
    panel.append(anchor("API 价格 · 美元 / 百万 token ↗", api.source));
    const table = make("table");
    table.setAttribute("aria-label", api.id + " 原厂阶梯价格");
    const head = table.createTHead().insertRow();
    for (const title of ["输入长度", "输入", "缓存输入", "输出"]) head.append(make("th", "", title));
    const body = table.createTBody();
    api.tiers.forEach((rates, index) => {
      const row = body.insertRow();
      row.append(make("th", "", (index ? "≥ " : "< ") + api.threshold.toLocaleString("en")));
      for (const cost of rates) row.append(make("td", "", "$" + cost.toFixed(2)));
    });
    const terms = (api.beta ? "测试期间按五折计费。" : "") + "达到分界点后，整次请求适用长上下文费率。";
    panel.append(table, make("p", "", terms), make("small", "", (api.retained ? "沿用 " : "核验 ") + api.checked));
    return panel;
  }
  function item(entry, compact, single = false) {
    const { date, kind, model, vendor, note, proof, url, api } = entry;
    const card = make("article", "update-card");
    card.dataset.type = group(kind);
    const meta = make("header");
    const time = make("time", "", date);
    time.dateTime = date;
    meta.append(make("span", "update-tag", kinds[kind]), time, anchor(vendor + " ↗", url, "update-source"));
    const title = make("h3");
    title.append(anchor(model, eventLink(model, date)));
    card.append(meta, title);
    if (api && single) {
      card.classList.add("update-focus");
      card.append(tariffs(api));
    }
    if (api) {
      const spec = make("div", "update-spec");
      spec.append(make("code", "", api.id), make("span", "", "上下文 " + api.context.toLocaleString("en") + " tokens"));
      if (api.beta) spec.append(make("span", "", "限受邀企业测试"));
      card.append(spec);
    }
    if (!compact) {
      card.append(make("p", "update-note", note));
      if (proof) {
        const quote = make("blockquote", "", proof + (Array.from(proof).length === 260 ? "…" : ""));
        quote.cite = url;
        card.append(quote);
      }
      if (api && !single) {
        const price = make("p", "update-rate");
        const terms = api.beta ? "测试期五折 · " : "";
        price.append(anchor(terms + "输入 $" + api.input + " / 输出 $" + api.output + " 每百万 token ↗", api.source),
          make("span", "", "输入低于 " + api.threshold.toLocaleString("en") + " tokens · " +
            (api.retained ? "沿用 " : "核验 ") + api.checked));
        card.append(price);
      }
    }
    const links = make("footer");
    links.append(anchor("原始公告 ↗", url));
    if (api?.docs) links.append(anchor("开发文档 ↗", api.docs));
    if (api) links.append(anchor("估算费用", route({ board: "prices", kind: "text", q: api.id })));
    if (!compact) {
      links.append(anchor("检索评测", route({ board: "arena", q: model })),
        anchor("查相关文章", route({ q: model }, "/search/")));
    }
    card.append(links);
    return card;
  }
  let notices, serial = 0;
  async function loadNotices() {
    const hash = document.getElementById("search-updates")?.content.textContent.trim();
    if (!/^[a-f0-9]{64}$/.test(hash)) return [];
    const response = await fetch("/models/reading/" + hash + ".json", { credentials: "same-origin", redirect: "error" });
    if (!response.ok) throw Error("Official announcements unavailable");
    const data = await response.arrayBuffer();
    const digest = new Uint8Array(await crypto.subtle.digest("SHA-256", data));
    if (Array.from(digest, b => b.toString(16).padStart(2, "0")).join("") !== hash) {
      throw Error("Stale announcements");
    }
    return JSON.parse(new TextDecoder().decode(data));
  }
  async function lookup(raw) {
    const result = document.getElementById("official-results"), current = ++serial;
    if (!result) return 0;
    result.hidden = true;
    result.replaceChildren();
    const q = raw.trim();
    if (normalize(q).length < 2) return 0;
    try {
      const entries = await (notices ||= loadNotices());
      if (current !== serial) return 0;
      const { filtered } = filter(entries, { q });
      if (!filtered.length) return 0;
      const header = make("header", "updates-heading");
      const label = make("h2", "site-section-title", "官方动态");
      header.append(label, anchor("查看全部 " + filtered.length + " 条 ↗", eventLink(q)));
      const grid = make("div", "updates-items");
      grid.replaceChildren(...filtered.slice(0, 3).map(r => item(r, true)));
      result.replaceChildren(header, grid);
      result.hidden = false;
      return filtered.length;
    } catch {
      notices = null;
      // An unavailable publisher index must not hide Pagefind matches.
      return 0;
    }
  }
  const perPage = 12;
  let generation = 0;
  async function show(params, read) {
    const request = ++generation;
    const query = id("query"), vendor = id("vendor"), day = id("day"), items = id("items");
    const types = id("types"), pages = id("index").parentElement;
    let type = Object.hasOwn(tabs, params.get("type")) ? params.get("type") : "all";
    let page = Math.max(1, parseInt(params.get("page"), 10) || 1);
    items.replaceChildren();
    pages.hidden = true;
    id("total").textContent = "正在读取公告…";
    query.value = (params.get("q") || "").slice(0, 100);
    day.value = params.get("date") || "";
    let entries;
    try {
      entries = await read();
    } catch {
      if (request === generation) id("total").textContent = "暂时无法读取公告，请刷新页面重试。";
      return;
    }
    if (request !== generation || document.getElementById("model-updates").hidden) return;
    const vendors = [...new Set(entries.map(r => r.vendor))].sort((a, b) => a.localeCompare(b, "zh"));
    vendor.replaceChildren(new Option("全部发布方", ""), ...vendors.map(name => new Option(name, name)));
    if (vendors.includes(params.get("vendor"))) vendor.value = params.get("vendor");
    const buttons = new Map();
    for (const [key, label] of Object.entries(tabs)) {
      const button = make("button", "", label);
      button.type = "button";
      const count = make("b");
      button.append(count);
      button.onclick = () => { type = key; resetPage(); };
      buttons.set(key, button);
    }
    types.replaceChildren(...buttons.values());
    function draw(save = true) {
      const q = query.value.trim();
      const { filtered, counts } = filter(entries, { type, q, vendor: vendor.value, date: day.value });
      for (const [key, button] of buttons) {
        button.setAttribute("aria-pressed", String(key === type));
        button.lastChild.textContent = counts[key];
      }
      const n = Math.max(1, Math.ceil(filtered.length / perPage));
      page = Math.min(n, Math.max(1, page));
      const slice = filtered.slice((page - 1) * perPage, page * perPage);
      items.replaceChildren(...slice.map(r => item(r, false, slice.length === 1)));
      id("total").textContent = slice.length ?
        filtered.length + " 条动态 · " + new Set(filtered.map(r => r.vendor)).size + " 个发布方 · 最近公告 " + filtered[0].date :
        "没有符合条件的官方动态，试试其他型号或重置筛选。";
      pages.hidden = n <= 1;
      id("prev").disabled = page <= 1;
      id("next").disabled = page >= n;
      id("index").textContent = page + " / " + n;
      if (save) {
        const state = new URLSearchParams({ board: "events" });
        if (q) state.set("q", q);
        if (vendor.value) state.set("vendor", vendor.value);
        if (day.value) state.set("date", day.value);
        if (type !== "all") state.set("type", type);
        if (page > 1) state.set("page", String(page));
        history.replaceState(null, "", "?" + state);
      }
    }
    function resetPage() { page = 1; draw(); }
    function flip(direction) {
      page += direction;
      draw();
      types.scrollIntoView({ block: "start" });
    }
    query.oninput = day.onchange = vendor.onchange = resetPage;
    id("prev").onclick = () => flip(-1);
    id("next").onclick = () => flip(1);
    id("reset").onclick = () => {
      query.value = day.value = vendor.value = "";
      type = "all";
      resetPage();
      query.focus();
    };
    draw(false);
  }
  root.AIStackUpdates = Object.freeze({ latest, lookup, show });
})(globalThis);

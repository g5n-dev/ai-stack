/* Local taps and GitHub accounts are independent of each other, and of
   scores. No client identifiers, visitor tokens or automatic voting. */
(function (root) {
  "use strict";
  const prefix = "ai-stack:cheer:1:";
  const memory = new Map();
  const clean = text => text.normalize("NFKC").trim().toLowerCase().replace(/\s+/g, " ");
  function read(key) {
    if (memory.has(key)) return memory.get(key);
    try {
      const n = Number(root.localStorage.getItem(key));
      return Number.isSafeInteger(n) && n > 0 ? n : 0;
    } catch {
      memory.set(key, 0);
      return 0;
    }
  }
  function update(button, key) {
    const n = read(key);
    const scope = memory.has(key) ? "本页" : "本机";
    button.dataset.active = String(n > 0);
    button.querySelector("output").textContent = scope + " " + n.toLocaleString("zh-CN");
    button.setAttribute("aria-label", "为 " + button.dataset.name + " 打 call，" + scope + "已打 " + n + " 次");
    button.title = button.getAttribute("aria-label") + "，不影响评测排名";
  }
  function sync(key) {
    for (const button of document.querySelectorAll("button.model-cheer")) {
      if (!key || button.dataset.cheer === key) update(button, button.dataset.cheer);
    }
  }
  function cheer(key) {
    const count = Math.min(Number.MAX_SAFE_INTEGER, read(key) + 1);
    try {
      root.localStorage.setItem(key, String(count));
      memory.delete(key);
    } catch { memory.set(key, count); }
    sync(key);
  }
  function bind(button, name, action, group = "model") {
    const key = prefix + group + ":" + clean(name);
    button.classList.add("model-cheer");
    button.type = "button";
    button.dataset.cheer = key;
    button.dataset.name = name;
    if (!button.childElementCount) {
      const heart = document.createElement("span");
      heart.setAttribute("aria-hidden", "true");
      heart.textContent = "♥";
      const count = document.createElement("output");
      count.setAttribute("aria-live", "off");
      button.append(heart, "打 call", count);
    }
    update(button, key);
    button.onclick = () => {
      action?.();
      // Where supported, serialise simultaneous taps from different tabs.
      if (navigator.locks?.request && !memory.has(key)) {
        navigator.locks.request(key, () => cheer(key)).catch(() => cheer(key));
      } else cheer(key);
      const heart = button.firstElementChild;
      if (heart.animate && root.AIStackMotion.enabled) {
        heart.getAnimations().forEach(a => a.cancel());
        heart.animate([{ transform: "scale(.83)" }, { transform: "translateY(-5px) scale(1.55) rotate(-11deg)" },
          { transform: "scale(1)" }], { duration: 440, easing: "ease-out" });
      }
    };
    return button;
  }
  root.addEventListener("storage", e => {
    if (!e.key || e.key.startsWith(prefix)) sync(e.key);
  });

  // Ordinary page loads only see a small aggregate from the build. The
  // GitHub reaction belongs to the logged-in visitor; the page cannot cast
  // one. Only read a single trusted comment after a visit or manual refresh.
  const api = "https://api.github.com/repos/g5n-dev/ai-stack/issues/";
  const issue = "https://github.com/g5n-dev/ai-stack/issues/684";
  const board = document.getElementById("rank-board");
  const pinned = JSON.parse(board?.dataset.cheers || "{}").comments || {};
  const snapshot = JSON.parse(board?.dataset.cheerCounts || "{}");
  const ids = { ...pinned, ...snapshot.extra };
  root.AIStackFamily.register(Object.keys(snapshot.extra || {}));
  const counts = new Map(), pending = new Set(), errors = new Set();
  const storage = "ai-stack:github-hearts:1";
  let returning, timer;
  const valid = n => Number.isSafeInteger(n) && n >= 0;
  function remember(id, n, time) {
    if (valid(n) && valid(time) && time <= 8640000000000000 && time > (counts.get(id)?.time || 0)) {
      counts.set(id, { n, time });
    }
  }
  function restore() {
    try {
      const data = JSON.parse(root.sessionStorage.getItem(storage) || "[]");
      for (const [id, { n, time }] of data) remember(id, n, time);
    } catch { /* Disabled storage never blocks public totals. */ }
  }
  const built = Date.parse(snapshot.as_of);
  for (const [id, n] of Object.entries(snapshot.counts || {})) remember(Number(id), n, built);
  restore();
  function updateSupport(el) {
    const id = Number(el.dataset.comment), name = el.dataset.family;
    const [link, refresh] = el.children;
    const record = counts.get(id);
    const count = record ? record.n.toLocaleString("zh-CN") + " 人" : "应援";
    const when = record ? " · " + new Date(record.time).toISOString().slice(0, 16).replace("T", " ") + " UTC" : "";
    const label = name === "Seed" ? "豆包" : name;
    link.textContent = "GitHub ♥ " + count + " ↗";
    link.title = label + " 系列 · 在 GitHub 给固定评论点 ❤️，每账号计一次，公开可撤销" + when;
    link.setAttribute("aria-label", "在 GitHub 支持 " + label + " 系列，" +
      (record ? count + "已支持" : "查看支持人数") + "，需登录并公开点爱心");
    const failed = errors.has(id);
    refresh.disabled = pending.has(id);
    refresh.textContent = pending.has(id) ? "…" : failed ? "重试" : "↻";
    refresh.title = failed ? "暂时无法更新，已保留上次读数" : "刷新 " + label + " 系列支持人数" + when;
    refresh.setAttribute("aria-label", refresh.title);
  }
  function redraw(id) {
    for (const el of document.querySelectorAll(".model-support[data-comment]")) {
      if (id === Number(el.dataset.comment)) updateSupport(el);
    }
  }
  async function refreshCount(family, id) {
    if (id !== ids[family] || pending.has(id)) return;
    pending.add(id);
    redraw(id);
    const controller = new AbortController();
    const timeout = setTimeout(() => controller.abort(), 6200);
    try {
      const endpoint = api + "comments/" + id;
      const response = await fetch(endpoint, {
        credentials: "omit", referrerPolicy: "no-referrer", redirect: "error",
        cache: "no-store", signal: controller.signal,
      });
      if (!response.ok) throw Error();
      const item = await response.json(), total = item.reactions?.heart;
      if (item.id !== id || item.issue_url !== api + "684" || !valid(total) ||
          item.user?.id !== (pinned[family] === id ? 25024102 : 41898282)) throw Error();
      // A manual read supersedes a build even when the device clock lags.
      counts.set(id, { n: total, time: Date.now() });
      errors.delete(id);
      try { root.sessionStorage.setItem(storage, JSON.stringify([...counts])); } catch { /* Memory-only. */ }
    } catch { errors.add(id); }
    finally {
      clearTimeout(timeout);
      pending.delete(id);
      redraw(id);
    }
  }
  function resume() {
    if (!returning || document.hidden) return;
    clearTimeout(timer);
    timer = setTimeout(() => {
      const target = returning;
      returning = null;
      if (target) refreshCount(target.family, target.id);
    }, 350);
  }
  root.addEventListener("focus", resume);
  document.addEventListener("visibilitychange", resume);
  function support(el, name) {
    const family = root.AIStackFamily.familyOf(name);
    const id = ids[family];
    el.hidden = !valid(id) || !id;
    if (el.hidden) {
      el.removeAttribute("data-comment");
      return;
    }
    if (!el.childElementCount) {
      const link = document.createElement("a"), refresh = document.createElement("button");
      link.target = "_blank";
      link.rel = "noopener noreferrer";
      link.onclick = () => {
        clearTimeout(timer);
        returning = { family: el.dataset.family, id: Number(el.dataset.comment) };
      };
      refresh.type = "button";
      refresh.onclick = () => refreshCount(el.dataset.family, Number(el.dataset.comment));
      el.append(link, refresh);
    }
    el.dataset.family = family;
    el.dataset.comment = id;
    el.firstElementChild.href = issue + "#issuecomment-" + id;
    updateSupport(el);
  }
  root.AIStackCheers = { bind, support };
})(globalThis);

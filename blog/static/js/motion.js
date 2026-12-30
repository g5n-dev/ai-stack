/* One preference and one visibility-aware frame clock for decorative layers. */
(() => {
  "use strict";
  const root = document.documentElement;
  const key = "ai-stack:motion";
  const reduced = matchMedia("(prefers-reduced-motion: reduce)");
  const toggles = document.querySelectorAll("[data-motion-toggle]");
  const fields = new Map();
  let enabled, frame = 0, last = 0, active = [];

  function preference() {
    try {
      const value = localStorage.getItem(key);
      if (value === "off") return false;
      if (value === "on") return true;
    } catch { /* Storage is optional. */ }
    return !reduced.matches;
  }

  function tick(now) {
    if (now - last >= 32) {
      const dt = last ? Math.min(80, now - last) / 1000 : 1 / 30;
      last = now;
      for (const field of active) field.draw(dt);
    }
    // A one-shot effect can unregister the last field from its draw call.
    // Do not leave an empty frame loop running until the next scroll.
    frame = active.length ? requestAnimationFrame(tick) : 0;
  }

  function schedule() {
    active = enabled && !document.hidden ? [...fields.values()].filter((f) => f.visible) : [];
    if (active.length && !frame) {
      last = 0;
      frame = requestAnimationFrame(tick);
    } else if (!active.length && frame) {
      cancelAnimationFrame(frame);
      frame = 0;
    }
  }

  const visibility = window.IntersectionObserver && new IntersectionObserver((entries) => {
    for (const entry of entries) {
      const field = fields.get(entry.target);
      if (field) field.visible = entry.isIntersecting;
    }
    schedule();
  });

  function watch(element, draw) {
    fields.set(element, { draw, visible: !visibility });
    visibility?.observe(element);
    schedule();
    return () => {
      visibility?.unobserve(element);
      fields.delete(element);
      schedule();
    };
  }

  function apply(value) {
    enabled = value;
    root.dataset.motion = enabled ? "on" : "off";
    const action = enabled ? "暂停动效" : "开启动效";
    const hero = document.querySelector(".particle-toggle");
    toggles.forEach((button) => {
      button.hidden = Boolean(hero && button.closest("[data-site-header]"));
      button.title = action + " · 全站生效";
      button.setAttribute("aria-label", action + "（全站）");
      button.querySelector("span").textContent = action;
      button.querySelector("path").setAttribute("d", enabled ? "M7 5v10m6-10v10" : "M6 4l9 6-9 6z");
    });
    schedule();
    window.dispatchEvent(new CustomEvent("ai-stack:motion", { detail: { enabled } }));
  }

  toggles.forEach((button) => button.addEventListener("click", () => {
    apply(!enabled);
    try { localStorage.setItem(key, root.dataset.motion); } catch { /* Page-only choice. */ }
  }));
  reduced.addEventListener("change", () => {
    try { localStorage.removeItem(key); } catch { /* Follow the OS without storage. */ }
    apply(!reduced.matches);
  });
  window.addEventListener("storage", (event) => {
    if (event.key === key || event.key === null) apply(preference());
  });
  document.addEventListener("visibilitychange", schedule);
  window.addEventListener("pageshow", (event) => {
    if (event.persisted) apply(preference());
  });
  apply(preference());
  window.AIStackMotion = Object.freeze({ watch, get enabled() { return enabled; } });

  // The links, disclosure controls and captions already work without JS.
  // Leave the four-canvas decoration off the critical path of the article.
  const tree = document.querySelector("[data-reading-tree]");
  const runtime = document.head.querySelector("#reading-tree-runtime")?.content.querySelector("script");
  if (tree && runtime) {
    const enhance = () => {
      const script = document.createElement("script");
      script.src = runtime.src;
      document.head.append(script);
    };
    if (window.IntersectionObserver) {
      const near = new IntersectionObserver(entries => {
        if (!entries.some(entry => entry.isIntersecting)) return;
        near.disconnect();
        enhance();
      }, { rootMargin: "540px" });
      near.observe(tree);
    } else enhance();
  }

  const nav = document.querySelector(".site-header__nav");
  if (nav) {
    const current = nav.querySelector("[aria-current=page]");
    const guide = (item) => {
      const link = item?.closest("a") || current;
      nav.classList.toggle("is-guided", Boolean(link));
      if (link) {
        nav.style.setProperty("--nav-x", link.offsetLeft + "px");
        nav.style.setProperty("--nav-width", link.offsetWidth + "px");
      }
    };
    nav.addEventListener("pointerover", (event) => guide(event.target));
    nav.addEventListener("pointerleave", () => guide(nav.querySelector(":focus-visible")));
    nav.addEventListener("focusin", (event) => guide(event.target));
    nav.addEventListener("focusout", (event) => guide(nav.contains(event.relatedTarget) ? event.relatedTarget : null));
    if (window.ResizeObserver) new ResizeObserver(() => guide(current)).observe(nav);
    guide(current);
  }

  const filters = document.getElementById("archive-filters");
  const disclosure = document.querySelector('[aria-controls="archive-filters"]');
  if (filters && disclosure) {
    const narrow = matchMedia("(max-width: 1024px)");
    const expand = (opened) => {
      disclosure.hidden = !narrow.matches;
      disclosure.setAttribute("aria-expanded", String(opened));
      disclosure.textContent = opened ? "收起归档筛选" : "展开归档筛选";
      filters.hidden = !opened;
    };
    disclosure.addEventListener("click", () => expand(filters.hidden));
    narrow.addEventListener("change", () => expand(!narrow.matches));
    expand(!narrow.matches);
  }

  // A single delegated highlight follows the pointer, including on newly
  // filtered rows. It never intercepts clicks or changes the row geometry.
  const surfaces = [
    ".kw-row", ".kw-article", ".kw-chip", ".trend-kpis > div", ".trend-card__button",
    ".trend-evidence-link", ".home-entries > li", ".home-groups > a", ".topic-tiles > li",
    ".site-ledger-row", ".search-result", ".site-quick-links a", "a.site-panel", ".site-panel .site-control-text",
    ".graph-console .mode-button", ".graph-control", ".search-select__trigger",
    ".graph-search-results > li", ".detail-article-list > li", ".article-topics a",
  ].join(",");
  let lit, update = 0, x, y;
  function clear() {
    if (!lit) return;
    lit.removeAttribute("data-lit");
    lit.style.removeProperty("--light-at");
    lit = null;
  }
  function aim() {
    update = 0;
    if (!lit || !enabled) return;
    const rect = lit.getBoundingClientRect();
    lit.style.setProperty("--light-at", `${Math.round(x - rect.left)}px ${Math.round(y - rect.top)}px`);
    lit.setAttribute("data-lit", "");
  }
  document.addEventListener("pointermove", (event) => {
    if (!enabled || event.pointerType === "touch") return;
    const target = event.target.closest(surfaces);
    if (lit !== target) clear();
    if (!target) return;
    lit = target;
    x = event.clientX;
    y = event.clientY;
    if (!update) update = requestAnimationFrame(aim);
  }, { passive: true });
  document.addEventListener("pointerleave", clear);
  document.addEventListener("scroll", clear, { capture: true, passive: true });
  window.addEventListener("blur", clear);

  // The source can open, and the tree below it can grow independently.
  const body = document.querySelector("article .site-reading-body");
  const article = body?.closest("article");
  const scroller = article?.closest("main");
  if (scroller) {
    const end = body.closest("#source-record") || body;
    const bar = document.createElement("div");
    bar.className = "site-reading-progress";
    bar.setAttribute("aria-hidden", "true");
    scroller.before(bar);
    let start = 0;
    let length = 0;
    let previous;
    const update = () => {
      const ratio = length > 0 ? Math.max(0, Math.min(1, (scroller.scrollTop - start) / length)) : 0;
      if (ratio === previous) return;
      previous = ratio;
      // Slide a full-width layer. Scaling it squashes the particles at 5%.
      bar.hidden = ratio === 0;
      bar.style.transform = `translateX(${(ratio - 1) * 100}%)`;
    };
    const measure = () => {
      const top = article.getBoundingClientRect().top;
      start = scroller.scrollTop + top - scroller.getBoundingClientRect().top;
      length = end.getBoundingClientRect().bottom - top - scroller.clientHeight;
      update();
    };
    scroller.addEventListener("scroll", update, { passive: true });
    if (window.ResizeObserver) {
      const observer = new ResizeObserver(measure);
      observer.observe(article);
      observer.observe(end);
      observer.observe(scroller);
    } else {
      window.addEventListener("resize", measure);
      end.addEventListener("toggle", measure);
    }
    measure();
  }
})();

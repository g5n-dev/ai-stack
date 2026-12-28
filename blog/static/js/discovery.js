(() => {
  const filters = [...document.querySelectorAll("[data-feed-filter]")];
  if (filters.length) {
    const entries = [...document.querySelectorAll("[data-feed-item]")];
    const more = document.querySelector("[data-feed-more]");
    let limit = 8, mode = "";
    function show() {
      const active = entries.filter((item) => !mode || item.dataset.feedItem.split(" ").includes(mode));
      entries.forEach((item) => { item.hidden = !active.slice(0, limit).includes(item); });
      more.hidden = active.length <= limit;
      filters.forEach((button) => button.setAttribute("aria-pressed", String(button.dataset.feedFilter === mode)));
      document.querySelector("[data-feed-count]").textContent = `匹配 ${active.length} / ${entries.length} 条`;
    }
    filters.forEach((button) => button.addEventListener("click", () => {
      mode = button.dataset.feedFilter;
      limit = 8;
      show();
    }));
    more.onclick = () => { limit += 8; show(); };
    show();
  }
})();

(() => {
  const root = document.querySelector("[data-topics]");
  if (!root) return;
  const input = root.querySelector("#topic-query");
  const filters = [...root.querySelectorAll("[data-topic-group]")];
  const blocks = root.querySelectorAll("[data-topic-block]");
  const normalize = (value) => value.normalize("NFC").trim().toLowerCase();
  const labels = new Map([...root.querySelectorAll("[data-topic-name]")].map((row) => [
    row, normalize([row.dataset.topicName, row.querySelector("p")?.textContent].join(" ")),
  ]));
  let group = "";

  function filter(store) {
    const text = normalize(input.value);
    // Short acronyms require a token boundary so RAG never matches "storage".
    const token = /^[a-z0-9]{1,4}$/u.test(text)
      ? new RegExp("(?:^|[^a-z0-9])" + text + "(?:$|[^a-z0-9])", "u") : null;
    let count = 0;
    filters.forEach((button) => {
      button.setAttribute("aria-pressed", String(button.dataset.topicGroup === group));
    });
    blocks.forEach((block) => {
      const name = block.dataset.topicBlock;
      let matches = 0;
      block.querySelectorAll("[data-topic-name]").forEach((row) => {
        const label = labels.get(row) + " " + name;
        const matched = token ? token.test(label) : label.includes(text);
        row.hidden = Boolean((group && name !== group) || !matched);
        if (!row.hidden) matches++;
      });
      block.hidden = !matches;
      count += matches;
    });
    root.querySelector("[data-topic-count]").textContent = count + " 个主题";
    root.querySelector("[data-topic-empty]").hidden = Boolean(count);
    if (store) {
      const url = new URL(location.href);
      url.search = "";
      if (group) url.searchParams.set("group", group);
      if (text) url.searchParams.set("q", input.value.trim());
      history.replaceState(null, "", url);
    }
  }
  function restore() {
    const params = new URLSearchParams(location.search);
    group = filters.find((item) => item.dataset.topicGroup === params.get("group"))?.dataset.topicGroup || "";
    input.value = (params.get("q") || "").slice(0, 100);
    filter(false);
  }
  filters.forEach((button) => button.addEventListener("click", () => {
    group = button.dataset.topicGroup;
    filter(true);
  }));
  input.addEventListener("input", () => filter(true));
  window.addEventListener("popstate", restore);
  restore();
})();

// The static chart is also the data source. Use the same labels as the
// no-script rendering, including the distinction between no records and zero.
(() => {
  const chart = document.querySelector(".topic-bars");
  if (!chart) return;
  const bars = [...chart.querySelectorAll("span")];
  if (!bars.length) return;
  const descriptions = bars.map((bar) => bar.title);
  const readout = document.createElement("p");
  readout.className = "topic-readout";
  chart.nextElementSibling.after(readout);
  chart.tabIndex = 0;
  chart.setAttribute("role", "slider");
  chart.setAttribute("aria-label", "每日去重事件数，使用左右方向键切换日期");
  chart.setAttribute("aria-valuemin", "0");
  chart.setAttribute("aria-valuemax", String(bars.length - 1));
  bars.forEach((bar) => bar.removeAttribute("title"));
  let selected = bars.length - 1;
  function show(index) {
    bars[selected].classList.remove("is-inspected");
    selected = Math.max(0, Math.min(bars.length - 1, index));
    bars[selected].classList.add("is-inspected");
    chart.setAttribute("aria-valuenow", String(selected));
    chart.setAttribute("aria-valuetext", descriptions[selected]);
    readout.textContent = descriptions[selected];
  }
  function inspect(event) {
    const { left, width } = chart.getBoundingClientRect();
    if (!width) return;
    const index = Math.floor((event.clientX - left) * bars.length / width);
    if (index !== selected) show(index);
  }
  chart.addEventListener("pointerdown", inspect);
  chart.addEventListener("pointermove", inspect, { passive: true });
  chart.addEventListener("keydown", (event) => {
    const keys = { ArrowLeft: selected - 1, ArrowDown: selected - 1, ArrowRight: selected + 1,
      ArrowUp: selected + 1, Home: 0, End: bars.length - 1, PageUp: selected + 7, PageDown: selected - 7 };
    if (!Object.hasOwn(keys, event.key)) return;
    event.preventDefault();
    show(keys[event.key]);
  });
  show(selected);
})();

/* 2049 Terminal Interaction
 * - Command input + history
 * - Page navigation, search, and graph commands
 * - Command suggestions and accessible output
 * - Enhances rain + fog density (optional)
 */

(function terminalCommandLibrary(root, factory) {
  const api = factory();
  if (typeof module === "object" && module.exports) module.exports = api;
  if (root) root.AIStackTerminalCommands = api;
})(typeof globalThis !== "undefined" ? globalThis : this, function createTerminalCommandApi() {
  "use strict";

  const COMMANDS = Object.freeze([
    { id: "help", label: "HELP", usage: "help", description: "显示全部命令", aliases: ["?", "帮助"], featured: 0 },
    { id: "ls", label: "LS", usage: "ls [数量]", description: "列出当前页面条目", aliases: ["list", "dir", "列表"], featured: 1 },
    { id: "open", label: "OPEN", usage: "open <序号>", description: "打开指定条目", aliases: ["打开"], featured: 2 },
    { id: "search", label: "SEARCH", usage: "search <关键词>", description: "检索全站文章", aliases: ["find", "搜索", "查找"], featured: 3 },
    { id: "filter", label: "FILTER", usage: "filter [关键词]", description: "筛选本页归档", aliases: ["筛选"] },
    { id: "home", label: "HOME", usage: "home", description: "返回首页", aliases: ["首页"] },
    { id: "posts", label: "POSTS", usage: "posts", description: "进入情报归档", aliases: ["文章", "归档列表"] },
    { id: "tags", label: "TAGS", usage: "tags", description: "浏览标签", aliases: ["标签"] },
    { id: "trends", label: "TRENDS", usage: "trends [词一,词二]", description: "对比关键词趋势", aliases: ["趋势"] },
    { id: "scenarios", label: "SCENARIOS", usage: "scenarios [关键词]", description: "进入知识图谱", aliases: ["场景", "知识图谱"] },
    { id: "about", label: "ABOUT", usage: "about", description: "查看项目介绍", aliases: ["关于"] },
    { id: "archive", label: "ARCHIVE", usage: "archive", description: "进入时间归档", aliases: ["时间归档"] },
    { id: "clear", label: "CLEAR", usage: "clear", description: "清空终端输出", aliases: ["cls", "清空"] },
    { id: "graph", label: "GRAPH", usage: "graph <命令>", description: "操作当前知识图谱", aliases: ["图谱"] },
    { id: "graph reset", label: "GRAPH RESET", usage: "graph reset", description: "复位图谱视图", aliases: ["图谱 复位"] },
    { id: "graph focus", label: "GRAPH FOCUS", usage: "graph focus <节点>", description: "聚焦图谱节点", aliases: ["图谱 聚焦"] },
    { id: "graph filter", label: "GRAPH FILTER", usage: "graph filter <图层>", description: "筛选图谱图层", aliases: ["图谱 筛选"] },
    { id: "graph search", label: "GRAPH SEARCH", usage: "graph search <关键词>", description: "检索图谱节点", aliases: ["图谱 搜索"] },
  ]);

  const MAX_INPUT_LENGTH = 240;

  function boundedCommandSource(value) {
    return String(value || "")
      .slice(0, MAX_INPUT_LENGTH)
      .normalize("NFKC")
      .slice(0, MAX_INPUT_LENGTH)
      .trim()
      .replace(/\s+/g, " ");
  }

  function normalizeCommandText(value) {
    return boundedCommandSource(value).toLocaleLowerCase("zh-CN");
  }

  function editDistance(left, right) {
    const a = Array.from(left);
    const b = Array.from(right);
    const matrix = Array.from({ length: a.length + 1 }, () => new Array(b.length + 1).fill(0));
    for (let i = 0; i <= a.length; i += 1) matrix[i][0] = i;
    for (let j = 0; j <= b.length; j += 1) matrix[0][j] = j;
    for (let i = 1; i <= a.length; i += 1) {
      for (let j = 1; j <= b.length; j += 1) {
        const cost = a[i - 1] === b[j - 1] ? 0 : 1;
        matrix[i][j] = Math.min(
          matrix[i - 1][j] + 1,
          matrix[i][j - 1] + 1,
          matrix[i - 1][j - 1] + cost
        );
        if (i > 1 && j > 1 && a[i - 1] === b[j - 2] && a[i - 2] === b[j - 1]) {
          matrix[i][j] = Math.min(matrix[i][j], matrix[i - 2][j - 2] + 1);
        }
      }
    }
    return matrix[a.length][b.length];
  }

  function scoreCandidate(query, candidate) {
    if (!query) return 1000;
    if (candidate === query) return 1400;
    if (candidate.startsWith(query)) return 1200 - Math.min(120, candidate.length - query.length);
    if (query.startsWith(`${candidate} `)) return 1120 - Math.min(120, query.length - candidate.length);
    if (candidate.includes(query)) return 960 - candidate.indexOf(query) * 8;

    const distance = editDistance(query, candidate);
    const scale = Math.max(query.length, candidate.length, 1);
    const similarity = 1 - distance / scale;
    if (similarity < 0.38) return Number.NEGATIVE_INFINITY;
    return Math.round(760 * similarity - distance * 8);
  }

  function rankCommandSuggestions(value, limit) {
    const query = normalizeCommandText(value);
    const max = Math.max(1, Math.min(Number(limit) || 4, 8));
    if (!query) {
      return COMMANDS.filter((item) => Number.isInteger(item.featured))
        .sort((a, b) => a.featured - b.featured)
        .slice(0, max)
        .map((item) => ({ ...item, match: "featured", score: 1000 - item.featured }));
    }

    return COMMANDS.map((item) => {
      const candidates = [item.id, ...(item.aliases || [])].map(normalizeCommandText);
      const score = Math.max(...candidates.map((candidate) => scoreCandidate(query, candidate)));
      const exact = candidates.includes(query);
      const prefix = !exact && candidates.some((candidate) => candidate.startsWith(query));
      return { ...item, score, match: exact ? "exact" : prefix ? "prefix" : "fuzzy" };
    })
      .filter((item) => Number.isFinite(item.score))
      .sort((a, b) => b.score - a.score || a.id.localeCompare(b.id))
      .slice(0, max);
  }

  function resolveFragmentedCommand(source) {
    const parts = source ? source.split(" ") : [];
    const commands = COMMANDS
      .filter((item) => /^[a-z]+$/u.test(item.id))
      .sort((left, right) => right.id.length - left.id.length);
    for (const command of commands) {
      const letters = Array.from(command.id);
      if (parts.length < letters.length) continue;
      const prefix = parts.slice(0, letters.length);
      if (!prefix.every((part, index) => normalizeCommandText(part) === letters[index])) continue;
      return {
        command: command.id,
        args: parts.slice(letters.length).join(" ").trim(),
        exact: true,
        suggestion: command,
      };
    }
    return null;
  }

  function resolveCommand(value) {
    const source = boundedCommandSource(value);
    const fragmented = resolveFragmentedCommand(source);
    if (fragmented) return fragmented;
    const normalizedSource = normalizeCommandText(source);
    const nestedMatch = COMMANDS
      .filter((item) => item.id.includes(" "))
      .flatMap((item) => [item.id, ...(item.aliases || [])].map((candidate) => ({
        item,
        candidate: normalizeCommandText(candidate),
      })))
      .filter(({ candidate }) => normalizedSource === candidate || normalizedSource.startsWith(`${candidate} `))
      .sort((left, right) => right.candidate.length - left.candidate.length)[0];

    if (nestedMatch) {
      const [parent, ...subcommand] = nestedMatch.item.id.split(" ");
      const suffix = source.slice(nestedMatch.candidate.length).trim();
      return {
        command: parent,
        args: [subcommand.join(" "), suffix].filter(Boolean).join(" "),
        exact: true,
        suggestion: nestedMatch.item,
      };
    }

    const parts = source ? source.split(" ") : [];
    const token = normalizeCommandText(parts.shift() || "");
    const args = parts.join(" ").trim();
    const command = COMMANDS.find((item) => {
      if (item.id.includes(" ")) return false;
      return [item.id, ...(item.aliases || [])].map(normalizeCommandText).includes(token);
    });
    if (command) return { command: command.id, args, exact: true, suggestion: command };

    const suggestion = rankCommandSuggestions(token, 1)[0] || null;
    return {
      command: token,
      args,
      exact: false,
      suggestion: suggestion && suggestion.score >= 390 ? suggestion : null,
    };
  }

  function applyCommandCompletion(value, suggestion) {
    if (!suggestion || !suggestion.id) return "";
    const source = boundedCommandSource(value);
    const parts = source ? source.split(" ") : [];
    if (!suggestion.id.includes(" ") && parts.length > 1) {
      return `${suggestion.id} ${parts.slice(1).join(" ")}`;
    }
    return `${suggestion.id} `;
  }

  return Object.freeze({
    commands: COMMANDS,
    maxInputLength: MAX_INPUT_LENGTH,
    normalizeCommandText,
    rankCommandSuggestions,
    resolveCommand,
    applyCommandCompletion,
  });
});

(function () {
  if (typeof document === "undefined") return;

  const commandApi = globalThis.AIStackTerminalCommands;

  function $(selector, root) {
    return (root || document).querySelector(selector);
  }

  function $all(selector, root) {
    return Array.from((root || document).querySelectorAll(selector));
  }

  function clamp(n, min, max) {
    return Math.max(min, Math.min(max, n));
  }

  function getQueryParam(name) {
    try {
      const url = new URL(window.location.href);
      return url.searchParams.get(name) || "";
    } catch (_) {
      return "";
    }
  }

  function setQueryParam(name, value) {
    const url = new URL(window.location.href);
    if (!value) {
      url.searchParams.delete(name);
    } else {
      url.searchParams.set(name, value);
    }
    window.history.replaceState({}, "", url.toString());
  }

  function parseYearMonth(value) {
    const m = /^(\d{4})-(\d{2})$/.exec(String(value || "").trim());
    if (!m) return null;
    return { year: m[1], month: m[2], yearMonth: `${m[1]}-${m[2]}` };
  }

  function parseYear(value) {
    const m = /^(\d{4})$/.exec(String(value || "").trim());
    return m ? m[1] : "";
  }

  function setActiveArchiveLink(params) {
    const links = $all('a[href^="/posts/?year="], a[href^="/posts/?month="]');
    links.forEach((a) => {
      a.classList.remove("bg-muted-teal/10", "text-off-white/80");
    });

    if (!params) return;
    const selector = `a[href="/posts/?${params}"]`;
    const active = $(selector);
    if (active) active.classList.add("bg-muted-teal/10", "text-off-white/80");
  }

  function applyPostsTimeFilterFromQuery() {
    const groups = $all(".posts-month-group");
    if (!groups.length) return;

    const ym = parseYearMonth(getQueryParam("month"));
    const year = parseYear(getQueryParam("year"));

    const shouldFilter = Boolean(ym || year);
    if (!shouldFilter) return;

    let visibleRows = 0;

    groups.forEach((el) => {
      const groupYM = String(el.getAttribute("data-year-month") || "");
      const groupYear = String(el.getAttribute("data-year") || groupYM.split("-")[0] || "");

      const show = ym ? groupYM === ym.yearMonth : groupYear === year;
      el.style.display = show ? "" : "none";

      if (show) {
        visibleRows += $all("tbody tr", el).length;
      }
    });

    const countEl = document.getElementById("posts-count");
    if (countEl) countEl.textContent = String(visibleRows);

    const emptyEl = document.getElementById("posts-empty");
    if (emptyEl) emptyEl.classList.toggle("hidden", visibleRows > 0);

    setActiveArchiveLink(ym ? `month=${ym.yearMonth}` : `year=${year}`);
  }

  function ensureOverlay() {
    let overlay = $("#terminal-overlay");
    if (overlay) return overlay;

    overlay = document.createElement("div");
    overlay.id = "terminal-overlay";
    overlay.className = "terminal-overlay";
    overlay.innerHTML =
      '<div class="terminal-overlay-header">' +
      '<span class="terminal-overlay-title">命令输出</span>' +
      '<button class="terminal-overlay-close" type="button" aria-label="关闭命令输出">×</button>' +
      "</div>" +
      '<div class="terminal-log" id="terminal-log" role="log"></div>';

    $(".terminal-command-bar").appendChild(overlay);
    $(".terminal-overlay-close", overlay).addEventListener("click", () => {
      $(".terminal-input").focus({ preventScroll: true });
      overlay.classList.remove("is-open");
    });
    return overlay;
  }

  function logLine(kind, text) {
    const overlay = ensureOverlay();
    overlay.classList.add("is-open");
    const log = $("#terminal-log");
    const line = document.createElement("div");
    line.className = "terminal-line terminal-line-" + (kind || "info");
    // A complete line is one live-region update, including composed characters.
    line.textContent = text;
    log.appendChild(line);
    if (log.childElementCount > 200) log.firstElementChild.remove();
  }

  function clearLog() {
    const overlay = ensureOverlay();
    const log = $("#terminal-log");
    log.innerHTML = "";
    overlay.classList.remove("is-open");
  }

  function getEntryLinks() {
    function isVisible(link) {
      let element = link;
      while (element && element !== document.documentElement) {
        if (element.hidden || element.getAttribute("aria-hidden") === "true") return false;
        const style = window.getComputedStyle(element);
        if (style.display === "none" || style.visibility === "hidden") return false;
        element = element.parentElement;
      }
      return true;
    }

    // Prefer explicit links, else fall back to the table rows.
    const links = $all("a[href][data-entry-link]").filter(isVisible);
    if (links.length) return links;

    const tableLinks = $all("table a[href]");
    return tableLinks.filter(
      (a) => a.getAttribute("href") && a.getAttribute("href").startsWith("/") && isVisible(a)
    );
  }

  function listEntries(limit) {
    const links = getEntryLinks();
    const max = clamp(Number(limit || 20), 1, 50);
    const items = links.slice(0, max).map((a, idx) => {
      const title = (a.getAttribute("data-entry-title") || a.textContent || "").trim().replace(/\s+/g, " ");
      const href = a.getAttribute("href");
      const n = String(idx + 1).padStart(2, "0");
      return `${n}  ${title}  ->  ${href}`;
    });
    return items.length ? items : ["本页没有可列出的条目"];
  }

  function openEntry(n) {
    const idx = Number(n) - 1;
    if (!Number.isSafeInteger(idx)) return null;
    const links = getEntryLinks();
    if (idx < 0 || idx >= links.length) return null;
    return links[idx].getAttribute("href");
  }

  function normalize(str) {
    return (str || "").toLowerCase().trim();
  }

  function filterTable(keyword) {
    const q = normalize(keyword);
    const groups = $all(".posts-month-group");
    if (!groups.length) return null;

    let shown = 0, total = 0;
    groups.forEach((group) => {
      if (group.style.display === "none") return; // Month or year filter.
      const rows = $all("tbody tr", group);
      let count = 0;
      for (const row of rows) {
        const match = !q || normalize(row.textContent).includes(q);
        row.hidden = !match;
        if (match) count++;
      }
      group.hidden = count === 0;
      const label = $(".site-code-text", group);
      if (label) label.textContent = count + " 篇";
      total += rows.length;
      shown += count;
    });
    const count = $("#posts-count");
    if (count) {
      count.dataset.total ||= count.textContent;
      count.textContent = q ? String(shown) : count.dataset.total;
    }
    $("#posts-empty")?.classList.toggle("hidden", shown > 0);
    return { total, shown };
  }

  function openGraph(query) {
    if (query.length > 100 || /[<>]/u.test(query)) {
      logLine("err", "图谱关键词限 100 个字符，请勿使用尖括号。");
      return;
    }
    window.location.href = query ? "/scenarios/?" + new URLSearchParams({ query }) : "/scenarios/";
  }

  function runCommand(raw) {
    const input = String(raw || "").trim();
    if (!input) return;

    logLine("cmd", `CMD:// ${input}`);

    const parsed = commandApi.resolveCommand(input);
    const cmd = parsed.command;
    const arg = parsed.args;
    const rest = arg ? arg.split(/\s+/) : [];

    if (!parsed.exact) {
      if (parsed.suggestion) {
        logLine(
          "err",
          `找不到命令「${cmd}」，你想输入的是 ${parsed.suggestion.id} 吗？可按 Tab 补全。`
        );
      } else {
        logLine("err", `找不到命令「${cmd}」，输入 help 查看可用命令。`);
      }
      return;
    }

    switch (cmd) {
      case "help": {
        logLine("info", "浏览  home · posts · archive · tags · trends · scenarios · about");
        logLine("info", "检索  ls [数量] · open <序号> · search <关键词>");
        logLine("info", "对比  trends RAG,MCP · scenarios Claude");
        if ($(".posts-month-group")) logLine("info", "本页  filter <关键词> 筛选，输入 filter 恢复");
        logLine("info", "操作  ↑ ↓ 选择 · Tab 或 → 补全 · Esc 关闭 · clear 清空");
        return;
      }
      case "home": {
        window.location.href = "/";
        return;
      }
      case "posts":
      case "ls": {
        if (cmd === "posts") {
          window.location.href = "/posts/";
          return;
        }
        const lines = listEntries(rest[0] || 20);
        for (const line of lines) {
          logLine("out", line);
        }
        return;
      }
      case "tags": {
        window.location.href = "/tags/";
        return;
      }
      case "trends": {
        const words = [...new Set(arg.split(/[,，]/u).map((word) => word.trim()).filter(Boolean))];
        if (words.length > 4 || words.some((word) => word.length > 60 || /[<>]/u.test(word))) {
          logLine("err", "最多对比 4 个词，每词不超过 60 个字符，用逗号分隔。");
          return;
        }
        const params = new URLSearchParams();
        for (const word of words) params.append("word", word);
        window.location.href = words.length ? "/trends/?" + params + "#kw-heading" : "/trends/";
        return;
      }
      case "scenarios": {
        openGraph(arg);
        return;
      }
      case "about": {
        window.location.href = "/about/";
        return;
      }
      case "archive": {
        window.location.href = "/archive/";
        return;
      }
      case "open": {
        const href = openEntry(rest[0]);
        if (!href) {
          logLine("err", "输入 open 和条目序号，先用 ls 查看本页条目。");
          return;
        }
        window.location.href = href;
        return;
      }
      case "search": {
        if (arg.length > 200) {
          logLine("err", "搜索关键词限 200 个字符。");
          return;
        }
        window.location.href = arg ? "/search/?" + new URLSearchParams({ q: arg }) : "/search/";
        return;
      }
      case "filter": {
        const result = filterTable(arg);
        if (!result) {
          logLine("err", "请在归档页使用 filter，或用 search 搜索全站。");
          return;
        }
        setQueryParam("q", arg);
        logLine("info", `本页匹配 ${result.shown} / ${result.total} 条。`);
        return;
      }
      case "clear": {
        clearLog();
        return;
      }
      case "graph": {
        // 图谱命令：graph reset | graph focus <node> | graph filter <layer> | graph search <kw>
        if (!arg) {
          window.location.href = "/scenarios/";
          return;
        }
        const graphCmd = arg.split(/\s+/)[0];
        const graphArg = arg.substring(graphCmd.length).trim();

        // 检查是否存在图谱实例
        if (!window.graphEngine) {
          if (graphCmd.toLowerCase() === "search") {
            openGraph(graphArg);
            return;
          }
          logLine("err", "输入 scenarios 打开图谱，在图谱中搜索或选择节点。");
          return;
        }

        switch (graphCmd.toLowerCase()) {
          case "reset": {
            window.graphEngine.resetView();
            logLine("info", "已复位图谱视图。");
            return;
          }
          case "focus": {
            if (!graphArg) {
              logLine("err", "使用 graph focus <节点编号> 聚焦节点。");
              return;
            }
            const node = window.graphEngine.getNodeInfo(graphArg);
            if (node) {
              window.graphEngine.focusNode(graphArg);
              logLine("info", `已聚焦「${node.name}」。`);
            } else {
              logLine("err", `找不到节点「${graphArg}」。`);
            }
            return;
          }
          case "filter": {
            if (!graphArg) {
              logLine("err", "输入 graph filter 和图层名称，用逗号分隔。");
              logLine("info", "可选图层  language · framework · model · application · scenario");
              return;
            }
            const layers = graphArg.split(",").map((l) => l.trim().toLowerCase());
            const validLayers = ["language", "framework", "model", "application", "scenario"];
            const invalid = layers.filter((l) => !validLayers.includes(l));
            if (invalid.length > 0) {
              logLine("err", `无法识别图层「${invalid.join("、")}」。`);
              return;
            }
            window.graphEngine.filterLayers(layers);
            logLine("info", `已筛选图层「${layers.join("、")}」。`);
            return;
          }
          case "search": {
            window.graphEngine.search(graphArg);
            logLine("info", `图谱搜索「${graphArg}」。`);
            return;
          }
          default: {
            logLine("err", `无法识别图谱命令「${graphCmd}」，输入 help 查看命令。`);
          }
        }
        return;
      }
      default:
        return;
    }
  }

  function enhanceCommandInput(input, host) {
    if (!host || !commandApi || host.dataset.commandEnhanced === "true") return null;
    host.dataset.commandEnhanced = "true";

    const listId = `terminal-command-list-${Math.random().toString(36).slice(2, 9)}`;
    input.setAttribute("aria-label", "终端命令输入");
    input.setAttribute("role", "combobox");
    input.setAttribute("aria-autocomplete", "list");
    input.setAttribute("aria-controls", listId);
    input.setAttribute("aria-expanded", "false");
    input.setAttribute("aria-haspopup", "listbox");

    const panel = document.createElement("div");
    panel.className = "terminal-suggestions";
    panel.hidden = true;
    panel.setAttribute("aria-label", "命令建议");

    const heading = document.createElement("div");
    heading.className = "terminal-suggestions__heading";
    const headingLabel = document.createElement("span");
    headingLabel.textContent = "命令建议";
    const headingKey = document.createElement("span");
    headingKey.textContent = "↑ ↓ 选择　Tab 补全";
    heading.append(headingLabel, headingKey);

    const list = document.createElement("div");
    list.id = listId;
    list.className = "terminal-suggestions__list";
    list.setAttribute("role", "listbox");

    const live = document.createElement("span");
    live.className = "terminal-sr-only";
    live.setAttribute("aria-live", "polite");
    live.setAttribute("aria-atomic", "true");
    panel.append(heading, list, live);
    host.appendChild(panel);

    let suggestions = [];
    let activeIndex = 0;
    let blurTimer = 0;
    let compositionRefreshTimer = 0;
    let composing = false;
    let navigating = false;

    // The onscreen keyboard can resize the visual viewport independently.
    function fitPanel() {
      const top = host.getBoundingClientRect().top - (window.visualViewport?.offsetTop || 0);
      host.style.setProperty("--cmd-room", Math.max(80, Math.min(320, top - 14)) + "px");
    }
    window.visualViewport?.addEventListener("resize", fitPanel);
    window.visualViewport?.addEventListener("scroll", fitPanel);

    function closeSuggestions() {
      window.clearTimeout(compositionRefreshTimer);
      navigating = false;
      panel.hidden = true;
      input.setAttribute("aria-expanded", "false");
      input.removeAttribute("aria-activedescendant");
    }

    function acceptSuggestion() {
      const suggestion = suggestions[activeIndex];
      if (!suggestion) return false;
      input.value = commandApi.applyCommandCompletion(input.value, suggestion).slice(0, input.maxLength);
      input.setSelectionRange(input.value.length, input.value.length);
      closeSuggestions();
      return true;
    }

    function suggestionQuery() {
      const parsed = commandApi.resolveCommand(input.value);
      if (parsed.exact && parsed.args && parsed.command !== "graph") return null;
      if (!parsed.exact && parsed.args) return parsed.command;
      return input.value;
    }

    function renderSuggestions() {
      const query = suggestionQuery();
      navigating = false;
      suggestions = query === null ? [] : commandApi.rankCommandSuggestions(query, 8)
        .filter((item) => window.graphEngine || !item.id.startsWith("graph"))
        .filter((item) => item.id !== "filter" || $(".posts-month-group"))
        .slice(0, 4);
      activeIndex = clamp(activeIndex, 0, Math.max(0, suggestions.length - 1));
      list.replaceChildren();

      suggestions.forEach((suggestion, index) => {
        const option = document.createElement("button");
        option.type = "button";
        option.id = `${listId}-option-${index}`;
        option.className = "terminal-suggestion";
        option.setAttribute("role", "option");
        option.setAttribute("aria-selected", String(index === activeIndex));
        option.tabIndex = -1;

        const label = document.createElement("strong");
        label.className = "terminal-suggestion__label";
        label.textContent = suggestion.id;
        const description = document.createElement("span");
        description.className = "terminal-suggestion__description";
        description.textContent = suggestion.description;
        option.title = suggestion.usage;
        const match = document.createElement("span");
        match.className = `terminal-suggestion__match terminal-suggestion__match--${suggestion.match}`;
        match.textContent = suggestion.match === "fuzzy" ? "近似" : suggestion.match === "featured" ? "推荐" : "匹配";
        option.append(label, description, match);

        option.addEventListener("pointerdown", (event) => {
          if (event.pointerType === "mouse") event.preventDefault();
        });
        option.addEventListener("click", () => {
          input.focus({ preventScroll: true });
          activeIndex = index;
          acceptSuggestion();
        });
        option.addEventListener("pointermove", (event) => {
          if (event.pointerType === "mouse" && activeIndex !== index) {
            navigating = false;
            highlight(index);
          }
        });
        list.appendChild(option);
      });

      const shouldOpen = document.activeElement === input && suggestions.length > 0;
      panel.hidden = !shouldOpen;
      input.setAttribute("aria-expanded", String(shouldOpen));
      if (shouldOpen) {
        panel.scrollTop = 0;
        input.setAttribute("aria-activedescendant", `${listId}-option-${activeIndex}`);
        live.textContent = `找到 ${suggestions.length} 条命令建议，首选 ${suggestions[activeIndex].label}`;
      } else {
        input.removeAttribute("aria-activedescendant");
      }
    }

    function highlight(index) {
      activeIndex = index;
      Array.from(list.children).forEach((child, childIndex) => {
        child.setAttribute("aria-selected", String(childIndex === activeIndex));
      });
      input.setAttribute("aria-activedescendant", list.children[activeIndex].id);
    }

    function moveSuggestion(direction) {
      if (panel.hidden || !suggestions.length) return false;
      navigating = true;
      highlight((activeIndex + direction + suggestions.length) % suggestions.length);
      list.children[activeIndex].scrollIntoView({ block: "nearest" });
      return true;
    }

    input.addEventListener("input", (event) => {
      if (composing || event.isComposing) {
        closeSuggestions();
        return;
      }
      window.clearTimeout(compositionRefreshTimer);
      activeIndex = 0;
      renderSuggestions();
    });
    input.addEventListener("compositionstart", () => {
      window.clearTimeout(compositionRefreshTimer);
      composing = true;
      host.dataset.commandComposing = "true";
      closeSuggestions();
    });
    input.addEventListener("compositionend", () => {
      composing = false;
      delete host.dataset.commandComposing;
      activeIndex = 0;
      compositionRefreshTimer = window.setTimeout(renderSuggestions, 0);
    });
    input.addEventListener("focus", () => {
      window.clearTimeout(blurTimer);
      fitPanel();
      if (!composing && !$("#terminal-overlay.is-open")) renderSuggestions();
    });
    input.addEventListener("blur", () => {
      blurTimer = window.setTimeout(closeSuggestions, 120);
    });

    return {
      acceptSuggestion,
      closeSuggestions,
      moveSuggestion,
      isNavigating: () => navigating && !panel.hidden,
      isComposing: () => composing,
      isOpen: () => !panel.hidden,
      hasSuggestions: () => suggestions.length > 0,
    };
  }

  function initTerminal() {
    const input = $(".terminal-input");
    if (!input) return;
    if (input.dataset.terminalInitialized === "true") return;
    input.dataset.terminalInitialized = "true";
    input.maxLength = commandApi.maxInputLength;
    input.inputMode = "text";
    input.autocapitalize = "off";
    input.setAttribute("autocorrect", "off");
    const host = input.closest(".terminal-command-bar");

    const suggestionsUi = enhanceCommandInput(input, host);
    const history = [];
    let historyIndex = -1;
    let draft = "";

    input.addEventListener("input", () => { historyIndex = -1; });

    function recall(step) {
      if (!history.length) return;
      if (historyIndex === -1) draft = input.value;
      historyIndex = clamp(historyIndex + step, -1, history.length - 1);
      input.value = historyIndex === -1 ? draft : history[historyIndex];
      input.setSelectionRange(input.value.length, input.value.length);
    }

    async function submitCurrentCommand({ restoreFocus = false } = {}) {
      if (suggestionsUi?.isComposing()) return false;
      const value = input.value;
      if (!String(value || "").trim()) return false;
      input.value = "";
      if (history[0] !== value) history.unshift(value);
      historyIndex = -1;
      if (restoreFocus) input.focus({ preventScroll: true });
      suggestionsUi?.closeSuggestions();
      await runCommand(value);
      const overlay = $("#terminal-overlay.is-open");
      if (overlay) overlay.scrollTop = overlay.scrollHeight;
      return true;
    }

    input.addEventListener("keydown", async (e) => {
      if (e.isComposing || e.keyCode === 229 || suggestionsUi?.isComposing()) return;
      if (e.key === "Tab" && e.shiftKey) return;
      if (e.metaKey || e.ctrlKey || e.altKey || e.shiftKey) return;

      if (e.key === "Home" || e.key === "End") {
        // Keep terminal navigation local even on platforms where these keys
        // would scroll the entire document away from the focused prompt.
        e.preventDefault();
        const pos = e.key === "Home" ? 0 : input.value.length;
        input.setSelectionRange(pos, pos);
        input.scrollLeft = pos ? input.scrollWidth : 0;
      } else if (
        (e.key === "Tab" || e.key === "ArrowRight") &&
        suggestionsUi &&
        suggestionsUi.isOpen() &&
        suggestionsUi.hasSuggestions() &&
        (e.key === "Tab" || input.selectionStart === input.value.length)
      ) {
        e.preventDefault();
        suggestionsUi.acceptSuggestion();
      } else if (e.key === "Enter") {
        e.preventDefault();
        if (suggestionsUi?.isNavigating()) {
          suggestionsUi.acceptSuggestion();
          return;
        }
        await submitCurrentCommand();
      } else if (e.key === "ArrowUp") {
        e.preventDefault();
        if (suggestionsUi && suggestionsUi.moveSuggestion(-1)) return;
        recall(1);
      } else if (e.key === "ArrowDown") {
        e.preventDefault();
        if (suggestionsUi && suggestionsUi.moveSuggestion(1)) return;
        recall(-1);
      } else if (e.key === "Escape") {
        if (suggestionsUi && suggestionsUi.isOpen()) {
          e.preventDefault();
          e.stopPropagation();
          suggestionsUi.closeSuggestions();
          return;
        }
        const overlay = $("#terminal-overlay");
        if (overlay) overlay.classList.remove("is-open");
      }
    });

    const execBtn = $(".terminal-exec");
    if (execBtn) {
      execBtn.addEventListener("click", async () => {
        if (suggestionsUi?.isComposing()) return;
        await submitCurrentCommand({ restoreFocus: true });
      });
    }

    applyPostsTimeFilterFromQuery();

    // Apply query filter if present.
    const q = getQueryParam("q");
    if (q) filterTable(q);
  }

  function initRainFog() {
    const rain = $(".rain-container");
    if (rain) {
      // If only a few streaks exist, add more for "light rain" density.
      const existing = rain.children.length;
      const target = 34;
      const toAdd = Math.max(0, target - existing);
      for (let i = 0; i < toAdd; i++) {
        const d = document.createElement("div");
        d.className = "rain-streak";
        const left = Math.random() * 100;
        const duration = 1.1 + Math.random() * 2.2;
        const delay = Math.random() * 2.2;
        const height = 55 + Math.random() * 70;
        const opacity = 0.08 + Math.random() * 0.18;
        d.style.left = `${left}%`;
        d.style.height = `${height}px`;
        d.style.opacity = `${opacity}`;
        d.style.animation = `rain-fall ${duration}s linear infinite`;
        d.style.animationDelay = `${delay}s`;
        rain.appendChild(d);
      }
    }

    const fog = $(".fog-container");
    if (fog) {
      // If fog markup is missing, seed a few layers.
      const existing = fog.children.length;
      if (existing < 3) {
        const mk = (klass, style, animClass) => {
          const el = document.createElement("div");
          el.className = `${klass} ${animClass}`;
          Object.assign(el.style, style || {});
          fog.appendChild(el);
        };
        mk("fog-cloud", { top: "10%", left: "-20%" }, "animate-fog");
        mk("fog-grey", { top: "40%", right: "-20%" }, "animate-fog-slow");
        mk("fog-cloud", { bottom: "-10%", left: "10%", opacity: "0.03" }, "animate-fog");
      }

      // Ensure there is a subtle teal "smoke" layer on all pages.
      if (!fog.querySelector(".fog-teal")) {
        const teal = document.createElement("div");
        teal.className = "fog-teal animate-smoke-reverse";
        teal.style.top = "18%";
        teal.style.left = "-10%";
        teal.style.opacity = "0.05";
        fog.appendChild(teal);
      }

      // Add a warm amber smoke layer to enrich depth.
      if (!fog.querySelector(".fog-amber")) {
        const amber = document.createElement("div");
        amber.className = "fog-amber animate-smoke";
        amber.style.bottom = "-25%";
        amber.style.left = "-35%";
        amber.style.opacity = "0.04";
        fog.appendChild(amber);
      }
    }
  }

  function updateCurrentTime() {
    const timeEl = document.getElementById("current-time");
    if (timeEl) {
      const now = new Date();
      const year = now.getFullYear();
      const month = String(now.getMonth() + 1).padStart(2, "0");
      const day = String(now.getDate()).padStart(2, "0");
      const hours = String(now.getHours()).padStart(2, "0");
      const minutes = String(now.getMinutes()).padStart(2, "0");
      const seconds = String(now.getSeconds()).padStart(2, "0");
      timeEl.textContent = `${year}-${month}-${day} ${hours}:${minutes}:${seconds}`;
    }
  }

  document.addEventListener("DOMContentLoaded", () => {
    initRainFog();
    initTerminal();
    if (!document.querySelector("[data-site-clock][data-site-clock-ready='true']")) {
      updateCurrentTime();
      setInterval(updateCurrentTime, 1000);
    }
  });
})();

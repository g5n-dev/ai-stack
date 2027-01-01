/* One visibility-aware clock coordinates the real-dated race, commentary
   and manual inspection. A click never writes to a benchmark snapshot. */
(function (root) {
  "use strict";
  const { chartYears, seriesFor, raceFor, chapters: groups, scenes } = root.AIStackMoments;
  const kinds = {
    start: "首期领跑", debut: "年内初登场", relay: "版本接力", pass: "反超",
    lead: "登顶", defend: "卫冕", record: "刷新纪录", rise: "上升", fall: "回落",
    launch: "正式发布", access: "平台上架", preview: "抢先预览", open: "开放权重", boost: "能力升级",
    price: "价格下调", report: "站内报道", sunset: "迁移预告",
    tempo: "语速控制", fade: "淡入淡出", pronounce: "读法转换",
    reset: "额度重置", guide: "桌面操作", voice: "语音交互", portrait: "图像编辑",
    search: "联网检索", swarm: "多智能体协作", steer: "运行中引导",
    vision: "视觉理解", memory: "记忆接续", motion: "视频创作",
    retire: "产品退场", shutdown: "接口关闭", transfer: "服务交接",
    focus: "正在追踪", now: "当期成绩", cheer: "打 call",
  };
  // Captions describe the animation. The score and source text above
  // them remain independent of the cast and any local applause.
  const reactions = {
    GPT: "银龙抱臂鼓脸", DeepSeek: "鲸鱼娘甩尾", GLM: "黑狐躲到书后", Qwen: "千问掩扇一笑",
    Gemini: "星猫伸手接星", Claude: "书页被吹散了", Kimi: "Kimi 抱紧月亮",
    Grok: "魔女拄斧眨眼", Seed: "豆包躲进围脖", ERNIE: "文心展开画卷",
  };
  const clamp = (v, min, max) => Math.min(max, Math.max(min, v));
  const dateOf = (event, stats) => event.date || stats.dates[event.tick];
  function explain(event, format) {
    if (event.note) return event.note;
    const { kind, entry, previous, donor } = event;
    const score = format(entry.score), rank = "第 " + entry.rank + " 名";
    switch (kind) {
      case "relay": return "接棒 " + donor.name + "，首次记录为 " + score + " · " + rank + "。";
      case "debut": return "本年首次出现在这张榜上，拿到 " + score + "，排在" + rank + "。";
      case "pass": return "从第 " + previous.rank + " 名追到" + rank + "，以 " + score + " 反超 " + donor.name + "。";
      case "defend": return "连续 " + previous + " 期守住榜首，本期 " + score + "。";
      case "record": return "年内最佳从 " + format(previous) + " 刷新到 " + score + "，登上本榜第一。";
      case "lead": return "以 " + score + " 拿下这期第一。";
      case "rise": case "fall":
        return "第 " + previous.rank + " 名 → " + rank + "，" + format(previous.score) + " → " + score + "。";
      default: return rank + " · " + score;
    }
  }

  function mount({ source, byId, params, ties, task, format }) {
    const flash = byId("year-flash"), sceneNote = byId("event-scene");
    const panel = byId("chart"), canvas = byId("curve"), card = byId("year-event");
    const picker = byId("year-pick"), leader = byId("year-leader"), slider = byId("year-slider");
    const date = byId("year-date"), series = byId("year-series"), tier = byId("year-tier");
    const amount = byId("year-limit"), sota = byId("year-record"), presets = byId("year-presets");
    const key = byId("chart-key"), log = byId("event-log"), play = byId("year-play");
    const loop = byId("year-loop"), replay = byId("replay"), openLog = byId("year-events"), filter = byId("year-filters");
    const motion = root.AIStackMotion;
    const chapters = byId("year-chapters");
    let chapter = Object.hasOwn(groups, params.get("chapter")) ? params.get("chapter") : "";
    let playlist = [], archive = [];
    const unique = byId("year-unique"), cast = byId("cast-modal"), gallery = byId("cast-grid");
    const controller = new AbortController();
    const on = (el, name, fn) => el.addEventListener(name, fn, { signal: controller.signal });
    const node = (tag, text) => {
      const el = document.createElement(tag);
      if (text !== undefined) el.textContent = text;
      if (tag === "button") el.type = "button";
      return el;
    };
    const flag = (el, key, value) => {
      if (el.getAttribute(key) !== String(value)) el.setAttribute(key, value);
    };
    const pressed = (el, yes) => flag(el, "aria-pressed", yes);
    const expanded = (el, yes) => flag(el, "aria-expanded", yes);
    function label(el, value) {
      if (el.textContent !== String(value)) el.textContent = value;
    }
    const setChoices = (el, values, all, current) => {
      el.replaceChildren();
      if (all) el.add(new Option(all, ""));
      for (const label of values) el.add(new Option(label, label));
      el.value = values.includes(current) ? current : el.options[0]?.value || "";
      el.hidden = el.options.length < 2;
    };
    const state = { time: 0, age: Infinity, tick: 0, fraction: 0, focus: null, hover: null, event: null };
    let decoded = 0;
    const racers = root.AIStackRacers(JSON.parse(byId("board").dataset.pilots || "[]"), task.key, () => {
      if (decoded || controller.signal.aborted) return;
      decoded = requestAnimationFrame(() => {
        decoded = 0;
        if (cast.open) paintGallery();
        if (!race) return;
        portrait();
        // An active field will draw the new cells on its next visible frame.
        if (!offClock || paused) render();
      });
    });
    const scene = root.AIStackRaceTrack(canvas, racers);
    const years = chartYears(source);
    let stats, race, timeline = false, paused = false, expandedKey = false;
    let follow = "", mixed = false, looping = true, lap = 1, finish = 0;
    const cycle = () => looping && race.first !== race.end;
    const watchName = () => stats.families.includes(follow) ? follow : stats.all.find(row => row.id === follow)?.name;
    let stops = [], hold = 0, timer, offClock, nextEvent = 0, dragging, width, height;
    let mode = ["score", "rank"].includes(params.get("chart")) ? params.get("chart") : "race";
    const frame = () => race.frames[state.tick];
    const current = row => frame().find(e => e.row === row);
    const render = () => { if (race && width && height) scene.draw(state); };
    const firstOfDay = tick => playlist.find(e => e.tick === tick);
    const active = () => state.event?.entry.row;
    const mobile = matchMedia("(max-width: 800px)");
    const unit = () => task.metric + (task.lower ? " · 越低越好" : " · 越高越好");

    function layout(paint = true) {
      if (!race) return;
      width = canvas.clientWidth;
      height = canvas.clientHeight;
      if (!width || !height) return;
      scene.layout(race, mode, format, width, height);
      if (paint) render();
    }
    function portrait() {
      const art = byId("event-avatar"), ctx = art.getContext("2d");
      ctx.clearRect(0, 0, art.width, art.height);
      const kind = state.event?.kind;
      const pose = kind === "fall" ? "react" : ["defend", "lead", "record", "cheer"].includes(kind) ?
        "win" : ["pass", "debut", "rise", "relay", "launch", "access", "open", "boost", "price", ...groups.feature].includes(kind) ? "cast" : "";
      const tile = active() && racers.get(active(), art.width, pose);
      if (tile) ctx.drawImage(tile, 0, 0, art.width, art.height);
    }
    function headline(event, color, ability) {
      const { kind, entry, previous, donor } = event;
      const compact = row => row.family || row.name;
      const description = kind === "pass" && reactions[donor.family];
      if (description) {
        sceneNote.textContent = "✦ " + ability + " · " + description;
        sceneNote.hidden = false;
      }
      if (["now", "start", "focus"].includes(kind)) return;
      let text = compact(entry.row) + " · " + format(entry.score);
      let title = kinds[kind];
      if (["pass", "rise", "fall"].includes(kind)) {
        title += "  #" + previous.rank + " → #" + entry.rank;
        if (kind === "pass") text = compact(entry.row) + "  ›  " + compact(donor);
      } else if (event.url) text = event.model;
      else if (kind === "defend") title += " · " + previous + " 期";
      else if (kind === "relay" && donor.version && entry.row.version) {
        const version = row => Math.floor(row.version / 100) + (row.version % 100 ? "." + row.version % 100 : "");
        text = compact(entry.row) + " " + version(donor) + " → " + version(entry.row);
      } else if (kind === "cheer") text = compact(entry.row) + " · " + ability;
      flash.firstElementChild.textContent = title;
      flash.lastElementChild.textContent = text;
      flash.style.setProperty("--pilot", color);
      flash.hidden = false;
      if (state.age === 0 && flash.animate) {
        flash.animate([{ transform: "translateX(-14px)", opacity: 0 },
          { transform: "translateX(0)", opacity: 1 }], { duration: 240, easing: "ease-out" });
      }
    }
    function story(event, animate = true) {
      state.event = event;
      state.featureLabel = event?.product ?
        (event.product === "Seed" ? "豆包" : event.product) + " · " + kinds[event.kind] : "";
      flash.hidden = sceneNote.hidden = true;
      state.age = animate && event && motion.enabled ? 0 : Infinity;
      byId("release").hidden = !state.focus;
      card.dataset.kind = event?.kind || "empty";
      card.getAnimations?.().forEach(a => a.cancel());
      byId("event-title").textContent = event ? event.model || event.entry.name : "本期无匹配型号";
      const kind = byId("event-kind");
      kind.textContent = event ? kinds[event.kind] : "暂无记录";
      // Use the full published roster. Opening a top-N window or changing
      // the tracked family cannot turn a model into a new entrant.
      if (event && ["debut", "rise", "pass"].includes(event.kind) && event.tick > 0) {
        const before = stats.frames[event.tick - 1], now = stats.frames[event.tick];
        const prior = before.find(e => e.row === event.entry.row);
        const gap = Date.parse(stats.dates[event.tick]) - Date.parse(stats.dates[event.tick - 1]);
        const was = prior?.rank ?? (event.kind === "debut" ? 0 : null);
        if (before.length >= 10 && now.length >= 10 && gap <= 45 * 86400000 &&
            root.AIStackInsights.rankMotion(was, event.entry.rank)) {
          kind.append(byId("horse-template").content.cloneNode(true), node("span", "黑马"));
        }
      }
      byId("event-date").textContent = event ? dateOf(event, stats) : stats.dates[state.tick];
      const note = byId("event-note");
      note.textContent = event ? explain(event, format) : "可拖动时间轴查看相邻日期。";
      const avatar = byId("pilot-play");
      const cheer = byId("year-cheer");
      avatar.hidden = cheer.hidden = !event;
      const support = byId("year-support");
      support.hidden = true;
      if (!event) return;
      if (event.url) {
        const report = event.kind === "report";
        const link = node("a", report ? "阅读原文 ↗" : "官方公告 ↗");
        link.href = event.url;
        link.target = "_blank";
        link.rel = "noopener";
        note.append(" ", link);
        if (event.product || event.date !== stats.dates[event.tick]) {
          sceneNote.textContent = (event.product ? "产品动态 · " : "") + "榜单对照期 " + stats.dates[event.tick];
          sceneNote.hidden = false;
        }
      }
      const row = active(), { color, ability } = racers.suit(row);
      card.style.setProperty("--pilot", color);
      headline(event, color, ability);
      const role = racers.suit(row).role;
      avatar.dataset.role = role;
      avatar.lastElementChild.textContent = ability;
      avatar.title = event.url ? "重演 " + event.model + " · " + kinds[event.kind] :
        "播放 " + row.name + (role ? " · " + role : "") + " 的动作「" + ability + "」";
      avatar.setAttribute("aria-label", avatar.title);
      portrait();
      if (event.product) {
        root.AIStackCheers.bind(cheer, event.product, () => visit(event.tick, event), "series");
      } else root.AIStackCheers.bind(cheer, row.name, () => activate(row, true));
      root.AIStackCheers.support(support, event.product || row.name);
      if (state.age === 0 && card.animate) {
        card.animate([{ transform: "translateY(4px)", opacity: .75 }, { transform: "translateY(-2px)", opacity: 1 },
          { transform: "translateY(0)" }], { duration: 390, easing: "ease-out" });
      }
    }
    function markKey() {
      for (const button of key.children) pressed(button, button.pilot === state.focus);
    }
    function standings() {
      const data = frame(), count = expandedKey ? data.length : Math.min(data.length, 5);
      byId("key-all").hidden = data.length <= (mobile.matches ? 3 : 5);
      byId("key-all").textContent = expandedKey ? "收起" : "全部 " + data.length;
      expanded(byId("key-all"), expandedKey);
      key.classList.toggle("is-open", expandedKey);
      const last = race.times[state.tick] - race.times[state.tick - 1] <= 45 ?
        race.frames[state.tick - 1] || [] : [];
      for (let i = 0; i < count; i++) {
        const entry = data[i];
        let button = key.children[i];
        if (!button) {
          button = node("button");
          button.append(node("b"), node("strong"), node("i"), node("span"));
          key.append(button);
        }
        if (button.pilot !== entry.row) {
          button.pilot = entry.row;
          button.style.setProperty("--pilot", racers.color(entry.row));
        }
        const old = last.find(e => e.row === entry.row);
        const move = old ? old.rank - entry.rank : 0;
        const [rank, title, change, score] = button.children;
        label(rank, entry.rank);
        label(title, entry.name);
        label(change, move ? (move > 0 ? "↑ " : "↓ ") + Math.abs(move) :
          entry.row.firstSeen === state.tick && state.tick > 0 ? "新" : "");
        const dir = move === 0 ? "" : move > 0 ? "up" : "down";
        if (change.className !== dir) change.className = dir;
        label(score, format(entry.score));
        flag(button, "title", "追踪 " + entry.name + " · 第 " + entry.rank + " 名 · " + score.textContent);
      }
      while (key.children.length > count) key.lastElementChild.remove();
      markKey();
    }
    function showTick(tick) {
      state.tick = tick;
      if (state.event?.tick !== tick) flash.hidden = true;
      const stamp = stats.dates[tick], data = frame(), top = data[0];
      byId("year-day").textContent = stamp;
      const tag = follow ? "追踪 " + watchName() : unique.getAttribute("aria-pressed") === "true" ? "每系一款" :
        series.value || (sota.getAttribute("aria-pressed") === "true" ? "SOTA" : tier.value);
      label(byId("year-count"), (tag ? tag + " · " : "同场 ") + data.length + " 款");
      byId("year-position").textContent = (lap > 1 ? "第 " + lap + " 轮 · " : "") +
        (tick - race.first + 1) + " / " + (race.end - race.first + 1) + " 期";
      slider.value = tick;
      slider.setAttribute("aria-valuetext", stamp);
      canvas.setAttribute("aria-valuenow", tick - race.first + 1);
      canvas.setAttribute("aria-valuetext", stamp + (top ? " · " + top.name + " " + format(top.score) : ""));
      leader.hidden = !top;
      if (top) {
        label(leader.querySelector("span"), top.rank === 1 ? "当期榜首" : "筛选领先");
        label(leader.querySelector("strong"), top.name);
        flag(leader, "title", "追踪 " + top.name + " · " + format(top.score));
      }
      standings();
      const ratio = (tick - race.first) / (race.end - race.first || 1);
      slider.parentElement.style.setProperty("--progress", (100 * ratio).toFixed(2) + "%");
    }

    function controls() {
      play.textContent = paused ? "继续" : "暂停";
      play.setAttribute("aria-label", (paused ? "继续" : "暂停") + "年度回放");
      play.hidden = !motion.enabled || race.first === race.end;
      loop.hidden = play.hidden;
      pressed(loop, looping);
      loop.title = looping ? "循环回放已开启，点击改为单次播放" : "单次播放，点击开启循环";
      state.playing = !paused;
      panel.dataset.lap = lap;
      replay.hidden = !motion.enabled || !race;
      panel.dataset.phase = timeline && !paused ? "drawing" : "ready";
      panel.dataset.sequence = paused ? "inspect" : timeline ? "history" : "cruise";
      panel.dataset.frozen = String(paused || !motion.enabled);
    }
    function schedule() {
      const needed = !!race && !cast.open && motion.enabled && (!paused || state.age < 1.6);
      if (needed && !offClock) offClock = motion.watch(canvas, advance);
      else if (!needed && offClock) { offClock(); offClock = null; }
    }
    function resetFocus() {
      state.focus = state.hover = null;
      byId("release").hidden = true;
      canvas.classList.remove("is-target");
    }
    function visit(tick, event, animate = true) {
      if (!event?.url && state.event?.url) pinEvent();
      resetFocus();
      paused = true;
      timeline = tick < race.end;
      state.entry = hold = finish = state.seam = 0;
      tick = clamp(tick, race.first, race.end);
      state.fraction = race.positions[tick];
      nextEvent = stops.findIndex(e => e.tick > tick);
      if (nextEvent < 0) nextEvent = stops.length;
      showTick(tick);
      const entry = frame()[0];
      story(event || firstOfDay(tick) || (entry && { kind: "now", tick, entry }), animate);
      controls();
      render();
      schedule();
    }
    function selectChapter() {
      const kinds = new Set(race.events.map(e => e.kind));
      if (race.readings.length) kinds.add("report");
      let available = 0;
      for (const option of chapters.options) {
        const code = option.value;
        option.hidden = !!code && !groups[code].some(kind => kinds.has(kind));
        option.disabled = option.hidden;
        if (option.hidden && chapter === code) chapter = "";
        if (!option.hidden) ++available;
      }
      chapters.value = chapter;
      chapters.hidden = available < 2;
      playlist = chapter === "report" ? race.readings : chapter ? race.events.filter(e => groups[chapter].includes(e.kind)) : race.events;
      panel.dataset.chapter = chapter || "all";
      showLog(false);
    }
    function markScenes() {
      const { first, end } = race;
      race.stops = stops = scenes(race, chapter, lap);
      const marks = byId("year-stops");
      marks.replaceChildren(...stops.map(e => {
        const point = node("i");
        point.style.left = (e.tick - first) * 100 / (end - first || 1) + "%";
        point.style.backgroundColor = racers.color(e.entry.row);
        return point;
      }));
    }
    function start(repeat = false) {
      resetFocus();
      paused = !motion.enabled;
      timeline = !paused && race.first !== race.end;
      nextEvent = 0;
      lap = repeat ? lap + 1 : 1;
      markScenes();
      finish = 0;
      hold = repeat ? .85 : .38;
      state.seam = repeat ? .6 : 0;
      state.entry = timeline && !repeat && !chapter ? 1 : 0;
      if (!repeat) state.time = 0;
      showTick(chapter && stops.length ? stops[0].tick : timeline ? race.first : race.end);
      state.fraction = race.positions[state.tick];
      const event = (timeline || chapter) && stops[0]?.tick === state.tick ? stops[0] : null;
      if (event) { nextEvent++; hold = 1.8; }
      const watched = frame().find(e => race.following(e.row));
      story(event || { kind: watched ? "focus" : timeline ? "start" : "now", tick: state.tick,
        entry: watched || frame()[0] }, !!event);
      controls();
      render();
      schedule();
    }
    function advance(dt) {
      state.age += dt;
      if (!paused) {
        state.time += dt;
        if (state.entry) state.entry = Math.max(0, state.entry - dt / 1.15);
        if (state.seam > 0) state.seam = Math.max(0, state.seam - dt);
        // Stay on the last dated field, then use a sweep to return to
        // January. Never infer a pass, rank or score across the seam.
        if (finish > 0) {
          finish -= dt;
          if (finish <= 0) {
            if (cycle()) { start(true); return; }
            paused = true;
            controls();
          } else if (finish < .6 && cycle()) state.seam = finish - .6;
        }
      }
      if (timeline && !paused) {
        hold -= dt;
        if (hold <= 0) {
          const event = stops[nextEvent];
          const stop = event ? race.positions[event.tick] : 1;
          state.fraction = Math.min(stop, state.fraction + dt / Math.min(11, 4 + race.count * .08));
          // On a slow display, catch up one real observation per frame.
          // A performance spike must not erase dates or skip a scene.
          if (state.tick < race.end && race.positions[state.tick + 1] <= state.fraction) {
            showTick(state.tick + 1);
          }
          if (state.fraction >= stop && state.tick === (event ? event.tick : race.end)) {
            if (event) {
              story(event);
              hold = 1.84;
              nextEvent++;
            } else {
              timeline = false;
              // The final field stays centred. During this stretch only the
              // nebula and each pilot's idle animation continue to move.
              finish = cycle() && mode === "race" ? 12 : 2.8;
              const watched = frame().find(e => race.following(e.row));
              if (state.event?.tick !== race.end) story({ kind: watched ? "focus" : "now", tick: race.end,
                entry: watched || frame()[0] }, false);
              controls();
            }
          }
        }
      }
      render();
      if (paused && state.age >= 1.6) schedule();
    }
    function activate(row, cheering = false) {
      if (!row) return;
      let point = current(row) || race.paths.get(row)?.find(p => p.tick === state.event?.entry.tick);
      if (!point && state.event?.entry.row === row && state.event.url) {
        // A product notice may concern a model outside the current field.
        // Bring it back at its last real observation to replay its skill.
        const tick = state.event.entry.tick;
        reset();
        follow = row.id;
        apply(true, tick);
        point = current(row);
      }
      if (!point) return;
      if (state.event?.url) pinEvent();
      if (point.tick !== state.tick) visit(point.tick, null, false);
      if (state.focus === row && !cheering) {
        visit(state.tick, null, false);
        return;
      }
      paused = true;
      hold = finish = state.seam = 0;
      state.focus = row;
      state.hover = null;
      state.fraction = race.positions[state.tick];
      story({ kind: cheering ? "cheer" : "focus", tick: point.tick, entry: point });
      byId("year-announcement").textContent = (cheering ? "已为 " : "已选中 ") + point.name +
        (cheering ? " 打 call" : "，第 " + point.rank + " 名，" + format(point.score));
      markKey();
      controls();
      render();
      schedule();
    }

    function stepEvent(dir) {
      const events = archive.length ? archive : playlist;
      const pos = events.indexOf(state.event);
      let aim;
      if (pos >= 0) aim = events[(pos + events.length + dir) % events.length];
      else if (dir === 1) aim = events.find(e => e.tick > state.tick) || events[0];
      else aim = [...events].reverse().find(e => e.tick < state.tick) || events[events.length - 1];
      if (aim) selectEvent(aim);
    }
    function eventKey(e) {
      const base = e.date + "." + e.kind;
      // Keep short product links where unambiguous. A vendor may ship
      // several versions on one day. Always include an exact model there.
      if (e.product && !playlist.some(p => p !== e && p.product && p.date === e.date && p.kind === e.kind)) return base;
      return base + "." + e.model;
    }
    function pinEvent(e) {
      // Only explicit user actions update the address, never animation frames.
      if (!e?.url && !location.search.includes("event=")) return;
      const url = new URL(location.href);
      if (e?.url) {
        // The default year changes when the next season opens.
        url.searchParams.set("year", date.value);
        url.searchParams.set("event", eventKey(e));
        url.hash = "rank-movement";
      } else url.searchParams.delete("event");
      if (url.href !== location.href) history.replaceState(null, "", url);
    }
    function selectEvent(e) {
      pinEvent(e);
      visit(e.tick, e);
    }
    function showLog(show) {
      expanded(openLog, show);
      log.hidden = !show;
      openLog.textContent = (show ? "收起事件" : "关键事件") + " · " + playlist.length;
      archive = playlist;
      log.replaceChildren();
      if (!show) return;
      const choices = new Map();
      for (const e of playlist) choices.set(e.kind, (choices.get(e.kind) || 0) + 1);
      const tools = node("div"), list = node("div"), more = node("button", "加载更多事件");
      const select = node("select"), query = node("input"), total = node("span");
      select.setAttribute("aria-label", "筛选事件类型");
      select.add(new Option("全部事件", ""));
      for (const [kind, count] of choices) select.add(new Option(kinds[kind] + " · " + count, kind));
      query.type = "search";
      query.placeholder = "搜型号、时间或事件";
      query.maxLength = 80;
      query.setAttribute("aria-label", "搜索回放事件");
      total.setAttribute("role", "status");
      tools.append(select, query, total);
      log.append(tools, list, more);
      let page = 0;
      function append() {
        const next = document.createDocumentFragment();
        for (const e of archive.slice(page * 9, page * 9 + 9)) {
          const item = node("button");
          item.dataset.kind = e.kind;
          item.style.setProperty("--pilot", racers.color(e.entry.row));
          item.append(node("time", dateOf(e, stats)), node("b", kinds[e.kind]),
            node("strong", e.model || e.entry.name), node("span", explain(e, format)));
          item.onclick = () => {
            selectEvent(e);
            canvas.focus({ preventScroll: true });
            canvas.scrollIntoView({ block: "center" });
          };
          next.append(item);
        }
        list.append(next);
        more.hidden = ++page * 9 >= archive.length;
      }
      const clean = s => s.normalize("NFKC").toLowerCase().replace(/[\s\-_.年/月日]+/g, "");
      // Build the search strings only when the full archive is requested.
      const text = playlist.map(e => clean([dateOf(e, stats), kinds[e.kind], e.model, e.entry.name,
        e.entry.row.family, e.donor?.name, e.note].join(" ")));
      function search() {
        const terms = query.value.trim().split(/\s+/).filter(Boolean).map(clean);
        archive = playlist.filter((e, i) => (!select.value || e.kind === select.value) &&
          terms.every(term => text[i].includes(term)));
        total.textContent = archive.length ? archive.length + " 条 · 点选回放" : "没有匹配事件";
        list.replaceChildren();
        page = 0;
        append();
      }
      select.onchange = search;
      query.oninput = search;
      more.onclick = append;
      search();
    }
    function paintRole(button) {
      const art = button.firstElementChild;
      const tile = racers.get(button.pilot, art.width, button.pose);
      // A cached 64px sprite is just a placeholder. Replace it in place
      // when the full atlas or the currently hovered pose finishes decoding.
      if (!tile || tile === art.tile) return;
      const ctx = art.getContext("2d");
      ctx.clearRect(0, 0, art.width, art.height);
      ctx.drawImage(tile, 0, 0, art.width, art.height);
      art.tile = tile;
      art.dataset.ready = tile.width >= art.width ? "true" : "preview";
    }
    function paintGallery() {
      for (const button of gallery.children) paintRole(button);
    }
    function watch(subject, inspect = false) {
      const tick = state.tick;
      reset();
      follow = subject;
      showTools(false);
      apply(true, inspect ? tick : -1);
      if (!race || !subject) return;
      if (inspect) {
        // Stay on the selected day if possible. Otherwise use the
        // nearest published observation, never a guessed score.
        let point = frame().find(e => race.following(e.row));
        if (!point) {
          for (const entries of race.frames) {
            const first = entries.find(e => race.following(e.row));
            if (first && (!point || Math.abs(race.times[first.tick] - race.times[tick]) <
                Math.abs(race.times[point.tick] - race.times[tick]))) point = first;
          }
        }
        if (point) {
          if (state.tick !== point.tick) visit(point.tick, null, false);
          activate(point.row);
        }
        canvas.focus({ preventScroll: true });
        byId("year-stage").scrollIntoView({ block: "start" });
      }
    }
    function openCast() {
      const entries = new Map();
      for (const row of stats.all) {
        const key = row.family || racers.suit(row).slot;
        if (!entries.has(key)) entries.set(key, { example: row, names: 0 });
        entries.get(key).names++;
      }
      gallery.replaceChildren();
      // Named families lead; show at most one unknown guest per unused
      // portrait. Choosing it always names the actual displayed row.
      const used = new Set();
      const order = e => !e.example.family ? 100 : e.example.family === "Seed" ? 8.5 : racers.suit(e.example).slot;
      for (const { example, names } of [...entries.values()].sort((a, b) => order(a) - order(b))) {
        const slot = racers.suit(example).slot;
        if (!example.family && used.has(slot)) continue;
        used.add(slot);
        const { color, ability, role } = racers.suit(example);
        const art = node("canvas");
        art.width = art.height = 152;
        art.setAttribute("aria-hidden", "true");
        const button = node("button");
        button.pilot = example;
        button.style.setProperty("--pilot", color);
        const title = example.family || example.name;
        button.dataset.role = example.family ? role : "";
        const name = role && example.family ? title + " · " + role : title;
        button.title = example.family ? name + " · " + names + " 款" : title;
        button.append(art, node("strong", title),
          node("small", example.family && role ? role + " · " + ability : ability + (example.family ? " · " + names + " 款" : "")));
        button.setAttribute("aria-label", button.title + " · " + ability);
        function showPose(pose) {
          button.pose = pose;
          paintRole(button);
        }
        button.onpointerenter = e => { if (e.pointerType === "mouse" && motion.enabled) showPose("win"); };
        button.onpointerleave = () => showPose();
        button.onclick = () => {
          cast.close();
          watch(example.family || example.id, true);
        };
        gallery.append(button);
      }
      byId("cast-note").textContent = date.value + " 年 · " + task.label +
        "。选一位在同场标亮，其他对手仍在。若当期缺席，会跳到最近一次上榜。点立绘播放动作。";
      cast.showModal();
      paintGallery();
      if (offClock) { offClock(); offClock = null; }
    }
    function view() {
      panel.dataset.view = mode;
      for (const button of byId("year-view").children) pressed(button, mode === button.dataset.view);
      byId("year-unit").textContent = mode === "race" ? task.metric + " · 右上领先" :
        mode === "rank" ? "名次 · 越高越好" : unit();
      const hint = mode === "race" ? "沿同一赛道向右上方看，越靠前名次越高。间距不代表分差。" :
        (mode === "score" ? "沿斜网格读分数，同一斜线代表同分。" : "按原榜名次排列。") +
        " 相邻两期相隔超过 45 天时断开。";
      const detail = (follow ? " 追踪 " + watchName() + "，接力时同场展示有成绩的两代型号。" : "") + (sota.getAttribute("aria-pressed") === "true" ?
        " SOTA 只看刷新过本榜年内纪录的型号。" : "") +
        (!follow && unique.getAttribute("aria-pressed") === "true" ? " 各系列取当期最高名次，未识别型号单列。" : "");
      byId("year-help").textContent = hint + detail +
        " 点型号锁定，按 ← → 逐期查看。首次上榜按年内记录，官方动态按公告日期。点 GitHub 应援，在系列评论点 ❤️，每账号计一次。";
    }
    function showTools(show) {
      byId("year-tools").hidden = !show;
      expanded(filter, show);
    }
    function settings() {
      return {
        follow, series: series.value, tier: tier.value, limit: Number(amount.value),
        unique: unique.getAttribute("aria-pressed") === "true",
        query: picker.value.trim(), sota: sota.getAttribute("aria-pressed") === "true",
      };
    }
    function save() {
      const url = new URL(location.href);
      url.searchParams.delete("event");
      const opt = settings();
      const values = { series: opt.series, tier: opt.tier, top: opt.limit === 20 ? "" : opt.limit,
        unique: opt.unique ? "1" : mixed ? "0" : "", watch: opt.follow,
        track: opt.query, chart: mode === "race" ? "" : mode, sota: opt.sota ? 1 : "",
        year: date.value === years[0] ? "" : date.value, chapter };
      for (const [key, val] of Object.entries(values)) {
        if (val) url.searchParams.set(key, val);
        else url.searchParams.delete(key);
      }
      if (url.href !== location.href) history.replaceState(null, "", url);
    }
    function filterSummary(filters) {
      const activeCount = [chapter, filters.query, filters.series, filters.tier, filters.limit !== 20,
        filters.sota, filters.unique !== mixed && !filters.series && !filters.query].filter(Boolean).length;
      filter.lastElementChild.textContent = activeCount ? "筛选 " + activeCount : "筛选";
      byId("year-reset").hidden = !activeCount && !follow;
      byId("year-reset").textContent = follow ? "结束追踪" : "清除筛选";
      const tags = [filters.series, filters.tier, filters.unique && "每系一款", filters.sota && "SOTA",
        filters.limit !== 20 && filters.limit + " 款", filters.query,
        chapter && chapters.selectedOptions[0]?.textContent].filter(Boolean);
      filter.title = tags.join(" · ") || "选择系列、版本和人数";
      filter.setAttribute("aria-label", activeCount ? "筛选 · " + filter.title : "筛选");
      byId("year-reset").title = follow ? "结束追踪 " + watchName() : activeCount ? "清除 " + filter.title : "";
    }
    // Only retain a few unmodified family comparisons for this year.
    // User-entered searches and the 50-runner view are never retained.
    const comparisons = new Map();
    function projection(filters) {
      const simple = filters.limit === 20 && !filters.query && !filters.series && !filters.tier &&
        !filters.sota && filters.unique === mixed;
      if (!simple) return raceFor(stats, filters);
      const previous = comparisons.get(filters.follow);
      const result = previous || raceFor(stats, filters);
      if (previous) comparisons.delete(filters.follow);
      if (result) comparisons.set(filters.follow, result);
      if (comparisons.size > 4) comparisons.delete(comparisons.keys().next().value);
      return result;
    }
    function apply(remember = true, preserve = -1) {
      clearTimeout(timer);
      const filters = settings();
      for (const button of presets.children) {
        pressed(button, button.dataset.family === follow);
      }
      race = projection(filters);
      if (race) selectChapter();
      filterSummary(filters);
      byId("year-stage").hidden = !race;
      byId("year-empty").hidden = !!race;
      log.replaceChildren();
      if (!race) {
        if (remember) save();
        panel.dataset.phase = "empty";
        replay.hidden = true;
        showTools(true);
        schedule();
        return;
      }
      const { first, end, best, count } = race;
      lap = 1;
      byId("year-title").textContent = date.value + " · " + count + " 期";
      byId("year-range").textContent = stats.dates[first].slice(5) + " — " + stats.dates[end].slice(5);
      canvas.setAttribute("aria-valuemax", end - first + 1);
      slider.min = first;
      slider.max = end;
      slider.disabled = first === end;
      if (remember) save();
      const bestButton = byId("year-best");
      bestButton.replaceChildren(node("b", race.filtered ? "筛选最佳" : "年度最佳"), node("strong", best.name),
        node("span", format(best.score) + " · " + stats.dates[best.tick].slice(5)));
      bestButton.title = best.name + " · " + stats.dates[best.tick] + " · " + format(best.score);
      view();
      state.tick = first;
      state.fraction = race.positions[first];
      state.event = null;
      resetFocus();
      layout(false); // start and visit draw the selected frame immediately.
      const cue = !remember && params.get("event");
      // Resolve against this filtered, sourced playlist only. A URL cannot
      // supply a score, text, remote destination or a synthetic observation.
      const moment = cue && playlist.find(e => e.url &&
        ((e.product && e.date + "." + e.kind === cue) || e.date + "." + e.kind + "." + e.model === cue));
      if (moment) {
        markScenes();
        visit(moment.tick, moment);
      } else if (preserve >= 0) {
        markScenes();
        visit(clamp(preserve, first, end), null, false);
      }
      else start();
    }

    function reset() {
      clearTimeout(timer);
      chapter = follow = picker.value = series.value = tier.value = "";
      amount.value = "20";
      pressed(sota, false);
      pressed(unique, mixed);
      hints();
    }
    let lastHint;
    function hints() {
      const last = picker.value.split(/[,，、]/).pop().toLowerCase().replace(/[\s\-_()]/g, "");
      if (last === lastHint) return;
      lastHint = last;
      const matches = [];
      for (const row of stats.all) {
        if (!row.search.includes(last)) continue;
        const option = node("option");
        option.value = row.name;
        matches.push(option);
        if (matches.length >= 12) break;
      }
      byId("year-hints").replaceChildren(...matches);
    }
    function chooseYear(initial) {
      comparisons.clear();
      lastHint = undefined;
      stats = seriesFor(source, date.value, ties, !!task.lower);
      mixed = stats.families.length >= 6;
      follow = "";
      setChoices(series, stats.families, "全部系列", initial && params.get("series"));
      setChoices(tier, stats.tiers, "全部版本", initial && params.get("tier"));
      if (initial) {
        const n = params.get("top");
        amount.value = ["10", "20", "50"].includes(n) ? n : "20";
        picker.value = (params.get("track") || "").slice(0, 180);
        pressed(sota, params.get("sota") === "1");
        const specific = series.value || picker.value || tier.value || params.get("sota") === "1";
        pressed(unique, params.has("unique") ? params.get("unique") === "1" : mixed && !specific);
        const wanted = params.get("watch");
        if (!specific && wanted && (stats.families.includes(wanted) || stats.all.some(r => r.id === wanted))) follow = wanted;
      } else reset();
      presets.replaceChildren();
      // Shortcuts name a family. Version and event names belong only
      // in the timeline, since a shortcut follows the whole lineage.
      const families = new Set(["GLM", "DeepSeek", "Gemini", "Claude", "GPT", "Qwen", "Kimi", ...stats.families]);
      for (const family of families) {
        if (!stats.families.includes(family)) continue;
        const button = node("button", family);
        button.dataset.family = family;
        button.title = "同场追踪 " + family;
        presets.append(button);
        if (presets.childElementCount >= 6) break;
      }
      hints();
      showTools(false);
      apply(!initial);
    }

    on(mobile, "change", () => { if (race) standings(); });
    on(date, "change", () => chooseYear(false));
    on(filter, "click", () => { showTools(byId("year-tools").hidden); layout(); });
    on(presets, "click", e => {
      const button = e.target.closest("button");
      if (!button) return;
      watch(button.dataset.family === follow ? "" : button.dataset.family);
    });
    on(byId("year-view"), "click", e => {
      const button = e.target.closest("button");
      if (!button || button.dataset.view === mode) return;
      mode = button.dataset.view;
      save();
      view();
      layout();
    });
    on(picker, "input", () => {
      clearTimeout(timer);
      follow = "";
      pressed(unique, mixed && !picker.value && !series.value && !tier.value);
      hints();
      timer = setTimeout(() => apply(), 270);
    });
    on(picker, "keydown", e => {
      if (e.key === "Enter") { e.preventDefault(); follow = ""; apply(); }
    });
    on(amount, "change", () => apply());
    for (const select of [series, tier]) on(select, "change", () => {
      follow = "";
      pressed(unique, mixed && !series.value && !tier.value && !picker.value);
      apply();
    });
    for (const button of [sota, unique]) on(button, "click", () => {
      follow = "";
      pressed(button, button.getAttribute("aria-pressed") !== "true");
      apply();
    });
    on(byId("cast"), "click", openCast);
    on(byId("cast-close"), "click", () => cast.close());
    on(cast, "close", () => { gallery.replaceChildren(); schedule(); });
    on(cast, "click", e => {
      if (e.target !== cast) return;
      const r = cast.getBoundingClientRect();
      if (e.clientX < r.left || e.clientX > r.right || e.clientY < r.top || e.clientY > r.bottom) cast.close();
    });
    for (const id of ["year-clear", "year-reset"]) on(byId(id), "click", () => { reset(); apply(); });
    on(leader, "click", () => activate(frame()[0]?.row));
    on(key, "click", e => activate(e.target.closest("button")?.pilot));
    on(key, "pointerover", e => {
      if (e.pointerType !== "mouse") return;
      state.hover = e.target.closest("button")?.pilot;
      render();
    });
    on(key, "pointerleave", () => { state.hover = null; render(); });
    on(byId("year-support"), "click", () => {
      if (race && !paused) {
        paused = true;
        controls();
        schedule();
      }
    });
    on(byId("key-all"), "click", () => { expandedKey = !expandedKey; standings(); });
    on(byId("release"), "click", () => visit(state.tick, null, false));
    on(byId("pilot-play"), "click", () => {
      if (state.event?.url) { visit(state.event.tick, state.event); return; }
      const row = active();
      if (row) {
        state.focus = null;
        activate(row);
      }
    });
    on(replay, "click", () => { if (race) { pinEvent(); start(); } });
    on(loop, "click", () => {
      looping = !looping;
      state.seam = 0;
      controls();
      render();
    });
    on(play, "click", () => {
      if (paused) pinEvent();
      if (paused && state.tick === race.end && !timeline && finish <= 0) { start(); return; }
      if (paused) {
        resetFocus();
        if (state.event?.kind === "focus" || state.event?.kind === "cheer") {
          story(frame()[0] && { kind: "now", tick: state.tick, entry: frame()[0] }, false);
        }
        markKey();
      } else {
        state.age = Infinity;
        state.seam = 0;
      }
      paused = !paused;
      controls();
      render();
      schedule();
    });
    on(byId("event-prev"), "click", () => stepEvent(-1));
    on(byId("event-next"), "click", () => stepEvent(1));
    on(chapters, "change", () => {
      if (!race) return;
      chapter = chapters.value;
      selectChapter();
      filterSummary(settings());
      save();
      start();
    });
    on(openLog, "click", () => showLog(log.hidden));
    on(byId("year-best"), "click", () => {
      const best = race.best;
      visit(best.tick, { kind: "focus", tick: best.tick, entry: best });
      state.focus = best.row;
      markKey();
      byId("release").hidden = false;
      render();
    });
    on(slider, "input", () => visit(Number(slider.value), null, false));
    on(slider, "change", () => visit(Number(slider.value)));
    on(canvas, "keydown", e => {
      const positions = { Home: race.first, End: race.end, ArrowLeft: state.tick - 1,
        ArrowRight: state.tick + 1, ArrowUp: state.tick + 1, ArrowDown: state.tick - 1, Escape: race.end };
      if (Object.hasOwn(positions, e.key)) {
        e.preventDefault();
        visit(positions[e.key]);
      }
    });
    function scrub(x) {
      const fraction = scene.fraction(x);
      let tick = race.first;
      while (tick < race.end && (race.positions[tick] + race.positions[tick + 1]) / 2 < fraction) tick++;
      if (tick !== state.tick || !paused || state.focus) visit(tick, null, false);
    }
    on(canvas, "pointerdown", e => {
      if (e.button || !e.isPrimary) return;
      dragging = { x: e.offsetX, y: e.offsetY, row: scene.pick(e.offsetX, e.offsetY), moved: false };
      canvas.setPointerCapture(e.pointerId);
    });
    on(canvas, "pointermove", e => {
      if (dragging) {
        if (Math.abs(e.offsetX - dragging.x) > 6) dragging.moved = true;
        if (dragging.moved) scrub(e.offsetX);
      } else if (e.pointerType === "mouse") {
        const row = scene.pick(e.offsetX, e.offsetY);
        if (state.hover === row) return;
        state.hover = row;
        canvas.classList.toggle("is-target", !!row);
        canvas.title = row ? row.name + " · " + racers.suit(row).ability : "";
        render();
      }
    });
    on(canvas, "pointerup", e => {
      if (!dragging) return;
      if (dragging.moved || !dragging.row) scrub(e.offsetX);
      else activate(dragging.row);
      dragging = null;
    });
    on(canvas, "lostpointercapture", () => { dragging = null; });
    on(canvas, "pointerleave", () => { state.hover = null; render(); });
    on(root, "ai-stack:motion", e => {
      if (!race) return;
      if (!e.detail.enabled) {
        visit(race.end, { kind: "now", tick: race.end, entry: race.frames[race.end][0] }, false);
      } else { pinEvent(); start(); }
    });
    const observer = new ResizeObserver(() => {
      if (race && (width !== canvas.clientWidth || height !== canvas.clientHeight)) layout();
    });
    observer.observe(canvas);
    setChoices(date, years, "", params.get("year"));
    chooseYear(true);
    return {
      destroy() {
        clearTimeout(timer);
        controller.abort();
        cancelAnimationFrame(decoded);
        observer.disconnect();
        cast.close();
        gallery.replaceChildren();
        if (offClock) offClock();
        racers.destroy();
        comparisons.clear();
        key.replaceChildren();
        log.replaceChildren();
        playlist = archive = [];
        byId("year-cheer").onclick = null;
        canvas.width = canvas.height = 1;
      },
    };
  }
  root.AIStackYear = { mount };
})(globalThis);

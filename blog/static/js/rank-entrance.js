/* The final list stays in reading order. Transform the actual cards and
   names once as they enter the viewport, never clone a parallel list. */
(() => {
  "use strict";
  const section = document.getElementById("rank-movement");
  const motion = window.AIStackMotion;
  if (!section || !motion || !section.animate) return;
  const lanes = document.getElementById("rank-lanes");
  const podium = document.getElementById("rank-podium");
  const replay = document.getElementById("rank-replay");
  const stage = new Set(), rows = new Set();
  const easing = "cubic-bezier(.24,.72,.32,1)";

  function animate(element, frames, duration, delay = 0, group = stage) {
    const run = element.animate(frames, { duration, delay, fill: "backwards" });
    group.add(run);
    run.onfinish = run.oncancel = () => group.delete(run);
    return run;
  }
  function stop(group) {
    for (const run of group) run.cancel();
    group.clear();
  }
  function flight(card, name, delta, delay, group = stage) {
    const up = delta > 0;
    const quick = group === rows;
    const duration = quick ? 880 : 1230;
    const start = "translateY(" + delta + "px) scale(.967)";
    const settle = "translateY(" + (up ? -1 : 1) * (quick ? 3 : 6) + "px)";
    const run = animate(card, [
      { transform: start, opacity: .38, offset: 0 },
      { transform: start, opacity: .85, offset: .17, easing },
      { transform: settle, opacity: 1, offset: .68, easing },
      { transform: "translateY(" + (up ? 1.8 : -1.8) + "px)", offset: .82, easing },
      { transform: "none", opacity: 1 },
    ], duration, delay, group);
    animate(name, [
      { transform: "translateY(" + Math.sign(delta) * 9 + "px)", opacity: .6, easing },
      { transform: "none", opacity: 1, offset: .73, color: up ? "#acfff1" : "#ffddc7" },
      { transform: "none", opacity: 1 },
    ], duration - 200, delay + 130, group);
    return run;
  }
  function movements() {
    section.dispatchEvent(new Event("launch"));
    const blink = [
      { opacity: 0, transform: "translateY(3px)" },
      { opacity: 1, transform: "none", offset: .12 },
      { opacity: 1, transform: "none", offset: .86 },
      { opacity: 0, transform: "translateY(-3px)" },
    ];
    let delay = 0;
    for (const lane of lanes.querySelectorAll(".rank-lane:not([hidden])")) {
      const down = lane.dataset.move === "down";
      flight(lane, lane.querySelector("strong"), down ? -31 : 39, delay);
      const [former, current] = lane.querySelectorAll(".rank-playback span");
      animate(lane.querySelector(".rank-span"), { opacity: [1, 0, 0, 1], offset: [0, .04, .95, 1] }, 2140, delay);
      animate(former, blink, 870, delay + 20);
      animate(current, blink, 1180, delay + 890);
      animate(lane.querySelector(".rank-impact svg"), [
        { opacity: 0, transform: "translateY(" + (down ? -16 : 16) + "px) scale(.5)" },
        { opacity: 1, transform: "scale(1.35) rotate(-9deg)", offset: .5 },
        { opacity: 1, transform: "none" },
      ], 580, delay + 560);
      delay += 105;
    }
  }
  function celebrate(card, delay) {
    const defending = card.dataset.win === "defend";
    const medal = card.querySelector(".rank-medal");
    const cup = card.querySelector(".rank-trophy");
    card.dispatchEvent(new Event("salute"));
    animate(medal, { opacity: [1, 0, 0, 1], offset: [0, .15, .8, 1] }, 1660, delay);
    animate(cup, [
      { transform: "translateY(10px) scale(.4)", opacity: 0, easing },
      { transform: "translateY(-4px) scale(1.13)", opacity: 1, offset: .26 },
      { transform: "none", opacity: 1, offset: .46 },
      { transform: "translateY(-2px) rotate(-7deg)", opacity: 1, offset: .62 },
      { transform: "none", opacity: 1, offset: .78 },
      { transform: "translateY(-8px) scale(.6)", opacity: 0 },
    ], 1660, delay);
    if (!defending) return;
    // The elbow pivots at the edge of the medal. Two independent fist pumps.
    for (const arm of card.querySelectorAll(".rank-arm")) {
      const sign = arm.classList.contains("left") ? -1 : 1;
      const pose = (angle, scale = 1) => "rotate(" + angle * sign + "deg) scale(" + scale + ")";
      animate(arm, [
        { transform: pose(57, .76), opacity: .5, easing },
        { transform: pose(-16, 1.08), opacity: 1, offset: .27, easing },
        { transform: pose(23, .95), offset: .45, easing },
        { transform: pose(-12, 1.07), offset: .63, easing },
        { transform: pose(6), offset: .8, easing },
        { transform: "none", opacity: 1 },
      ], 1720, delay + (sign === 1 ? 70 : 0));
    }
    animate(card, [
      { transform: "none", easing },
      { transform: "translateY(5px) scale(.98)", offset: .14, easing },
      { transform: "translateY(-10px) scale(1.015)", offset: .32, easing },
      { transform: "translateY(2px)", offset: .49, easing },
      { transform: "translateY(-6px)", offset: .67, easing },
      { transform: "none" },
    ], 1720, delay);
  }
  function awards() {
    const cards = [...podium.querySelectorAll(".rank-winner:not([hidden])")];
    for (const [i, card] of cards.entries()) {
      const kind = card.dataset.direction;
      const name = card.querySelector(".rank-winner__name");
      const delay = 100 + (i ? i * 90 : 160);
      if (kind === "up" || kind === "down" || kind === "new") {
        flight(card, name, kind === "down" ? -25 : 30, delay);
      }
      if (card.dataset.medal === "1") celebrate(card, card.dataset.win === "crown" ? 720 : delay);
    }
  }

  // Re-arm on a new time window or explicit replay. A below-fold podium or
  // row should not finish its one-off animation before it has been seen.
  const pending = new Map();
  const observer = window.IntersectionObserver && new IntersectionObserver(entries => {
    const ready = [];
    for (const entry of entries) {
      if (!entry.isIntersecting || document.hidden) continue;
      if (entry.intersectionRatio < (entry.target === podium ? .45 : .2)) continue;
      const pendingRun = pending.get(entry.target);
      if (pendingRun) ready.push([entry.target, pendingRun.measure?.()]);
    }
    // Batch all row geometry reads before applying the first transform.
    for (const [target, offset] of ready) play(target, offset);
  }, { threshold: [.2, .45] });
  function play(element, offset) {
    const run = pending.get(element);
    pending.delete(element);
    observer?.unobserve(element);
    if (run && motion.enabled && !document.hidden) run.start(offset);
  }
  function whenVisible(element, start, measure) {
    if (!motion.enabled || element.hidden) return;
    pending.set(element, { start, measure });
    if (observer) observer.observe(element);
    else play(element, measure?.());
  }
  function clearRows() {
    for (const target of pending.keys()) {
      if (target === lanes || target === podium) continue;
      observer?.unobserve(target);
      pending.delete(target);
    }
    stop(rows);
  }
  function clear() {
    observer?.disconnect();
    pending.clear();
    stop(stage);
    stop(rows);
  }
  function start() {
    clear();
    whenVisible(lanes, movements);
    whenVisible(podium, awards);
  }
  section.addEventListener("boardchange", start);
  section.addEventListener("tablepaint", ({ detail }) => {
    clearRows();
    if (!motion.enabled || !detail.animate) return;
    const list = document.getElementById("rank-rows");
    let n = 0;
    for (const li of list.children) {
      const kind = li.dataset.direction;
      if (!kind || kind === "same") continue;
      const delay = n++ % 3 * 70;
      whenVisible(li, offset => {
        const dy = offset && Math.abs(offset) <= 110 ? offset : (kind === "down" ? -29 : 34);
        li.classList.add("is-flying");
        const run = flight(li, li.querySelector(".rank-name"), dy, delay, rows);
        const finish = () => li.classList.remove("is-flying");
        run.addEventListener("finish", finish);
        run.addEventListener("cancel", finish);
      }, () => {
        const from = li.dataset.from;
        const prior = detail.natural && from !== "0" ? list.querySelector('[data-position="' + from + '"]') : null;
        return prior ? prior.parentElement.offsetTop - li.offsetTop : 0;
      });
      if (n >= 8) break;
    }
  });
  replay.addEventListener("click", () => {
    start();
    // A replay is intentional. Play visible targets immediately.
    for (const el of [lanes, podium]) {
      const box = el.getBoundingClientRect();
      if (box.height && box.bottom > 0 && box.top < innerHeight) play(el);
    }
  });
  window.addEventListener("ai-stack:motion", clear);
  document.addEventListener("visibilitychange", () => {
    if (observer && !document.hidden) {
      // An intersection can occur while the browser tab is in the background.
      observer.disconnect();
      for (const element of pending.keys()) observer.observe(element);
    }
    for (const group of [rows, stage]) for (const run of group) {
      if (document.hidden) run.pause();
      else if (motion.enabled) run.play();
    }
  });
})();

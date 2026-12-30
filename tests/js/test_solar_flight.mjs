import assert from "node:assert/strict";
import { createRequire } from "node:module";
import test from "node:test";

const require = createRequire(import.meta.url);
const { crossing, paths, projection } = require("../../blog/static/js/solar-flight.js");

test("the sun travels right and re-enters on different continuous arcs", () => {
  const at = projection(0, .5, 1, 1);
  const entries = [];
  let previous = at(0);
  for (let frame = 1; frame <= crossing * 30 * 24; frame++) {
    const t = frame / 30;
    const current = at(t);
    const step = current.x - previous.x;
    assert.ok(current.x >= 0 && current.x < 1);
    const forward = step < 0 ? step + 1 : step;
    assert.ok(forward > 0 && forward < .014);
    assert.ok(Math.abs(current.y - previous.y) < .04);
    assert.ok(Math.abs(current.scale - previous.scale) < .55);
    if (step < -.5) {
      entries.push([0, .25, .5, .75].map(k => at(t + k * crossing).y));
    }
    previous = current;
  }
  assert.equal(entries.length, 24);
  for (let i = 0; i < entries.length; i++) {
    for (const earlier of entries.slice(0, i)) {
      assert.ok(entries[i].some((height, j) => Math.abs(height - earlier[j]) > .005));
    }
  }
});

test("a planet orbits in depth without flipping its light source at the wrap", () => {
  const at = projection(100, 90, 700, 180);
  assert.equal(paths.length, 4);
  assert.equal(new Set(paths.map(p => p.period)).size, paths.length);
  for (const path of paths) {
    let front = false, back = false;
    for (let i = -300; i < 700; i++) {
      const t = i / 30;
      const sun = at(t);
      const p = at(t, path);
      front ||= p.z > .5;
      back ||= p.z < -.5;
      const delta = (p.x - sun.x - p.dx) / 700;
      assert.ok(Math.abs(delta - Math.round(delta)) < 1e-9);
      assert.ok(Math.abs(p.y - sun.y - p.dy) < 1e-9);
      assert.ok(p.x >= 100 && p.x < 800 && p.y > 0 && p.y < 180);
    }
    assert.ok(front && back, "the camera sees both sides of each orbit");
  }
});

test("the system accelerates on alternating diagonal sweeps and recedes again", () => {
  for (const view of [.25, .75]) {
    const at = projection(0, .5, 1, 1, view);
    const close = [];
    const speed = t => (at(t + .01).flight - at(t - .01).flight) / .02;
    for (let frame = 1; frame < 22 * crossing * 30; frame++) {
      const t = frame / 30;
      const p = at(t);
      if (p.near <= at(t - 1 / 30).near || p.near <= at(t + 1 / 30).near) continue;
      assert.ok(p.x > .39 && p.x < .61);
      assert.ok(speed(t) > 3.5 * Math.max(speed(t - 4), speed(t + 4)));
      assert.ok(p.scale > 2.8 * Math.max(at(t - 4).scale, at(t + 4).scale));
      const rise = at(t + .55).y - at(t - .55).y;
      assert.ok(Math.abs(rise) > .27);
      if (close.length) assert.ok(rise * close.at(-1).rise < 0);
      close.push({ rise, x: p.x, scale: p.scale });
    }
    assert.ok(close.length >= 21);
    assert.ok(close.some(p => p.scale > 4) && close.some(p => p.scale < 1.7));
    assert.equal(Math.sign(close[0].rise), view < .5 ? -1 : 1);
    assert.ok(new Set(close.map(p => p.x.toFixed(2))).size >= 8);
  }
});

test("camera angles change the orbit and keep the system framed on phones and desktops", () => {
  for (const [width, height] of [[150, 101], [898, 176]]) {
    const radius = Math.min(height * .1, width * .054);
    const poses = new Set();
    for (const view of [0, .12, .25, .49, .56, .75, .92]) {
      const at = projection(0, height / 2, width, height, view);
      poses.add(at(0, paths[0]).y.toFixed(2));
      for (let frame = 0; frame < 12 * crossing * 30; frame++) {
        for (const path of [null, ...paths]) {
          const p = at(frame / 30, path);
          const r = radius * (path?.size ?? 1) * p.scale * (1 + p.z * .126);
          assert.ok(p.y >= r && p.y <= height - r);
          assert.ok(p.x >= 0 && p.x < width);
        }
      }
    }
    assert.equal(poses.size, 7);
  }
});

test("only the second or third pass breaks the frame, then every two or three", () => {
  const first = new Set();
  for (const view of [0, .25, .46, .62, .75, .999]) {
    const at = projection(228, 92, 898, 176, view, 1);
    let previous = -1, pass = 0, crossed = false;
    for (let frame = 0; frame < 36 * crossing * 30; frame++) {
      const t = frame / 30;
      const p = at(t);
      if (p.edge < .04) {
        assert.equal(p.leap, 0);
        if (p.x < at(t - 1 / 30).x) {
          pass++;
          crossed = false;
        }
      }
      const bottom = p.y + 17.6 * p.scale;
      assert.ok(bottom < 248);
      if (bottom <= 184) continue;
      assert.ok(p.leap > 0);
      if (!crossed) {
        if (previous < 0) first.add(pass + 1);
        assert.ok([2, 3].includes(pass - previous));
        previous = pass;
        crossed = true;
      }
    }
    assert.ok(previous >= 33);
  }
  assert.deepEqual(first, new Set([2, 3]));
});

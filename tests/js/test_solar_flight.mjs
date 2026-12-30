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
    assert.ok((step < 0 ? step + 1 : step) > 0 && (step < 0 ? step + 1 : step) < .002);
    assert.ok(Math.abs(current.y - previous.y) < .001);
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
    const front = -path.phase * path.period / (2 * Math.PI);
    assert.equal(at(front, path).z, 1);
    assert.ok(at(front + path.period / 2, path).z < -.999);
    for (let i = -300; i < 700; i++) {
      const t = i / 30;
      const sun = at(t);
      const p = at(t, path);
      const delta = (p.x - sun.x - p.dx) / 700;
      assert.ok(Math.abs(delta - Math.round(delta)) < 1e-9);
      assert.ok(Math.abs(p.y - sun.y - p.dy) < 1e-9);
      assert.ok(p.x >= 100 && p.x < 800 && p.y > 0 && p.y < 180);
    }
  }
});

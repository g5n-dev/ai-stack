/* Physical beats for the miniature actors. These offsets exist only in the
   current paint pass. The race data, hit scores and traces never change. */
(function (root) {
  "use strict";
  const { PI, sin, cos, abs, min, max } = Math;
  const tau = PI * 2;
  const clamp = t => min(1, max(0, t));
  const pulse = t => sin(PI * clamp(t));
  const gold = "#ffe398", ice = "#e1fbff";

  root.AIStackPilotActions = function (c, racers, glow, star) {
    function ring(x, y, r, color, width, ratio = 1, tilt = 0, from = 0, to = tau) {
      c.beginPath();
      c.ellipse(x, y, r, r * ratio, tilt, from, to);
      c.lineWidth = width;
      c.strokeStyle = color;
      c.stroke();
    }
    function sparks(x, y, radius, t, color, n = 14) {
      c.save();
      c.globalAlpha *= 1 - t * t;
      c.strokeStyle = color;
      c.lineWidth = 1.4;
      for (let i = 0; i < n; ++i) {
        const a = i * 2.4, d = radius * (1 - (1 - t) ** 3) * (.63 + .43 * sin(i * 23));
        const dx = cos(a) * d, dy = sin(a) * d;
        const u = x + dx, v = y + dy + radius * t * t * .25;
        if (i % 3 === 0) star(u, v, 1 + 3 * pulse(t), i % 2 ? ice : color);
        else {
          c.beginPath();
          c.moveTo(u - dx * .16, v - dy * .16);
          c.lineTo(u, v);
          c.stroke();
        }
      }
      c.restore();
    }
    function aura(p, t, effect) {
      const { x, y, size, color } = p, r = size * (.55 + .55 * t);
      c.save();
      c.globalAlpha *= min(1, 3 * pulse(t));
      glow(x, y, r * 2.2, color, .53);
      c.strokeStyle = color;
      c.fillStyle = color;
      c.lineCap = "round";
      switch (effect) {
        case "wave":
        case "dragon":
          // A crest breaks below the whale. The dragon exhales in a cone.
          for (let i = 0; i < 3; i++) {
            c.beginPath();
            for (let k = 0; k <= 32; k++) {
              const u = k / 32, d = (u - .5) * r * 3;
              const crest = sin(u * 10 - t * 6 + i * .6) * (.5 - abs(u - .5));
              const px = effect === "wave" ? x + d : x + r * 2.6 * u;
              const py = effect === "wave" ? y + r * (.41 + i * .11 + crest) :
                y + r * (.8 * crest + (i - 1) * u * .55);
              if (!k) c.moveTo(px, py);
              else c.lineTo(px, py);
              if (k % 4 === 0) star(px, py - r * ((k + i) % 3) * t, 2.3, ice);
            }
            c.lineWidth = 3.3 - i;
            c.strokeStyle = i === 2 ? ice : color;
            c.stroke();
          }
          break;
        case "blink": {
          const tile = racers.get(p.row);
          for (let i = 1; i <= 3; ++i) {
            c.globalAlpha *= .56;
            if (tile) c.drawImage(tile, x - size * (.5 + i * .48), y - size * (.5 - i * .12), size, size);
            c.fillRect(x - i * r, y + r * (.3 - i * .16), r, 2);
          }
          break;
        }
        case "fan":
          c.translate(x, y + size * .32);
          for (let i = -6; i <= 6; ++i) {
            const a = i * min(1, 4 * t) * .23;
            c.beginPath();
            c.moveTo(0, 0);
            c.lineTo(sin(a) * r * 1.55, -cos(a) * r * 1.55);
            c.lineWidth = i % 2 ? 1.4 : 2.6;
            c.strokeStyle = i % 2 ? ice : color;
            c.stroke();
            star(sin(a) * r * 1.55, -cos(a) * r * 1.55, i % 3 ? 1.8 : 4.2, gold);
          }
          ring(0, 0, r * 1.42, color, 4, 1, 0, -PI / 2 - 1.4 * min(1, 4 * t), -PI / 2 + 1.4 * min(1, 4 * t));
          break;
        case "moon":
        case "ring":
        case "twin":
          for (let i = 0; i < 2; ++i) {
            const a = PI * i + t * tau;
            const dx = cos(a) * r, dy = sin(a) * r * .85;
            ring(x, y, r * (1 - .15 * i), i ? color : gold, i ? 1.2 : 2.3,
              effect === "ring" ? .36 : 1, i ? t : -t, a - 2.8, a);
            if (effect === "moon") {
              ring(x + dx, y + dy, r * .21, gold, 4, 1, 0, a - 2, a + 2);
            } else star(x + dx, y + dy, 7, ice);
          }
          break;
        case "abacus":
          // Slide beads up the rods at uneven intervals, then settle them.
          for (let i = -3; i <= 3; i++) {
            const u = x + i * r * .31, v = y + r * (i * -.08 + .64);
            const a = clamp((t - .08 * (i + 3)) * 3.2);
            c.lineWidth = 1;
            c.beginPath(); c.moveTo(u, v - .65 * r); c.lineTo(u, v + r * .26); c.stroke();
            for (let k = 0; k < 2; k++) {
              const w = v + (k * .21 - .46 * a) * r;
              c.fillStyle = k ? gold : color;
              c.beginPath(); c.ellipse(u, w, r * .13, r * .08, 0, 0, tau); c.fill();
            }
          }
          break;
        case "lens":
        case "gear": {
          const gear = effect === "gear", n = gear ? 12 : 4;
          ring(x, y, r, color, gear ? 3.2 : 1.4);
          ring(x, y, .78 * r, ice, 1, 1, 0, t * tau, t * tau + 1.7);
          c.translate(x, y);
          c.rotate(t * (gear ? 3 : -PI));
          for (let i = 0; i < n; i++) {
            c.rotate(tau / n);
            if (gear) c.fillRect(-.1 * r, .96 * r, .2 * r, .21 * r);
            else star(0, r, 4.6, i % 2 ? ice : gold);
          }
          break;
        }
        case "rocket": {
          const a = clamp(t * 1.26), u = x + (.29 + a * .54) * r, v = y - a * a * r * 1.32;
          for (let i = 0; i < 11; i++) {
            const d = i * .065;
            star(u - d * r * .38, v + r * d, 4.4 - .37 * i, i % 2 ? color : gold);
          }
          star(u, v, 7, ice);
          if (a > .94) sparks(u, v, r * .68, clamp((t - .74) / .26), gold, 13);
          break;
        }
        case "cross":
        case "prism": {
          const cuts = effect === "cross";
          for (let i = -1; i <= 1; i += cuts ? 2 : 1) {
            const a = (cuts ? cos(PI * t * 2) * .53 : .33 + t * .37) * i - .25;
            const u = x + r * cos(a) * 1.25, v = y + r * sin(a) * 1.25;
            c.lineWidth = cuts ? 2.8 : 2;
            c.strokeStyle = cuts ? ice : i < 0 ? "#73eefe" : i ? "#ffa061" : color;
            c.beginPath();
            c.moveTo(x - r * .92, y + r * .42);
            c.lineTo(x + r * .28, y);
            c.lineTo(u, v);
            c.stroke();
            star(u, v, 4.2, i ? gold : ice);
          }
          if (cuts && t > .24 && t < .58) sparks(x + r, y - .23 * r, r, (t - .24) / .34, ice, 11);
          break;
        }
        case "axe":
          // Grok's two flashes cross, then break apart.
          for (let i = -1; i <= 1; i += 2) {
            const tip = (2 * clamp(t * 2.6 - (i + 1) * .19) - 1) * r;
            c.beginPath();
            c.moveTo(x - r, y - i * r);
            c.quadraticCurveTo(x + .16 * r, y, x + tip, y + i * tip);
            c.lineWidth = 4;
            c.strokeStyle = "#ff879b";
            c.stroke();
            c.lineWidth = 1.6;
            c.strokeStyle = gold;
            c.stroke();
            star(x + tip, y + i * tip, 5, ice);
          }
          break;
        case "ink":
          // Tinted ink follows each painter's brush.
          for (let i = 0; i < 29; ++i) {
            const a = t * 7 - .17 * i;
            c.fillStyle = i % 3 ? color : ice;
            c.beginPath();
            c.arc(x + r * cos(a), y + r * sin(a) * .76, .55 + 3.8 * (1 - i / 29), 0, tau);
            c.fill();
          }
          break;
        case "waveHi":
          // A high five sends a little scarlet scarf behind the runners.
          for (let i = 0; i < 2; i++) {
            c.lineWidth = i ? 1.9 : 4;
            c.strokeStyle = i ? "#ffd4ba" : "#ff4c52";
            c.beginPath();
            for (let j = 0; j <= 28; j++) {
              const a = j / 28;
              c.lineTo(x - r * a * 1.8, y + r * a * (.1 + .29 * sin(a * 8 - t * 10 + i)));
            }
            c.stroke();
          }
          star(x + .65 * r, y - .31 * r, 8 * pulse(t), gold);
          break;
        case "bounce":
          for (let i = 0; i < 3; ++i) {
            const a = clamp(3 * t - i);
            ring(x + (i - 1) * r, y + r * .5, r * .5 * a, ice, 3 * (1 - a) + .1, .25);
          }
          break;
        default:
          for (let i = 0; i < 10; ++i) {
            const a = i * PI / 5 + t * 2, u = x + r * cos(a), v = y + r * sin(a);
            if (effect === "bubble") {
              ring(u, v, 3 + 4 * (i % 3), i % 2 ? ice : color, 1.3);
              star(u - 3, v - 3, 2, ice);
            } else if (effect === "music") {
              c.font = "bold " + (12 + 6 * (i % 2)) + "px serif";
              c.fillText(i % 2 ? "♪" : "♫", u - 4, v);
            } else if (p.row.family === "Claude") {
              c.save();
              c.translate(u, v);
              c.rotate(a + t * 4);
              c.fillStyle = i % 2 ? "#ffedcd" : "#fda472";
              c.fillRect(-r * .09, -r * .15, .18 * r, .25 * r);
              c.restore();
            } else {
              c.beginPath();
              c.ellipse(u, v + t * r * .3, r * .08, r * .2, a + t, 0, tau);
              c.fillStyle = i % 2 ? ice : color;
              c.fill();
            }
          }
      }
      c.restore();
    }
    function relay(a, b, t, clash) {
      const pos = u => [a.x + (b.x - a.x) * u, a.y + (b.y - a.y) * u - 39 * pulse(u)];
      c.save();
      c.lineCap = "round";
      c.globalAlpha *= min(1, 5 * pulse(t));
      for (let i = 0; i < (clash ? 2 : 1); i++) {
        const start = i ? 1 : 0;
        const end = clash ? .5 + (i ? 1 : -1) * .5 * (1 - min(1, t * 2.1)) : min(1, t * 1.6);
        const color = i ? b.color : a.color;
        c.beginPath();
        c.moveTo(...pos(start));
        for (let j = 1; j <= 16; j++) c.lineTo(...pos(start + (end - start) * j / 16));
        c.lineWidth = 5;
        c.strokeStyle = color + "80";
        c.stroke();
        c.lineWidth = 1.5;
        c.strokeStyle = ice;
        c.stroke();
        const [x, y] = pos(end);
        glow(x, y, 23, color, .96);
        star(x, y, 7, gold);
      }
      if (clash && t > .46) {
        const [x, y] = pos(.5);
        sparks(x, y, 60, (t - .46) / .54, gold, 20);
      }
      c.restore();
    }
    function reaction(p, other, t, mode) {
      const side = Math.tanh((p.x - other.x) / max(8, p.size * .45));
      const f = pulse(t), r = p.size * .62;
      c.save();
      c.globalAlpha *= f;
      if (mode === 0) {
        p.x += side * f * 12;
        p.y += 5 * f;
        p.tilt = .25 * f * side;
        ring(p.x, p.y, r, p.color, 3.2, 1, side > 0 ? PI : 0, -1.4, 1.4);
        ring(p.x, p.y, r + 3, ice, 1, 1, side > 0 ? PI : 0, -.9, .9);
      } else if (mode === 1) {
        p.y -= 13 * f;
        const x = p.x, y = p.y - r;
        c.fillStyle = "#ff9abd";
        c.beginPath();
        c.moveTo(x, y);
        c.bezierCurveTo(x - 13, y - 8, x - 3, y - 13, x, y - 8);
        c.bezierCurveTo(x + 3, y - 13, x + 13, y - 8, x, y);
        c.fill();
      } else {
        p.x -= side * 7 * f;
        p.y -= 9 * abs(sin(2 * PI * t));
        star(p.x + r * .7, p.y - r, 5, gold);
        star(p.x + r, p.y - r * .7, 3, ice);
      }
      c.restore();
    }
    // The reaction follows the defender's personality, not their random
    // layout seed. Cap an interaction to two featured figures; bystanders
    // keep their original size and rank.
    function respond(p, other, t, large) {
      const effect = racers.suit(p.row).effect;
      const f = pulse(t);
      const guard = ["fan", "ink", "blink", "axe"].includes(effect);
      if (t > .08 && t < .93) p.pose = "react";
      if (large) {
        p.size *= 1 + .86 * f;
        p.y += p.size * .38 * f;
        p.spotlight = true;
      }
      reaction(p, other, t, guard || effect === "dragon" ? 0 : 2);
      if (!large) return;
      const s = p.size;
      c.save();
      c.globalAlpha = f;
      if (effect === "dragon") {
        // Puffed cheeks and an indignation mark on the silver dragon.
        const x = p.x + s * .36, y = p.y - s * .36;
        for (let i = 0; i < 4; ++i) {
          const a = i * PI / 2, r = 5 + 3 * f;
          ring(x + r * cos(a), y + r * sin(a), r * .72, "#ff7c8f", 2, 1, a, PI - .89, PI + .89);
        }
      } else if (effect === "wave") {
        for (let i = 0; i < 7; ++i) {
          const x = p.x - s * (.14 + .09 * i);
          const y = p.y - s * (.24 + .6 * f * sin(i * 1.5));
          glow(x, y, 5, p.color);
          star(x, y, 2, ice);
        }
      } else if (effect === "waveHi") {
        star(p.x - s * .45, p.y, 4, "#ff7764");
      } else if (effect === "moon") {
        ring(p.x, p.y, s * .61, gold, 2, 1, t * 4, .4, PI);
      } else if (effect === "twin" || effect === "bloom") {
        sparks(p.x, p.y, s * 1.2, t, p.color, 12);
      }
      c.restore();
    }
    // Each event directs a scene, independent of the model's costume.
    // Open weights send crystals to nearby pilots; a discount showers
    // coins. No gain here is added to a measured score.
    function token(x, y, r, turn, gem, color) {
      c.save();
      c.translate(x, y);
      c.scale(.24 + .76 * abs(cos(turn)), 1);
      c.strokeStyle = gem ? ice : "#fff4b2";
      c.fillStyle = gem ? color : "#f2a43c";
      c.lineWidth = 1.3;
      c.beginPath();
      if (gem) {
        c.moveTo(0, -r); c.lineTo(r * .72, 0);
        c.lineTo(0, r); c.lineTo(-r * .72, 0); c.closePath();
      } else c.arc(0, 0, r, 0, tau);
      c.fill();
      c.stroke();
      c.beginPath(); c.moveTo(0, -.57 * r); c.lineTo(0, .57 * r); c.stroke();
      c.restore();
    }
    function share(p, receiver, t, gem) {
      const f = t * t * (3 - 2 * t);
      const dx = receiver.x - p.x, dy = receiver.y - p.y;
      const h = min(45, 15 + abs(dx) * .22);
      c.save();
      c.globalAlpha *= min(1, pulse(t) * 4);
      for (let k = 3; k >= 0; k--) {
        const s = max(0, f - k * .055);
        const x = p.x + s * dx, y = p.y + s * dy - 4 * h * s * (1 - s);
        if (!k) token(x, y, 5.6, t * tau, gem, p.color);
        else star(x, y, 3.6 - .8 * k, gem ? ice : gold);
      }
      if (t > .71) {
        const u = (t - .71) / .29;
        ring(receiver.x, receiver.y, 6 + u * 12, gem ? p.color : gold, 1.4);
        receiver.y -= pulse(u) * 8;
      }
      c.restore();
    }
    function waveform(x, y, s, t, color, n) {
      c.strokeStyle = color;
      c.lineWidth = max(1, s * .055);
      c.beginPath();
      for (let i = 0; i < n; ++i) {
        const f = i / (n - 1);
        const dy = s * (.035 + .16 * sin(PI * f) * abs(sin(t * 23 + f * 9)));
        const px = x + (f - .5) * s * 1.2;
        c.moveTo(px, y - dy);
        c.lineTo(px, y + dy);
      }
      c.stroke();
    }
    // The desktop is a small illustration of a spoken command. The bars
    // are decorative; never draw an invented point into a score path.
    function guide(p, t, width, height) {
      const { x, y, size: s } = p;
      const edge = x < width * .5 ? 1 : -1;
      const w = s * 1.85, h = s * 1.32, dx = x + edge * (w * .5 + s * .86);
      const dy = max(32 + h / 2, min(height - 38 - h / 2, y - s * .5));
      p.panel = { x: dx - w / 2, y: dy - h / 2, w, h };
      glow(dx, dy, w, "#6be0ff", .51);
      c.save();
      c.translate(dx, dy);
      const appear = .6 + .4 * min(1, t * 5);
      c.scale(appear, appear);
      c.fillStyle = "#07182ef6";
      c.strokeStyle = "#95eeff";
      c.lineWidth = 1.2;
      c.beginPath();
      c.roundRect(-w * .5, -h * .5, w, h, 5);
      c.fill(); c.stroke();
      for (let i = 0; i < 3; i++) {
        c.fillStyle = ["#ff9ab2", gold, "#88ffdd"][i];
        c.fillRect(w * (i * .096 - .4), -h * .39, w * .052, w * .052);
      }
      const click = clamp((t - .44) * 3.9);
      if (click < 1) {
        c.save();
        c.globalAlpha *= 1 - click;
        waveform(0, h * .06, w * .65, t, "#90fbff", 11);
        c.restore();
      }
      for (let i = 0; i < 4; i++) {
        const rise = clamp((t - .44 - .041 * i) * 4.7);
        c.fillStyle = i === 3 ? gold : "#6bf8dd";
        c.fillRect(w * (-.38 + i * .203), h * .34, w * .12, -h * [.21, .45, .32, .58][i] * rise);
      }
      const hit = clamp((t - .42) * 4.4);
      const tx = w * .26, ty = -h * .3;
      ring(tx, ty, 2.2 + hit * w * .23, "#66ffd8", 1.3 * (1 - hit) + .1);
      if (hit && hit < 1) sparks(tx, ty, s * .82, hit, gold, 9);
      c.translate(tx + (x - dx - tx) * (1 - clamp(t / .44)) ** 2, ty + h * .6 * (1 - sin(PI * t)));
      c.rotate(-.39);
      c.fillStyle = ice; c.strokeStyle = "#26658d"; c.lineWidth = .9;
      c.beginPath();
      c.moveTo(0, 0); c.lineTo(-s * .18, s * .48); c.lineTo(0, s * .36); c.lineTo(s * .18, s * .48);
      c.closePath(); c.fill(); c.stroke();
      c.restore();
    }

    // Tiny echoes represent work being divided, not extra leaderboard rows.
    function swarm(p, t) {
      const { x, y, size: s, color } = p;
      const spread = pulse(t), d = .53 * s, tile = racers.get(p.row, d, "cast");
      p.pose = t > .76 ? "win" : "cast";
      for (let i = 0; i < 3; ++i) {
        const angle = tau * (i / 3 + .35 * t) - .7;
        const u = x + cos(angle) * s * spread * 1.19;
        const v = y + sin(angle) * s * spread * .96;
        c.strokeStyle = color; c.lineWidth = 1;
        c.beginPath(); c.moveTo(x, y); c.lineTo(u, v); c.stroke();
        const a = (t * 3 + i / 3) % 1;
        star(x + (u - x) * a, y + (v - y) * a, 2.8, gold);
        glow(u, v, d, color, .78);
        if (tile) c.drawImage(tile, u - d / 2, v - d / 2, d, d);
        else star(u, v, d * .46, ice);
      }
      if (t > .73) sparks(x, y, s * 1.5, (t - .73) / .27, gold, 13);
    }
    // A mid-flight instruction replaces the destination. Only the little
    // waypoint moves across the guide, never the rank or a rival's path.
    function steer(p, t, width) {
      const { x, y, size, color } = p;
      const dir = x < width / 2 ? 1 : -1;
      const s = size * .91;
      const bend = clamp((t - .28) / .36);
      const ease = bend * bend * (3 - 2 * bend);
      p.tilt = dir * (.25 - .63 * ease) * pulse(t);
      p.pose = t > .74 ? "win" : "cast";
      c.save();
      c.translate(x, y);
      c.scale(dir, 1);
      const tip = 1.32 * s;
      const end = (.51 - 1.5 * ease) * s;
      c.lineWidth = 1.6;
      c.strokeStyle = color;
      c.beginPath();
      c.moveTo(-.8 * s, .6 * s);
      c.quadraticCurveTo(.53 * s, .17 * s, tip, end);
      c.stroke();
      const r = 4 + pulse(bend) * 4;
      ring(tip, end, r, gold, 1.3);
      star(tip, end, r * .87, ice);
      if (t < .42) {
        const d = t / .42;
        star((d - .7) * s, -s + d * s, 4.3, gold);
      } else {
        const a = clamp((t - .42) * 2.28), b = 1 - a;
        const u = (1.06 * a * b + 1.32 * a * a) * s;
        const v = .34 * s * a * b + a * a * end;
        glow(u, v, 13, color, .89);
        star(u, v, 4.4, ice);
      }
      if (t > .82) sparks(tip, end, s * .76, (t - .82) / .18, gold, 10);
      c.restore();
    }
    function scan(p, t, search) {
      const { x, y, size: s, color } = p;
      const r = .82 * s, a = tau * t - PI;
      p.pose = t > .65 ? "win" : "cast";
      if (search) {
        // Sweep with a glass, focus on one result, then flash the match.
        const u = x + r * cos(a), v = y + r * sin(a) * .86;
        ring(x, y, r, color, 1.3, .86, 0, a - 2, a);
        c.strokeStyle = gold;
        c.lineWidth = 3;
        c.beginPath(); c.moveTo(u + r * .2, v + r * .2);
        c.lineTo(u + r * .41, v + r * .41); c.stroke();
        ring(u, v, .32 * r, ice, 1.9);
        star(u, v, 2.5 + 3 * pulse((t - .42) * 3), gold);
      } else {
        // A moving light plane scans the field of view between two lenses.
        const v = y + r * .83 * sin(a);
        for (let i = 0; i < 2; ++i) {
          ring(x, y, r, i ? ice : color, 2.1, .78, 0, i * PI - 1.2, i * PI + 1.2);
          const tip = x + (i ? 1 : -1) * r * .98;
          glow(tip, v, 11, color, .95);
          star(tip, v, 4, ice);
        }
        c.fillStyle = "#8affff";
        c.fillRect(x - r, v, 2 * r, 1.45);
        for (let i = -2; i <= 2; ++i) c.fillRect(x + r * .36 * i, v - 4, 1, 4);
      }
    }
    function recall(p, t) {
      const { x, y, size: s, color } = p;
      // Two notes bookmark the previous state, fold and return to the pilot.
      p.pose = t < .54 ? "react" : "win";
      for (let i = -1; i <= 1; i += 2) {
        const a = 4.2 * t, lift = pulse(t);
        const u = x + i * s * lift, v = y - s * .57 * sin(a + i * .59);
        c.save(); c.translate(u, v); c.rotate(i * .37 * sin(a));
        c.fillStyle = "#0a1938"; c.strokeStyle = color; c.lineWidth = 1.6;
        c.beginPath(); c.roundRect(-.27 * s, -.35 * s, .54 * s, .7 * s, 3); c.fill(); c.stroke();
        c.fillStyle = ice;
        for (let j = 0; j < 3; ++j) c.fillRect(-s * .18, (j - 1) * s * .14, s * (j === 2 ? .21 : .36), 1.2);
        star(s * .23, -s * .3, 3, gold);
        c.restore();
      }
    }
    function film(p, t) {
      const { x, y, size: s, color } = p;
      p.tilt = .32 * sin(t * tau);
      c.save(); c.translate(x, y); c.rotate(-.29);
      const tile = racers.get(p.row, s);
      for (const side of [-1, 1]) {
        const v = side * s * .69;
        c.fillStyle = color; c.fillRect(-s * 1.4, v, s * 2.8, 1.5);
        c.fillStyle = ice;
        for (let j = 0; j < 12; ++j) {
          const u = ((j / 12 + t * .47) % 1 - .5) * s * 2.7;
          c.fillRect(u, v + side * s * .13, s * .09, s * .07);
        }
        if (tile) {
          c.save(); c.globalAlpha *= .48;
          c.drawImage(tile, side * s - s * .32, s * (-.31 + .18 * sin(12*t + side)), s * .64, s * .64);
          c.restore();
        }
      }
      c.restore();
    }

    function spoken(kind) {
      return kind === "tempo" || kind === "fade" || kind === "pronounce";
    }
    function speech(p, kind, t) {
      const { x, y, size: s, color } = p;
      const u = pulse(t);
      if (kind === "tempo") {
        // A metronome swings faster as the bars bunch together.
        const beat = sin(tau * (t + 2.5 * t * t));
        p.tilt = beat * .24;
        p.y -= u * s * .26 * abs(beat);
        const r = s * .98, a = beat * .75 - PI / 2;
        ring(x, y, r, color, 1.6, 1, 0, -2.35, -.79);
        for (let i = 0; i < 5; i++) {
          const theta = -2.31 + i * .37;
          star(x + r * cos(theta), y + r * sin(theta), 1.7, ice);
        }
        star(x + r * cos(a), y + r * sin(a), 5, gold);
        waveform(x, y + s * .68, s * (1.38 - .78 * t), t * (1 + t), color, 11);
      } else if (kind === "fade") {
        // A crest travels along the feathers and dissolves into silence.
        p.tilt = .26 * sin(tau * t);
        c.save();
        for (let i = 0; i < 19; ++i) {
          const f = i / 18, amp = pulse(1.8 * t - .8 * f);
          const px = x + (f - .5) * s * 2.35, py = y + s * .65;
          const h = amp * s * (.09 + .19 * abs(sin(f * 9 + t * 14)));
          c.globalAlpha = amp;
          c.fillStyle = i % 3 ? color : ice;
          c.fillRect(px, py - h, max(1.5, .068 * s), h * 2);
          if (i % 3 === 0) star(px, py - h - amp * s * .35, 2.3 * amp, gold);
        }
        c.restore();
      } else {
        // The sample is a currency amount, never a score or a rank.
        p.pose = t < .48 ? "cast" : "win";
        p.tilt = .14 * sin(2 * tau * t);
        const label = "¥12";
        c.font = "bold " + Math.round(.47 * s) + "px monospace";
        c.textAlign = "center";
        c.textBaseline = "middle";
        for (let i = 0; i < label.length; ++i) {
          const a = clamp(t * 1.45 - i * .16);
          const px = x + s * .39 * (i - 1), py = y - s * (.54 + .38 * pulse(a));
          c.fillStyle = i ? ice : gold;
          if (a < .68) c.fillText(label[i], px, py);
          else star(px, py, (1 - a) * 13, color);
        }
        waveform(x, y + s * .66, s * (.5 + .54 * t), t, ice, 9);
      }
    }
    function feature(p, kind, t, width, height) {
      const s = p.size, f = pulse(t);
      const r = s * .87;
      p.margin = kind === "guide" ? .55 : ["motion", "swarm", "steer", "memory", "search"].includes(kind) ? 1.35 : .96;
      p.y += f * (max(42 + r, min(height - 41 - r, p.y - r * .55)) - p.y);
      p.x += f * (max(r, min(width - r, p.x)) - p.x);
      const { x, y, color } = p;
      c.save();
      c.globalAlpha = min(1, f * 4);
      c.lineJoin = "round";
      glow(x, y, s * 1.7, color, f * .58);
      if (kind === "swarm") swarm(p, t);
      else if (kind === "steer") steer(p, t, width);
      else if (kind === "memory") recall(p, t);
      else if (kind === "vision" || kind === "search") scan(p, t, kind === "search");
      else if (kind === "motion") film(p, t);
      else if (spoken(kind)) speech(p, kind, t);
      else if (kind === "guide") {
        p.tilt = (x < width / 2 ? .17 : -.17) * sin(tau * t);
        guide(p, t, width, height);
      } else if (kind === "reset") {
        const fill = clamp((t - .28) * 1.9);
        p.pose = t < .36 ? "react" : "win";
        p.y -= .22 * s * pulse(fill);
        ring(x, y, r, "#122c4f", 5);
        ring(x, y, r, "#94aacc", .8);
        for (let i = 0; i < 16; ++i) {
          const a = -PI / 2 + tau * i / 16;
          ring(x, y, r, i < fill * 16 ? "#78ffec" : "#4c658c", 3, 1, 0, a, a + .285);
          const radius = r * (2.2 - 1.22 * clamp(t / .38));
          if (t < .38) star(x + radius * cos(a + 5*t), y + radius * sin(a + 5*t), 2.2, gold);
        }
        const a = tau * fill - PI / 2;
        star(x + r * cos(a), y + r * sin(a), 5.4, ice);
        if (t > .77) sparks(x, y, s * 2, (t - .77) / .23, "#71ffe1", 22);
      } else if (kind === "voice") {
        for (const side of [-1, 1]) {
          const a = side > 0 ? 0 : PI;
          for (let i = 0; i < 3; ++i) {
            const v = (2 * t + i / 3) % 1;
            ring(x, y, r * (.68 + .8 * v), i === 1 ? ice : color, 2.4 - v * 2,
              1, 0, a - .58, a + .58);
          }
        }
        waveform(x, y + .87 * s, s, t, "#64ffdd", 13);
      } else if (kind === "portrait") {
        // A crop frame, quick cheek squeeze and change of expression.
        // The real sprite is redrawn at full resolution, never deformed.
        p.pose = t < .28 ? "cast" : t < .56 ? "react" : "win";
        p.tilt = .12 * sin(t * 5 * PI);
        const side = r * (.88 - .12 * pulse(t * 1.7));
        for (const u of [-1, 1]) for (const v of [-1, 1]) {
          c.strokeStyle = v > 0 ? "#84ffe3" : "#ffb9ff";
          c.lineWidth = 1.9;
          c.beginPath();
          c.moveTo(x + u * side * .53, y + v * side);
          c.lineTo(x + u * side, y + v * side);
          c.lineTo(x + u * side, y + v * side * .53);
          c.stroke();
        }
        for (const d of [-1, 1]) {
          const finger = x + d * s * (.6 - .23 * pulse((t - .17) * 2));
          glow(finger, y - s * .07, 9, "#ff90bd", .9);
          star(finger, y - s * .07, 3.2, "#ffd1e6");
        }
        if (t > .55) sparks(x, y, 1.65 * s, (t - .55) / .45, "#ffc0d9", 21);
      }
      c.restore();
    }
    // One impulse, two ways to fly. Keep the numeric charts stationary.
    // Scale the path by the available space, and finish exactly on the
    // measured point. The wake is analytic, so seeking needs no trail buffer.
    function surge(p, t, width, flip) {
      const { x, y, size: s, color } = p;
      const phase = clamp((t - .14) / .6);
      const turn = tau * phase * phase * (3 - 2 * phase);
      const air = pulse((t - .12) / .84), tuck = pulse(phase);
      const charge = pulse(t / .2), land = pulse((t - .9) * 10);
      const rise = min(s * 1.48, max(0, y - 35 - s * .69));
      const radius = max(0, min(s * .72, x - s * .67, width - x - s * .67));
      p.y += s * (.23 * charge + .09 * land) - rise * air;
      if (flip) {
        // Lean back, tuck for one forward somersault, open before landing.
        p.tilt += turn - .36 * charge + .18 * land;
        p.size *= 1 - .13 * tuck;
        p.x += radius * (.19 * air - .27 * charge);
      } else {
        // A corkscrew. Shrink on the far half of the coil and swing
        // toward the camera on the near side before catching the pack.
        p.x -= radius * sin(turn);
        p.y += s * .2 * (cos(turn) - 1);
        p.size *= 1 - .15 * sin(turn);
        p.tilt += .53 * sin(turn - .54) * air;
      }
      if (!phase || phase === 1) return;
      c.save();
      c.globalAlpha = .86 * tuck;
      const r = .83 * s;
      for (let i = 0; i < 2; ++i) {
        const a = turn + PI * i, tint = i ? ice : color;
        if (flip) {
          ring(p.x, p.y, r, tint, i ? 1.4 : 2.5, 1, 0, a - 2.35, a);
          star(p.x + r * cos(a), p.y + r * sin(a), i ? 3 : 4.4, tint);
        } else {
          c.strokeStyle = tint;
          c.lineWidth = i ? 1.3 : 2.3;
          c.beginPath();
          for (let j = 0; j <= 18; ++j) {
            const u = j / 18, angle = a - u * 4.8;
            const px = x - radius * sin(angle);
            const py = p.y + u * r * 1.88 + s * .19 * cos(angle);
            c.lineTo(px, py);
          }
          c.stroke();
          for (let j = 1; j <= 3; ++j) {
            const angle = a - j * 1.6;
            star(x - radius * sin(angle), p.y + j * r * .63 + s * .19 * cos(angle),
              3.1 - j * .55, i ? color : ice);
          }
        }
      }
      c.restore();
    }
    function scene(p, kind, t, gap) {
      const { x, y, color, size } = p;
      const f = pulse(t);
      c.save();
      c.globalAlpha = min(1, 4 * f);
      c.lineJoin = "round";
      if (kind === "launch") {
        // Two halves of a star gate open around the new pilot.
        const r = size * (.45 + .57 * f);
        for (const d of [-1, 1]) {
          const a = d * PI / 2 + t * 2;
          ring(x, y, r, color, 2.6, 1, 0, a, a + 2.64);
          ring(x, y, r * 1.14, ice, 1, 1, 0, a + .32, a + 2.52);
          star(x + r * cos(a), y + r * sin(a), 5.8, gold);
        }
        glow(x, y, size * 1.9, color, .83 * f);
        p.tilt = sin(tau * t) * .18;
      } else if (kind === "access") {
        // Platform availability: two doors part, revealing the pilot.
        const door = size * (.14 + .64 * clamp(t * 2.1));
        c.strokeStyle = color;
        c.lineWidth = 1.8;
        for (const side of [-1, 1]) {
          const dx = x + door * side;
          c.beginPath(); c.moveTo(x + side * door * .52, y - size * .72);
          c.lineTo(dx, y - size * .72); c.lineTo(dx, y + size * .65);
          c.lineTo(x + side * door * .52, y + size * .65);
          c.stroke();
          star(dx, y + size * (.65 - t * 1.37), 4, ice);
        }
      } else if (kind === "preview") {
        // Scan the silhouette before it solidifies.
        p.alpha *= .48 + .52 * clamp(t * 1.8);
        const v = y + (t - .5) * size * 1.6;
        glow(x, v, size, color, .84 * f);
        for (let i = 0; i < 4; i++) {
          c.fillStyle = i ? color : ice;
          c.fillRect(x - size * .69, v - i * 4, size * 1.38, i ? .7 : 1.6);
          c.globalAlpha *= .6;
        }
      } else if (kind === "boost" || kind === "rise") {
        // Staggered thrusters, keeping launch and ranking gains distinct.
        for (let i = 0; i < (kind === "boost" ? 3 : 2); i++) {
          const v = y + size * (1.23 + i * .29 - .82 * t);
          const r = size * (.34 - i * .05);
          c.strokeStyle = i === 0 ? ice : color;
          c.lineWidth = 2.8 - i * .8;
          c.beginPath(); c.moveTo(x - r, v + r * .5);
          c.lineTo(x, v); c.lineTo(x + r, v + r * .5); c.stroke();
        }
        p.y -= gap * .38 * pulse(t * 1.6);
      } else if (kind === "open" || kind === "price") {
        const gem = kind === "open";
        for (let i = -3; i <= 3; ++i) {
          const u = clamp(t * 1.38 - abs(i) * .085);
          if (!u || u === 1) continue;
          const a = i * .47;
          const r = size * (.5 + .8 * u);
          const v = gem ? -cos(a) * r : size * (.68 - 1.78 * pulse(u) + i * .035);
          token(x + sin(a) * r, y + v, (gem ? 6 : 4.7) * pulse(u), tau * u + i, gem, color);
        }
        p.tilt = (gem ? .22 : -.24) * sin(2 * tau * t);
      } else if (kind === "sunset") {
        // A warning is an hourglass, never the disappearance of the pilot.
        const s = size * .3;
        c.translate(x + size * .65, y - size * .38);
        c.rotate(PI * clamp(t * 1.9));
        c.strokeStyle = gold;
        c.lineWidth = 1.7;
        c.beginPath();
        c.moveTo(-s * .7, -s); c.lineTo(s * .7, -s);
        c.lineTo(-s * .7, s); c.lineTo(s * .7, s);
        c.closePath(); c.stroke();
        for (let i = 0; i < 3; i++) star(0, s * (1.34 * ((2 * t + i / 3) % 1) - .67), 1.75, ice);
        ring(0, 0, s * 1.5, gold, 1.1, 1, 0, 0, tau * t);
      } else if (kind === "report") {
        // A little folded bulletin opens like a book.
        c.translate(x + size * .55, y - size * .45);
        c.rotate(-.34 * f);
        for (const dir of [-1, 1]) {
          const s = .42 * size;
          c.save(); c.scale(dir * f, 1);
          c.fillStyle = ice; c.fillRect(0, -s * .63, s, 1.28 * s);
          c.fillStyle = "#457792";
          for (let i = 0; i < 3; ++i) c.fillRect(s * .15, s * (i * .28 - .37), (i === 2 ? .42 : .72) * s, 1.3);
          c.restore();
        }
        star(size * .43, -size * .26, 5.3, gold);
      } else if (kind === "lead" || kind === "record" || kind === "defend") {
        const r = size * (.5 + .56 * f);
        if (kind === "defend") {
          c.fillStyle = "#88ebff21"; c.strokeStyle = gold; c.lineWidth = 1.8;
          c.beginPath(); c.moveTo(x, y - r);
          for (const [dx, dy] of [[.8, -.62], [.7, .32], [0, 1], [-.7, .32], [-.8, -.62]]) {
            c.lineTo(x + r * dx, y + r * dy);
          }
          c.closePath(); c.fill(); c.stroke();
        } else {
          for (let i = 0; i < 9; ++i) {
            const a = PI * (1 + i / 8);
            star(x + cos(a) * r, y + sin(a) * r, i === 4 ? 8 : 3.5, i % 2 ? ice : gold);
          }
        }
      }
      c.restore();
    }
    // Small, independently timed gestures. The real x position is fixed.
    // Keep this quiet between announcements so a gesture cannot look
    // like an overtake. No per-character timers or extra DOM nodes.
    function idle(actors, time) {
      for (const p of actors) {
        if (p.dot || p.ghost) continue;
        const { seed, effect } = racers.suit(p.row);
        const phase = (time + (seed % 983) * .017) % (9.4 + seed % 5);
        if (phase >= 1.62) continue;
        const f = phase / 1.62, wave = pulse(f), beat = sin(tau * f);
        const { x, y, color, size: s } = p;
        c.save();
        c.globalAlpha = p.alpha * min(1, 4 * wave);
        p.pose = f > .2 && f < .8 ? "cast" : "";
        if (effect === "wave") {
          // The whale leans into a double paddle. Two wakes open behind her.
          p.tilt = -.33 * wave + .19 * sin(tau * 2 * f);
          for (let i = 0; i < 2; ++i) {
            const u = (2 * f + i * .5) % 1;
            ring(x - s * u * .65, y + .35 * s, s * (.3 + u), color, 1.3 - u,
              .24, -.18, .1, 3.3);
            star(x - s * (.55 + u), y - s * pulse(u) * .43, 1.8, ice);
          }
        } else if (effect === "blink" || effect === "ink" || effect === "bloom") {
          // A page folds over, the reader peeks up at the little glyph.
          p.pose = beat < 0 ? "react" : p.pose;
          p.tilt = -.18 * beat;
          const u = x + s * (.55 + .18 * beat), v = y - .32 * s;
          for (const side of [-1, 1]) {
            c.beginPath(); c.moveTo(u, v);
            c.lineTo(u + side * s * .31, v - s * (.16 + .1 * beat));
            c.lineTo(u + side * s * .31, v + s * .18);
            c.lineTo(u, v + s * .28);
            c.fillStyle = side === 1 ? color : ice; c.fill();
          }
          star(u, v - s * .35, 2 * wave, gold);
        } else if (effect === "dragon") {
          // Fold arms, pout and blow a little puff of dragon breath.
          p.pose = f < .62 ? "react" : "win";
          p.tilt = -.19 * beat;
          for (let i = 0; i < 3; ++i) {
            const q = clamp(1.7 * f - .21 * i);
            c.beginPath(); c.arc(x - s * (.48 + .54 * q), y - s * q * .58,
              s * .16 * pulse(q), 0, tau); c.fillStyle = ice; c.fill();
          }
        } else if (effect === "fan") {
          p.tilt = .14 * beat;
          const u = x + .37 * s, v = y + .12 * s;
          const a = -.92 + .41 * sin(3 * tau * f);
          for (let i = -3; i <= 3; i++) {
            const angle = a + i * wave * .31;
            c.strokeStyle = (i % 2) ? color : ice;
            c.lineWidth = 1.2; c.beginPath(); c.moveTo(u, v);
            c.lineTo(u + cos(angle) * .6 * s, v + sin(angle) * .6 * s); c.stroke();
          }
        } else if (effect === "waveHi") {
          p.pose = "win";
          p.tilt = .2 * sin(2 * tau * f);
          ring(x + s * .5, y - s * .36, s * .36, "#ff697f", 1.8, 1, beat, -1.7, .5);
          star(x + s * .77, y - s * .71, 3 * wave, gold);
        } else {
          p.tilt = beat * .18;
          const a = tau * f;
          if (effect === "moon" || effect === "ring") {
            ring(x, y, s * .81, color, 1.6, .62, -.34, a, a + PI * 1.25);
          } else if (effect === "bubble") {
            for (let i = 0; i < 3; ++i) {
              const v = (f + .32 * i) % 1;
              ring(x + s * (.48 + .15 * sin(v * tau)), y - s * v, 2 * pulse(v), color, .85);
            }
          }
          const n = effect === "twin" ? 2 : 1;
          for (let i = 0; i < n; ++i) {
            star(x + s * .81 * cos(a + i * PI), y + s * .62 * sin(a + i * PI),
              2.7 * wave, i ? gold : ice);
          }
        }
        c.restore();
      }
    }

    // A field has up to 50 pilots. Keep just three nearest squared
    // distances, avoiding an allocation and full sort for every pilot.
    const closest = Array(3), distances = new Float64Array(3);
    return function stage(actors, event, age, width, height, time) {
      if (!event || age < 0 || age > 1.6) {
        if (time > 1.2) idle(actors, time);
        return;
      }
      const { kind } = event;
      const p = actors.find(a => a.row === event.entry.row);
      if (!p) return;
      p.spotlight = true;
      const { effect } = racers.suit(p.row), t = age / 1.6, u = pulse(t);
      const other = actors.find(a => a.row === event.donor);
      if (other && kind === "pass" && !p.dot && !other.dot) {
        // A short run-up and two different jump heights leave both
        // silhouettes readable, even at the instant their x values cross.
        const open = clamp(t * 4.1) * clamp((1 - t) * 5);
        const space = min(width < 525 ? 27 : 36, height * .098);
        const center = min(height - 2.8 * space, max(3.6 * space, (p.y + other.y) / 2));
        p.y += open * (center - .22 * space - p.y);
        other.y += open * (center + .52 * space - other.y);
        p.x -= space * .87 * pulse(3.1 * t);
        other.x += space * .38 * pulse(3.1 * t);
      }
      const { x, y, color } = p;
      const zoom = Math.min(1, .5 - .5 * cos(PI * clamp(t / .32)), .5 - .5 * cos(PI * clamp((1 - t) / .26)));
      const size = p.size += (min(width < 525 ? 30 : 43, 2.25 * p.size) - p.size) * zoom;
      p.x = min(width - size / 2 - 3, max(size / 2 + 3, p.x));
      if (t > .13 && t < .84) {
        if (kind === "fall") p.pose = "react";
        else if (["defend", "lead", "record", "cheer"].includes(kind)) p.pose = "win";
        else if (!["retire", "shutdown"].includes(kind)) p.pose = "cast";
      }
      if (other) other.spotlight = true;
      const gap = min(34, height * .105, max(6, y - size - 33));
      const jump = 4 * t * (1 - t);
      c.save();
      c.lineCap = "round";
      if (event.product) {
        p.dot = false;
        feature(p, kind, t, width, height);
      } else if (kind === "shutdown") {
        // A named API stops answering. The actual historical point is
        // unchanged; the model will be visible again on the next sample.
        const decay = clamp((t - .3) / .64);
        p.alpha *= 1 - decay;
        p.size *= 1 - decay ** 2;
        p.y += gap * .34 * decay;
        c.globalAlpha = 1 - decay ** 2;
        glow(x, y, size * (1.75 - decay), ice, min(1, t * 4));
        star(x, y, size * pulse(t * 1.7), ice);
        ring(x, y, size * (.88 - decay * .75), color, 1.6);
        if (t > .3) sparks(x, y, size * 2.7, decay, color, 49);
      } else if (kind === "retire") {
        const f = clamp((t - .2) / .78);
        p.x += (width * 1.08 - x) * f ** 2;
        p.y -= gap * jump;
        p.tilt = .14 * sin(8 * PI * t);
        p.alpha *= 1 - f * f;
        c.globalAlpha = u;
        ring(x, y, size * .75, color, 2, .48, -.8);
        c.strokeStyle = ice;
        c.beginPath();
        for (let i = 0; i <= 30; ++i) {
          const a = tau * i / 30, r = size * (.57 + .1 * sin(i * 97 + t * 30));
          c.lineTo(p.x + r * cos(a), p.y + r * sin(a));
        }
        c.stroke();
        for (let i = 1; i < 10; i++) star(p.x - i * 7, p.y + 9 * sin(i + t * 8), 4 - i * .3, gold);
      } else if (kind === "fall") {
        p.y += min(gap, height - y - size) * jump * .7;
        p.tilt = -.21 * u;
        c.globalAlpha = u;
        for (let i = 0; i < 3; i++) {
          const dx = (i - 1) * size * .42;
          c.beginPath();
          c.moveTo(x + dx, y - size * .78);
          c.lineTo(x + dx, y + size * .2);
          c.lineWidth = 2;
          c.strokeStyle = "#ff8fac";
          c.stroke();
          star(x + dx, y - size * .73, 3, ice);
        }
      } else {
        const birth = kind === "debut" || kind === "relay" || kind === "launch";
        if (birth) {
          c.globalAlpha = u;
          ring(x, y, size * (.6 + t), color, 4 - 3 * t, .34, -.19);
          ring(x, y, size * (.43 + t), ice, 1, .36, -.19);
          glow(x, y, size * 1.7, color, .66);
          p.alpha *= min(1, 6 * t);
          p.size *= .18 + .82 * min(1, 3.4 * t);
          c.globalAlpha = 1;
        }
        const fast = p.stride !== undefined && ["pass", "rise", "boost", "relay"].includes(kind);
        if (fast) {
          const flip = kind === "rise" || (kind === "pass" && ["dragon", "wave", "bounce", "axe"].includes(effect));
          surge(p, t, width, flip);
        } else p.y -= gap * jump;
        if (!fast && effect === "blink") p.x += min(15, width - x - size) * pulse(t * 1.8);
        if (!fast && (effect === "bounce" || kind === "defend")) {
          p.y += gap * (jump - .85 * abs(sin(PI * t * (kind === "defend" ? 2 : 3))));
          p.tilt = .22 * sin(PI * 4 * t);
        }
        if (kind === "pass" && other) {
          other.spotlight = true;
          respond(other, p, clamp((t - .21) / .77), true);
        }
        if (other && kind !== "pass") {
          other.size *= 1 + .76 * pulse(t * 1.6);
          other.y += 9 * pulse(t * 1.6);
          if (t > .05 && t < .55) other.pose = "cast";
        }
        if (other) relay(other, p, t, kind === "pass");
        if (!["open", "price", "sunset", "report", "preview"].includes(kind)) aura(p, t, effect);
        scene(p, kind, t, gap);
        if (kind === "defend" || kind === "record") {
          for (let i = -1; i <= 1; i += 2) sparks(p.x + size * i, p.y - 9, size * 1.5, t, gold, 17);
        } else sparks(p.x, p.y, size * 1.7, t, color);
      }
      c.restore();
      // React in order of arrival. Only the nearest three neighbours move.
      distances.fill(Infinity);
      for (const a of actors) {
        if (a === p || a === other) continue;
        const d = (a.x - x) ** 2 + (a.y - y) ** 2;
        if (d >= distances[2]) continue;
        let i = 2;
        while (i && distances[i - 1] > d) {
          distances[i] = distances[i - 1]; closest[i] = closest[i - 1]; i--;
        }
        distances[i] = d;
        closest[i] = a;
      }
      for (let i = 0; i < 3 && distances[i] !== Infinity; ++i) {
        const a = closest[i], d = Math.sqrt(distances[i]);
        const arrive = (t - .1 - .27 * min(1, d / (width * .5))) / .59;
        if (arrive <= 0 || arrive >= 1) continue;
        if (event.product) {
          const response = pulse(arrive);
          a.tilt = .32 * (a.x < p.x ? 1 : -1) * response;
          a.y -= 8 * response;
          if (!a.dot && arrive > .23 && arrive < .87) a.pose = kind === "portrait" ? "win" : "react";
          if (!i && (kind === "voice" || spoken(kind))) {
            waveform(a.x, a.y - a.size, a.size, arrive, a.color, 7);
          }
          if (kind === "reset" && arrive > .26) star(a.x, a.y - a.size * .7, response * 4, "#81ffec");
        } else if (kind === "open" || kind === "price") {
          share(p, a, arrive, kind === "open");
        } else if (["retire", "shutdown", "defend", "record", "fall", "sunset"].includes(kind)) {
          reaction(a, p, arrive, 1 + i % 2);
        } else if (i || other) {
          reaction(a, p, arrive, i === 1 ? 2 : 0);
        } else {
          respond(a, p, arrive, !a.dot && ["cheer", "focus"].includes(kind));
        }
        a.x = min(width - a.size / 2, max(a.size / 2, a.x));
      }
    };
  };
})(globalThis);

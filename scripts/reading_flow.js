/* README illustration. The entire right side comes straight from the running
 * graph. No second implementation of its layout, labels, counts or colours. */
(() => {
  const matrix = document.querySelector("#trend-matrix");
  const light = document.querySelector(".trend-matrix-light");
  const mist = matrix.parentElement.querySelector(".graph-nebula");
  if (!mist?.width || !light?.width) throw new Error("Graph lighting not ready");
  const surface = document.createElement("canvas");
  const W = surface.width = 1280, H = surface.height = 660;
  const g = surface.getContext("2d", { alpha: false });
  const tau = Math.PI * 2, pi = Math.PI;
  const { sin, cos, pow, abs } = Math;
  const aspect = matrix.width / matrix.height;
  const w = Math.round(665 * aspect), x = W - w, ox = x + .5 * w;
  const oy = 13 + .51 * 665;
  const shade = ["#37f1e3", "#6498ff", "#bc8aff", "#fff2ab", "#ff9b66", "#89deff"];
  let seed = 3482;
  const random = () => (seed = seed * 16807 % 2147483647) / 2147483647;
  const bell = () => random() + random() + random() - 1.5;
  const discs = shade.map((colour) => {
    const sprite = document.createElement("canvas");
    sprite.width = sprite.height = 80;
    const ctx = sprite.getContext("2d");
    const ramp = ctx.createRadialGradient(40, 40, 0, 40, 40, 40);
    for (const [stop, alpha] of [[0, "ff"], [.09, "d9"], [.23, "77"], [.52, "23"], [1, "00"]]) {
      ramp.addColorStop(stop, colour + alpha);
    }
    ctx.fillStyle = ramp;
    ctx.fillRect(0, 0, 80, 80);
    return sprite;
  });
  function glow(colour, px, py, rx, ry, alpha) {
    g.globalAlpha = Math.min(1, alpha);
    g.drawImage(discs[colour], px - rx, py - ry, rx * 2, ry * 2);
  }
  function star(px, py, n, colour, power) {
    glow(colour, px, py, n * 6, n * 6, power * .55);
    glow(colour, px, py, n * 12, n * .69, power * .67);
    glow(colour, px, py, n * .64, n * 6, power * .5);
    g.globalAlpha = Math.min(1, power);
    g.fillStyle = "#f1fffe";
    g.beginPath();
    g.arc(px, py, n * .6, 0, tau);
    g.fill();
  }
  const stars = Array.from({ length: 1380 }, () => [
    random() * (ox + 80), random() * H, random(), Math.floor(random() * 6), tau * random()
  ]);
  const bands = [
    // Source height, spin, bend, size, tint. The channels wind toward a
    // single reading coordinate. Brighter paths carry individual streaks.
    [-159, .35, 1.34, 68, 2], [-75, 1.4, 1.83, 67, 1], [9, 2.7, 1.44, 55, 0],
    [48, 4.55, 1.63, 96, 5], [131, 5.7, 1.92, 74, 0], [185, 3.25, 1.48, 58, 4],
  ];
  const threads = Array.from({ length: 178 }, (_, i) => {
    const [y, a, span, r, tint] = bands[i % bands.length];
    return {
      y: y + bell() * 92, a: a + bell() * 1.36, span: span + bell() * .48,
      r: r * (.62 + random()), tint, dust: random(), lead: random(),
    };
  });
  const grains = Array.from({ length: 3800 }, (_, i) => ({
    line: threads[i % threads.length], phase: random(), z: random(), flutter: random() * tau,
    spread: bell() * (i % 7 ? 17 : 100), size: .54 + 2 * pow(random(), 5),
  }));
  // Match the page stacking order. Blend complete frames, so the slow
  // cloud and faster particle field both loop without a sudden jump.
  const first = [];
  const fade = g.createLinearGradient(x, 0, x + w * .087, 0);
  fade.addColorStop(0, "#070e19");
  fade.addColorStop(1, "#070e1900");
  function picture(phase, blend, remember) {
    g.globalCompositeOperation = "source-over";
    g.globalAlpha = 1;
    g.fillStyle = "#070e19";
    g.fillRect(0, 0, W, H);
    g.drawImage(mist, x, 13, w, 665);
    g.drawImage(matrix, x, 13, w, 665);
    g.globalCompositeOperation = "screen";
    g.drawImage(light, x, 13, w, 665);
    g.globalCompositeOperation = "source-over";
    if (remember) {
      const start = document.createElement("canvas");
      start.width = W;
      start.height = H;
      start.getContext("2d").drawImage(surface, 0, 0);
      first.push(start);
      return;
    }
    if (blend > 0) {
      g.globalAlpha = blend;
      g.drawImage(first.shift(), 0, 0);
    }
    g.globalAlpha = 1;
    g.fillStyle = fade;
    g.fillRect(x, 0, w * .10, H);
    for (const [edge, end] of [[13, 27], [H - 14, H - 44]]) {
      const veil = g.createLinearGradient(0, edge, 0, end);
      veil.addColorStop(0, "#070e19");
      veil.addColorStop(1, "#070e1900");
      g.fillStyle = veil;
      g.fillRect(x, edge === 13 ? 0 : end, w, 44);
    }
    g.globalCompositeOperation = "lighter";

    const t = phase * tau;
    const pulse = pow(.5 + .5 * cos(2 * t - .8), 6);
    for (const [px, py, r, colour, seed] of stars) {
      const size = 1 + r * r * r * 2.2;
      const brightness = (.48 + .35 * sin(seed + t)) * (px < x ? .7 : .25);
      glow(colour, px, py, size, size, brightness);
      if (r > .99) star(px, py, size, colour, brightness);
    }
    function elevation(l, u) {
      const roll = l.a + pi * u * l.span + sin(t - 2.2 * u + l.a) * .26;
      const spread = pow(1 - u, 1.12) * (1 + .13 * cos(4 * pi * u + l.a));
      return oy + spread * (l.y + l.r * sin(roll) * (1 + .68 * sin(pi * u)))
        + 36 * sin(t + 7 * u + l.a * .16) * sin(pi * u);
    }
    // A diffuse ribbon sits behind each group of fine trails. Its width and
    // depth narrow at different rates, keeping the silhouette irregular.
    for (let i = 0; i < 6; i++) {
      const l = threads[i];
      for (let n = 0; n < 48; n++) {
        const u = n / 49;
        glow(l.tint, ox * u, elevation(l, u), 167 - u * 58, 117 - u * 95, .024);
      }
    }
    for (const [i, line] of threads.entries()) {
      g.strokeStyle = shade[line.tint];
      g.lineWidth = i % 9 ? .65 : 1.12;
      g.globalAlpha = (.037 + line.dust * .148) * (.8 + .16 * cos(t + line.a));
      g.beginPath();
      for (let j = 0; j <= 100; j++) {
        const u = j / 100;
        g.lineTo(ox * u, elevation(line, u));
      }
      g.stroke();
    }
    // Depth, speed and luminance vary per speck. A small number of larger,
    // bright data packets leave long, curved meteor tails.
    for (const [index, p] of grains.entries()) {
      const u = (p.phase + phase * (p.z > .83 ? 2 : 1)) % 1;
      const py = elevation(p.line, u) + (p.spread + 8 * sin(t + p.flutter)) * (1 - u);
      const px = u * ox, z = p.size * (.62 + .72 * p.z);
      const opacity = Math.min(1, u * 14, (1 - u) * 8) * (.38 + .28 * cos(t + p.flutter) + .32 * p.z);
      glow(p.line.tint, px, py, z * (p.z > .86 ? 5 : 1.92), z * 1.62, opacity);
      if (p.size > 1.63) {
        g.globalAlpha = opacity * .8;
        g.fillStyle = shade[p.line.tint];
        g.fillRect(px, py, z * (index % 11 === 0 ? 3 : 1.13), .72 * z);
      }
    }
    for (let i = 0; i < 19; i++) {
      const l = threads[i * 7], u = (phase * (i % 4 ? 1 : 2) + l.lead) % 1;
      const alpha = Math.min(1, u * 12, (1 - u) * 10) * (.48 + l.dust);
      for (let j = 1; j <= 34; j++) {
        const k = u - j * .003;
        if (k < 0) break;
        glow(l.tint, k * ox, elevation(l, k), 9.5, 3.7 - j * .077, alpha * pow(1 - j / 34, 2) * .71);
      }
      star(u * ox, elevation(l, u), 1.8 + l.dust * 2.3, l.tint, alpha);
    }
    glow(0, ox - 74, oy, 188, 24, .35 + .15 * pulse);
    glow(4, ox, oy, 108 + 51 * pulse, 96 + 42 * pulse, .18 + .25 * pulse);
    star(ox, oy, 5.2 + 3 * pulse, 4, .79);
    glow(4, ox + 28, oy, 171 + 79 * pulse, 3.1, .65);
    // The captions describe the illustration. Matrix labels remain the actual
    // text, values and sparklines from the selected snapshot.
    g.globalCompositeOperation = "source-over";
    g.globalAlpha = 1;
    g.font = '600 19px "Noto Sans CJK SC", sans-serif';
    g.fillStyle = "#e2ecff";
    g.fillText("五类来源", 42, 598);
    g.fillText("提取证据", 234, 598);
    g.fillText("关联技术主题", 426, 598);
    for (const [i, left] of [140, 332].entries()) {
      g.fillStyle = i === 0 ? "#62ece0" : "#ffc87b";
      g.fillRect(left, 589, 72, 1);
      for (let j = 0; j < 6; j++) g.fillRect(left + 72 - j, 589 - j, 1, 1 + j * 2);
      star(left + 72 * ((phase * 2 + i * .5) % 1), 589, 3, i === 0 ? 0 : 3, .98);
    }
    g.font = '600 22px monospace';
    g.fillStyle = "#7efbef";
    g.fillText("AI STACK", 42, 71);
    g.font = '16px monospace';
    g.fillStyle = "#92abc8";
    g.fillText("/  SIGNAL TRACE", 171, 71);
    return surface.toDataURL("image/png").split(",")[1];
  }
  window.renderReadingFlow = picture;
})();

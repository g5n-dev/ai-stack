/* Four 3×3 rosters and two on-demand action sheets. The annual entry starts no image
   requests until the first dated lineup is known. A missing sheet never
   prevents a score, event or hit target from being drawn. */
(function (root) {
  "use strict";
  const pilots = [
    ["DeepSeek", "#57abff", "鲸跃", "wave", "鲸鱼娘"], ["GLM", "#9cd9ff", "狐影", "blink", "黑狐"],
    ["Gemini", "#b5a0ff", "双星", "twin", "星猫"], ["Claude", "#ffad7d", "飞页", "bloom", "书姬"],
    ["Qwen", "#88a8ff", "展扇", "fan", "千问"], ["Kimi", "#e3d8ff", "月轮", "moon", "月影"],
    ["ERNIE", "#80bfff", "墨迹", "ink", "文心一言"], ["GPT", "#e4daff", "龙息", "dragon", "银白龙"],
    ["Grok", "#ffda76", "斧光", "axe", "金发魔女"], ["Muse", "#f593d0", "和弦", "music"],
    ["MiMo", "#ffc394", "月兔三跳", "bounce"], ["FLUX", "#ffa171", "林间火花", "bloom"],
    ["Llama", "#92d6ff", "雪团", "bubble"], ["MiniMax", "#ff768a", "泡泡阵", "bubble"],
    ["Seed", "#ffa198", "击掌", "waveHi", "豆包"], ["Gemma", "#75f1dd", "晶簇", "twin"],
    ["Mistral", "#ff9358", "热风", "dragon"], ["Hunyuan", "#60f2d6", "玉环", "ring"],
    ["Seedance", "#ff847a", "飞花", "bloom"], ["Kling", "#ff7488", "风切", "blink"],
    ["Wan", "#56dfff", "潮汐", "wave"], ["Sora", "#a8cdff", "云翼", "fan"],
    ["Veo", "#ed8aff", "镜头闪光", "twin"], ["Whisper", "#d6baff", "余音", "music"],
    ["TTS", "#ff85ce", "高音", "music"], ["OmniASR", "#ffcf68", "声波", "ring"],
    ["Recraft", "#aff197", "泼彩", "wave"], ["Step", "#ffd169", "登峰", "bounce"],
    ["Nemotron", "#b7ff64", "闪击", "blink"], ["Nova", "#70acff", "星航", "moon"],
    ["Phi", "#be98ff", "蝶翼", "fan"], ["Granite", "#ffa1c3", "星笔", "blink"],
    ["Command", "#58e9e5", "蓄力", "ring"], ["Phoenix", "#ffb967", "焰羽", "dragon"],
    ["LongCat", "#fb8cf1", "猫步", "bounce"], ["OLMo", "#b8e989", "绿野", "bloom"],
  ];
  const index = new Map(pilots.map(([family], i) => [family, i]));
  // A stable guest from the same discipline for unclassified families.
  // Never infer a vendor, version or transition from a costume.
  function slotFor(row, task, seed) {
    if (index.has(row.family)) return index.get(row.family);
    if (row.family) {
      // An automatically registered family keeps the same guest across
      // versions and disciplines. Its individual models still tint the trail.
      let familySeed = 0;
      for (const ch of row.family) familySeed = (Math.imul(familySeed, 31) + ch.codePointAt(0)) >>> 0;
      return 27 + familySeed % 9;
    }
    if (task.startsWith("tts-")) return (seed % 4) ? 27 + seed % 9 : 24;
    if (task.startsWith("asr-")) return (seed % 4) ? 27 + seed % 9 : 25;
    if (task.startsWith("image")) return (seed % 4) ? 27 + seed % 9 : 26;
    return 27 + seed % 9;
  }

  root.AIStackRacers = (urls, task, refresh) => {
    const sheets = new Map(), cache = new WeakMap(), tiles = new Map();
    function suit(row) {
      if (!cache.has(row)) {
        let seed = 0;
        for (const ch of row.id) seed = (Math.imul(seed, 31) + ch.codePointAt(0)) >>> 0;
        const slot = slotFor(row, task, seed);
        const [, base, ability, effect, role = ""] = pilots[slot];
        const color = base.replace(/[a-f\d]{2}/gi, (part, i) => {
          const n = parseInt(part, 16) + ((seed >>> (i * 3)) % 61 - 30);
          return Math.max(50, Math.min(255, n)).toString(16);
        });
        cache.set(row, { color, slot, ability, effect, seed, role });
      }
      return cache.get(row);
    }
    function get(row, size, pose) {
      const { slot } = suit(row);
      // The ten featured pilots share a reaction sheet and a skill
      // sheet. A running sprite stays visible during download or failure.
      const custom = (slot < 9 || slot === 14) && pose;
      const sheet = custom ? pose === "react" ? 4 : 5 : Math.floor(slot / 9);
      const cellIndex = custom ? slot === 14 ? 9 : pose === "win" && slot === 7 ? 10 : slot : slot % 9;
      const small = size <= 64;
      const key = (sheet * 12 + cellIndex) * 2 + Number(small);
      if (tiles.has(key)) return tiles.get(key);
      const spec = urls[sheet];
      if (!spec) return custom ? get(row, size) : null;
      // Portraits may already have requested the original. Never fetch
      // a second copy of the same atlas for a smaller tile in that case.
      const base = sheet * 2;
      const compact = small && !sheets.has(base);
      const id = compact ? base + 1 : base;
      let image = sheets.get(id);
      if (!image) {
        image = new Image();
        image.decoding = "async";
        image.onload = refresh;
        if (compact) image.onerror = () => {
          image.onerror = null;
          image.src = spec.full;
        };
        image.src = compact ? spec.small : spec.full;
        sheets.set(id, image);
      }
      if (!image.naturalWidth || !image.complete) {
        // The reduced tile stays visible while a close-up is decoding.
        return tiles.get(key | 1) || (custom ? get(row, size) : null);
      }
      const tile = document.createElement("canvas");
      const cols = sheet === 5 ? 11 : sheet === 4 ? 5 : 3;
      const cell = image.naturalWidth / cols;
      tile.width = tile.height = small ? 64 : cell;
      const c = tile.getContext("2d");
      c.imageSmoothingQuality = "high";
      const x = cellIndex % cols, y = Math.floor(cellIndex / cols);
      c.drawImage(image, cell * x, cell * y, cell, cell, 0, 0, tile.width, tile.height);
      tiles.set(key, tile);
      return tile;
    }
    return {
      get, suit, color: row => suit(row).color,
      destroy() { sheets.forEach(image => { image.onload = image.onerror = null; }); },
    };
  };
})(globalThis);

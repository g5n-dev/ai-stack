/* Six 3×3 rosters and two on-demand action sheets. The annual entry starts no image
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
    ["IndexTTS", "#ff85ce", "变速节拍", "music", "节拍歌手"], ["OmniASR", "#ffcf68", "声波", "ring"],
    ["Recraft", "#aff197", "泼彩", "wave"], ["Step", "#ffd169", "登峰", "bounce"],
    ["Nemotron", "#b7ff64", "闪击", "blink"], ["Nova", "#70acff", "星航", "moon"],
    ["Phi", "#be98ff", "蝶翼", "fan"], ["Granite", "#ffa1c3", "星笔", "blink"],
    ["Command", "#58e9e5", "蓄力", "ring"], ["OmniVoice", "#ffb967", "声羽", "dragon", "金羽凤凰"],
    ["LongCat", "#fb8cf1", "猫步", "bounce"], ["OLMo", "#b8e989", "绿野", "bloom"],
    ["QwQ", "#b894ff", "拨珠", "abacus"], ["Ling", "#92ef89", "叶舞", "bloom"],
    ["Ring", "#fe587d", "金环", "ring"], ["Ming", "#ffbd56", "莺歌", "music"],
    ["InternLM", "#88caf7", "落笔", "ink", "书生浦语"], ["InternVL", "#99eaff", "观星", "lens"],
    ["MiniCPM", "#ff9f59", "点火", "rocket"], ["Yi", "#ff97ae", "梅影", "bloom", "零一万物"],
    ["CogVLM", "#ff77ad", "齿轮", "gear"], ["MOSS", "#82e396", "萌芽", "bloom"],
    ["Seedream", "#fba7ff", "绘梦", "ink"], ["SeedEdit", "#999fff", "裁光", "cross"],
    ["PixVerse", "#df89ff", "折射", "prism"], ["SkyReels", "#71ceff", "卷云", "ring"],
    ["Hailuo", "#ff7769", "螺音", "bubble", "海螺"], ["RWKV", "#5df3ad", "回响", "wave"],
    ["OpenAI o", "#e1dfff", "星轨", "twin"], ["Stable Diffusion", "#cb83ff", "幻彩", "prism"],
  ];
  const index = new Map(pilots.map(([family], i) => [family, i]));
  // Keep the headphone and phoenix costumes distinct in speech synthesis.
  // Unclassified voices share the already decoded guest sheet.
  const voiceGuests = [27, 28, 29, 30, 31, 32, 34, 35];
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
    if (task.startsWith("tts-")) return voiceGuests[seed % voiceGuests.length];
    if (task.startsWith("asr-")) return (seed % 4) ? 27 + seed % 9 : 25;
    if (task.startsWith("image")) return (seed % 4) ? 27 + seed % 9 : 26;
    return 27 + seed % 9;
  }

  root.AIStackRacers = (urls, task, refresh) => {
    const sheets = new Map(), failed = new Set(), cache = new WeakMap(), tiles = new Map();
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
      // Sheets 5 and 6 contain expressions; later rosters skip the pair.
      const sheet = custom ? pose === "react" ? 4 : 5 : Math.floor(slot / 9) + (slot >= 36 ? 2 : 0);
      const cellIndex = custom ? slot === 14 ? 9 : pose === "win" && slot === 7 ? 10 : slot : slot % 9;
      const small = size <= 64;
      const key = (sheet * 12 + cellIndex) * 2 + Number(small);
      if (tiles.has(key)) return tiles.get(key);
      const spec = urls[sheet];
      if (!spec) return custom ? get(row, size) : null;
      // Portraits may already have requested the original. Never fetch
      // a second copy of the same atlas for a smaller tile in that case.
      const base = sheet * 2;
      // At most one request per size, even if the compact image fails
      // and a portrait requests the full sheet during fallback.
      let id = small && !sheets.has(base) ? base + 1 : base;
      if (failed.has(id)) id ^= 1;
      let image = sheets.get(id);
      if (!image) {
        image = new Image();
        image.decoding = "async";
        image.onload = refresh;
        image.onerror = () => { failed.add(id); refresh(); };
        image.src = id === base ? spec.full : spec.small;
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

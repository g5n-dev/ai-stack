/* Shared by the current board and the lazy historical viewer. Keep the
   public family identity separate from variants, costumes and scores. */
(function (root) {
  "use strict";
  const families = ["GLM", "Gemini", "Claude", "GPT", "Qwen", "DeepSeek", "Kimi",
    "Grok", "MiniMax", "Llama", "Gemma", "Mistral", "MiMo", "Whisper", "Veo",
    "Kling", "Seedance", "Seedream", "MOSS", "Wan", "Muse", "FLUX", "Hunyuan", "Sora", "ERNIE", "Seed", "Step", "Nemotron",
    "Nova", "Phi", "Granite", "Command", "LongCat", "Recraft", "OmniASR", "OLMo",
    "Stable Diffusion", "Voxtral", "Kokoro", "IndexTTS", "OmniVoice", "Marlin"];
  const names = new Map(families.map(s => [s.toLowerCase(), s]));
  const pattern = new RegExp("^(" + families.join("|") + ")(?=$|[^a-z]|asr|vl)", "i");
  const registered = new Map();
  function register(labels) {
    for (const label of labels) {
      const key = label.toLowerCase();
      if (names.has(key) || registered.has(key)) continue;
      registered.set(key, label);
      families.push(label);
    }
  }
  // A conservative fallback for new benchmark names. Only a short name or
  // an explicit numbered series can become the title of a public comment.
  function candidate(name) {
    const short = name.normalize("NFKC").trim().replace(/^[\w.-]+\//, "");
    if (short.length > 100 || /[^a-zA-Z0-9\u3400-\u9fff ()._-]/u.test(short)) return "";
    const match = /^([a-zA-Z]{3,24}|[\u3400-\u9fff]{2,12})(?:[-_ ]?[vV]?\d{1,4}(?=[- ._()]|$)|$)/u.exec(short);
    if (!match || /^(?:model|chat|test|unknown|beta|preview|baseline|untitled|other|open|example)$/i.test(match[1])) return "";
    return match[1];
  }
  function familyOf(name) {
    const short = name.normalize("NFKC").replace(/^[\w.-]+\//, "").trim();
    const tagged = short.replace(/^chat(gpt|glm)/i, "$1").replace(/^Dreamina[ -]/i, "")
      .replace(/^(?:Dola|Doubao|豆包)[ -]Seed/i, "Seed")
      .replace(/^(?:Doubao|豆包)(?=$|[^a-z])/i, "Seed").replace(/^文心一言/, "ERNIE")
      .replace(/^HY(?=\d)/i, "Hunyuan").replace(/^(NVIDIA|amazon|distil)[ -]/i, "")
      .replace(/^stable[-_]diffusion/i, "Stable Diffusion");
    return names.get(pattern.exec(tagged)?.[1].toLowerCase()) ||
      (registered.size && registered.get(candidate(short).toLowerCase())) || "";
  }
  const api = { families, familyOf, candidate, register };
  if (typeof AI_STACK_BROWSER === "undefined" && typeof module === "object" && module.exports) {
    module.exports = api;
  } else root.AIStackFamily = api;
})(globalThis);

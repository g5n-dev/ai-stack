// Compile announcements once, alongside the real dated score snapshots.
// Neither the ordinary leaderboard nor playback crawls third-party sites.
import { readFileSync, readdirSync } from "node:fs";
import family from "../blog/static/js/model-family.js";

const folder = new URL("../data/model-events/", import.meta.url);
const day = /^\d{4}-\d\d-\d\d$/;
const speechKinds = new Set(["tempo", "fade", "pronounce"]);
const productKinds = new Set([...speechKinds, "reset", "guide", "voice", "portrait",
  "search", "swarm", "steer", "vision", "memory", "motion"]);
const videoBoards = new Set(["video", "i2v", "video-edit"]);
const textBoards = new Set(["arena", "arena-zh", "swe", "webdev"]);
function relevant(item, board) {
  if (speechKinds.has(item.kind)) return board === "tts-zh" || board === "tts-en";
  if (item.kind === "motion") return videoBoards.has(board);
  if (item.product === "MiniCPM") return board === "vision" || board === "mmmu";
  if (item.product === "Seedream") return board === "image" || board === "image-edit";
  return textBoards.has(board);
}
const kinds = new Set([...productKinds, "launch", "access", "preview", "boost", "open", "price", "sunset",
  "retire", "shutdown", "transfer"]);
const plain = (s, max) => typeof s === "string" && s.length && s.length <= max &&
  s === s.trim() && !/[\x00-\x1f\x7f<>]/u.test(s);
const validDate = s => day.test(s) && Number.isFinite(Date.parse(s)) &&
  new Date(s).toISOString().slice(0, 10) === s;

// Match the complete model identifier and then a serving option. In particular,
// 5, 5.1 and 5.10 must not collide; a base name cannot swallow a Flash,
// Pro or Lite branch. Only serving configurations may follow an exact name.
function key(s) {
  return s.normalize("NFKC").toLowerCase().replace(/^[\w.-]+\//, "")
    // Claude uses e.g. "4-6" in API IDs and "4.6" in display names.
    // Preserve this separator, but ignore the dot in "FLUX.2".
    .replace(/^(claude-[a-z-]*)(\d{1,2})-(\d{1,2})\b/, "$1$2.$3")
    .replace(/(?<!\d)\.|\.(?!\d)|[\s\-_‐‑,()[\]]+/g, "");
}
const options = /^(?:high|xhigh|medium|low|max|thinking|nothinking|nonthinking|32k|16k|minimal|codexharness|highfidelity|720p|1080p|2k|nanobanana(?:pro|2lite|2)?|websearch|20\d{6})*$/;
function signature(label) {
  const s = key(label);
  if (!s) throw Error("Missing model name");
  return s;
}

// Registry entries use their display name by default. "match" is needed
// only for published aliases, named snapshots or a multi-model release.
export function validateEvents({ sources, events }, year) {
  const seen = new Set();
  for (const url of Object.values(sources)) {
    const link = new URL(url);
    if (link.protocol !== "https:" || link.username || link.password ||
        !plain(url, 420)) throw Error("Expected an HTTPS source");
  }
  return events.map(({ date, kind, model, note, source, proof, match = [model], to, family: product }) => {
    const id = JSON.stringify([date, kind, model]);
    if (!validDate(date) || (year && date.slice(0, 4) !== year) || seen.has(id) ||
        (productKinds.has(kind) ? !plain(product, 37) : product !== undefined) ||
        !kinds.has(kind) || !Object.hasOwn(sources, source) ||
        (proof !== undefined && (!plain(proof, 520) || [...proof].length > 260)) || !plain(model, 85) || !plain(note, 160) || !Array.isArray(match) ||
        !match.length || !match.every(name => plain(name, 90)) ||
        (kind === "transfer" ? !plain(to, 85) : to !== undefined)) {
      throw Error("Incomplete or duplicate model event " + id);
    }
    seen.add(id);
    return { date, kind, model, note, proof, url: sources[source], labels: match.map(signature), product,
      to: to && signature(to) };
  });
}

export function eventLibrary() {
  const curated = readdirSync(folder).filter(file => /^\d{4}\.json$/.test(file)).sort().flatMap(file =>
    validateEvents(JSON.parse(readFileSync(new URL(file, folder), "utf8")), file.slice(0, 4)));
  const feed = JSON.parse(readFileSync(new URL("feed.json", folder), "utf8"));
  if (feed.schema !== 1) throw Error("Unknown model feed");
  return curated.concat(validateEvents(feed).map(e => ({ ...e, automatic: true })));
}

const outlets = new Map();
for (const [name, hosts] of Object.entries({
  Google: "ai.google.dev aistudio.google.com gemini.google deepmind.google gemma.ai",
  OpenAI: "openai.com developers.openai.com help.openai.com",
  Anthropic: "platform.claude.com code.claude.com",
  "SpaceXSI · xAI": "spacexsi.com docs.grok.com",
  "Black Forest Labs": "bfl.ai docs.bfl.ml", LTX: "docs.ltx.io",
  "阿里云": "help.aliyun.com", "字节跳动": "seed.bytedance.com", "智谱": "docs.bigmodel.cn docs.z.ai",
  "百度": "ernie.baidu.com", "阶跃星辰": "platform.stepfun.com", "月之暗面": "www.kimi.com",
  "小米": "mimo.mi.com", "美团": "longcat.chat", "快手": "kling.ai",
  DeepSeek: "api-docs.deepseek.com", MiniMax: "www.minimax.cn platform.minimax.cn",
  Mistral: "docs.mistral.ai mistral.ai", Meta: "ai.meta.com", Recraft: "www.recraft.ai",
  ElevenLabs: "elevenlabs.io", Deepgram: "developers.deepgram.com",
})) {
  for (const host of hosts.split(" ")) outlets.set(host, name);
}

export function publisher(url) {
  const link = new URL(url);
  if (link.protocol !== "https:" || link.username || link.password || link.port) return "";
  if (link.hostname !== "github.com") return outlets.get(link.hostname) || "";
  const repos = /^(?:QwenLM\/(?:Qwen3\.5|Qwen4|Qwen3-TTS|Qwen3-ASR|Qwen-Image)|OpenMOSS\/MOSS-TTS|OpenBMB\/MiniCPM-V|index-tts\/index-tts|SkyworkAI\/SkyReels-V3|Tencent-Hunyuan\/(?:Hy3-preview|HunyuanImage-3\.0)|k2-fsa\/OmniVoice)$/;
  const [, owner, repo] = link.pathname.split("/");
  return repos.test(owner + "/" + repo) ? owner : "";
}

// An event has its own publisher, independent of leaderboard participation,
// coverage on this site or whether an older product has changed name.
export function announcements(library) {
  const notices = new Map();
  for (const { date, kind, model, note, url, proof, labels } of library) {
    const vendor = publisher(url);
    if (!vendor) throw Error("Unapproved announcement publisher");
    const id = [date, kind, key(model)].join("/");
    const previous = notices.get(id);
    if (previous && (previous.proof || !proof)) continue;
    notices.set(id, { date, kind, model, note, url, vendor, proof, labels });
  }
  return [...notices.values()].sort((a, b) => b.date.localeCompare(a.date) || a.model.localeCompare(b.model, "en"));
}

// A dated local article can be discovered without inventing a launch.
// Require an explicit numbered model at the beginning of the headline.
// Keep at most one local reading per model per day and never extract
// claims from replies, article bodies, tags or a vendor name by itself.
export function coverage(records) {
  const news = [];
  for (const { date, title, url } of records) {
    if (!/^\/posts\/[^\\/?#]+\/$/.test(url) || !validDate(date) || !plain(title, 200)) continue;
    const name = title.normalize("NFKC").replace(/^\[AINews\]\s*/i, "")
      .replace(/^(Introducing|Announcing|Releasing)\s+/i, "")
      .split(/\s+(?:—|–|-|is now|is generally|system card)\s*|[:：]/i, 1)[0].trim();
    if (!/\d/.test(name) || name.length > 50 || !family.familyOf(name)) continue;
    news.push({ date, kind: "report", model: name, note: title, url, labels: [key(name)] });
  }
  // Prefer the shorter canonical link when a headline is syndicated.
  return news.sort((a, b) => a.url.length - b.url.length || (a.url < b.url ? -1 : a.url > b.url ? 1 : 0));
}

export function compileEvents(record, library, board = "") {
  const years = new Set(record.frames.map(([d]) => d.slice(0, 4)));
  const names = record.names.map(key);
  const matches = labels => {
    const ids = [];
    for (const label of labels) {
      for (let i = 0; i < names.length; ++i) {
        const name = names[i];
        if (name.startsWith(label) && options.test(name.slice(label.length))) ids.push(i);
      }
    }
    return ids;
  };
  const result = [], covered = new Set(), reports = new Set();
  const products = new Set(record.names.map(family.familyOf));
  for (const item of library) {
    if (!years.has(item.date.slice(0, 4))) continue;
    // A consumer feature affects a product, not a particular benchmark row.
    // Carry only the family name in the wire format, never a guessed model.
    if (item.product && (!products.has(item.product) || !relevant(item, board))) continue;
    const ids = item.product || [...new Set(matches(item.labels))];
    if (!ids.length) continue;
    if (item.kind !== "report") {
      const group = ["preview", "open", "launch", "access"].includes(item.kind) ? "release" : item.kind;
      const slots = item.product ? [item.model] : [key(item.model), ...ids];
      const claims = slots.map(id => item.date + ":" + group + ":" + id);
      // Reviewed aliases and scope take precedence over a matching notice.
      if (item.automatic && claims.some(k => covered.has(k))) continue;
      for (const claim of claims) covered.add(claim);
    }
    if (item.kind === "report") {
      const key = item.date + ":" + ids.join(",");
      if (reports.has(key)) continue;
      reports.add(key);
    }
    const { date, kind, model, note, url } = item;
    const row = [date, kind, model, note, url, ids];
    if (item.to) row.push(matches([item.to]));
    result.push(row);
  }
  return result.sort((a, b) => a[0].localeCompare(b[0]));
}

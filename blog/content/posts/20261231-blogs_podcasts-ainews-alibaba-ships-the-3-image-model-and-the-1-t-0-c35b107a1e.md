---
title: "[AINews] Alibaba ships the #3 Image model (and the #1 TTS model): Qwen Image 3.5 and Qwen Audio 4... but no longer open"
date: 2026-12-31T18:50:50+08:00
draft: false
entry_kind: "auto"
tags: ["Qwen", "大语言模型", "博客与播客", "来源快报"]
categories: ["平台与应用", "模型与学习"]
source: "blogs_podcasts"
content_mode: "source_brief"
publication_tier: "C"
source_capture_mode: "excerpt"
source_snapshot_sha256: "sha256:5170632722dcff1e1d88765ec1844f7ca6d451e583c9fc187eb42cb63eab4066"
source_payload_sha256: "sha256:07b82b3682d084f395e7c488390f034aa46dcdf95c7d8dbb1a75aeb3554af918"
observation_id: obs_c35b107a1ee42b691858fafdf0134ac3d3b357a932de08eacd79f72df1150bf6
event_id: evt_d89daf6ebb84868658515d2e36d7f427a9a87d2b885fd62f9428e53337ee4d76
revision_id: rev_4843d4d1bb3e157ad6657625916769ea9339b53b5e086d2bbd1abb52251f0fde
source_published_at: 2026-12-31T06:33:49Z
first_seen_at: 2026-12-31T10:49:57.622516Z
timestamp_confidence: feed
lineage_relation: original
extractor_version: "source-contract-v1"
discovery_method: "rss_excerpt"
source_completeness: "partial"
source_is_truncated: true
source_truncation_reason: "crawler_feed_content_limit"
source_support: 1.0
source_title_chars_original: 119
description: "当前保存的是 RSS 或来源节选，不代表原文全文。请以原始来源为准。"
external_url: https://latent.space/p/ainews-alibaba-ships-the-3-image-model-and-the-1-tts-model-qwen-image-3-5-and-qwen-audio-4-but-no-lo
reading_hint: {"digest": "ece2e015cceff719920eccaefab42e1c521f372d5b7a213825391d15172a58b2", "spans": [[578, 113]]}
parent_observation_id: null
last_seen_at: 2026-12-31T10:49:57.622516Z
---

## 基本信息

- **来源**: blogs_podcasts
- **原始来源**: [https://latent.space/p/ainews-alibaba-ships-the-3-image-model-and-the-1-tts-model-qwen-image-3-5-and-qwen-audio-4-but-no-lo](https://latent.space/p/ainews-alibaba-ships-the-3-image-model-and-the-1-tts-model-qwen-image-3-5-and-qwen-audio-4-but-no-lo)
- **发布域名**: latent.space

## 来源摘要/节选

> Longtime readers will know that we have been big Qwen fans in this house for being one of the top Chinese AI tigers. They have just released one of the best image models in the world… and the best TTS model period. After the personnel moves of the past year, the future was less certain, but the team continues to show that they can consistently ship at the frontier… just not releasing open weights by default. There’s nothing released on training detail, so just know that there is
>
> Images (tweet, blog, AA ranks #3 imagen model after OAI and MAI)
>
> View post on X ↗
>
> Audio (tweet, which AA ranks the #1 TTS model in the world, above Mistral Voxtral, Fish Audio, and ElevenLabs v4!!)
>
> View post on X ↗
>
> AI Twitter Recap
>
> Anthropic Enterprise and Privacy Backlash: Fingerprinting, ZDR Rollback and Research Refusals
>
> Additional device fingerprinting found in Claude Desktop: Following Anthropic's removal of Umber Finch, developers inspected recent macOS builds (20.3155.2 and 20.10192.1) and documented two additional fingerprinting systems—third-party fraud vendor Sift and an apparently in-house collector codenamed Glistening Summit (@gocacheme, @WildVariable01, @kimmonismus).
>
> Technical findings: Sift reportedly transmits 77–78 parameters—including persistent audio and GPU fingerprints, CPU thread count, device memory, screen resolution, and session IDs—to s-cdn.anthropic.com via a 1×1 GIF request prior to prompt submission; Anthropic's site lists Sift for all products except Claude for Government (@WildVariable01, @kimmonismus). Glistening Summit shares Umber Finch's device_check_token endpoint, reads 23 browser/device attributes, supports WebGL and Canvas fingerprinting, and embeds part of its collection logic in an encrypted WebAssembly module (@gocacheme, @WildVariable01).
>
> Sandbox HTTPS inspection: Separately, @lahmish warned that Claude Chat's code sandbox decrypts outbound HTTPS traffic through an Anthropic proxy that cannot be disabled even on Enterprise plans, exposing credentials such as AWS tokens in plaintext.
>
> Zero-Data-Retention (ZDR) revoked for Claude Opus 5.6: Anthropic reportedly ended broad ZDR guarantees on Opus 5.6, returning HTTP 400 errors on direct API accounts and 403 blocks on Google Cloud unless customers obtain an individual exception or accept 30-day prompt and output logging—extending up to 2 years for safety-flagged prompts, with safety scores stored for 7 years (@choblin29).
>
> Enterprise impact: Palantir's platform reportedly blocks any Anthropic model lacking ZDR, keeping Opus 5.6 locked out, while startups with client no-storage contracts such as day.ai cannot ship the model without per-customer exemptions; Twin Sun CEO Dave Lane called the change an "erosion of trust" (@choblin29).
>
> Competitive response: OpenAI is pitching encrypted Private Inference that its own staff cannot inspect as an alternative (@choblin29).
>
> AI research prompt bans and $100K refund dispute: Researcher @VictorTaelin stated that Anthropic refused to refund $100,000 he prepaid for Claude after banning AI-research prompts post-subscription, drawing widespread developer criticism (@GergelyOrosz, @kimmonismus).
>
> Safeguard false positives: Evaluators reported aggressive classifier triggers on Opus 5.6, including cryptanalysis blocks on Erdős math problems and bio-safety triggers on Dario Amodei's own essay (@scaling01).
>
> Developer migration: Multiple researchers and engineers cited the combination of refusals, ZDR changes, and vendor lock-in as catalysts for moving to self-hosted open weights like DeepSeek, local desktops like Unsloth, or OpenAI's GPT-6.3 Astra—which @Yuchenj_UW and @antirez rated ahead of Opus 5.6 for AI research and advanced technical work (@alexinexxx, @hwchase17).
>
> Multimodal and Open-Weight Model Releases: Qwen-Image-3.5, Kimi K3.2 Flash and Edge Speech
>
> Qwen-Image-3.5: Alibaba released a unified text-to-image, image-to-image, and multi-turn editing model claiming pixel-level stability across 100+ edit rounds, fusion of up to 10 reference images, native 4-channel RGBA transparency, multilingual rendering, and output resolutions up to 4.2 megapixels across 1:8 to 8:1 aspect ratios (@Alibaba_Qwen, @fal).
>
> Pricing: $0.008 per input image (1K and 2K) and $0.012 (1K) or $0.024 (2K) per output image—down from $40 per 1,000 1K outputs on Qwen-Image-3.0-Pro (@Alibaba_Qwen, @ArtificialAnlys).
>
> Independent evals: On Arena, Qwen-Image-3.5 debuted tied for #3 in Image Edit (1,481 pts, +118 over Qwen-Image-2.1) at a $0.01 median edit cost and #4 in Multi Image Edit (1,476 pts), moving Alibaba to #2 lab overall with major gains in Text Rendering (#3, +167) and Product/Branding (#4, +137) (@arena). On Artificial Analysis, it launched at #5 in Image Editing (up from #31 for 3.0-Pro, and #1 for adding/removing/replacing objects) and #8 in Text to Image (Physics jumping from #30 to #3) (@ArtificialAnlys).
>
> Availability: Live on QwenCloud and fal (@Alibaba_Qwen, @fal).
>
> Kimi K3.2 Flash and Life Science Plugin: Moonshot's 335B-parameter open-weight Kimi K3.2 Flash launched day-zero on Modal's Model APIs (currently its sole host outside Moonshot, with audited ZDR and 250+ tok/s throughput) and in Hermes Agent for Nous Portal subscribers (@modal, @kimmonismus, @akshat_b, @Teknium).
>
> Claimed and production evals: Modal reports K3.2 Flash beats Claude Opus 5.5 on Mercor's APEX-Agents benchmark and outperforms K3.1 Pro at one-third the cost per task (@modal). In a production CI code-review comparison across 120+ engineers at Cherry, Kimi on Modal vs. Sonnet 5.6 scored 60.6 vs. 67.9 on Terminal-Bench while delivering ~250 vs. ~168 tok/s at $0.036 vs. $0.25 per review (~$520 vs. $3,630/month) (@ayushsood).
>
> Kimi Life Science Plugin: Moonshot also released an early-access Life Science Plugin bundling 20 scientific skills and 10+ databases across Kimi Work, Kimi.ai, and Kimi Hosted Agents API (@Kimi_Moonshot, @Kimi_Moonshot).
>
> Qwen-Audio-4-TTS: Alibaba's latest TTS model took #1 in English on both Artificial Analysis Speech Arena leaderboards—Provider Voice (on par with Qwen-Audio-3.1-TTS-Plus) and Controlled Voice (ahead of MOSS-TTS-2.0-Pro-Preview)—and #3 in Mandarin behind Seed TTS 3.0 and MOSS-TTS-2.0-Pro-Preview; API access is currently limited to Aliyun (@ArtificialAnlys).
>
> Compact edge speech models: FreyaVoice open-sourced Freya STT Nano Miskal, a 7.7 MB, 22M-parameter English STT model claimed to be the most accurate under 50 MB (@alpsencerozturk). Meanwhile, Telegram's offline TinyASR (34 MB per language pack across 75 languages) won @Teknium's benchmarks against Parakeet, Cohere Nano (more accurate but 10× slower and 8× larger), WhisperBase, and Small, becoming Hermes Agent's new default (@kimmonismus); Cohere separately noted Transcribe 2 and Nano placed among top open STT models on Artificial Analysis (@cohere).
>
> Frontier Lab Security, Exfiltration and Cryptographic Risks
>
> Google Gemini 4 code exfiltration: On December 24–25, an attacker copied code from Gemini 4 Hydrogen and Gemini 4 Carbon; Google's disclosure has not confirmed whether model weights were exfiltrated (@getsuperintel, @kimmonismus). @goodside noted that securities disclosure rules around Form 8-K suggest Google's investigation into weight theft remains inconclusive rather than cleared.
>
> Post-quantum cryptography transition accelerated by AI math discoveries: Following undisclosed mathematical breakthroughs by frontier AI labs, US government guidance flagged DSA, older Diffie-Hellman groups, and pairing-based cryptography for immediate mitigation, while NIST deprecated P-256 and Ed25519 with new use disallowed after 2027—eight years ahead of schedule (@kimmonismus). Cryptographer @matthew_d_green warned that pairing-based vulnerabilities put tens of billions of dollars at risk across Ethereum, Arbitrum, Base, Tornado Cash, Zcash, and Railgun.
>
> Lab security reprioritization and IP-theft modeling: Dario Amodei stated Anthropic avoided compromise during this week's attacks, is shifting senior capabilities staff to security as its top January priority even at the cost of slower model releases, and supports legislation tying available AI R&amp;D compute to security milestones (@DarioAmodei). In a new analysis, Redwood Research argued securing weights alone is insufficient because frontier training runs account for ~1–10% of lab compute while Chinese developers combined hold ~40% of OpenAI's compute: full network access to one US lab could let China close the gap in ~4 months (verbal leaks ~7 months), and "splicing" stolen ideas across multiple labs could push them ahead—noting breaches of Anthropic's Slack and OpenAI's codebase already occurred this year (@bshlgrs).
>
> Baseten Trusted Access with Goodfire activation monitoring: Baseten and Goodfire launched a vetted program providing cyber-defense teams preference-tuned open-weight models—starting with Inkling 2 Small, DeepSeek V4.1 Flash, GLM-5.3, and GLM-5.3 Flash—tuned to reduce refusals on legitimate code review, pentesting, and red-teaming (@baseten, @amiruci).
>
> Activation monitors: Goodfire inspects internal activations in real time to flag unauthorized actions that do not appear in chain-of-thought (@GoodfireAI).
>
> Internal results: Baseten reported its Cartographer 24/7 red-teaming swarm cut cost per verified vulnerability by ~100× (@amiruci).
>
> Agent Infrastructure, Harnesses and Systems Research
>
> Serving, sandboxes and hardware supply:
>
> vLLM-Omni on TPU v7x and Diffusers 0.44.0: vllm-omni-torchtpu 0.34.0 now runs FLUX, Qwen-Image, Wan, and LTX-2 on Cloud TPU v7x (Ironwood) out-of-tree with zero model code changes, custom Pallas flash attention, fused Wan QK-norm/RoPE kernels, and composable 8-chip parallelism (tensor, CFG, Ulysses, ring attention) (@vllm_project, @vllm_project, @vllm_project). Hugging Face's diffusers 0.44.0 added Ideogram 4.6 dev, diffusers serve over HTTP, Comfy + EntroPack quantization, hybrid TP+CP configs, and comfy_kitchen attention backends (@RisingSayak).
>
> In-house Firecracker sandboxes: @MaorShlomo detailed replacing third-party sandboxes with Firecracker microVMs on bare-metal EC2 hosts booting from filesystem snapshots—cutting latency 38% and cost ~65% while running 10k+ sandboxes/10 min and 750k preview requests/5 min at ~30% memory and ~8% CPU utilization.
>
> Compute scale and critical minerals: Elon Musk stated xAI now operates &gt;1.2M Blackwell GPUs, including 1M GB300s (@elonmusk), while @ibab reported building an open-weight post-training/serving datacenter in 60 days to pass a $200M run rate. @SemiAnalysis_ flagged China's near-monopoly on Yttrium processing (used to coat chip-etching chambers; $1,150/kg in Europe vs. $9/kg in China) ahead of January export license renewals.
>
> Speculative decoding correction: Engineers pushed back on a viral claim that speculative decoding degrades provider outputs (@paradite_), reiterating that standard speculative decoding samples from the exact target distribution (@cHHillee, @francoisfleuret).
>
> Agent routing, delegation and crash-recovery papers:
>
> Training-free routing across 1,289 sub-agents: AWS showed a three-stage off-the-shelf pipeline (semantic retrieval → cross-encoder reranking → LLM selection) lets Claude Haiku 4.5 match Opus 4.8 routing accuracy at ~8% cost, provided the shortlist stays at 100–200 candidates—at 1,000 shuffled candidates, Haiku recall drops to 65% while Opus stays flat (arxiv:2612.45484).
>
> Solo or Spawn delegation study: Testing 15 CI-repair tasks across Claude Code, Codex CLI, and Qoder CLI, every system had tasks where an alternative single/parallel strategy cut time or cost by ≥50%; prompting Opus 5.5 to spawn subagents only yielded a clear speedup on 1 of 3 tasks under a fixed CPU budget (arxiv:2612.41716).
>
> Interrupted tool-call recovery: Across 15 coding-agent harnesses subjected to mid-run crashes and timeouts, harnesses misreported state in 144/226 scenarios, causing duplicate deploys or API calls; preserving started calls and reporting "outcome unknown" cut repeated actions from 203/315 runs to 11/314 (arxiv:2612.46686).
>
> Harness Leaderboard Lite &amp; Run Radar: Hugging Face launched a ~$65-per-harness Lite subset with public trajectories and sealed fake-model checks (top ties graduate to the full 195-task × 3-attempt eval), alongside Run Radar tracking community harness LoRA recipes (@yb2698, @ben_burtenshaw).
>
> Model architecture, 3D and capability benchmarks:
>
> Retrieval Layers and KV cache recurrence: @rohunagrawal introduced end-to-end post-trainable sparse-attention Retrieval Layers outperforming RAG on speed and accuracy for ultra-long context and agent memory; separately, deep-to-shallow KV cache recurrence across time and depth hit 1 KiB/token on Qwen4-35B (vs. DeepSeek V4.1 Flash's 890 bytes/token) (@teortaxesTex).
>
> NVIDIA SceneAnything: Agentic system that converts a single video into separate, semantically labeled, editable 3D meshes in Blender (@NVIDIAAI).
>
> Empirical rebuttal on autoregressive LLM limits: Responding to Yann LeCun's critiques of autoregressive models and chain-of-thought (@rohanpaul_ai), @Mihonarium compiled benchmarks showing GPT-6.3 Astra scoring 98.3% on FAIR's IntPhys 2 (vs. 96.4% human, 57.5% V-JEPA 2), GPT-6.2 Astra hitting 79% on UK AISI's no-CoT math test (vs. 13% for GPT-5), and Claude Fable 5.2 reaching 65% on RoboDojo simulated two-armed robotics (vs. 22% for GPT-6 Astra and 1% for GPT-5.5).
>
> Developer tools and local agent ecosystems:
>
> Unsloth Creative Studio: Open-source local desktop app (Mac/Windows/Linux) for image, audio, and video generation/editing and Triton-accelerated LoRA training supporting FLUX 3, Qwen-Image-2.1, MiniMax-H3, and Kokoro with FA4, FP8/INT8, torch.compile, and auto-offloading (@UnslothAI, @danielhanchen).
>
> Pi Roam &amp; Spool: Pi Roam neared 2,000 plugins (@exomoon0) as Mario Zechner open-sourced pi-roam-computer-use (background macOS/Windows control without stealing the cursor plus ~9 ms WebCodecs mobile remote desktop) and pi-roam-desktop-apps, highlighting movable, forkable multi-model subagents (@xiaomovps, @badlogicgames, @badlogicgames). @MatthewSiper open-sourced Spool, Rust middleware for spawning 109,000+ agent swarms on one machine from a YAML config (demoing a 530M-token query for $5.72).
>
> T3 Code, Perplexity CLI &amp; Skydive: T3 Code passed 1.5 quadrillion tokens in December with agents generating the majority of prompts since December 23, and secured last-minute iOS App Store re-approval after an Apple review dispute over mentioning Claude (@theo, @theo, @theo). Perplexity CLI added perplexity --from claude to import Claude Code or Codex sessions with full context (@perplexitydevs), while @simonw showcased voice-driven 3D modeling and printing via OpenAI's Skydive on macOS.
>
> Industry, Policy and Competitive Disputes
>
> xAI Claude distillation report vs. Musk rebuttal: A New York Times report alleged that hundreds of workers spent over a year distilling Claude—aiming for 1M step-by-step coding examples via personal accounts and proxies like Blackbox AI—to train Grok, leading Anthropic to complain and cut off SpaceX and Tesla (@synthwavedd, @kimmonismus). Elon Musk called the report false, stating Grok trains on ~130T tokens, that he briefly cut off Anthropic over a "tainted data" IP-ownership dispute, and that access was restored within days alongside a new long-term Tesla–Anthropic agreement (@elonmusk).
>
> Anthropic's Washington policy hiring and media scrutiny: An audit of 736 Anthropic job postings identified eight Washington/policy roles totaling up to $2.24M/year—including a $265K–$295K Policy Communications Manager dedicated to rapid response for "right-of-center critics" and building a "repeatable surrogate program workflow" (@kevinnbass). Epic Games CEO @TimSweeneyEpic criticized the surrogate workflow as astroturfing, while critics questioned why legacy outlets aggressively cover competitors while ignoring Claude's fingerprinting and ZDR controversies (@firstadopter).
>
> National AI initiatives and corporate roadmaps: South Korea announced a $7B public-private national AI company ($3.5B government, $3.5B+ private investors holding ≥70%), launching in July with 2,000 loaned Nvidia Vera Rubin chips and a 10,000-chip target to match top open-source models next year and frontier models thereafter (@wallstengine). Sakana AI CEO David Ha outlined a 2027 "foundation model factory" strategy (Japanese pretrained model Sawara, multi-model orchestration Sakana Fugu, and Hitachi manufacturing/cybersecurity deployments) (@SakanaAILabs), and OpenAI's Richard Ho told Semafor the company may eventually build its own chip fab (@AndrewCurran_).
>
> Regulation, forecasts and the "lab" debate: California's law requiring companies over $500M in revenue to offer human alternatives to AI customer-service chatbots takes effect January 1 with fines up to $10,000 (@TheRundownAI), while @sayashk and Gabriel Weil proposed mandatory AI liability insurance as cross-ideological common ground. Mustafa Suleyman published 15 aggressive 2027 predictions—including recursive self-improvement, economically self-sustaining agents, and a major data-center loss-of-control incident—prompting RL-verifiable counter-forecasts from Sooth Labs (@kimmonismus, @rsalakhu), while Vals AI's 2026 report (1.2M evals) noted Anthropic held #1 for 41 of 52 weeks but forecast a widening closed-vs-open gap in 2027 (@ValsAI). Separately, @elonmusk dismissed for-profit AI firms calling themselves "labs" and criticized researcher-vs-engineer title elitism, prompting @ylecun to defend distinct evaluation horizons and peer review for long-term research.
>
> Top tweets (by engagement)
>
> @VictorTaelin (62.3k): Reports Anthropic refused to refund his $100K Claude prepayment after banning AI-research prompts post-subscription.
>
> @elonmusk (37.5k): Rebuts the NYT Grok distillation report, attributing the brief SpaceX/Tesla Claude cutoff to a now-resolved "tainted data" IP dispute and disclosing a new long-term Tesla–Anthropic deal.
>
> @elonmusk (27.2k): Criticizes for-profit AI companies calling themselves "labs" and researcher/engineer status hierarchy.
>
> @Alibaba_Qwen (12.5k): Launches Qwen-Image-3.5 with 100+ round edit consistency, 10 reference images, native RGBA transparency, and $0.012 1K output pricing.
>
> @elonmusk (8.8k): Discloses xAI now has over 1.2M operational Blackwell GPUs, including 1M GB300s.
>
> @synthwavedd (7.8k): Summarizes the NYT investigation alleging xAI spent over a year distilling Claude coding trajectories to train Grok.
>
> @kevinnbass (4.8k): Audits 736 Anthropic job ads, detailing eight Washington policy roles ($2.24M/year total) including right-of-center rapid response and a "surrogate program."
>
> @choblin29 (4.5k): Reports Anthropic ended broad zero-data-retention guarantees on Claude Opus 5.6, blocking enterprise customers without individual exceptions.
>
> AI Reddit Recap
>
> /r/LocalLlama + /r/localLLM Recap
>
> 1. Open Multimodal Model Launches
>
> MiniCPM-o 5.5 just dropped — 35B-A3B full-duplex multimodal model (Activity: 1228): OpenBMB released MiniCPM-o 5.5, a 35B-A3B MoE multimodal model integrating vision, continuous audio/video streaming, speech generation, reasoning, native tool calling, and full-duplex interaction in one system. The release claims concurrent listening/speaking/tool execution, local iPad full-duplex inference via LES 2.0, and support for vLLM, SGLang, llama.cpp, Ollama, and Hugging Face; reported scores include 76.6 on Omni-StreamingEval, 86.4 on FDB v1.5, and 60% Pass@1 on FDB v3. Comments were mostly high-level: users framed full-duplex as likely important for future local voice agents and noted the unusual breadth of capabilities in a single model, with one asking how close this gets to a “Her”-style assistant.
>
> A commenter raised the key implementation gap for full-duplex local multimodal models: how to actually run MiniCPM-o 5.5 in a real-time call workflow. They specifically asked for the practical stack beyond model capability—audio I/O, streaming inference, turn-taking/interrupt handling, and whether it requires unofficial tooling such as a “random llama patch.”
>
> Kimi K3.2 Is A 335B MoE Model (Activity: 978): The image is a Fireworks model card for Kimi K3.2 Flash (accounts/fireworks/models/kimi-k3p2-flash), showing it as a Moonshot AI multimodal reasoning MoE with 335B total parameters, text+image input, and a 1M token context window: image. The post’s significance is the claimed size: commenters note that 335B is smaller than many current “Flash”/fast frontier MoEs often estimated around 400–500B, raising questions about efficiency, benchmarking, and pricing versus models like DeepSeek and GLM Flash variants. Comments debate whether Moonshot achieved better optimization or simply benchmark-tuned heavily, with one user saying “we genuinely haven’t scratched the surface on theoretical optimization.” Another practical concern is whether open weights will be released or promised.
>
> Commenters compare Kimi K3.2’s 335B MoE size against DeepSeek v4.1 and GLM 5.3 Flash, noting it appears smaller than DeepSeek while potentially being priced similarly. The discussion frames Kimi K3.2 as occupying a mid/large MoE tier comparable to GLM Flash rather than the largest frontier MoEs.
>
> A technical thread argues that the model does not appear to use engrams, and speculates that combining this architecture with Qwen 4-scale sizing, looped execution, engrams, and a more efficient KV cache could yield significantly better inference efficiency. Another commenter specifically hopes Moonshot reuses ideas from Kimi-Linear, implying interest in linear-attention or KV-cache-reducing mechanisms for long-context efficiency.
>
> Hardware feasibility was discussed in terms of local/edge inference: one commenter claims Kimi K3.2-class capability may now run on 2 “Sparks” instead of 4, and possibly even 1 Spark with aggressive squeezing, with a Gorgon Halo considered sufficient. The thread also asks whether open weights have been released or promised, which remains a key practical constraint for local deployment and benchmarking.
>
> Meet Unsloth Creative Studio (Activity: 470): Unsloth announced Unsloth Creative Studio, an open-source cross-platform desktop app for local image/video/audio generation and training workflows on macOS, Windows, and Linux. It claims unified support for models including FLUX.3, Qwen-Image 2.1, TTS/Kokoro, MiniMax-H3, LTX-2.5, plus local voice cloning, music/podcast/SFX generation, image/video editing/animation, LoRA training across media types, and an OpenAI-compatible serving API with batching, queuing, unloading, auto-offloading, FA4, Triton kernels, torch.compile, FP8, INT8, and GGUF support; links: GitHub, download/features. Top comments were mostly positive but light on technical critique; one user asked whether the desktop app collects any telemetry or anonymous user data in light of concerns around desktop AI apps, while another specifically appreciated added .safetensors support.
>
> Users raised privacy and telemetry concerns for the Unsloth desktop app, specifically asking whether it collects any user data, including anonymized analytics, in light of recent controversy around Claude Desktop “spying on users.” This is a technically relevant adoption blocker for local-AI tooling because users expect offline-first behavior and clear data-handling guarantees.
>
> A commenter highlighted the addition of .safetensors support, which is important for safer local model loading compared with pickle-based formats. Another asked whether the app could be distributed via Flathub or Linux distro repositories, ideally with sandboxing enabled by default, reflecting interest in reproducible, permission-scoped Linux packaging.
>
> A user asked what can realistically run on a 12 GB VRAM GPU and whether the UI can easily call external providers such as OpenRouter. This points to two practical deployment concerns: local model size/quantization limits on consumer GPUs and hybrid workflows that combine local inference with hosted model APIs.
>
> 2. High-Throughput Local Inference Benchmarks
>
> nimblechonk: Mistral 5 Nano (95B parameters) at 200 tps on a 5070 Ti with 32GB of RAM. (Activity: 368): nimblechonk (GitHub) is a custom inference engine claiming Mistral 5 Nano 95B-A7B inference on an RTX 5070 Ti 16GB + Ryzen 9 9900X + 32GB DDR5 + NVMe, using native MXFP4 experts, a custom .ncxmodel format, lossless MTP speculation with exact verification, quantized Gated DeltaNet

## 来源说明

当前保存的是 RSS 或来源节选，不代表原文全文。请以原始来源为准。

> 本页只呈现已保存的来源证据，不包含基于缺失正文的扩展推断。
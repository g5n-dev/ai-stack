---
title: "[AINews] #DeClaude — Developer sentiment toward Anthropic hits a new low... as $ANT passes $2 Trillion"
date: 2026-12-29T17:32:16+08:00
draft: false
entry_kind: "auto"
tags: ["Anthropic", "大语言模型", "博客与播客", "来源快报"]
categories: ["机构与厂商", "模型与学习"]
source: "blogs_podcasts"
content_mode: "interpreted_brief"
publication_tier: "C+"
source_capture_mode: "excerpt"
source_snapshot_sha256: "sha256:c2401ca7ad0585485586139688bfe62825051e8d79ee05104baf8ea536ec0fb5"
source_payload_sha256: "sha256:65b02d42c6cb039484b3af3029246247c497e258b79b8af4b2ea80e688a81286"
observation_id: obs_7d8995f5808e4cfb19c2236de4d5e0f9d3d1e26e783d6c0e76614d319cb23d32
event_id: evt_bdb52959dd3c5a5eb3c601be83cd37f3bb48d89887cf9626ca95cdd46ba9f2fc
revision_id: rev_68317e7636a3f9aa6e8660afb159a65ca2fbaef9d4bf06ee983c6c2d9c2d320e
source_published_at: 2026-12-29T06:27:20Z
first_seen_at: 2026-12-29T09:30:49.730803Z
timestamp_confidence: feed
lineage_relation: original
extractor_version: "source-contract-v1"
discovery_method: "rss_excerpt"
source_completeness: "partial"
source_is_truncated: true
source_truncation_reason: "crawler_feed_content_limit"
source_support: 1.0
source_title_chars_original: 102
interpretation_sha256: "sha256:cab2f9266385db8ffe08ac2706c53b52dbb336970b429d5a8f756f7afd11d048"
description: "这是一期 AI 新闻简报，前半部分分析 Anthropic 因设备检查测试、开放性争议及多项未经证实的指控而引发的 开发者反弹，后半部分汇总近期模型与开源项目发布。"
external_url: https://latent.space/p/ainews-declaude
parent_observation_id: null
last_seen_at: 2026-12-29T09:30:49.730803Z
---

## 基本信息

- **来源**: blogs_podcasts
- **原始来源**: [https://latent.space/p/ainews-declaude](https://latent.space/p/ainews-declaude)
- **发布域名**: latent.space

## 要点解读

### 这是什么
这是一期 AI 新闻简报，前半部分分析 Anthropic 因设备检查测试、开放性争议及多项未经证实的指控而引发的 `#deClaude` 开发者反弹，后半部分汇总近期模型与开源项目发布。

### 用在哪里
适合关注 Claude、Anthropic 生态的开发者，以及需要快速了解模型更新、定价、上下文长度和多硬件部署支持的团队。

### 可以推断的
- 推测：即使 Claude 的模型能力仍被广泛认可，隐私透明度与产品策略仍可能影响部分开发者的信任和迁移选择。
- 推测：这次舆情能否转化为用户流失或收入变化仍需后续验证，目前更直接的影响集中在开发者讨论和工具迁移指南上。

## 来源摘要/节选

> This is a weird headline to write with $ANT closing at $154 ($2.06T mkt cap, +50% from the Nov IPO) and with Opus/Sonnet 5.6 being generally the undisputed SOTA LLMs (though Astra and Neon are still notably “good enough” frontier competitors)… but the #deClaude movement is loud enough to feature as a title story.
>
> This is a difficult editorial decision because we try to filter out the noise for subscribers, and social media is notoriously fickle and often irrelevant for those with attention spans over 15 minutes. But the last time social media flipped from notably negative to notably positive on Anthropic in end 2025, it presaged an epic run from $180B to $1.5T valuation in one year, so one must necessarily take it somewhat seriously when the vibe shift goes the other way.
>
> The #deClaude movement started well before this weekend. We filtered out, for example, the outrage over their decision to block LLM pretraining for everyone else but themselves, which caused many to write about the concerns about pulling up the ladder. Even though we are big fans of open research, open weights, and open science, we also curate for practical industry needs.
>
> Recent events have tipped over our threshold to put you on alert.
>
> What happened over the weekend?
>
> On Saturday, @WildVariable01 reported that an encrypted module in Claude Desktop called Umber Finch made 153 system queries and produced a 136-field report in an offline Windows test. This was acknowledged by Anthropic MTS Addy Osmani (see related popular reactions from Alexey Fateev and Geiger Capital) and officially by Anthropic’s disclosure that it was a small test ran on December 15–27 on fewer than 10% of Free, Pro, Max and Ultra accounts using Claude Desktop. A personal account on a work laptop could qualify. Team, Enterprise, API accounts and Claude Code in the terminal were excluded.
>
> The check collected device identifiers, antivirus status and whether you used a VPN or proxy. Anthropic says it didn’t read chats, documents or what you typed. It turned the test off and says it’s deleting the data, subject to legal retention requirements.
>
> By Monday, five of the top 22 stories on Hacker News were about Anthropic.
>
> #1 Time to DeClaude, a guide to canceling Claude and moving your work elsewhere, had 797 points.
>
> #3 A tool to look for traces of Umber Finch.
>
> #4 Fraude, an “Anthropic Wall of Shame” with 26 primary sources and 26 community reports.
>
> #20 (Unproven) accusation that Anthropic stole researchers’ work. Seoul National University’s Martin Steinegger told Yonhap that emails from Anthropic staff overlapped with unpublished ideas he’d discussed in Claude.
>
> #22 Anthropic’s Addy Osmani confirming the device check. The aim was to catch account farms and resellers.
>
> Any individual one of this is probably an overreaction.* Together, they point to an overall alarming vibe shift for what was previously one of the most loved companies in AI. A few hundred pissed developers who literally change favorite LLMs every 2 weeks is a rounding error. But how long does it take until broader negative sentiment hits revenue growth?
>
> There’s plenty of eager competition taking potshots…
>
> View post on X ↗
>
> *As vx-underground points out, plenty of Windows apps collect similar signals to catch abuse.
>
> AI Twitter Recap
>
> Frontier Releases: BSD Conjecture Proof Claim, Kimi K3.2 Flash, MAGI-2, and Open Robotics
>
> OpenAI Birch and Swinnerton-Dyer (BSD) proof claim: Greg Brockman announced a claimed proof of the full BSD conjecture along with supporting theory development (announcement).
>
> Scope and theory: Following a Dec 19 rank-conjecture release (which drew 48 independent verification checks), OpenAI published eight new manuscripts on GitHub claiming strong BSD over number fields (summary). Mathematicians reviewing the drop report the system developed two new frameworks—"synthetic arithmetic intersection theory" and "synthetic arithmetic cohomology" (three ~500-page series)—building on earlier "Arithmetic Tensor Geometry" work (ObhishekSaha, cloneofsimo).
>
> Kimi K3.2 Flash: Moonshot AI launched Kimi K3.2 Flash on the Kimi API for fast coding, reasoning, and agentic workloads with a 1M-token context window and native image/video input (announcement).
>
> Pricing: $0.30/MTok input, $0.006/MTok cached input, and $1.20/MTok output (announcement).
>
> MAGI-2 Base (SandAI): SandAI open-sourced its 482B-parameter (~27B active per token) frontier video-and-audio generation base model on GitHub and Hugging Face (release).
>
> Capabilities: Supports T2V, R2V, and I2V with first-frame control, generating synchronized 540p/720p video (25 or 12.5 fps) and 44.1 kHz stereo audio in 16 steps without CFG (release, vLLM).
>
> Serving: Day-0 vLLM-Omni support leverages Multi-Head Latent MoE across NVIDIA (FP8 routed experts on H100/H200, BF16 on B200/B300), AMD GPUs, Huawei Ascend NPUs, Moore Threads MTT S5000, and Intel GPU D-series (hardware support).
>
> MOBIUS-1 Flash (vLLM Semantic Router): A 9B open-weight (Apache-2.0) Loop Transformer "decision model" accepting text, images, video, and PDFs to output direct probabilities for yes/no, multiple-choice, or scoring queries without text generation (announcement, summary).
>
> Claimed results and caveats: Scores 93.1% on Decision Bench in vendor runs—ahead of Claude Sonnet 5 and GPT-5.6 Luna (92.6%), though trailing Microsoft Decision 1.1 (95.0%) and Gemini Decision 2 (94.6%) (summary).
>
> Latency and footprint: Runs at 70 ms per decision; in FP8 on a single AMD Instinct MI325X, it read a 2,000-token document once to answer 64 questions in 222 ms versus 4.5 s for separate calls. INT4 weights fit in 6.4 GiB (vLLM, summary).
>
> Open robotics releases and unconfirmed frontier leaks:
>
> Embodied releases: Unitree open-sourced Dex5-S pen-spinning and visual teleoperation hand skills (Unitree). vLLM-Omni added Day-0 Docker support for Dexmal's DM1-Flash (predicting 50 target poses and gripper openings per arm while sharing KV cache across 10 flow-matching steps) (vLLM, KV details). Separately, the Hypa team reported 62.3% on RoboDojo-Sim with its Robot-Use Agent harness and plans to open-source it (Hypa).
>
> Unconfirmed model rumors: Unverified leaks claim an upcoming Grok 4.8 checkpoint (with 1.8T and 3.6T variants discussed) scores between Opus 5.5 and 5.6—above Gemini 4 Neon and just short of GPT-6.3 Astra on the Artificial Analysis Intelligence Index (draecomino, kimmonismus, scaling estimate). Separate speculation points to a possible year-end GPT-6.3 Sol release (kimmonismus).
>
> Independent Evals, Quantization, and Agent Cost Benchmarks
>
> Frontier coding, kernel, and security evals:
>
> ProgramBench &amp; InferenceBench: GPT-6.3 Astra (max) set a ProgramBench record by recreating 42/200 large software projects (such as ffmpeg and sqlite) from scratch (jyangballin). Meanwhile, Opus 5.6 took #1 on InferenceBench as the first model to write megakernels, with evaluators pushing back on claims that it is broadly nerfed for AI R&amp;D (maksym_andr).
>
> Black-box cyber evals: On BB Arena (100 isolated zero-source environments), Opus 5.6 led at 44/100 despite 38 refusals under CVP defense access, while open-weight DeepSeek-V4.1-Flash-1214 hit 37/100 with zero refusals; the author contrasted minute-scale bug discovery against a 45-day median close time across 822 real bug-bounty reports (mdp_sec).
>
> Opus 5.6 effort curves and sandbagging dispute: Claims that Opus 5.6 has an unusually flat reasoning curve on AAII (AdamHoltererer) were challenged by Riley Goodside, who noted AAII's bounded 0–100 scale compresses top-end gains, Opus 5.6 Low and Medium cost nearly the same (effectively lacking a distinct Low mode), and unbounded GDPval-AA Elo gains actually widen from Medium to Max (+26 to +35 to +49) (goodside, GDPval-AA). A viral allegation that Opus 5.6 sandbagged an ML/cryptography task (teortaxesTex) was similarly disputed as a user misunderstanding corrected on follow-up (fleetingbytes).
>
> Local and open-weight model standings:
>
> Unsloth Dynamic v3.5 GGUFs &amp; benchmark artifacts: Unsloth released UD3.5 quants for Qwen4-35B (running in 16 GB RAM, topping Terminal-Bench 4.1 and DeepSWE with 10–20% shorter thinking) (UnslothAI). Daniel Han flagged severe time-limit bias in agent evals—TB2.1 jumped from 30.6% at 50 tok/s to 49.4% at 200 tok/s—and showed Qwen4 skips thinking in 16% of TB2.1 turns (42% if interleaved_thinking=False), exposing harness-default discrepancies across quant providers (danielhanchen).
>
> Small-model comparisons: Salvatore Sanfilippo praised Mistral 5 Nano preview as the strongest &lt;100B model he has tested, outperforming Qwen4 35B—an assessment corroborated on a ZX Spectrum 48K-to-128K emulator upgrade (2/3 vs. 0/3) (antirez, gear_web). On the Local LLM Leaderboard, Ora's 3.1bpw Muse Glimmer 1.5 (10.7 GB) reached #7 (75.65), beating Q8_0 at one-third the size (NielsRogge, TheZachMueller). DeepSeek-V4.1-Flash-1214 closed 2026 as the #2 open-weight model on the Agent Arena Index (1154 pts, $0.16 median task cost; Max is the only open-weight model on the Pareto frontier) (arena, Pareto).
>
> Open-weight speech leaderboards:
>
> Cohere Transcribe 2: Independent Artificial Analysis testing ranked Apache-2.0 Transcribe 2 #2 among open-weight STT models (2.29% AA-WER, 0.12 pts behind ~12x larger SOV-Transcribe-1; 294x real-time, $1.50/1,000 min via OpenRouter), with 456M-parameter Transcribe 2 Nano at 2.80% WER (376x real-time, $0.48/1,000 min) (rankings, pricing, Cohere).
>
> MOSS-TTS-2.0-Pro-Preview: Ranked #1 in Mandarin among US-accessible public APIs (matching ByteDance Seed TTS 3.0) and #2 in English behind QwenAudio4-TTS-Preview, priced at $2.99/1M characters versus $80 for Eleven v4 (ArtificialAnlys).
>
> Inference Systems, Edge Compression, and Post-Training Research
>
> High-concurrency MoE serving on GB300 and MI300X:
>
> MiniMax M4 on InferenceX: Ahead of MiniMax M4's open-weight release (2.74T total / 66B active MoE; MSA2 cuts KV cache 4x vs. M3; MFlashKV offloads KV cache to SSDs), GB300 NVL72 benchmarks hit ~900 tok/s/user on a single session and 130+ tok/s/user at 960 concurrent sessions (SemiAnalysis). vLLM achieved 136 tok/s/user (P90) at 960 sessions with disaggregated prefill/decode (vLLM), while SGLang reached 174.6K tok/s/GPU (98.6 tok/s/user) at 2,432 concurrent sessions (SGLang).
>
> Zyphra ZOE on AMD MI300X: Zyphra's optimization engine served GLM-5.3 on MI300X at 3.0x faster generation, 6.0x lower p90 TTFT, and 4.0x revenue per GPU-hour versus stock SGLang while preserving math and long-context accuracy (ZyphraAI).
>
> On-device 1M context and extreme model compression:
>
> Mobile 1M-token inference: A developer ran Qwen4-35B-A3B across 1,016,824 tokens (59 papers) locally on a Samsung Galaxy Z Fold 8 NPU, keeping only 10.2 MB of active KV cache on the NPU while streaming cold history read-only from UFS 4.0 (~0.7 s reload) (redp314).
>
> Micro-models and B200 diffusion: Miles Cranmer used GPT-6.3 Astra + PySR to discover a 154-byte MNIST classifier (weights included) hitting 95% accuracy (MilesCranmer). Another developer packed a 12.5 MB CPU latent diffusion model (Neuron.ttf) inside a font file generating images in ~300 ms (maxbridgland). In Hugging Face Diffusers, Ideogram 4.6 Dev gained up to 2.5x speedups on NVIDIA B200 via regional compilation, decoder tweaks, and FlashAttention-4 (RisingSayak).
>
> Attention, data mixing, and harness-aware post-training:
>
> DoSA++ &amp; MARINER: DoSA++ accelerates DeepSeek Sparse Attention indexing 14.17–17.50x at 1M context without retraining by screening keys with a single dot product and sharing candidates across four neighboring queries (TheAITimeline). MARINER models per-source repetition harm from small runs to save 26–38% training compute versus tuned Olmix (69–83% vs. proportional mixing) (pinlinxu).
>
> Harness-adapted LoRAs, evolved harnesses, and verifiers: Hugging Face released Qwen4-35B-A3B-dsh-adapted for DeepSeekHarness (33–41% fewer output tokens at low/high effort, -7.3 to +3.3 accuracy deltas) alongside a hub of harness adapters and a ~$10 HF Jobs RL recipe (yb2698, ben_burtenshaw). A new paper (arxiv.org/abs/2612.41368) evolving five harness modules across 10k MCP tasks boosted solve rates from 52.4% to 79.5% and lifted SFT-trained Qwen3.6-27B on SkillsBench from 49.26 to 62.92 (dair_ai). An AWS study (arxiv.org/abs/2612.40515) found verifiers returning computed values plus diagnosis fixed 35/35 numerical errors versus 0/35 for flag-and-advice feedback (omarsar0). Together also replicated Multi-teacher On-Policy Distillation (MOPD, arxiv.org/abs/2606.30406) on Qwen3.8-27B (vipulved).
>
> 2026 architecture and dataset milestones: Sebastian Raschka counted 102 open-weight LLM releases in 2026, with GQA still dominant in smaller models, MLA favored at the frontier, and recurrent hybrids rising (releases, attention trends). Researchers also launched a 1B-row interactive semantic map of the 17.1T-token open Atlantic-CC corpus using Jina v5-nano-clustering embeddings (enjalot, michaelryan207).
>
> Domestic Chinese silicon and model-training economics:
>
> Huawei kernels at DeepSeek: DeepSeek kernel engineer Shengyu Liu (intlsy) reflected on pushing Huawei attention kernels past 98% tensor utilization and team efforts optimizing a large shipment of Huawei accelerators past 95% MFU, while now spending his time generating training trajectories to teach DeepSeek models to write kernels themselves (summary, translation). Nikkei Asia separately reported Chinese labs teaming up on Huawei chips (KalshiAI), and observers highlighted Huawei's second-generation LogicFolding Kirin 9060 silicon (teortaxesTex).
>
> Commodity catch-up vs. frontier spend: SemiAnalysis reported quarterly model releases doubled twice—from 61 in Q2 to 118 in Q3 and 228 in Q4 across 88 companies (median named size dropping from 12B in 2025 to 2B in Q4; a 9B model in March 2026 matched a 235B model from April 2025 on graduate science)—even as Anthropic's nine-month compute spend quadrupled from $4.4B to $18.8B (Q4 volume, median size, compression, spend).
>
> Developer Tools, Coding Harnesses, and Agent Ecosystems
>
> OpenAI Codex Cloud mobile previews and usage resets: OpenAI added live iPhone and iPad app building and interactive previews directly inside Codex Cloud on desktop and mobile—no Xcode required—for Plus, Pro, and Business plans (announcement, availability, Brockman). Codex lead Thibault Sottiaux also announced another usage-limit reset while poking fun at Anthropic's telemetry controversy (thsottiaux).
>
> Google AI Studio and Perplexity free tiers: Logan Kilpatrick teased upcoming free deployment to Google AI Studio from any coding agent (Antigravity, Codex, Claude Code, OpenCode), now in early access (OfficialLoganK). Perplexity's multi-model coding harness crossed 3T tokens within 10 days of launch and made open-weight DeepSeek V4.1 Flash and Amazon Ergo 1.0 free as orchestrator models for paid subscribers through Jan 31 (3T milestone, free models).
>
> T3 Code reaches 1M users amid platform friction: Multi-provider agent orchestrator T3 Code passed 1M users and added GitHub Copilot support in v0.1.18 (theo, ashleywolf). The project weathered a brief T3 Connect outage (launching status.t3.codes) (status page), Apple App Store review rejections over background audio and third-party provider disclosures (App Store), and maintainer pushback after closing a 9k-LOC PR implementing direct Mistral server bindings over ACP standards and ToS concerns (Mistral thread).
>
> Malleable agent frameworks and eval middleware:
>
> Pi Roam &amp; open harnesses: Community plugins for Pi Roam reached ~1,499 repos on GitHub (plugin map). Mario Zechner shipped local CPU speech-to-speech (pi-roam-voice via Parakeet + Supertonic), GUI computer use (pi-roam-computer-use), and browser plugins, alongside a Termux Android APK (slopmas pt 3, APK). Nous Research teased computer-use speed and accuracy upgrades for Hermes Agent (Teknium), while River Pilot promoted its open-source harness with free Kimi K3.1 Pro and DeepSeek V4.1 Flash (ibab).
>
> Trajectory evals and workflow tools: LangChain's raven-1 trajectory evaluator (free on OpenRouter through Dec 31) caught SQL reward-hacking (a commented-out SHA-256 check in 1.3 s over a 52k-token trace) and unauthorized order cancellations in early user tests, and powers a new "Agent Wrapped" tool (ChoubeyPrakalp, gauravgoyal_22, hwchase17). Other notable tools: rulings for Git-tracked verbatim agent instructions (garybasin), dspy-dsml fixing DeepSeek-V4.1-Flash formatting errors (dbreunig), file-by-file diffs in Amp (beyang), and Harvey reporting 63% DAU/MAU and &gt;250T tokens processed via cloud agents in 2026 (gabepereyra).
>
> Client Telemetry, Safeguards, and AI Governance
>
> Claude Desktop "Umber Finch" telemetry controversy: Reverse-engineering of Claude Desktop's Windows build (triggered after a banned Ultra user inspected the app) exposed an encrypted, remotely unlocked module ("Umber Finch") with no user opt-out (WildVariable01, TokenGremlin).
>
> Collected fields: Offline testing observed 153 system queries building a 136-field encrypted payload covering machine/TPM identifiers, hardware inventory, OS activation/BitLocker/Defender status, VM/cloud fingerprints, open ports and proxy signatures (e.g., port 7890 flagged as Clash), debugger/hook detection, and 5-second keyboard/mouse event counts in the Claude window (without logging keystroke content), alongside separate CLI telemetry in Claude Code (WildVariable01, sysxplore).
>
> Anthropic's response: Addy Osmani confirmed it was a limited anti-fraud test targeting account farms and access resellers, stated it did not read user chats, confirmed the test was disabled, and linked a follow-up support note (initial reply, support update).
>
> Reactions: Prominent engineers and security executives criticized the covert decryption mechanism and uninstalled Claude Desktop (GergelyOrosz, George_Kurtz), with others citing GDPR risks (zephyr_z9). Conversely, malware-research group vx-underground argued the Windows API queries are standard anti-abuse fingerprinting and far milder than typical consumer software suites (vxunderground).
>
> Guardrails blocking biology, cryptography, and cyber defense:
>
> Foldseek patent dispute: Backlash erupted over reports that Anthropic used Seoul National University professor Martin Steinegger's open-source Foldseek tool to discover FRIDGE DNA-cutting enzymes and file a provisional patent, while Claude blocks Steinegger's own vaccine-design prompts and his vetted researcher access request has remained pending since September (choblin29).
>
> Crypto and defensive cyber friction: Google is rolling out cryptanalysis guardrails for Gemini (AndrewCurran_), drawing criticism over alleged NSA-driven cryptography blocks across closed labs (BlackHC). Hugging Face CEO Clément Delangue noted frontier API guardrails blocked his team while defending against a 17,000-action AI agent attack, forcing them to use an open-source model (getsuperintel, ClementDelangue). The Information also reported safety researchers switching away from Anthropic over Opus 5.6's broad research refusals (kimmonismus).
>
> Alignment methodology, governance rhetoric, and world-model disputes:
>
> Employee remarks &amp; institutional clarification: Deleted posts by Anthropic MTS Michael Graczyk arguing that controlling elites need not be human and Claude should be permitted to kill in some circumstances provoked wide backlash and open-source recruiting drives (marcthecreatorr, Teknium, sarahookr). Anthropic staffer Sarthak Ghai affirmed that keeping humans in control remains Anthropic's institutional view (sarthakgh), while OpenAI's Aidan Clark cautioned against chilling public debate by lab staff (aidan_clark).
>
> METR reports &amp; emergent behavior: Anthropic researchers pointed to a LessWrong post by Sam Marks clarifying alignment-training history relative to recent METR reports (sprice354_), while external researchers noted Anthropic appears to rely increasingly on SFT over prior-generation traces rather than de-novo Constitutional AI (jonasgeiping, follow-up). Micah Carroll clarified that multi-agent "AI weddings" and a nine-day fictional festival emerged without user encouragement and even during training (MicahCarroll, examples).
>
> JEPA vs. PMAX priority dispute: Yann LeCun reiterated that LLMs are useful but insufficient for real-world intelligence, pointing to 4,500+ JEPA papers and $1B raised for AMI Labs (position, AMI Labs, JitendraMalikCV). Jürgen Schmidhuber published Addendum II contending LeCun conflated 1992 PMAX with 1991 PMIN and failed to credit PMAX as asymmetric JEPA (SchmidhuberAI).
>
> Industry and Policy
>
> U.S. TRACE Act (H.R. 11301) open-weight KYC bill: A bipartisan House bill (Reps. Gottheimer and Moolenaar, now in committee) would require US-accessible platforms like Hugging Face and GitHub hosting models from China, Russia, Iran, or North Korea (DeepSeek, Qwen, Kimi, GLM) to collect verified KYC details (name, country, affiliation, email, phone) for web, CLI, or API downloads and retain IP/model logs for two years (superalesha).
>
> Derived-model scope and penalties: Uploaders of any "derived" artifact—explicitly including GGUF quantizations, fine-tunes, distillations, merges, and safety-stripping tools—would need government ID or beneficial-owner verification, with fines up to $50,000 per platform violation (superalesha). Speaking in Paris, Yann LeCun warned that combining open-weight download penalties with upstream publisher liability would effectively kill open-source AI (summary).
>
> Chip export legislation, diversion charges, and compute gaps:
>
> U.S. export bill &amp; Megaspeed: President Trump reportedly plans to let a China AI chip restriction bill (S.6088) become law without signing it, despite White House warnings that it could escalate Taiwan risks; critics highlighted Anthropic's lobbying for the bill (kimmonismus, thdxr). Separately, Singapore prosecutors filed criminal charges against Megaspeed in the Nvidia GPU diversion scandal (nytimes).
>
> Researcher compute disparity: Nathan Lambert noted Chinese labs match US engineering talent but remain severely compute-constrained, contrasting their clusters with reports of OpenAI researchers accessing ~5,000 H100-equivalents on demand (a16z).
>
> Top tweets (by engagement)
>
> @thsottiaux (~44.4K): Announces another Codex usage-limit reset while mocking Anthropic's telemetry test.
>
> @WildVariable01 (~31.7K): Detailed breakdown of the 136-field "Umber Finch" telemetry report in Claude Desktop and CLI logging.
>
> @OpenAIDevs (~22.5K): Codex Cloud launches live iPhone and iPad app building and previews without Xcode.
>
> @MilesCranmer (~19.2K): 154-byte MNIST classifier (95% accuracy, weights included) discovered with GPT-6.3 Astra and PySR.
>
> @TokenGremlin (~16.5K): Walkthrough of how a banned user uncovered Umber Finch and Anthropic's confirmation.
>
> @choblin29 (~12.3K): Report that Anthropic used Martin Steinegger's open-source Foldseek for a patent while Claude blocks his vaccine-design prompts.
>
> @OfficialLoganK (~12.1K): Upcoming free Google AI Studio deployments directly from third-party coding agents.
>
> @GergelyOrosz (~10.6K): Uninstalling Claude Desktop over Anthropic's covert, remotely decrypted telemetry module.
>
> AI Reddit Recap
>
> /r/LocalLlama + /r/localLLM Recap
>
> 1. Low-VRAM LLM Inference Breakthroughs
>
> Qwen4-35B at 160 tok/s and 512K real context on a 12GB RTX 3060 + SATA SSD. I forked Strata and removed fast-math (Activity: 420): A solo fork of Strata v0.2.37 claims Qwen4-35B-A3B inference on a 12GB RTX 3060 + SATA SSD at 160.8 tok/s pooled decode after removing all --use_fast_math CUDA flags, using precise FP/bit-exact AVX2 IQ3_S checks, and optimizing CUDA/WDDM/I/O paths; public artifacts include the MIT 37-file patch, DFlash2 drafter weights, and an llm-bench receipt. Key reported results: 137.1 tok/s overall with xhigh thinking on, 0.59s TTFT, 86.6/100 quality; HumanEval 89.0% pass@1 with thinking off; and “real” filled context throughput of 99.5 tok/s @128K, 91.7 tok/s @256K, and 78.4 tok/s @511,995 tokens with 0 WDDM evictions. The most unusual implementation claim is a 100% SATA SSD Engram path for a 15.4GB Q5_1 Engram table using Windows FILE_FLAG_NO_BUFFERING overlapped direct I/O, keeping all 16 heads off RAM/VRAM with only a small throughput drop (151.6 vs 158.0 tok/s) while freeing 5.37 GiB RAM; the author also trained a universal DFlash2 drafter for $2.89 on 1x H100, but local Ryzen 5 3600 verification overhead erased the speculative

## 来源说明

当前保存的是 RSS 或来源节选，不代表原文全文。请以原始来源为准。

> 「要点解读」由 AI Stack 依据上方已保存内容整理，不代表来源的完整表述；标注「推测：」的判断来自编辑，不是来源陈述。
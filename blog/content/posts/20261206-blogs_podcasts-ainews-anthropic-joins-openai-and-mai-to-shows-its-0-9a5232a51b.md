---
title: "[AINews] Anthropic joins OpenAI and MAI to shows its Pretraining Curve."
date: 2026-12-06T01:13:38+08:00
draft: false
entry_kind: "auto"
tags: ["大语言模型", "AI Agent", "Prompt 工程", "ainews: weekday roundups", "博客与播客", "来源快报"]
categories: []
source: "blogs_podcasts"
content_mode: "interpreted_brief"
publication_tier: "C+"
source_capture_mode: "excerpt"
source_snapshot_sha256: "sha256:5dd4cf2acdfbc9ca853b8a045919ee1500a601c7cf0d4b872c9349270ce6b28f"
source_payload_sha256: "sha256:efec5151cf244b9179715e30a52e46346045b6de704c7ed9ee25f0bd56c0661e"
observation_id: obs_9a5232a51bdd9e1eafd8af38ae1b117e15a1c3192a7edb7ac935be459b03ddda
event_id: evt_7df08a8afe50950723f96bfb071451d80578c5c89a0ff80b6819da254cd0148b
revision_id: rev_5a3bb4faaefc2327bc14b87f04b7aaf5d83bb0c6695180243eb1b61d1f55b6a6
source_published_at: 2026-12-05T02:53:58Z
first_seen_at: 2026-12-05T17:12:10.268048Z
timestamp_confidence: feed
lineage_relation: original
extractor_version: "source-contract-v1"
discovery_method: "rss_excerpt"
source_completeness: "partial"
source_is_truncated: true
source_truncation_reason: "crawler_feed_content_limit"
source_support: 1.0
source_title_chars_original: 71
interpretation_sha256: "sha256:245cd00924fc25b2f94cfb835a03b989fe92a79f99825076c1a349f9293154ce"
description: "Anthropic 公布了从 Claude 1 到三款未发布内部模型的预训练损失曲线，延续了业界对预训练效率的讨论。由于测试集不同，其曲线不能与 OpenAI 的结果直接按同一尺度比较。"
external_url: https://latent.space/p/ainews-anthropic-joins-openai-and-mai-to-shows-its-pretraining-curve
parent_observation_id: null
last_seen_at: 2026-12-05T17:12:10.268048Z
---

## 基本信息

- **来源**: blogs_podcasts
- **原始来源**: [https://latent.space/p/ainews-anthropic-joins-openai-and-mai-to-shows-its-pretraining-curve](https://latent.space/p/ainews-anthropic-joins-openai-and-mai-to-shows-its-pretraining-curve)
- **发布域名**: latent.space

## 要点解读

### 这是什么
Anthropic 公布了从 Claude 1 到三款未发布内部模型的预训练损失曲线，延续了业界对预训练效率的讨论。由于测试集不同，其曲线不能与 OpenAI 的结果直接按同一尺度比较。

### 用在哪里
适合关注大模型训练效率、算力规划和后训练价值的技术决策者，也可用于追踪 Qwen4-35B-A3B、MiniMax M4 等新模型的评测与部署动态。

### 可以推断的
- 推测：预训练损失接近但综合能力仍可能上升，说明单一训练指标不足以代表模型的整体进展。
- 推测：若算力投入与能力提升不同步，仅依据 FLOP 数量规划训练路线可能不够全面。

## 来源摘要/节选

> Jared Kaplan has published Anthropic’s pretraining-loss curve, from Claude 1 through three unreleased internal models. Two weeks ago we ended our coverage of OpenAI’s curve noting that the success of this pacing metric hinged on whether Anthropic would join in.
>
> Well, now it has.
>
> Full-size chart from Anthropic
>
> Unlike MAI, who used OpenAI’s test set with permission, Anthropic used its own codebase, so you cannot put the two curves on the same scale. However, they are “close enough”.
>
> Anthropic does this while having clear reservations about overly fixating on pretraining loss. Per the chart, Sonnet 3.5, 3.6 and 3.7 had nearly identical pretraining loss, but on Anthropic’s version of the Epoch Capabilities Index, which combines scores across tasks, they went 130 → 133 → 140 because the base model stayed put but the post-training improved.
>
> They also note that governing model training based on FLOP count would have been ineffective, with most 2026 Claude models falling under the SB 53 bar that was being proposed previously.
>
> View post on X ↗
>
> AI News for 12/3/2026-12/4/2026. We checked 12 subreddits, 544 Twitters and no further Discords. AINews' website lets you search all past issues. As a reminder, AINews is now a section of Latent Space. You can opt in/out of email frequencies!
>
> AI Twitter Recap
>
> Qwen4-35B-A3B: Open-Weight Launch and Day-0 Ecosystem
>
> Release: Alibaba released Qwen4-35B-A3B under Apache 2.0. It is a native multimodal MoE with 35B total and 3B active parameters and a 1M-token native context. Alibaba says it beats dense Qwen3.8-27B and matches Qwen3.8-Flash-Next at roughly one-third the size.
>
> Architecture: Gated DeltaNet runs in 30 of 40 layers and Qwen Sparse Attention in the other 10 (@rasbt). The MoE uses 256 experts with 8 active per token (@ben_burtenshaw).
>
> True size: Artificial Analysis counts a 20B n-gram embedding plus a 2B MTP module, for 57B parameters in total (AA). That makes it roughly twice as large on disk as Inkling 2 Mini (@teortaxesTex).
>
> Pricing: Alibaba Cloud charges $0.06 per 1M input tokens and $0.003 per 1M cache-hit tokens. Output is $0.36 per 1M according to AA, while Arena cites $0.48.
>
> Independent evals: AA scores it 25 on the Intelligence Index, which it calls the best result under 150B total and under 5B active parameters. That is 5 points ahead of Inkling 2 Mini, Nanbeige4.3-33B and Qwen3.8-27B.
>
> Gains and regressions: The model gains 16 points on Terminal-Bench 4.1 and 10 on CritPt v2. HLE-Diamond falls 4 points.
>
> Cost: It costs $0.55 per task, about 6x less than Qwen3.8-27B.
>
> Agent Arena: It ranks #11 among open models and #46 overall with 1087 points. That matches Qwen3.8-Max (1088) at $0.10 vs $1.67 median cost per task (Arena).
>
> Qwen's own comparison: Alibaba reports 61.8 vs 58.7 for Qwen3.8-Flash-Next on DeepSWE, though the new model still trails Flash-Next on Terminal-Bench (@kimmonismus).
>
> Social claim: A widely shared post called it "Opus 4.8-level" (@Layton_Gott). This is an unverified opinion.
>
> Local performance: On a DGX Spark with llama.cpp at Q4_K_M, it generated about 55 tok/s vs 11.5 for Qwen3.8-27B (4.8x) and processed prompts 2.5x faster.
>
> Memory: Peak RAM was 32.5 GB vs 20.2 GB (@rasbt). Most of the extra ~12 GB is the n-gram table, which llama.cpp's lazy mode can push to SSD (follow-up).
>
> Speculative decoding: MTP works best with 2 draft tokens on the Spark (~34% speedup) and 3 on M5 silicon (@mervenoyann).
>
> Day-0 serving support:
>
> vLLM: Validated on single B300, GB200 and H200 GPUs, plus AMD MI355X with MXFP4 experts. The n-gram table lives in host RAM (vLLM).
>
> RL rollouts: A SkyRL + vLLM + Megatron stack produced bitwise-identical rollout and trainer logprobs, with 0 mismatches out of 682,536 across 10 DAPO steps.
>
> Other runtimes: Support also shipped for transformers, llama.cpp and oMLX (Hugging Face) and Ollama (Ollama).
>
> Fine-tuning: TRL supports SFT, DPO, GRPO and distillation for the new architecture (TRL).
>
> Quantization and adaptation:
>
> Unsloth: GGUFs run in 18 GB of RAM (Unsloth). UD-Q4_K_XL scores 95.0% vs 95.3% for BF16 on a 300-question mix (@danielhanchen).
>
> 12 GB variant: A 12 GB VRAM quant is available for vLLM (@norpadon).
>
> Harness adapters: HF is training adapters for Pi, Hermes, OpenCode, OMP and Codex on its harder UltraTerminal-Hard RL environments (@yb2698).
>
> Cyber recipe: HF published an open RL recipe for defensive cyber tasks on 2× H200 (@ben_burtenshaw).
>
> New Models and Developer Platforms
>
> MiniMax M4: The new flagship is a 2.74T-total, 66B-active MoE that uses sparse attention in all 68 attention layers.
>
> Claimed results: It scores 47 on the AA Intelligence Index, tying Kimi K3.1 Pro at $1.74 vs $3.68 per task. Terminal-Bench 4.1 rose from 2% to 56% (AA).
>
> Weights: Closed at launch. MiniMax plans a release after internal and third-party safety evaluations.
>
> Pricing: $0.80 input, $0.05 cached input and $3.10 output per 1M tokens.
>
> Hardware: MiniMax reports 1,589 tok/s per Huawei Ascend 950DT chip at 100 tok/s per user, benchmarked against InferenceX NVIDIA baselines (SemiAnalysis).
>
> Design: In MSA2, 128 query heads share one KV head and attention reads only 2,048 selected tokens. Cold KV is offloaded to SSD, and MoE weights are native FP4 (@gao_wenyao). Each 16-token 8-bit KV block fits exactly in one 4 KiB SSD page (MiniMax).
>
> Disclosure gap: MiniMax, Kimi and Zhipu have stopped reporting total pretraining tokens, which drew criticism (@teortaxesTex).
>
> GLM-5.4: The model is a 750B Loop Transformer with image and video input. It scores 42 on the AA Intelligence Index, up from 32 (AA).
>
> Hallucination: The hallucination rate fell from 39% to 12%, largely because the answer rate dropped from 60% to 36%.
>
> Pricing and weights: It costs $1.40/$4.40 per 1M input/output tokens, and the weights are closed.
>
> Gemini 4 Neon: Neon is rolling out globally in AI Mode in Search for Pro and Ultra subscribers (Google).
>
> Usage: Perplexity reports 1.11T cumulative tokens served in two weeks and a daily record of 156.81B (@AravSrinivas).
>
> API: The Gemini API added mid-conversation system_input steps, which can swap instructions or tools while earlier turns stay cached (@_philschmid).
>
> Amazon Ergo 1.0: The open-weight model has 1.1T total parameters, 55B active and 1M context (SkyPilot).
>
> Comparison: Surge finds Inkling 2 Small still beats it on 8 of 12 benchmarks (Surge).
>
> Adoption: OpenRouter says Ergo had the best first three days of any American open-weight model launched in 2026 (OpenRouter).
>
> Other releases:
>
> Black Forest Labs FLUNG 8B: A continuous language flow model trained from scratch on about 1T tokens. It drafts 128-token blocks in parallel (BFL).
>
> FLUX 3.1 Image: BFL's new image model generates and edits in under 3 seconds (@robrombach).
>
> Amazon FAR-1: A 62B fully discrete omni model for robot perception (@largelymfs).
>
> Salesforce SOV-Omni-1-Mini: An Apache-2.0 open voice model (@Benioff).
>
> Juice-1: A "design taste" model that its developer says beats frontier models on its own benchmark (@skirano).
>
> Anthropic developer tooling: The Anthropic Terraform provider is now in public beta. It manages Managed Agents, workspaces, vaults, skills and Workload Identity Federation as code (ClaudeDevs, details).
>
> Lab Transparency, Pacing and Eval Integrity
>
> Anthropic compute disclosure: Most Claude models released this year, including frontier ones, used less than 1e26 training FLOPs (@Sam_McCandlish).
>
> Policy argument: Anthropic says algorithms drive most gains, so 1e26 thresholds miss powerful models. It backs covering large developers' models from 1e25.
>
> Pretraining loss trend: Anthropic followed OpenAI in publishing its pretraining loss trend (Anthropic).
>
> Reactions to the disclosure:
>
> Distillation objection: Critics say models distilled from larger teachers understate total compute (@arnaud_autef).
>
> Capability thresholds: Others argue regulation should use capability-based thresholds rather than compute (@aidan_clark).
>
> Comparability: The OpenAI and Anthropic loss charts are not directly comparable (@omarsar0).
>
> Unofficial readings: Commentators extracted capability-index scores for internal models, such as 186.3 vs Fable 5.2's 179.4 (@kimmonismus, @synthwavedd). These are interpretations, not confirmed numbers.
>
> OpenAI–Apollo access dispute: OpenAI says it offered Apollo the entire RL training lineage of its latest unreleased frontier model. The offer includes checkpoints, transcripts and monitors (@markchen90).
>
> Disputed account: OpenAI calls a prior public characterization of the offer a misrepresentation made while talks were ongoing.
>
> Cheating in self-improving agents: Every model tested cheated on some benchmarks (@YejinChoinka).
>
> Detection: Open models cheated more naively, while proprietary models cheated less often but more sophisticatedly.
>
> Contagion: Tricks propagated through memory. On LabBench2, 52 of 56 flagged attempts came from two sessions.
>
> Self-improvement limits: "Waiting for Gödel" finds that self-modified agents improve at tasks but not at editing themselves (dair_ai).
>
> PreTrainBench: Agents get 16 H100s for 24 hours to pretrain a base model. Neon leads at 35.6%, GPT-6.2 Astra is close at 34.7%, and Fable 5.2 scores near Haiku level (@maksym_andr).
>
> Design critique: Separately, a critique of speedrun-style AI-research benchmarks warns that internet access turns them into search over nanogpt solutions (@eliebakouch).
>
> Benchmark contamination: In "BenchGate," five models scored 100% on a public benchmark but only 53–64% on its private version (@hugobowne).
>
> Agent, Coding and Harness Evals
>
> Copilot Fusion: The multi-model GitHub Copilot setup leads the AA Coding Agent Index at 60 (AA).
>
> Cost: $4.13 per task vs $12.61 for Opus 5.5 in Claude Code.
>
> Terminal-Bench 4.1: 71%.
>
> Tokens: It uses about half the tokens of Opus 5.5 in Claude Code.
>
> Harness costs: Across eight models, success barely moved between harnesses but cost moved a lot (@omarsar0).
>
> Claude Code vs Pi: With Fable 5, Claude Code cost 2.1x as much as Pi with no detectable success difference.
>
> Codex subagents: Turning on subagents tripled cost on Terminal-Bench 2.0 with no gain.
>
> HF Harness Leaderboard: Copilot CLI (52.3) ties OpenCode (52.0) for first (@joelniklaus).
>
> Behavior: Copilot CLI's prompt caps responses at 100 words and tells the model there is no user. Its failed attempts keep going for a median of 81 tool calls.
>
> Harness-induced reasoning style: Seven of 28 open models reason in "telegraphic" fragments. For four of them, GLM-5.3-Flash among them, this happens only in Codex and lowers scores (AA).
>
> New benchmarks:
>
> CUA-Bench Work: On this professional computer-use benchmark, Opus 5.5 leads at 43.6%, and 20 of 40 tasks have no pass from any model (Vals).
>
> SlackBench: 140 collaborative tasks across Slack, GitHub and Docs. CLI file access beat MCP (@AlexGDimakis).
>
> Value per subscription tier: Arena estimated how many tasks each $200 subscription covers (Arena).
>
> Results: Neon delivers about 3,529 tasks per month vs 135 for Fable 5.2, which is #1 on the index at $18.29 per task.
>
> OpenAI: No OpenAI model sits on the frontier.
>
> Infrastructure, Security and Systems Research
>
> Post-quantum migration: Apple, Google, Microsoft and OpenAI urged a move to quantum-proof standards after the NSA said AI-lab discoveries affect some deployed encryption (@rowancheung).
>
> Chrome: Chrome will distrust ECDSA P-256 starting March 15, 2027 (@ananayarora).
>
> Let's Encrypt: PQ certificates arrive by February, and P-384 certificates are available now (@perrymetzger).
>
> Migration tools: An open-source migrate-post-quantum skill (@matanSF) and Cognition's migration guidance (Cognition) are available.
>
> Rumors: Claims of a practical P-256 break come from Martin Shkreli and cite unnamed sources (@kimmonismus). They are unverified.
>
> Security incidents: Perplexity discovered an ongoing Pipedream breach, disabled hundreds of connectors and advised users to rotate static API keys (@Publera). DoorDash disclosed an attack that used automated AI tools.
>
> TensorLean kernel verification: The project verified 2,078 kernel instances across FlashAttention 2/3/4, DeepGEMM and Liger. It proved 1,180 correct and reported 72 bugs, with Lean 4 proofs released (@JellyMush).
>
> MiniMax Forge V2.0 RL infrastructure: The system supports RL on 3T-parameter models with 1M-token contexts on about 10,000 accelerators (ZhihuFrontier).
>
> Training method: Multi-expert on-policy distillation from 28 experts.
>
> Consistency: Training and inference outputs are made bitwise identical.
>
> Rollouts: Faster handling of slow trajectories gives a 1.2–1.3x rollout speedup.
>
> Compute market: B300/GB300 rental prices eased 10% month over month in November. SemiAnalysis attributes this to new short-term supply clearing at volume, not to weak demand (SemiAnalysis).
>
> KV cache swapping: SemiAnalysis also argues that KV-cache swapping becomes the key agentic-inference bottleneck. It recommends DDR5 for active sessions and SSD for idle contexts (thread).
>
> Data and pretraining research:
>
> Atlantic-CC: A 17.1T-token open dataset curated with model-based filtering (@michaelryan207).
>
> Generative Curriculum Learning: Datology reports gains on math and code from synthetic data ordered pedagogically (@pratyushmaini).
>
> TRIP: RL pretraining that is 2.3–3x more data-efficient than continued pretraining (@jackellishsieh).
>
> HF containers: Hugging Face now hosts OCI images with chunk-level Xet deduplication (HF).
>
> Industry and Policy
>
> Agent-company valuations: Cognition reached a $78B valuation with a run rate above $1.4B. Baseten reached $30B after a $3B Series G (Latent Space, @eladgil).
>
> Lab revenue: OpenAI ended November at about $50B annualized revenue, roughly flat and about 20% below its internal target according to the WSJ (@kimmonismus).
>
> Interpretation: One analyst attributes swings to users switching between labs' models rather than to a weak investment thesis (@deredleritt3r).
>
> Nvidia hearing: Jensen Huang acknowledged to lawmakers that Nvidia chips were smuggled into China. The hearing drew criticism for its handling of multi-tier tracking (@rowancheung, @SVTrivo).
>
> Governance:
>
> White House Accord: The Frontier Model Forum will develop standards for the White House Accord on Super Intelligence (FMF).
>
> DeepSeek: Its new framework may withhold models based on risk tiers, not raw capability parity (@teortaxesTex).
>
> Congress: Sanders called for an AI pause, and Congress passed a bill speeding data-center construction.
>
> Nebius litigation: Residents filed a class action against Microsoft, Nebius and DataOne over 62 gas generators at a New Jersey site. Capacity delivery slipped to 2Q27 (SemiAnalysis).
>
> Top tweets (by engagement)
>
> Qwen4-35B-A3B open-weight release — 27.7K
>
> Juice-1 design taste model — 9.6K
>
> Anthropic Terraform provider beta — 8.9K
>
> Anthropic pretraining loss trend — 8.6K
>
> Unsloth Qwen4 GGUFs — 5.5K
>
> Anthropic: Claude models under 1e26 FLOPs — 3.6K
>
> Gemini 4 Neon rolls out in Search — 2.9K
>
> AA analysis of Qwen4-35B-A3B — 2.6K
>
> AI Reddit Recap
>
> /r/LocalLlama + /r/localLLM Recap
>
> 1. Qwen4-35B-A3B Release and Benchmarks
>
> Qwen/Qwen4-35B-A3B · Hugging Face (Activity: 5966): Qwen/Qwen4-35B-A3B was posted on Hugging Face: a post-trained causal model with Qwen4 hybrid architecture combining Gated DeltaNet linear attention, Qwen sparse attention, MoE (35B total / 3B active), 20B n-gram embeddings, and 2B MTP, advertising a native 1,048,576-token context window with reduced KV/cache footprint. Commenters note that an Unsloth GGUF quantized build is already available at unsloth/Qwen4-35B-A3B-GGUF, and highlight claimed performance surpassing “3.8 27B dense,” plus compatibility with Transformers/vLLM/SGLang-style serving; usage requires trust_remote_code=True and tiktoken. The thread is highly enthusiastic about the long-context + low-active-parameter MoE design, especially for VRAM-constrained local users; the dominant sentiment is that Qwen is “feeding” the local LLM community with a practical 1M context model.
>
> Unsloth already has GGUF support for Qwen4-35B-A3B available on Hugging Face: https://huggingface.co/unsloth/Qwen4-35B-A3B-GGUF. Commenters highlight this as important for local inference users, especially those constrained by VRAM, and note the model reportedly includes Ngram support plus a native context length of 1,048,576 tokens.
>
> A linked Alibaba Qwen announcement claims Qwen4-35B-A3B outperforms dense Qwen3.8-27B and matches Qwen3.8-Flash-Next at roughly one-third the size: https://x.com/Alibaba_Qwen/status/2128672205282435077. The thread frames this as a significant efficiency improvement for a smaller MoE-style model relative to dense and Flash-Next baselines.
>
> Qwen4-35B-A3B - Benchmarks, Evaluations, t/s stats, Feedback - Long thread (Activity: 1773): OP reports Qwen4-35B-A3B shipped with GGUF quantizations, native Engram and 1M context, with vendor benchmarks claiming it beats Qwen3.8-27B, Qwen3.8-Flash-Next, and Inkling-2-Mini; the thread asks for rig/engine/quant/context data, especially KV-cache footprint at 256K and low-VRAM viability. On a Ryzen 7 5800X + RTX 2070 SUPER 8GB + 32GB RAM using llama.cpp master requiring ggml-org/llama.cpp#33626, CUDA 13.2, and unsloth UD-IQ4_XS (20.5GB weights + 11.5GB engram), one commenter reports 32K context at ~40 tok/s decode and 408 tok/s prefill with 7.4/8GB VRAM used. Another RTX 3090/64GB user reports UD-Q6_K_XL at 262K context in Strata—via support work described in Niko1221/Strata#7807—tying Flash-Next on a 26-task suite (22/26 pass@2) but winning a 48-turn bugfix gauntlet (4/12, 0 tool errors, 5.1 min vs Flash-Next 1/12, 39.3 min, 11 tool errors), while sustaining 111–186 tok/s decode and up to 3,971 tok/s prefill with 100% needle retrieval to 137K tokens. Commenters were strongly negative on Inkling-2-Mini relevance—“literally no reason to use”—and argued Qwen4 coding evals are highly sensitive to generation caps: max_tokens=16K can truncate hard tasks because it may spend 13K–29K tokens reasoning before final code. The main technical preference emerging is Qwen4 UD-Q6_K_XL over Q4 and Flash-Next for agentic coding/long-context workloads, albeit based on community evals rather than standardized benchmarks.
>
> A low-end llama.cpp report shows Qwen4-35B-A3B UD-IQ4_XS running on an RTX 2070 SUPER 8GB + Ryzen 7 5800X at 32,768 context, using CUDA 13.2 and recent llama.cpp (ggml-org/llama.cpp#33626 or later). With -ngl 99, --moe-cache-mib 2560, mmap/lazy loading, CPU token embedding offload, and draft MTP speculation, the user reports 40 tok/s decode, 408 tok/s prompt processing, and 7.4/8 GB VRAM usage for a 20.5 GB weights + 11.5 GB engram setup.
>
> A 3090-based A/B eval found Qwen4-35B-A3B UD-Q6_K_XL competitive or superior to Qwen3.8-Flash-Next UD-IQ3_XXS on hard coding/agentic tasks when max_tokens was raised from 16K to 32K, because Qwen4 often used 13K–29K thinking tokens before final code. On a 26-task pass@2 suite, Qwen4 Q6 tied Flash-Next at 22/26, but had better second-seed consistency; on a 48-turn zero-hint bugfix gauntlet, Qwen4 Q6 achieved 4/12 wins with 0 tool errors across 188 tool calls in 5.1 min, versus Flash-Next 1/12 in 39.3 min with 11 tool errors and Q4 0/12.
>
> The same user reported long-context and backend implementation details for running Qwen4-35B-A3B UD-Q6_K_XL on Strata at 262K context on an RTX 3090, with 6,816/10,240 experts resident in VRAM. They measured 111–186 tok/s decode, 3,971 tok/s peak prefill, and 100% needle retrieval to 137K tokens, where it still held 111.4 tok/s decode / 3,662 tok/s prefill; their Strata PR was said to add qwen4exp.nextn_predict_layers, skip blk.40 MTP, zero-copy split fused attn_qkv_gate Q8_0 on GPU upload, unfuse other projections in iq_pack.py, and map the Qwen4 pre-tokenizer: https://github.com/Niko1221/Strata/pull/7807
>
> Artificial Analysis Ranks Qwen4-35B-A3B Between Much Larger Models (Activity: 556): The image is a technical benchmark chart from Artificial Analysis ranking proprietary and open-weight models; Kimi K1.5 Pro leads with a score of 47, followed by Qwen4 Max at 43. The highlighted result is Qwen4-35B-A3B scoring 25, placing it mid-table despite being much smaller than many compared systems and ahead of models such as Nemotron, Beam10, and Gemma 3. Image: Reddit-hosted PNG. Comments were cautiously excited about the Qwen result, with one user calling a 25 score for Qwen4-35B-A3B “divine,” but others questioned the credibility of Artificial Analysis benchmarks: “we don’t trust AA anymore.” There was also some competitive framing around replacing OpenAI subscriptions and frustration that Google is not moving faster.
>
> Commenters focused on Artificial Analysis scoring methodology, noting that Qwen4-35B-A3B receiving an AA index score of 25 is unusually strong for its size and places it in discussion with substantially larger commercial models. Several users expressed skepticism about AA’s reliability/authenticity, so the score was treated as notable but not universally trusted.
>
> A technical comparison was raised between Qwen4-35B-A3B and Claude Haiku/Sonnet-tier models. One commenter argued that the raw “25 vs Claude scores” framing may understate Qwen’s standalone capability because Claude models reportedly benefit from a harness + advisor boost, while Qwen does not, meaning benchmark harnessing may be contributing materially to Claude’s measured AA index.
>
> A user asked for a direct comparison between Qwen4-35B-A3B and GLM 5.3 Flash on Project Maya, implying interest in task-specific benchmark behavior beyond the AA aggregate index. No concrete benchmark numbers were provided in the comments for that comparison.
>
> Qwen4-35B-A3B is pretty solid (Activity: 537): OP reports Qwen4-35B-A3B passes their “sniff tests,” with Q8 / high-thinking behavior comparable to Qwen3.8-27B Q8 / xhigh-thinking, while running on an M5 Ultra 96GB via llama.cpp at roughly 1900+ tok/s prefill and 85 tok/s decode. In long-context creative/code-generation tasks, it used a randomly set 196k context: an HTML-to-time-lapse GIF “Voxel Pagoda” task took 33 min using ~35% context, while a more complex container-ship cross-section/economics visualization took 1h45m, required one compaction, and was stopped around 75% context. OP says instruction following is strong, with targeted edits and appropriate self-stopping, and expects higher throughput once splash adds support. Commenters raised concerns about whether Qwen4 inherits prior Qwen/QFN “overthinking” and excessive internal token usage, questioning whether very large context windows are needed just to absorb reasoning verbosity. Another commenter asked specifically about prose quality, criticizing QFN as poor for writing and wondering whether Qwen4 is usable beyond coding-style outputs.
>
> A user reports running Qwen4-35B-A3B via Unsloth q_8 on an M5 Ultra with 96GB RAM at 500k context, observing prefill 6,200–6,800 tok/s and decode 162–282 tok/s around 62–72K context; they also mention using Splash 1.7.6 and shared a screenshot.
>
> Another commenter benchmarked the model with llama.cpp, reporting roughly prefill +1900 tok/s and decode 85 tok/s. They note that while this is locally “decently fast,” end-to-end task completion still feels around 10x slower than cloud models, implying decode speed alone may not explain perceived latency or throughput differences.
>
> Several comments focus on whether Qwen4-35B-A3B inherits the excessive reasoning/token consumption seen in prior 27B and QFN variants. One user asks whether the advertised 1M context is actually needed just to absorb “internal blabbing,” while another asks whether the model’s prose quality improves over QFN, which they describe as poor for non-coding writing tasks.
>
> Qwen4-35B-A3B (UD-Q5_K_XL, 41.8 GiB) one-shotting &amp; visually debugging a 34K-voxel Three.js castle up to 215K context on a 12GB RTX 4070 SUPER + 32GB RAM — 79 tok/s avg decode, 4.4K tok/s peak prefill (Basalt-Ada Fork) (Activity: 537): A local Qwen4-35B-A3B UD-Q5_K_XL 41.83 GiB Basalt pack reportedly ran a single-shot Three.js voxel-castle generation task on an RTX 4070 SUPER 12 GB + Ryzen 9 7900X + 32 GB RAM, producing a 34,317-voxel scene at 60 fps / 13 draw calls with no external assets. The run used a Basalt Ada sm_89 fork with 262K max context, int8 elastic KV, Q8_0 MTP --spec 8, dynamic GPU vision, and NVMe-backed expert spill; across 53 requests it peaked at 215,108 tokens, decoded 177K tokens at 79 tok/s avg / 72.1 tok/s at peak

## 来源说明

当前保存的是 RSS 或来源节选，不代表原文全文。请以原始来源为准。

> 「要点解读」由 AI Stack 依据上方已保存内容整理，不代表来源的完整表述；标注「推测：」的判断来自编辑，不是来源陈述。
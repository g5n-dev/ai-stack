---
title: "NeurIPS 2026 Preview: alphaXiv’s Top 100 Papers of 2026"
date: 2026-12-07T05:53:18+08:00
draft: false
entry_kind: "auto"
tags: ["AI Agent", "生成式 AI", "Prompt 工程", "博客与播客", "来源快报"]
categories: []
source: "blogs_podcasts"
content_mode: "interpreted_brief"
publication_tier: "C+"
source_capture_mode: "excerpt"
source_snapshot_sha256: "sha256:856eee9a779e4835fb5830a9fe7855d5534e84f68404bc35f846bbd39fe923bd"
source_payload_sha256: "sha256:629994b57a4c3643c66a13c69292785bf0fe1d6ae43b56a895464ab37c536aae"
observation_id: obs_b8e046f8f19eeeee3e1acdabb0d5f0958059a5c4e5798cdc1defa5914ec0646a
event_id: evt_0915fb1151c8e655b595e9da7783d72731703333cbbc3e57fb0711ea6ca7ab5c
revision_id: rev_2e5dccb6beaa727ace5144e4327dccf135df65e96a39aab69a6a1b3c6d14c05d
source_published_at: 2026-12-06T05:37:01Z
first_seen_at: 2026-12-06T21:51:58.271622Z
timestamp_confidence: feed
lineage_relation: original
extractor_version: "source-contract-v1"
discovery_method: "rss_excerpt"
source_completeness: "partial"
source_is_truncated: false
source_support: 1.0
source_title_chars_original: 55
interpretation_sha256: "sha256:41c8ab7e650dc3069fd3c0de335f67bfe61bf3764471f779495b0a44758ec762"
description: "这是 alphaXiv 团队对 NeurIPS 2026 候选论文的盘点，内容依据读者选择与研究者反馈，介绍年度关注的 100 篇论文及其筛选方法。重点涵盖递归智能体、后训练、推理加速、模型架构、可解释性、扩散模型与机器人世界模型。"
external_url: https://latent.space/p/neurips_2026_preview_alphaxiv_s_top_100_papers_of_2026
parent_observation_id: null
last_seen_at: 2026-12-06T21:51:58.271622Z
---

## 基本信息

- **来源**: blogs_podcasts
- **原始来源**: [https://latent.space/p/neurips_2026_preview_alphaxiv_s_top_100_papers_of_2026](https://latent.space/p/neurips_2026_preview_alphaxiv_s_top_100_papers_of_2026)
- **发布域名**: latent.space

## 要点解读

### 这是什么
这是 alphaXiv 团队对 NeurIPS 2026 候选论文的盘点，内容依据读者选择与研究者反馈，介绍年度关注的 100 篇论文及其筛选方法。重点涵盖递归智能体、后训练、推理加速、模型架构、可解释性、扩散模型与机器人世界模型。

### 用在哪里
适合 AI 研究者、工程师和论文选读者快速了解 NeurIPS 2026 的研究热点，并寻找智能体、长上下文处理、训练与推理优化等方面的阅读线索。

### 可以推断的
- 推测：递归语言模型、循环变换器和单次生成等主题受到关注，说明如何用更多计算换取能力或如何降低推理成本可能是重要研究方向。
- 推测：内容横跨模型、推理、可解释性与机器人等多个方向，能为读者建立技术全景，但深入理解仍需结合对应论文。

## 来源摘要/节选

> What we’re reading from a year of recursive agents, self-distillation, and faster inference.
>
> At NeurIPS last year, we talked with the alphaXiv team about finding good papers and making it easier to try the work behind them. For NeurIPS in Sydney this year, we caught up with Rehaan Ahmad, Daniel Kim, and Lino Le Van to ask what they’d actually go back and read from 2026.
>
> The team started with readership on alphaXiv, then asked researchers what the numbers had missed. For the conference program, browse alphaXiv’s NeurIPS 2026 paper index.
>
> We started with everyone’s picks. Rehaan chose Finetuning with Sampling, a fresh look at how far supervised fine-tuning can go. Lino picked LeJEPA for its approach to learning representations. Daniel picked Recursive Language Models, which lets a model inspect long inputs with code. swyx had the same pick. Vibhu chose MiMo-V2.6 for its multi-teacher distillation and the team’s public look at a large RL run.
>
> In this episode
>
> Recursive Language Models and long inputs
>
> Finetuning with Sampling and how to choose training examples
>
> Diffusion drafting in DFlash and load-aware verification in DSpark
>
> Looped transformers and when to stop reasoning
>
> DeepSeek-V4.1-Flash and smaller KV caches
>
> The Dead Salmons test for interpretability methods
>
> One-pass generation and continuous latent diffusion
>
> Fast-WAM’s towel-folding experiment
>
> OpenResearch for running and tracking experiments
>
> Paper highlights from the episode
>
> We went through alphaXiv’s list category by category and talked about what stood out. A few are highlighted below.
>
> Agents
>
> Daniel’s Recursive Language Models pick lets a model break up a long prompt and spend more compute on the hard parts. Recursive Language Models
>
> Post-training
>
> Rehaan’s Finetuning with Sampling pick asks how far supervised fine-tuning can go when expert examples are reshaped to be closer to what the model would produce on its own. Finetuning with Sampling
>
> Inference
>
> Rehaan pairs DFlash, which uses diffusion to draft tokens, with DSpark, which adjusts how much to verify as the server gets busy. DFlash · DSpark
>
> Architectures
>
> Rehaan singles out two looped-transformer papers. Fixed-Point Reasoners explores when to stop looping, and How Much Is One Recurrence Worth? asks how much capacity you gain by reusing a layer. Fixed-Point Reasoners · How Much Is One Recurrence Worth?
>
> Open models
>
> Lino thought DeepSeek-V4.1-Flash deserved a major version bump, pointing to the causal encoder–decoder and the much smaller KV cache. DeepSeek-V4.1-Flash
>
> Interpretability and safety
>
> Lino’s Dead Salmons pick asks whether interpretability methods still find convincing patterns in an untrained network. Mind Viruses asks which ideas stick and spread when agents share memory. The Dead Salmons of AI Interpretability · Mind Viruses
>
> Diffusion and flow
>
> swyx highlights Continuous Latent Diffusion Language Model for planning text in a continuous representation. Lino picks Generative Modeling via Drifting, which moves work into training so the generator can sample in one pass. Continuous Latent Diffusion Language Model · Generative Modeling via Drifting
>
> Robotics and world models
>
> Rehaan singles out π₀.₇ for transfer across robot tasks. Lino uses Fast-WAM’s towel-folding experiment to explain why video helps during training even when the robot skips generating future frames while acting. π₀.₇ · Fast-WAM
>
> We close with what the team is building next for people who want to run and track their own experiments. OpenResearch
>
> From the pod and Paper Club
>
> We’ve covered a few of the same papers and benchmarks on the Latent Space pod and at Paper Club.
>
> On the pod. Recursive Language Models with coauthor Alex Zhang · Terminal-Bench with creators Alex Shaw and Mike Merrill · ARC-AGI-3 preview with ARC Prize’s Greg Kamradt
>
> At Paper Club. Recursive Language Models · Reinforcement Learning via Self-Distillation · Self-Distilled Reasoner in Everything Distillation · DeepSeek-V4 launch discussion
>
> Chapters
>
> 00:00 Cold open
>
> 00:22 Welcome, intros &amp; 2026 top picks
>
> 02:19 The paper deluge &amp; Top 100 methodology
>
> 14:30 Agents, Recursive Language Models &amp; alphaXiv profiles
>
> 21:52 Reasoning, self-distillation &amp; Finetuning with Sampling
>
> 37:59 Inference, kernel agents &amp; diffusion drafters
>
> 49:53 Architectures: looped transformers, mHC &amp; Mamba-3
>
> 54:25 Open models: DeepSeek-V4.1-Flash &amp; Xiaomi MiMo-V2.6
>
> 59:00 Interpretability &amp; safety: Dead Salmons to Mind Viruses
>
> 1:06:25 Diffusion &amp; flow models: Cola DLM &amp; Drifting
>
> 1:12:03 Robotics &amp; world models: π₀.₇, Fast-WAM &amp; Dyna
>
> 1:20:46 OpenResearch, Society of AI Scientists &amp; wrap

## 来源说明

当前保存的是 RSS 或来源节选，不代表原文全文。请以原始来源为准。

> 「要点解读」由 AI Stack 依据上方已保存内容整理，不代表来源的完整表述；标注「推测：」的判断来自编辑，不是来源陈述。
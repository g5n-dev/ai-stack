---
title: "Top 100 Papers of 2026 — NeurIPS 2026 Preview with alphaXiv"
date: 2026-12-06T21:28:56+08:00
draft: false
entry_kind: "auto"
tags: ["AI Agent", "生成式 AI", "Prompt 工程", "博客与播客", "来源快报"]
categories: []
source: "blogs_podcasts"
content_mode: "interpreted_brief"
publication_tier: "C+"
source_capture_mode: "excerpt"
source_snapshot_sha256: "sha256:fea86c5b8f79c5cfdd1cc87c3a719f59f103e25770d8f19ff048f88dad5a1a6b"
source_payload_sha256: "sha256:70908ce7836df1152abb03c59ec4d8e56cfff2b669fff6471c8626bf4119955a"
observation_id: obs_4eb518c8702337dbd0e77ef7a03bfe6213e94b2761156ddbdd6f452176ee0884
event_id: evt_f1c16fa3a22c2c7a1883fab6808d48db336b287117a15c8dc3ea024d90fa0928
revision_id: rev_91403cc4a792e578a06bfbd8a9818cfb45bcbb1883ea0d2c1b295426425145da
source_published_at: 2026-12-06T05:37:01Z
first_seen_at: 2026-12-06T13:27:33.556783Z
timestamp_confidence: feed
lineage_relation: original
extractor_version: "source-contract-v1"
discovery_method: "rss_excerpt"
source_completeness: "partial"
source_is_truncated: false
source_support: 1.0
source_title_chars_original: 59
interpretation_sha256: "sha256:a83d5ecfe3e7fe5208d9ab6b469ce40ed824e8d1be80c2c553a395a8b8ed9b22"
description: "这是 NeurIPS 2026 的论文精选预览，邀请五位从业者各推荐一篇，最终形成四组推荐，并按智能体、后训练、推理、架构、可解释性、扩散模型和机器人等方向介绍代表论文。内容还提供可搜索的 2026 论文索引，方便按主题、篇幅、引用量和社交平台讨论度筛选。"
external_url: https://latent.space/p/top_100_papers_of_2026_neurips_2026_preview_with_alphaxiv
parent_observation_id: null
last_seen_at: 2026-12-06T13:27:33.556783Z
---

## 基本信息

- **来源**: blogs_podcasts
- **原始来源**: [https://latent.space/p/top_100_papers_of_2026_neurips_2026_preview_with_alphaxiv](https://latent.space/p/top_100_papers_of_2026_neurips_2026_preview_with_alphaxiv)
- **发布域名**: latent.space

## 要点解读

### 这是什么
这是 NeurIPS 2026 的论文精选预览，邀请五位从业者各推荐一篇，最终形成四组推荐，并按智能体、后训练、推理、架构、可解释性、扩散模型和机器人等方向介绍代表论文。内容还提供可搜索的 2026 论文索引，方便按主题、篇幅、引用量和社交平台讨论度筛选。

### 用在哪里
适合准备 NeurIPS、规划论文阅读或寻找研究方向的研究者与 AI 从业者。页面同时充当配套索引，可用于快速了解推荐理由，并跳转阅读论文或观看注解视频。

### 可以推断的
- 推测：递归语言模型同时获得两位推荐者关注，可能因处理超长输入的方式具有较高讨论价值。
- 推测：按多个维度建立可筛选索引，可能比单纯按引用量排列更适合用于发现尚未广泛传播、但值得阅读的论文。

## 来源摘要/节选

> Which AI papers from 2026 are worth reading in full? We asked five people to bring one pick each. We got four papers. Daniel and swyx both picked Recursive Language Models.
>
> Explore all 100 papers in our 2026 Paper Index · Watch the annotated episode on YouTube when it goes live
>
> At NeurIPS last year, we talked with the alphaXiv team about finding good papers and making it easier to try the work behind them. Ahead of NeurIPS in Sydney, Vibhu and swyx caught up with Rehaan Ahmad, Daniel Kim, and Lino Le Van to ask what they’d actually go back and read from 2026.
>
> The team started with readership on alphaXiv, then asked researchers what the numbers had missed. We built a searchable companion to the episode so you can build your own reading list. Pick a topic like agent memory or GPU kernels, filter for short PDFs, or compare the most cited papers with the ones people discussed most on X. The NeurIPS tab shows which papers made the conference program. You can also browse alphaXiv’s NeurIPS 2026 paper index.
>
> Our four picks
>
> Rehaan chose Finetuning with Sampling, a fresh look at how far supervised fine-tuning can go. Lino picked LeJEPA for its approach to learning representations. Daniel picked Recursive Language Models, which lets a model inspect long inputs with code. swyx had the same pick. Vibhu chose MiMo-V2.6 for its multi-teacher distillation and the team’s public look at a large RL run.
>
> In this episode
>
> How an RLM reads a prompt too large for its context window
>
> Why the examples you sample can change how well fine-tuning works
>
> Diffusion drafting in DFlash and load-aware verification in DSpark
>
> Looped transformers and when to stop reasoning
>
> Why Lino would have called DeepSeek-V4.1-Flash “DeepSeek V5”
>
> The Dead Salmons test for interpretability methods
>
> One-pass generation and continuous latent diffusion
>
> How Fast-WAM learns from video and skips generating frames while folding a towel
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
> 00:19 Welcome and introductions
>
> 02:19 The paper deluge
>
> 14:43 Agents and reliability
>
> 22:09 Reasoning and post-training
>
> 38:36 Inference and systems
>
> 50:40 Architectures
>
> 55:22 Open models
>
> 59:57 Interpretability and safety
>
> 1:07:40 Diffusion and flow
>
> 1:13:24 Robotics and world models
>
> 1:22:13 The wrap and OpenResearch

## 来源说明

当前保存的是 RSS 或来源节选，不代表原文全文。请以原始来源为准。

> 「要点解读」由 AI Stack 依据上方已保存内容整理，不代表来源的完整表述；标注「推测：」的判断来自编辑，不是来源陈述。
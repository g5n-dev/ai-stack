---
title: "Reelvolve: Recursively Self-Evolving Code-Video Agents"
date: 2026-12-29T17:32:16+08:00
draft: false
entry_kind: "auto"
tags: ["AI Agent", "cs.AI", "ArXiv", "来源快报"]
categories: ["智能体与检索"]
source: "arxiv"
content_mode: "interpreted_brief"
publication_tier: "C+"
source_capture_mode: "abstract"
source_snapshot_sha256: "sha256:72afc893bc9a2fc93c21f607086a93205556b8b7744b23b86544f112e5d21ee2"
source_payload_sha256: "sha256:cc287838211dd695b7f7771c7a3585b591a1f43b2f43b9e3cb38344ffe44bdfb"
observation_id: obs_311b51e52634863e6ac6969addab86f88190ecd2cd2b24ff2d1476940f6ba299
event_id: evt_a64191f81e8225990a64af071fb85fcee56dd6fa8a5d4aaf4023973437a1a457
revision_id: rev_f9e78ca1de87a1f8472ac519e92333ed58a457eac3dee73d8868997a1fa627d2
source_published_at: 2026-12-28T18:59:43Z
first_seen_at: 2026-12-29T09:30:46.285427Z
timestamp_confidence: publisher
lineage_relation: original
extractor_version: "source-contract-v1"
discovery_method: "arxiv_api"
source_completeness: "abstract_only"
source_is_truncated: false
source_support: 1.0
source_title_chars_original: 54
interpretation_sha256: "sha256:f20fb702508bf743a14338bd68ef4b18a62d42f42d9ad63bd15035dd346cd40f"
description: "Reelvolve 是一种递归自我演化的“代码—视频”智能体框架，通过实验结果调整代码与视频模型之间的控制分工。它还会提出新基准 CVRSI-Bench，用于评估智能体持续改进场景构建和视频生成控制能力的效果。"
external_url: http://arxiv.org/abs/2612.45391v1
parent_observation_id: null
last_seen_at: 2026-12-29T09:30:46.285427Z
---

## 基本信息

- **来源**: arxiv
- **原始来源**: [http://arxiv.org/abs/2612.45391v1](http://arxiv.org/abs/2612.45391v1)
- **发布域名**: arxiv.org
- **分类**: cs.AI
- **作者**: Merrick Lei、Yujia Zhang、Longbin Ji 等

## 要点解读

### 这是什么
Reelvolve 是一种递归自我演化的“代码—视频”智能体框架，通过实验结果调整代码与视频模型之间的控制分工。它还会提出新基准 CVRSI-Bench，用于评估智能体持续改进场景构建和视频生成控制能力的效果。

### 用在哪里
该框架适用于需要精确控制角色动作、交互时序和场景内容的视频生成系统，尤其适合研究如何让代码逐步承担更细粒度控制的团队与方法开发者。

### 可以推断的
- 推测：把有效策略沉淀为可复用代码与知识，可能减少后续视频任务中手工设计控制规则的工作量。
- 推测：递归改进能否持续带来收益，可能取决于实验反馈是否可靠，以及系统能否妥善保留有效能力并避免退化。

## 来源摘要/节选

> Code-video agents use 3D programs to stage scenes and render proxy videos that guide video foundation models. However, collaboration between code and video models still faces the dual challenges of under-following and over-following. The generated video may deviate from the interaction timing specified in code while faithfully reproducing the proxy video's crude appearance. This makes it difficult to handcraft a general strategy for deciding what code should explicitly control, to what extent, and how to convey these constraints to the video model. Thus, we propose Reelvolve, a framework for recursively self-evolving code-video agents. Reelvolve extends the role of code from expressing creative intent for individual scenes to supporting controlled experiments on video generation and encoding evolvable production strategies shared across tasks. This allows the division of control between code and the video model to evolve with experience. Within a hierarchical program evolution space, the agent uses evidence from its own experiments to choose the granularity of its revisions. It can refine behavioral instructions, develop reusable tools, or restructure workflows to jointly improve scene construction and video conditioning. Through dual inheritance of programs and knowledge, Reelvolve preserves both validated production capabilities and insights gained during exploration. We further introduce CVRSI-Bench to evaluate recursive self-improvement in code-video agents. Experiments show that Reelvolve improves both spatiotemporal control and video quality through evolution. Its overall score exceeds that of the initial agent by 7.1% with MiniMax H3 and 6.0% with Seedance 2.5. Project page: https://reelvolve.github.io/

## 来源说明

当前保存的是来源摘要，不代表论文全文。请以原始来源为准。

> 「要点解读」由 AI Stack 依据上方已保存内容整理，不代表来源的完整表述；标注「推测：」的判断来自编辑，不是来源陈述。
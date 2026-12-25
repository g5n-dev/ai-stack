---
title: "RSIBench: Can AI Agents Improve Their Own Harnesses?"
date: 2026-12-26T01:44:39+08:00
draft: false
entry_kind: "auto"
tags: ["大语言模型", "AI Agent", "cs.CL", "ArXiv", "来源快报"]
categories: []
source: "arxiv"
content_mode: "interpreted_brief"
publication_tier: "C+"
source_capture_mode: "abstract"
source_snapshot_sha256: "sha256:781c269c67b6695f2494795dedbf6a98ce7d73d9a586cb40d4bcab4f05bc8d09"
source_payload_sha256: "sha256:74f5eaee84a4d52af71658255a11edee4420f501218d76665e154f10a56b5e4b"
observation_id: obs_ce5796a29b3b6b6092119e0a60b7b8cb7c57e68f59c6878a92d1b7b095f3e90d
event_id: evt_c1f85cec52db8e14a243f8725f2e1969ed148842163e8f0b01ba8f31c43c00c8
revision_id: rev_9eff03a005c9f9c4ba60662402607e8fe11a19fcdcd91033a5df65ebfcf1215f
source_published_at: 2026-12-24T18:59:37Z
first_seen_at: 2026-12-25T17:43:17.024056Z
timestamp_confidence: publisher
lineage_relation: original
extractor_version: "source-contract-v1"
discovery_method: "arxiv_api"
source_completeness: "abstract_only"
source_is_truncated: false
source_support: 1.0
source_title_chars_original: 52
interpretation_sha256: "sha256:28511805b24d5837945af1141960d2d561e4b88caaa8d35a1d52bed337b147ca"
description: "RSIBench 用于测试 AI 智能体能否迭代改进自己的 harness：模型权重保持不变，智能体根据任务轨迹修改 Pi harness，并在训练任务表现提升时保留新版本。评测重点是改进后的 harness 能否将收益迁移到未参与训练的任务。"
external_url: http://arxiv.org/abs/2612.41450v1
parent_observation_id: null
last_seen_at: 2026-12-25T17:43:17.024056Z
---

## 基本信息

- **来源**: arxiv
- **原始来源**: [http://arxiv.org/abs/2612.41450v1](http://arxiv.org/abs/2612.41450v1)
- **发布域名**: arxiv.org
- **分类**: cs.CL
- **作者**: Yuxuan Zhang、Haoxiang Cao、Weicheng Gu 等

## 要点解读

### 这是什么
RSIBench 用于测试 AI 智能体能否迭代改进自己的 harness：模型权重保持不变，智能体根据任务轨迹修改 Pi harness，并在训练任务表现提升时保留新版本。评测重点是改进后的 harness 能否将收益迁移到未参与训练的任务。

### 用在哪里
适用于递归自我改进、代理 harness 优化以及模型能力迁移评估。研究者可以用它比较不同模型在 Terminal、环境学习、软件工程和科学任务上的自我改进效果。

### 可以推断的
- 推测：仅在训练任务上取得提升，不足以证明智能体获得了可泛化的自我改进能力，保留任务上的表现同样关键。
- 推测：harness 改进效果可能具有明显的任务依赖性，跨领域迁移不能只依据总体平均分判断。

## 来源摘要/节选

> Recursive self-improvement (RSI) rests on a simple loop: an AI system improves itself, and each updated version repeats the process. As agent harnesses increasingly shape how language models use context, tools, and feedback, evolving those harnesses offers a plausible near-term way to realize this loop. But can today's agents improve their own harnesses? Do these gains generalize to unseen tasks? Which harness changes help? To answer these questions, we introduce RSIBench, a benchmark that tests whether agents can improve their own harnesses. At each round, an agent uses task trajectories to revise its open-source Pi harness, while the model weights remain fixed. If a harness revision improves performance on training tasks, it replaces the current harness. The agent then uses the revised harness to solve tasks and propose the next revision. Unlike most prior work, we evaluate the final harness on held-out tasks. We evaluate seven models on 100 tasks across Terminal, Environment Learning, Software Engineering, and Science. We define RSI lift as the final harness's held-out score minus the initial harness's held-out score. Claude Opus 5 achieves an RSI lift of +8.33 percentage points (pp) across all held-out tasks. However, for GPT-5.5, the overall gain is small (+0.55 pp) and uneven: it improves on Science training tasks but loses 8.33 pp on held-out tasks, and cross-domain transfer varies across source-target pairs, underscoring the importance of evaluating RSI on held-out tasks. Overall, RSIBench provides an empirical testbed for a concrete step toward RSI: whether a model can revise its own harness under an inherited loop and generalize those gains to unseen tasks. Code and data are available on the project page: https://rsigym.org/

## 来源说明

当前保存的是来源摘要，不代表论文全文。请以原始来源为准。

> 「要点解读」由 AI Stack 依据上方已保存内容整理，不代表来源的完整表述；标注「推测：」的判断来自编辑，不是来源陈述。
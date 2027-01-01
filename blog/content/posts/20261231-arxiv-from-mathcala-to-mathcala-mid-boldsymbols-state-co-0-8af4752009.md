---
title: "From $\\mathcal{A}$ to $(\\mathcal{A} \\mid \\boldsymbol{s})$: State-Conditioned Optimization Algorithm Design with Large Language Models"
date: 2026-12-31T10:41:46+08:00
draft: false
entry_kind: "auto"
tags: ["大语言模型", "cs.AI", "ArXiv", "来源快报"]
categories: ["模型与学习"]
source: "arxiv"
content_mode: "source_brief"
publication_tier: "C"
source_capture_mode: "abstract"
source_snapshot_sha256: "sha256:3df7e7be7750df675c875ca6560389ada151d6e0375b0036545f0a5736a6c211"
source_payload_sha256: "sha256:19dac1f11d70f4f13196095e6ebe15d12861eda0a7eb8f7c2184cac91ed09f58"
observation_id: obs_8af47520097f34763702a26229a11bd1096b507c37b8254b74974541d9825a54
event_id: evt_8037009aac1fc9ef5cd9694d38cb914701a4faf8907948194ea4ffc034d2626c
revision_id: rev_9f7fa361b4b35d649580c7fc936531185606e8c573aa314604169aec90d8fa06
source_published_at: 2026-12-30T05:04:38Z
first_seen_at: 2026-12-31T02:40:14.956564Z
timestamp_confidence: publisher
lineage_relation: original
extractor_version: "source-contract-v1"
discovery_method: "arxiv_api"
source_completeness: "abstract_only"
source_is_truncated: false
source_support: 1.0
source_title_chars_original: 133
description: "当前保存的是来源摘要，不代表论文全文。请以原始来源为准。"
external_url: http://arxiv.org/abs/2612.47763v1
reading_hint: {"digest": "c5690d70d002801be30f1078f7c5009327d6cb7cd8d1b341ccddf82e8e2fd2ac", "spans": [[0, 118]], "outline": {"problem": [786, 225], "result": [1190, 135]}}
parent_observation_id: null
last_seen_at: 2026-12-31T02:40:14.956564Z
---

## 基本信息

- **来源**: arxiv
- **原始来源**: [http://arxiv.org/abs/2612.47763v1](http://arxiv.org/abs/2612.47763v1)
- **发布域名**: arxiv.org
- **分类**: cs.AI
- **作者**: Hao Guo、Wenjie Qiu、Yue-Jiao Gong 等

## 来源摘要/节选

> Large language models (LLMs) have reshaped automated algorithm design by evolving executable solvers for optimization. Yet most existing approaches search for an unconditional algorithm $\mathcal{A}$ rather than a state-conditioned algorithmic policy that adapts to the evolving optimization state $\boldsymbol{s}$. Such fixed, monolithic solvers may have limited adaptability to unfamiliar landscapes, dimensions, or tighter budgets. We introduce $\text{Meta}^2$, a bilevel framework for co-learning a compact library of search operators and a state-conditioned algorithm design policy. This moves the LLM one level higher, from designing a single solver to evolving the algorithm design space within which the policy learns to select operators, allocate budgets, and tune parameters. Our design enables a single trained policy to tailor algorithms to individual problem instances and adapt them as the optimization state evolves, with a shared blackboard preserving search continuity across operator switches. $\text{Meta}^2$ achieves the highest mean score among 19 methods on all test suites, including two zero-shot transfer benchmarks, while averaging $0.31$ s per task at test time. These results demonstrate the potential of state conditioning to overcome the generalization limits of static LLM-generated algorithms.

## 来源说明

当前保存的是来源摘要，不代表论文全文。请以原始来源为准。

> 本页只呈现已保存的来源证据，不包含基于缺失正文的扩展推断。
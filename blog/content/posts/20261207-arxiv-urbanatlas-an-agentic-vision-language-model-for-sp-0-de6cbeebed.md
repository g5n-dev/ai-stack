---
title: "UrbanAtlas: An Agentic Vision-Language Model for Spatio-Temporal Reasoning in Dynamic Urban Sensing"
date: 2026-12-07T11:29:52+08:00
draft: false
entry_kind: "auto"
tags: ["AI", "cs.AI", "ArXiv", "来源快报"]
categories: []
source: "arxiv"
content_mode: "interpreted_brief"
publication_tier: "C+"
source_capture_mode: "abstract"
source_snapshot_sha256: "sha256:5c99586a7fe93a0630916f84c33f674aca75d76d106d507de52410e720987186"
source_payload_sha256: "sha256:ec57fb87e0c3dd122c6ced149bc0f57d298565f2a54d1028fc21a3b1196e7651"
observation_id: obs_de6cbeebed32950bcc63e5ba7caaa60a74debb2189a9b47bc59a4d912ef48bdc
event_id: evt_019ccd69d4317e04f5dae923ca110fef57453d95495d30cc54e2f981c231e4f7
revision_id: rev_acf2c44f258d2606eee77d9087ca583559ff8bfef350c70fd8184ae912eda634
source_published_at: 2026-12-04T14:13:15Z
first_seen_at: 2026-12-07T03:28:34.986483Z
timestamp_confidence: publisher
lineage_relation: original
extractor_version: "source-contract-v1"
discovery_method: "arxiv_api"
source_completeness: "abstract_only"
source_is_truncated: false
source_support: 1.0
source_title_chars_original: 99
interpretation_sha256: "sha256:50ceab3b093a07e4a6d6ce882eb605662615434df90b5d598f3c497a0e69f3ad"
description: "UrbanAtlas 是一种面向动态城市感知的智能体视觉语言模型，可联合处理地点、时间演化、视觉视角与社会经济信息，并借助虚拟工具生成结构化推理轨迹。"
external_url: http://arxiv.org/abs/2612.07530v1
parent_observation_id: null
last_seen_at: 2026-12-07T03:28:34.986483Z
---

## 基本信息

- **来源**: arxiv
- **原始来源**: [http://arxiv.org/abs/2612.07530v1](http://arxiv.org/abs/2612.07530v1)
- **发布域名**: arxiv.org
- **分类**: cs.AI
- **作者**: Tianhui Liu、Hetian Pang、Xin Zhang 等

## 要点解读

### 这是什么
UrbanAtlas 是一种面向动态城市感知的智能体视觉语言模型，可联合处理地点、时间演化、视觉视角与社会经济信息，并借助虚拟工具生成结构化推理轨迹。

### 用在哪里
它适用于城市变化分析、社会经济推理、空间定位与对应、空间顺序判断等任务，可服务城市研究者及遥感、街景分析相关团队。

### 可以推断的
- 推测：将多源时空数据转化为可调用工具的推理流程，可能提升复杂城市问答任务的可解释性。
- 推测：该模型在未见城市和外部基准上的泛化表现，值得关注其能否迁移到新的城市监测场景。

## 来源摘要/节选

> Cities continuously evolve across space and time, yet existing urban vision-language models mainly focus on static perception, single-time socioeconomic prediction, or isolated change understanding. This leaves dynamic urban sensing, which requires jointly reasoning over locations, temporal evolution, visual perspectives, and socioeconomic signals, largely underexplored. We introduce \textbf{UrbanAtlas}, an 8B agentic vision-language model for spatio-temporal reasoning in dynamic urban sensing. We first construct a large-scale Spatio-Temporal Sensing Dataset spanning satellite, street-view, and cross-view observations, with five task families covering socioeconomic reasoning, temporal evolution, spatial localization and correspondence, spatial ordering, and auxiliary visual reasoning. We then formulate these heterogeneous tasks as an agentic reasoning process with virtual tools, enabling the model to select and execute task-relevant reasoning operations and produce structured intermediate trajectories before reaching the final answer. To optimize such reasoning behaviors, we propose a Dynamic Process-Aware reward that jointly evaluates tool use, intermediate reasoning, output structure, and answer accuracy, while dynamically allocating credit across reward components and reasoning steps. Experiments show that UrbanAtlas achieves the strongest overall performance among all evaluated models, with an accuracy of 0.608 across the 12 evaluation settings, outperforming its Qwen3-VL-8B base model by 35.9\%. UrbanAtlas further exhibits strong transfer to unseen cities and zero-shot generalization to external urban benchmarks, demonstrating the effectiveness of agentic, structured, and process-aware reasoning for dynamic urban sensing.

## 来源说明

当前保存的是来源摘要，不代表论文全文。请以原始来源为准。

> 「要点解读」由 AI Stack 依据上方已保存内容整理，不代表来源的完整表述；标注「推测：」的判断来自编辑，不是来源陈述。
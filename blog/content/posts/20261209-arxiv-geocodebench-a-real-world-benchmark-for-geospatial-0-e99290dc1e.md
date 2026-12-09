---
title: "GeoCodeBench: A Real-World Benchmark for Geospatial Code Generation"
date: 2026-12-09T10:37:28+08:00
draft: false
entry_kind: "auto"
tags: ["大语言模型", "AI Agent", "cs.AI", "ArXiv", "来源快报"]
categories: []
source: "arxiv"
content_mode: "interpreted_brief"
publication_tier: "C+"
source_capture_mode: "abstract"
source_snapshot_sha256: "sha256:cbb3ebd28a36cde8041a985647bd24f66beb32cd23f125294f777a811e91ca4f"
source_payload_sha256: "sha256:e5bf725adeeeafee16b637d9a0954c62be4fcf6a20434e8812203492460e3256"
observation_id: obs_e99290dc1e71e407c412409fcd672c43629a8ae3c7cfb9e76477b819ce25f39d
event_id: evt_d73853f871acc5f7bfa2aa95351cf19ee89d3e4d48753f84e9f3915c3598865d
revision_id: rev_167683d3765b90c0eb853d1c471b8c7bd43744d9db9a9a4ab7a330c6df4cfcb7
source_published_at: 2026-12-08T03:10:07Z
first_seen_at: 2026-12-09T02:36:03.109965Z
timestamp_confidence: publisher
lineage_relation: original
extractor_version: "source-contract-v1"
discovery_method: "arxiv_api"
source_completeness: "abstract_only"
source_is_truncated: false
source_support: 1.0
source_title_chars_original: 67
interpretation_sha256: "sha256:091483f488b27d9a4278902f5b6b0772b11b82766e2dc796422739dd943ed972"
description: "GeoCodeBench 是一个面向真实地理空间代码生成任务的基准，汇集了源自真实开源项目的 178 个端到端任务。每个任务包含自然语言需求、真实地理空间数据、可复现的 Docker 环境及专用结果评估器。"
external_url: http://arxiv.org/abs/2612.12374v1
parent_observation_id: null
last_seen_at: 2026-12-09T02:36:03.109965Z
---

## 基本信息

- **来源**: arxiv
- **原始来源**: [http://arxiv.org/abs/2612.12374v1](http://arxiv.org/abs/2612.12374v1)
- **发布域名**: arxiv.org
- **分类**: cs.AI
- **作者**: Hao Zhou、Quanjun Zhang、Jingzhou Chen 等

## 要点解读

### 这是什么
GeoCodeBench 是一个面向真实地理空间代码生成任务的基准，汇集了源自真实开源项目的 178 个端到端任务。每个任务包含自然语言需求、真实地理空间数据、可复现的 Docker 环境及专用结果评估器。

### 用在哪里
它适用于评测大语言模型和代理框架完成完整地理空间数据处理流程的能力，也可用于复现实验、分析现有系统的能力边界。

### 可以推断的
- 推测：统一的输入、运行环境与评估器，可能便于不同模型和代理方案之间的横向比较。
- 推测：该基准或有助于推动面向地理空间科学代码生成的专门优化。

## 来源摘要/节选

> Large language models (LLMs) have made substantial progress in general code generation, yet their code-generation capabilities in scientific domains, particularly on real-world geospatial tasks, remain insufficiently evaluated. To address this gap, we introduce GeoCodeBench, a real-world benchmark for geospatial code generation. It comprises 178 end-to-end tasks reconstructed from real open-source projects and covers four core categories of geospatial applications. Each task provides a natural-language specification, real geospatial input data, and a reproducible Docker environment, together with a dedicated evaluator for validating the results. Models must generate code that completes the full processing workflow and produces the required geospatial data products. We evaluate 11 state-of-the-art LLMs and two agent frameworks. Even the best-performing model-agent configuration achieves a correctness pass rate below 58%, revealing clear limitations of current code-generation systems on real-world geospatial tasks. GeoCodeBench provides a reproducible testbed for identifying these capability boundaries, and we hope it will advance the development of LLMs and agents for scientific code generation, particularly in the geospatial domain.

## 来源说明

当前保存的是来源摘要，不代表论文全文。请以原始来源为准。

> 「要点解读」由 AI Stack 依据上方已保存内容整理，不代表来源的完整表述；标注「推测：」的判断来自编辑，不是来源陈述。
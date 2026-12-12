---
title: "MI-MMSearch: Multi-Image Vision Centric Benchmark for Multimodal Agentic Search"
date: 2026-12-12T15:44:46+08:00
draft: false
entry_kind: "auto"
tags: ["AI Agent", "计算机视觉", "cs.CV", "ArXiv", "来源快报"]
categories: []
source: "arxiv"
content_mode: "interpreted_brief"
publication_tier: "C+"
source_capture_mode: "abstract"
source_snapshot_sha256: "sha256:401032f5b7a85b3de1a70f7ed0508a0e013e0b139596e5376ce43d29ee4d2783"
source_payload_sha256: "sha256:784565336a87e669cfc2bebca921ae488fc3a4c22f5a1d6e73c20392cdca9ead"
observation_id: obs_4ed6f401031787eb73a2184b0385d8f7c7bf5e90f188f70059009a53fff2d4d6
event_id: evt_6bf50a47d69fe78175c130f808fe7dc50c3a9d6cf4bedf720abdfbfa594c2339
revision_id: rev_f3f59f9a358499fd06efa2e9d5898eebf598153ec7e3cb64e3e910158522084f
source_published_at: 2026-12-10T18:59:59Z
first_seen_at: 2026-12-12T07:43:11.872715Z
timestamp_confidence: publisher
lineage_relation: original
extractor_version: "source-contract-v1"
discovery_method: "arxiv_api"
source_completeness: "abstract_only"
source_is_truncated: false
source_support: 1.0
source_title_chars_original: 79
interpretation_sha256: "sha256:3873177445ba9270f147431ac1614881ff01b31ffa9db7a6605b8bbd421420bd"
description: "MI-MMSearch 是面向多模态智能体搜索的视觉中心基准，包含 339 个问题，覆盖单图、双图和三图场景，要求模型联合处理跨图像的视觉与文本证据及外部知识。"
external_url: http://arxiv.org/abs/2612.17347v1
parent_observation_id: null
last_seen_at: 2026-12-12T07:43:11.872715Z
---

## 基本信息

- **来源**: arxiv
- **原始来源**: [http://arxiv.org/abs/2612.17347v1](http://arxiv.org/abs/2612.17347v1)
- **发布域名**: arxiv.org
- **分类**: cs.CV
- **作者**: Kartik Narayan、Tian Cao、Zhen Yang 等

## 要点解读

### 这是什么
MI-MMSearch 是面向多模态智能体搜索的视觉中心基准，包含 339 个问题，覆盖单图、双图和三图场景，要求模型联合处理跨图像的视觉与文本证据及外部知识。

### 用在哪里
该基准可用于评估多模态搜索与深度研究系统在跨图像聚合、歧义消解、规划及工具调用方面的能力，也适用于比较不同智能体的多图推理表现。

### 可以推断的
- 推测：随着需要联合推理的图像数量增加，依赖单图或纯文本捷径的方案可能更难完成任务。
- 推测：该基准可为改进跨图像定位、规划和多模态工具使用提供评测参考。

## 来源摘要/节选

> Multimodal large language models (MLLMs) are now capable of leveraging external search tools for visual question answering. However, existing multimodal deep research systems still exhibit shallow multimodal reasoning. Current benchmarks typically rely on a single image, after which retrieval and reasoning proceed largely in the textual domain. Likewise, most data generation pipelines remain text-centric, using images primarily as retrieval cues rather than integral components of reasoning. This setup fails to capture challenges such as cross-image evidence aggregation, visual disambiguation, and reasoning over distributed visual context. To quantify these limitations, we introduce MI-MMSearch, a benchmark of 339 questions spanning 1-image, 2-image, and 3-image settings. Our tasks require joint reasoning over interconnected visual and textual evidence distributed across multiple images and external knowledge sources, preventing reliance on single-image or text-only shortcuts. The evaluations of state-of-the-art multimodal search agents on our benchmark reveals significant performance degradation as image cardinality increases, exposing failures in cross-image grounding, planning, and multimodal tool use. These findings highlight the need for deeper integration of visual evidence in future MLLM-based research agents.

## 来源说明

当前保存的是来源摘要，不代表论文全文。请以原始来源为准。

> 「要点解读」由 AI Stack 依据上方已保存内容整理，不代表来源的完整表述；标注「推测：」的判断来自编辑，不是来源陈述。
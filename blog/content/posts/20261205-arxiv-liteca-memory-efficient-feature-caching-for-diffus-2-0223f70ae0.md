---
title: "LiteCa: Memory-Efficient Feature Caching for Diffusion Acceleration"
date: 2026-12-05T07:56:28+08:00
draft: false
entry_kind: "auto"
tags: ["生成式 AI", "计算机视觉", "cs.CV", "ArXiv", "来源快报"]
categories: []
source: "arxiv"
content_mode: "source_brief"
publication_tier: "C"
source_capture_mode: "abstract"
source_snapshot_sha256: "sha256:8ce1f5705a0d9dbe716173eeac0fe9577a1b73e8a429cdd6ecbe7b6b447fa2ea"
source_payload_sha256: "sha256:7e75cffdf40df7fc4526eb96bb2d02dd40828f8bbef6fc4561c568697c8e5b3e"
observation_id: obs_0223f70ae0017382e39d200c0f723bad96451c0ac21194bb4f725ad0eb359720
event_id: evt_01efdff9882ff2470a5f25749bbb6ba17f01829f67e6de8297ef2954e152354f
revision_id: rev_c42e0b7265388bd2d3e9e57d3e72ffc43d27284484101ada181bb150b8b75d6f
source_published_at: 2026-12-03T18:59:52Z
first_seen_at: 2026-12-04T23:55:07.353988Z
timestamp_confidence: publisher
lineage_relation: original
extractor_version: "source-contract-v1"
discovery_method: "arxiv_api"
source_completeness: "abstract_only"
source_is_truncated: false
source_support: 1.0
source_title_chars_original: 67
description: "当前保存的是来源摘要，不代表论文全文。请以原始来源为准。"
external_url: http://arxiv.org/abs/2612.06318v1
parent_observation_id: null
last_seen_at: 2026-12-04T23:55:07.353988Z
---

## 基本信息

- **来源**: arxiv
- **原始来源**: [http://arxiv.org/abs/2612.06318v1](http://arxiv.org/abs/2612.06318v1)
- **发布域名**: arxiv.org
- **分类**: cs.CV
- **作者**: Mian-Heng Shan、Cheng-De Fan、Cheng-Yu Yang 等

## 来源摘要/节选

> Feature caching accelerates Diffusion Transformers (DiTs) by reusing intermediate features across timesteps. Recently, forecasting-based methods have shown that module features evolve predictably across timesteps, enabling temporal extrapolation for feature forecasting. However, storing module-level features and their historical states introduces substantial cache memory overhead. To solve this problem, we propose LiteCa, a training-free and plug-and-play memory-efficient feature caching framework. We observe that the Adaptive Layer Normalization (AdaLN) modulation parameters exhibit a low-rank structure, enabling LiteCa to build a more compact cache representation with an adjustable rank for different memory budgets. We further introduce Test-Time Correction to improve generation quality without changing the original forecasting method. Experiments on recent DiT models show that LiteCa reduces feature-cache memory by 90-99% compared with module-level caching, while improving both inference speed and generation quality and achieving state-of-the-art performance. Project page: https://samynhn.github.io/LiteCa/

## 来源说明

当前保存的是来源摘要，不代表论文全文。请以原始来源为准。

> 本页只呈现已保存的来源证据，不包含基于缺失正文的扩展推断。
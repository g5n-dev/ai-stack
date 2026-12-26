---
title: "RUA-R1: Scaling Reinforcement Learning across Heterogeneous Simulators for Robot-Use Agents"
date: 2026-12-26T11:00:12+08:00
draft: false
entry_kind: "auto"
tags: ["大语言模型", "AI Agent", "cs.RO", "ArXiv", "来源快报"]
categories: []
source: "arxiv"
content_mode: "source_brief"
publication_tier: "C"
source_capture_mode: "abstract"
source_snapshot_sha256: "sha256:c1b27471263c651f9b02671a15e145f44478c4a00bf8c7a6b477b5dca5928887"
source_payload_sha256: "sha256:9f702c83cdbf31d12f7a8fc5f589730c31ca8965d16edf2be055d606319b8b31"
observation_id: obs_7ac2c18afdbf77daadfabca2e9307082fc676e0985e0e88e57c71f31240fde04
event_id: evt_5d2c6853ad2a54d1ccfa31c69309d39884984fe30724e34eff724c8e98542d94
revision_id: rev_46cac53fdaa49d397d608c5ea63de95fd1156da2ff06986f5c01af3284172ab0
source_published_at: 2026-12-24T18:58:11Z
first_seen_at: 2026-12-26T02:58:24.275141Z
timestamp_confidence: publisher
lineage_relation: original
extractor_version: "source-contract-v1"
discovery_method: "arxiv_api"
source_completeness: "abstract_only"
source_is_truncated: false
source_support: 1.0
source_title_chars_original: 91
description: "当前保存的是来源摘要，不代表论文全文。请以原始来源为准。"
external_url: http://arxiv.org/abs/2612.41437v1
parent_observation_id: null
last_seen_at: 2026-12-26T02:58:24.275141Z
---

## 基本信息

- **来源**: arxiv
- **原始来源**: [http://arxiv.org/abs/2612.41437v1](http://arxiv.org/abs/2612.41437v1)
- **发布域名**: arxiv.org
- **分类**: cs.RO
- **作者**: Zhexuan Xu、Yuchen Yan、Zuojun Li 等

## 来源摘要/节选

> Recent advances in robot-use agents (RUAs) show that vision-language models can learn manipulation via online reinforcement learning (RL) without costly teacher demonstrations. Yet scaling tasks within a single simulator still shares one physical model; training across simulators introduces variations in appearance, dynamics, and embodiment that complicate exploration and training, but can improve generalization. We introduce RUA-R1, a generalist RUA trained from Qwen3.8-27B via online RL alone across 13,890 scenarios spanning seven simulators, five physics engines, and ten robot embodiments. To support learning at this scale, RUA-Harness enables cross-embodiment exploration through 3D geometric perception, action chunking, and a shared coordinate frame; RUA-Infra balances asynchronous rollouts despite a 20x episode-duration skew; and DAGPO (Decoupled Asynchronous Group Policy Optimization) pairs asynchronous optimization with a progressive frontier curriculum. Our central finding is that simulator diversity changes how physical generalization scales with experience. At a fixed update budget, training on more simulators improves sample efficiency and transfer. As interaction scales, uniform training in fixed domains plateaus, whereas pairing broader simulator and task coverage with frontier sampling sustains gains across unseen perturbations, simulators, and embodiments. Across LIBERO, LIBERO-PRO, RoboLab-120, and RoboTwin 2.0, RUA-R1 reaches 80.0% average success (+60.1 percentage points over Qwen3.8-27B), achieving 89.0% on LIBERO and 88.3% on zero-shot LIBERO-PRO while preserving general multimodal, math, and coding capabilities. RUA-R1 transfers zero-shot to four single- and dual-arm physical robot platforms, matching GPT-6 Astra in paired trials with up to a 3.1x end-to-end speedup.

## 来源说明

当前保存的是来源摘要，不代表论文全文。请以原始来源为准。

> 本页只呈现已保存的来源证据，不包含基于缺失正文的扩展推断。
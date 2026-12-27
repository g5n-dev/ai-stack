---
title: "MO-GEPA: Pareto-Aware Multi-Objective Search in Reflective Text Evolution"
date: 2026-12-27T08:44:30+08:00
draft: false
entry_kind: "auto"
tags: ["Prompt 工程", "cs.AI", "ArXiv", "来源快报"]
categories: []
source: "arxiv"
content_mode: "source_brief"
publication_tier: "C"
source_capture_mode: "abstract"
source_snapshot_sha256: "sha256:2cbb4b5afc74fbf1b9228205ebfb5942967d639e83c7944ab85766378ebf9db2"
source_payload_sha256: "sha256:35b1f2786f8a82e5fbb25be4112df5693a2bfb4356b1e5f84bdf5c6dc5ccd177"
observation_id: obs_26eeb9917b9ee11122aca45d387c819108da5be391c69f448803262c97a07316
event_id: evt_cb84812b9fa77bc8f337d06ef00aac3591274c4c104c2f554a304e99e0b65ec4
revision_id: rev_2a439179f0546a644b9eeaefc3c1e5d7034387dac5bf4ace0672850d71a3f797
source_published_at: 2026-12-24T18:55:17Z
first_seen_at: 2026-12-27T00:43:26.712988Z
timestamp_confidence: publisher
lineage_relation: original
extractor_version: "source-contract-v1"
discovery_method: "arxiv_api"
source_completeness: "abstract_only"
source_is_truncated: false
source_support: 1.0
source_title_chars_original: 73
description: "当前保存的是来源摘要，不代表论文全文。请以原始来源为准。"
external_url: http://arxiv.org/abs/2612.41428v1
parent_observation_id: null
last_seen_at: 2026-12-27T00:43:26.712988Z
---

## 基本信息

- **来源**: arxiv
- **原始来源**: [http://arxiv.org/abs/2612.41428v1](http://arxiv.org/abs/2612.41428v1)
- **发布域名**: arxiv.org
- **分类**: cs.AI
- **作者**: Shabnam Hassani、Amin Nikanjam、Soroosh Shahtalebi

## 来源摘要/节选

> Large language models are highly sensitive to prompt design, motivating reflective optimization methods that automate prompt refinement. Recent approaches such as GEPA use natural-language reflection to diagnose failures and propose prompt mutations. However, practical optimization often involves competing objectives, such as maximizing task accuracy while minimizing inference cost. We propose Multi-Objective GEPA (MO-GEPA), which extends GEPA's Pareto-based optimization with Pareto-aware candidate selection and a diversity-aware archive to discover and retain distinct accuracy--cost trade-offs. Unlike cost-aware methods such as MO-CAPO, which rely on template-based crossover and rephrasing, MO-GEPA generates mutations through reflection on execution feedback. Evaluations across three tasks and two open-weight models show that all three MO-GEPA variants achieve better noisy R2 (nR2) and optimistic and pessimistic hypervolume than MO-CAPO and NSGA-II-PO in five of six model--dataset settings. The diversity-aware archive retains 36% fewer prompts than the full candidate-pool front while preserving 99.2% of its training-set hypervolume on average. Its selected prompts also remain non-dominated on test data in 12 of 18 runs, compared with 7 for the Pareto-based variant. Furthermore, selecting the highest-accuracy prompt from each front achieves accuracy within 0.03 of single-objective GEPA at 2.3-9.2x lower inference cost. These results highlight the potential of reflective prompt evolution for multi-objective optimization and demonstrate the value of diversity preservation in producing compact, practical accuracy--cost trade-offs.

## 来源说明

当前保存的是来源摘要，不代表论文全文。请以原始来源为准。

> 本页只呈现已保存的来源证据，不包含基于缺失正文的扩展推断。
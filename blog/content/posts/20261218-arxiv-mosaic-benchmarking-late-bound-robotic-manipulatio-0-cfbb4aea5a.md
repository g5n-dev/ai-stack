---
title: "MOSAIC: Benchmarking Late-Bound Robotic Manipulation"
date: 2026-12-18T07:39:17+08:00
draft: false
entry_kind: "auto"
tags: ["AI Agent", "cs.RO", "ArXiv", "来源快报"]
categories: []
source: "arxiv"
content_mode: "source_brief"
publication_tier: "C"
source_capture_mode: "abstract"
source_snapshot_sha256: "sha256:11125e6d8a4ec8a819df327deb90c7f04c627f569e0d89b22eeceee608c6075f"
source_payload_sha256: "sha256:7adb796d15ae89784cdbdb1b77125d1de2f940becf11e58a44d492d399fbdfe0"
observation_id: obs_cfbb4aea5ab21a5c28fdf1adcebc9787368e562db1464d5ed65ba2aa6fd69539
event_id: evt_faa6e43af8edc2e1f9b62c931ad60072cc2aba56e13df91cd38aeeb20ca1a7cf
revision_id: rev_34f35fbb24b72a1a0cee2d0ab8b8778aa018608f358592bdd74b1478213319fd
source_published_at: 2026-12-16T18:59:31Z
first_seen_at: 2026-12-17T23:37:53.318939Z
timestamp_confidence: publisher
lineage_relation: original
extractor_version: "source-contract-v1"
discovery_method: "arxiv_api"
source_completeness: "abstract_only"
source_is_truncated: false
source_support: 1.0
source_title_chars_original: 52
description: "当前保存的是来源摘要，不代表论文全文。请以原始来源为准。"
external_url: http://arxiv.org/abs/2612.27226v1
parent_observation_id: null
last_seen_at: 2026-12-17T23:37:53.318939Z
---

## 基本信息

- **来源**: arxiv
- **原始来源**: [http://arxiv.org/abs/2612.27226v1](http://arxiv.org/abs/2612.27226v1)
- **发布域名**: arxiv.org
- **分类**: cs.RO
- **作者**: Tingyi Yang、Yinghua Zhou、Hao Gu 等

## 来源摘要/节选

> Humans often experience daily events without knowing which details a later request will need. Motivated by this, we formulate late-bound manipulation, where a robot collects experience before receiving its task instruction. In this setting, the current observation alone is insufficient, and only a task-dependent part of history is useful. Existing memory policies typically process the full history, yet more history is not better. Irrelevant past events distract execution while driving up GPU memory use and latency. To this end, prior methods commonly compress the entire history, which is lossy and drops fine details before the task is known. To study this problem, we introduce MOSAIC, a benchmark that pairs a shared history and starting state with different later instructions, along with ground-truth annotations of the relevant events. We further introduce ReWAM, a sparse-retrieval framework for world-action modeling, with three baselines (ReWAM-Native, ReWAM-Sup, and ReWAM-Agent). Each baseline retains detailed visual history in memory and reads a few task-relevant chunks at inference. Experiments show that full-history conditioning works for simple tasks, whereas temporal, relational, and trajectory tasks benefit from selective recall. Controlled interventions further separate failures in finding past evidence from failures in using it, while sparse access keeps inference latency nearly constant over long histories.

## 来源说明

当前保存的是来源摘要，不代表论文全文。请以原始来源为准。

> 本页只呈现已保存的来源证据，不包含基于缺失正文的扩展推断。
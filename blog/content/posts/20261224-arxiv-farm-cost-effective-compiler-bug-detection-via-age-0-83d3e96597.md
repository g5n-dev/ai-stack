---
title: "FARM: Cost-Effective Compiler Bug Detection via Agentic Reasoning and CPU Co-Allocation"
date: 2026-12-24T04:41:04+08:00
draft: false
entry_kind: "auto"
tags: ["大语言模型", "AI Agent", "cs.PL", "ArXiv", "来源快报"]
categories: []
source: "arxiv"
content_mode: "source_brief"
publication_tier: "C"
source_capture_mode: "abstract"
source_snapshot_sha256: "sha256:6476d46efff7472900a5f0a4b5c1c40a183ffd7c838c44c440a26dbcfa97d2b9"
source_payload_sha256: "sha256:805604d360d4a5eb4cef76a894ca4306be79eaa8f4b8e22a5cc3db79190fd09d"
observation_id: obs_83d3e96597c7e0242bec6576396bb5122f94b1af2ee87a4b10ee3ddccbd2ad58
event_id: evt_51e0492501bdfb70466bb1193b05ad86462dac555910d97864c960f0d8b0d1be
revision_id: rev_e7b5c80bddaba533776202b0a77e38e4a8ea08c4c018f207c5c7ec52c2fab16d
source_published_at: 2026-12-22T18:56:53Z
first_seen_at: 2026-12-23T20:39:46.985182Z
timestamp_confidence: publisher
lineage_relation: original
extractor_version: "source-contract-v1"
discovery_method: "arxiv_api"
source_completeness: "abstract_only"
source_is_truncated: false
source_support: 1.0
source_title_chars_original: 87
description: "当前保存的是来源摘要，不代表论文全文。请以原始来源为准。"
external_url: http://arxiv.org/abs/2612.37731v1
parent_observation_id: null
last_seen_at: 2026-12-23T20:39:46.985182Z
---

## 基本信息

- **来源**: arxiv
- **原始来源**: [http://arxiv.org/abs/2612.37731v1](http://arxiv.org/abs/2612.37731v1)
- **发布域名**: arxiv.org
- **分类**: cs.PL
- **作者**: Zhiyang Chen、Fan Long、Zhendong Su

## 来源摘要/节选

> LLM coding agents excel at compiler wrong-code testing, where a deterministic C program free of undefined behavior prints different outputs at -O0 and -O3. Yet scaling these agents exposes a sharp throughput paradox: naive CPU offloading cuts token cost substantially and raises candidate volume 3.6x, yet finds fewer distinct valid bugs than standalone Claude Code because validity collapses from 68% to 22%. We show that this paradox arises because expensive LLMs write new generators dynamically while CPU execution remains an essential physical check whose feedback is sparse, delayed, and noisy with undefined behavior. We formulate this two-level orchestration problem and present FARM, a decoupled compiler-testing framework combining soft-doubling Thompson Sampling, validity-gated scheduling, event-triggered builder callbacks, and four-level lazy online deduplication. Across 28 paired dual-rater GCC runs, decoupled short-context execution consistently cuts per-run LLM cost by 42%-47% compared to standalone Claude Code. In our 16-run end-to-end comparison, 2-worker FARM leads every arm under exact single-commit bisection in mean yield, cross-run bug union, and cost per valid bug (\$2.84 vs. \$13.16 for standalone Claude Code), though small-sample variance remains wide. Across our project, our agents filed 218 real-world bug reports (156 confirmed, 68 fixed), including 107 GCC wrong-code reports (87 confirmed, 36 fixed), 71 LLVM reports (44 confirmed, 15 fixed), and 40 reports across Solidity compilers, SMT solvers, and the formally verified C compiler CompCert (2 fixed).

## 来源说明

当前保存的是来源摘要，不代表论文全文。请以原始来源为准。

> 本页只呈现已保存的来源证据，不包含基于缺失正文的扩展推断。
---
title: "Sapience: A Hybrid Architecture for Long-Context Reasoning and Continual Learning"
date: 2027-01-02T00:45:11+08:00
draft: false
entry_kind: "auto"
tags: ["长上下文", "cs.LG", "ArXiv", "来源快报"]
categories: ["智能体与检索"]
source: "arxiv"
content_mode: "source_brief"
publication_tier: "C"
source_capture_mode: "abstract"
source_snapshot_sha256: "sha256:4a7e9a5140f29b4bc60ed33e6af36980c237af52653bf54ba99358dcb828a81b"
source_payload_sha256: "sha256:8ff04f1a289361aee71e7b6288849f8617019f93401371a40aef0e16d3f8cdc5"
observation_id: obs_2b345482ee1ee66f742fcf18ef00feaaf39db2198032e09433479473d51410f3
event_id: evt_66362b9906eeffa924e72437ff2bb9612816662eea1cea411a1a29b8d12ca49b
revision_id: rev_866aaddac9d092fad804989d4bca766fe961fe5c84d07c0fc6dd462885bc4de1
source_published_at: 2026-12-31T18:45:25Z
first_seen_at: 2027-01-01T08:15:06.496360Z
timestamp_confidence: publisher
lineage_relation: original
extractor_version: "source-contract-v1"
discovery_method: "arxiv_api"
source_completeness: "abstract_only"
source_is_truncated: false
source_support: 1.0
source_title_chars_original: 81
description: "当前保存的是来源摘要，不代表论文全文。请以原始来源为准。"
external_url: http://arxiv.org/abs/2612.51130v1
reading_hint: {"digest": "7b7e98844fec932a490b380743de2ca3502dd86a44383efb4baaf4c7717229a4", "spans": [[270, 232], [580, 239]], "branches": [["20260811-juejin-浅析大模型推理十二篇之kv-cache-2-773af8d622", "6918cd6ad67440029890b6c2c2203f584df9f663e18f5e5c048afb25a39bb69d", "长上下文"], ["20260726-juejin-长上下文时代rag-还有必要吗-从企业级实践出发的深度分析-0-86be526e69", "86f4a30862b45374f4f2b96d6debf31cd8341e6c17528f5c5906e78ad3aabf7e", "长上下文"], ["20260716-juejin-人类如何利用超长上下文与-ai-协作-0-7948c0b3cd", "512676cb90ca157b4033d36d234d2da8e751fdafd1ea1fb2fadb3d89d8f0e30d", "长上下文"], ["20260610-juejin-模型越来越强我们还需要-agent-工程吗-从价值重估到-harness-实践-0", "718ed61263069527c3cb5aba22e815c37ded5dd53db73de5b0fa3ea5745dd908", "长上下文"], ["20260302-arxiv_ai-memory-caching-rnns-with-growing-memory-5", "6707356d559a15702726a1793eb7f38ba7bf3be40a9fd3349bb953f83bc76254", "长上下文"], ["20260228-juejin-一天一个开源项目第36篇evermemos-跨-llm-与平台的长时记忆-os让-agent-会记忆-2", "5f35fee26033966e0db90e24713d39029dfb5de773eb1ed098c3d2f0c9709930", "长上下文"], ["20260226-arxiv_ai-dysco-dynamic-attention-scaling-decoding-for-long--8", "c17ee9505ab1a6d9434a290a32df9f95b3fdcb981cd771621d6d5dbf38993e37", "长上下文"], ["20260206-arxiv_ai-rrattention-dynamic-block-sparse-attention-via-per-7", "1490def74e704910f77e97bc1f42b259ca5bd6e18c4b9f641c8acbd678efc2b2", "长上下文"]], "article": {"version": "source-article-v1", "spans": [[1332, 60], [1393, 76], [1470, 180], [1651, 257]], "breaks": [3, 4], "relations": [[1, "comparison", 36, 6]], "digest": "00c7309d2b30ed608650e19f9754bbad85644b201c6d90d757367b8194a2dd32"}}
parent_observation_id: null
last_seen_at: 2027-01-01T08:15:06.496360Z
---

## 基本信息

- **来源**: arxiv
- **原始来源**: [http://arxiv.org/abs/2612.51130v1](http://arxiv.org/abs/2612.51130v1)
- **发布域名**: arxiv.org
- **分类**: cs.LG
- **作者**: Oliver Zahn

## 来源摘要/节选

> Frontier models meet long inputs by widening the context window. Complementary learning systems theory predicts that a transformer alone is incomplete: like a neocortex without a hippocampus, one substrate cannot serve both fast episodic recall and slow generalization. In Sapience, a replaceable transformer reader works beside a persistent, versioned store that keeps what it has read, records which facts replaced which, selects the few facts each question needs and supplies weight-update material. The theory is an analogy for testable predictions, with no anatomical claim. With the reader fixed, ~700 tokens from the store instead of a ~959K-token raw window lift 3-hop accuracy from 34.4% to 66.7%, mostly through fact extraction at ingest (all extracted facts: 67.8%; BM25+dense over them: 60.0%, 3 draws, n.s. vs the store). On one benchmark selection holds ~82% from 2M to 1B tokens (3 seeds at 2M-10M, n=100/scale/seed). The store's record of which value replaced which beats naive relevance retrieval by +40.4pp on real Wikipedia revision histories. In an internally pre-registered design, replay from the store (phase-1 training rows verbatim) cuts forgetting in two-phase LoRA of &lt;=8B models by 47.0pp without hurting acquisition (+6.7pp; 97.5% lower bound +0.3pp paired, -0.2pp independent; post hoc 5pp margin). Generic replay keeps stale values (14/81 superseded probes). Current-only replay cut it to 0/81, unlike a volume-matched control (13.6%). On 11 retrieval-class tasks of RULER 128K, selection ties full-context reading with one matched reader and leads on the full response with a second (+3.9 pts, 95% CI [+1.6, +6.2]). The architecture also predicts where memory should not help or should stay off, both confirmed by the in-window tie and a lesion study in which all six brain-inspired memory features always on cost up to 47.2pp of P@1, while per-query routing gains 13-31pp.

## 来源说明

当前保存的是来源摘要，不代表论文全文。请以原始来源为准。

> 本页只呈现已保存的来源证据，不包含基于缺失正文的扩展推断。
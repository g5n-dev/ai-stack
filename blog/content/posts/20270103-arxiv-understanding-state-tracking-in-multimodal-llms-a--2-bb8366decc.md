---
title: "Understanding State Tracking in Multimodal LLMs: A Study of Final-State Sufficiency in Graph Reasoning"
date: 2027-01-03T02:23:19+08:00
draft: false
entry_kind: "auto"
tags: ["多模态", "大语言模型", "cs.CL", "ArXiv", "来源快报"]
categories: ["模型与学习"]
source: "arxiv"
content_mode: "source_brief"
publication_tier: "C"
source_capture_mode: "abstract"
source_snapshot_sha256: "sha256:52a175017dee7c614a83f5984b877847399873c552c7034ed96d3ef8e0aadff0"
source_payload_sha256: "sha256:3ff48e52d8177d8b9f1e1c2d6d80526fc9a876a6fab6b56b281c1414804d67a9"
observation_id: obs_bb8366decc06bc86455401324e2632b23172862f736fa474314de7bec6577c83
event_id: evt_abb4f859e092dcb47bfbed6974011ee553ef1afaf57cfc50647e3f280dede430
revision_id: rev_296488d2be6071ec5761f6ca10b224bbdb6b9376f0e11824221aec12b845ef43
source_published_at: 2026-12-31T18:41:19Z
first_seen_at: 2027-01-01T08:15:06.496547Z
timestamp_confidence: publisher
lineage_relation: original
extractor_version: "source-contract-v1"
discovery_method: "arxiv_api"
source_completeness: "abstract_only"
source_is_truncated: false
source_support: 1.0
source_title_chars_original: 102
description: "当前保存的是来源摘要，不代表论文全文。请以原始来源为准。"
external_url: http://arxiv.org/abs/2612.51117v1
reading_hint: {"digest": "ec96776da6ed441f5627c3c0e1a714552e8064a1e4dab2d00732849a989ebef6", "spans": [[319, 158]], "article": {"version": "source-article-v1", "spans": [[0, 100], [101, 217], [319, 158], [478, 203], [682, 134], [817, 156], [974, 178], [1153, 184], [1338, 75], [1414, 98], [1513, 153], [1667, 80]], "breaks": [2, 4, 6, 9, 12], "relations": [[2, "method", 0, 12], [4, "setup", 0, 10]], "adapter": "105ea1038dd724636463545696d66e5c67001096ce485e90fd1467e1eeaefb18", "digest": "c4336cd176ca9ced3a5967f0341c0a7f5344e172732dfe08dab417817e531da3"}}
parent_observation_id: null
last_seen_at: 2027-01-02T00:00:00Z
---

## 基本信息

- **来源**: arxiv
- **原始来源**: [http://arxiv.org/abs/2612.51117v1](http://arxiv.org/abs/2612.51117v1)
- **发布域名**: arxiv.org
- **分类**: cs.CL
- **作者**: Zixiang Xu、Yuyang Peng、Chenxiao Yu 等

## 来源摘要/节选

> State tracking asks a model to answer questions about the state that a sequence of updates produces. A multimodal large language model can answer such a question correctly under two orders of the same updates even when the relative likelihood of the correct answer differs between them, which accuracy does not reveal. We introduce final-state sufficiency as a requirement on state tracking: once the final state is reached, the answer distribution depends on that state alone. We also introduce a controlled test using matched histories that add the same two edges to a graph in opposite orders while keeping the final graph, question, candidate answers, and input modality fixed. We measure the correct-answer margin, the advantage in log-likelihood of the correct answer over the strongest other candidate answer. From its change when updates are reversed, we subtract that for a matched control, a question of the same type about a property the updates leave unchanged. When the update histories result in the complete graph on four nodes, all seven models we tested violate final-state sufficiency because their margins depend on the update order. For Qwen3-VL-8B and Gemma-4-12B, the two models analyzed in detail, accuracy is perfect under both orders in four of the eight combinations of model, question type, and input modality. In three of the four, the correct-answer margin still depends on the order. For Gemma-4-12B, this dependence extends to larger graphs across four non-complete graph families. In an interpretability analysis of both models, activation patching replaces the hidden state at the final prompt token with that from the other history. It transfers 80 to 96 percent of the order effect from one history to the other. Evaluations of state tracking should therefore compare the correct-answer margin across orders that reach the same state, even when accuracy is perfect.

## 来源说明

当前保存的是来源摘要，不代表论文全文。请以原始来源为准。

> 本页只呈现已保存的来源证据，不包含基于缺失正文的扩展推断。
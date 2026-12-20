---
title: "Ask Twice: Bidirectional Cross-Encoder Scoring for Faithfulness Evaluation"
date: 2026-12-20T07:54:28+08:00
draft: false
entry_kind: "auto"
tags: ["大语言模型", "cs.CL", "ArXiv", "来源快报"]
categories: []
source: "arxiv"
content_mode: "source_brief"
publication_tier: "C"
source_capture_mode: "abstract"
source_snapshot_sha256: "sha256:83a0bd6bf5d4385404e01e3631507d803ea27a539cbb1cfb804cb93d0eeee427"
source_payload_sha256: "sha256:03aa8f0f649313cf819ba44423f8af24a4876c89b2f6d5abecaed6e11fbc516c"
observation_id: obs_c46b6abb6b2936237a415877422b50361bfc077891564fe12587cf4433c3045f
event_id: evt_245d238be840005798d06be8eb4c495a2de584dc4e3d8a5a22b36480bb803f15
revision_id: rev_0fe71175cce0b9a79b08f197f21624ee57f9b539f7909e2d49702fa160c473d0
source_published_at: 2026-12-17T18:55:38Z
first_seen_at: 2026-12-19T23:53:10.948307Z
timestamp_confidence: publisher
lineage_relation: original
extractor_version: "source-contract-v1"
discovery_method: "arxiv_api"
source_completeness: "abstract_only"
source_is_truncated: false
source_support: 1.0
source_title_chars_original: 74
description: "当前保存的是来源摘要，不代表论文全文。请以原始来源为准。"
external_url: http://arxiv.org/abs/2612.29410v1
parent_observation_id: null
last_seen_at: 2026-12-19T23:53:10.948307Z
---

## 基本信息

- **来源**: arxiv
- **原始来源**: [http://arxiv.org/abs/2612.29410v1](http://arxiv.org/abs/2612.29410v1)
- **发布域名**: arxiv.org
- **分类**: cs.CL
- **作者**: Arnav Mantro、Leslie Barrett

## 来源摘要/节选

> Current LLM-based question answering systems provide cited evidence for their claims. However, determining whether each claim within the generated responses is fully supported by its cited evidence is still an ongoing research problem. The task of evaluating attribution quality, or faithfulness to the source text, goes beyond the traditional idea of lexical matching used for relevance in early QA tasks, and the use of lexical models based on semantic distance or word overlap has declined in favor of NLI-based models and large fine-tuned models. The larger fine-tuned models tend to perform best on current special-purpose benchmarks such as AttributionBench despite struggling with OOD data. Still, exactly why human judgments of faithfulness should align better with LLM evaluators than those based on lexical entailment has never been fully explained. We address the problem with current entailment models by introducing bidirectionality and codifying that idea into a new evaluation modeling approach. We show that this approach is both lightweight and extensible yet competitive with SOTA LLM-based methods, avoiding the pitfalls of both standard NLI and word-overlap approaches. We further show that our model architecture is motivated by a deeper understanding of the gap between lexical distance and faithful claim attribution, exposing the conceptual mechanism behind attribution quality evaluation.

## 来源说明

当前保存的是来源摘要，不代表论文全文。请以原始来源为准。

> 本页只呈现已保存的来源证据，不包含基于缺失正文的扩展推断。
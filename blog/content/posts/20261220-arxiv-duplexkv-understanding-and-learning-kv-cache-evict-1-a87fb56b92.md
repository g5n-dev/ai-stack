---
title: "DuplexKV: Understanding and Learning KV Cache Eviction in Full-Duplex Speech Models"
date: 2026-12-20T05:16:06+08:00
draft: false
entry_kind: "auto"
tags: ["大语言模型", "AI Agent", "cs.CL", "ArXiv", "来源快报"]
categories: []
source: "arxiv"
content_mode: "source_brief"
publication_tier: "C"
source_capture_mode: "abstract"
source_snapshot_sha256: "sha256:43d98e6492e17b479a41fab42780d7f027e15edc7ec48f03698abeea7b68ddb6"
source_payload_sha256: "sha256:4b4d5c123eb5d24ae0f7c7667e7e8fecbcb5fa0ab2fc70b6e6a7f661dbc565a7"
observation_id: obs_a87fb56b92d8e01aa4ee1b421b454edfdcce5d14c466328428e3ed9d7ec9d2d0
event_id: evt_ca232326022e14455a1b8e4f8ff661adc9d5442412fc0f1a7e7c20daa532e622
revision_id: rev_048398cb0de15381b6fbbaa868ba7d88ddc393706f5fc3f9dda179fc2fc9de96
source_published_at: 2026-12-17T18:56:48Z
first_seen_at: 2026-12-19T21:15:06.228061Z
timestamp_confidence: publisher
lineage_relation: original
extractor_version: "source-contract-v1"
discovery_method: "arxiv_api"
source_completeness: "abstract_only"
source_is_truncated: false
source_support: 1.0
source_title_chars_original: 83
description: "当前保存的是来源摘要，不代表论文全文。请以原始来源为准。"
external_url: http://arxiv.org/abs/2612.29415v1
parent_observation_id: null
last_seen_at: 2026-12-19T21:15:06.228061Z
---

## 基本信息

- **来源**: arxiv
- **原始来源**: [http://arxiv.org/abs/2612.29415v1](http://arxiv.org/abs/2612.29415v1)
- **发布域名**: arxiv.org
- **分类**: cs.CL
- **作者**: Jungwon Choi、Saehoon Kim、Byungseok Roh 等

## 来源摘要/节选

> Full-duplex spoken dialogue models listen and speak at once, and every audio frame of both speakers appends key-value states to the cache, so its memory grows with elapsed session time, even during silence, rather than only with the amount of speech exchanged. We first analyze what this cache holds on two full-duplex models, MiniCPM-o 4.5 and Raon-SpeechChat. The cost of losing a token depends not only on its recency and accumulated attention but also on its content and on whether the token belongs to the user or to the agent. Eviction under a budget can also leave the model taking the turn while the reply loses its content, a failure that the next-token loss tracks poorly because the loss scores a given reply token by token rather than the reply that the model generates under eviction. We propose DuplexKV, a lightweight $L_0$-Gate trained jointly with the backbone under a fixed cache budget with an $L_0$-regularized objective and combined with attention and recency at inference, together with Judged Eviction Tuning (JET), which tunes the gate on an LLM judge's verdicts about the replies the model generates. On the user interruption task of Full-Duplex-Bench, DuplexKV with JET attains the highest judge score among prior eviction policies on both backbones even at small budgets, responding to almost every interruption, and its advantage grows as conversations become longer.

## 来源说明

当前保存的是来源摘要，不代表论文全文。请以原始来源为准。

> 本页只呈现已保存的来源证据，不包含基于缺失正文的扩展推断。
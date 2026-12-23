---
title: "OmegaLoop: Towards Scalable Deep Looping in Language Models"
date: 2026-12-23T08:29:55+08:00
draft: false
entry_kind: "auto"
tags: ["大语言模型", "cs.LG", "ArXiv", "来源快报"]
categories: []
source: "arxiv"
content_mode: "source_brief"
publication_tier: "C"
source_capture_mode: "abstract"
source_snapshot_sha256: "sha256:e9e8c3cea39ba418ae33a46e87b8dc066de3b56fc9aa7240f7c335200eb1253b"
source_payload_sha256: "sha256:2adaef3eb284656c2563d94550b26d2a38d52cb86299ebfa47ddb8770b5f610f"
observation_id: obs_88f44214fe237b46631119e056adab3a0245db1bc3255366115c6a57d4b7aff6
event_id: evt_24497058aec2cdf09b8098ada979012e6a13ee823c70fc184d1e27744e7dedeb
revision_id: rev_fcae6a7c42a3912d53f753c902e649dc4098efe91a49922fc3bf6c400bbaa0cd
source_published_at: 2026-12-21T18:59:27Z
first_seen_at: 2026-12-23T00:28:08.865655Z
timestamp_confidence: publisher
lineage_relation: original
extractor_version: "source-contract-v1"
discovery_method: "arxiv_api"
source_completeness: "abstract_only"
source_is_truncated: false
source_support: 1.0
source_title_chars_original: 59
description: "当前保存的是来源摘要，不代表论文全文。请以原始来源为准。"
external_url: http://arxiv.org/abs/2612.35519v1
parent_observation_id: null
last_seen_at: 2026-12-23T00:28:08.865655Z
---

## 基本信息

- **来源**: arxiv
- **原始来源**: [http://arxiv.org/abs/2612.35519v1](http://arxiv.org/abs/2612.35519v1)
- **发布域名**: arxiv.org
- **分类**: cs.LG
- **作者**: Jingbo Zhou、Huan Ma、Xinjiang Lu 等

## 来源摘要/节选

> Looped Transformers increase the effective depth of large language models (LLMs) without adding parameters. Although prior work has shown promising results, loop depth (i.e., the number of iterations) has not yet proven to be a reliable and efficient scaling axis for LLMs. Controlled studies show that gains from additional loops diminish rapidly, whereas decoding latency grows roughly linearly with loop depth. For looping to scale efficiently, each additional loop should reliably improve accuracy without incurring excessive latency. To address these challenges, we introduce OmegaLoop, a unified recipe for training looped LLMs. OmegaLoop is built on the insight that intermediate states across loops can not only lay the foundation for progressively accurate predictions, but also be reused to accelerate decoding. To support incremental refinement across loops while keeping cross-loop transitions lightweight for decoding acceleration, we propose Cross-Loop Residual (CLR) updates, which extend standard pre-norm residuals across loops via an identity residual stream. We complement CLR with a Stochastic Loop Training strategy that distributes supervision across all loop depths within each batch, encouraging monotonic accuracy gains as depth increases. Together, these techniques enable an Aggressive Speculative Decoding (ASD) scheme in which shallow loops serve as early verifiers to guide subsequent drafting. To further reduce decoding latency, we introduce Shift-Residual Parallel (SRP) decoding, which extends CLR with the token-shifting mechanism of the Parallel Loop Transformer. SRP preserves parallel efficiency while matching the prediction quality of sequential looping. We validate OmegaLoop on a mixture-of-experts (MoE) model with 4.8B total and 0.46B active parameters pretrained on 100B tokens, and justify our design choices through extensive ablation studies.

## 来源说明

当前保存的是来源摘要，不代表论文全文。请以原始来源为准。

> 本页只呈现已保存的来源证据，不包含基于缺失正文的扩展推断。
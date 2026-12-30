---
title: "Re-injecting the Normalized Token Embedding Stabilizes Transformer Training at High Learning Rates"
date: 2026-12-30T10:43:20+08:00
draft: false
entry_kind: "auto"
tags: ["Transformer", "cs.CL", "ArXiv", "来源快报"]
categories: ["模型与学习"]
source: "arxiv"
content_mode: "source_brief"
publication_tier: "C"
source_capture_mode: "abstract"
source_snapshot_sha256: "sha256:d0a0fa16f2dc1b78c70626ffd607abd6b33dc1374cbef0dd4aa31697147e8e48"
source_payload_sha256: "sha256:33b578b075f5b21392e12f8be10997b06599f73f01f01fe94062e00ec9218fa0"
observation_id: obs_58336cc9186c9298b0e8cc7c0028ff388996e6961f31b1aa418da27996c944e3
event_id: evt_fbf24355a9f358ff6a29581827f9ad3278435d4578648fe2001e1582a68a516a
revision_id: rev_e3a595e6aee6936126d4a46b5931fdc946741ecbf92657c4d3e78a97e4320f59
source_published_at: 2026-12-29T04:56:02Z
first_seen_at: 2026-12-30T02:41:42.125294Z
timestamp_confidence: publisher
lineage_relation: original
extractor_version: "source-contract-v1"
discovery_method: "arxiv_api"
source_completeness: "abstract_only"
source_is_truncated: false
source_support: 1.0
source_title_chars_original: 98
description: "当前保存的是来源摘要，不代表论文全文。请以原始来源为准。"
external_url: http://arxiv.org/abs/2612.45945v1
parent_observation_id: null
last_seen_at: 2026-12-30T02:41:42.125294Z
---

## 基本信息

- **来源**: arxiv
- **原始来源**: [http://arxiv.org/abs/2612.45945v1](http://arxiv.org/abs/2612.45945v1)
- **发布域名**: arxiv.org
- **分类**: cs.CL
- **作者**: Guilherme Dallmann Lima、Ulisses Brisolara Corrêa、Larissa Astrogildo de Freitas 等

## 来源摘要/节选

> Training Transformers with higher learning rates can shorten training and improve the final loss, but it often triggers loss spikes and divergence. We propose X0R, a simple modification that, at the input of every block, adds the token embedding rescaled to the norm of the residual stream through a learned per-layer gate, without changing the residual stream itself. We apply X0R on top of value residual learning (ResFormer) and evaluate it in decoder-only language models with 102M to 760M parameters trained on FineWeb-Edu. Across learning-rate sweeps in four width/depth configurations, X0R moves the optimal learning rate 1.7-4$\times$ higher and keeps training stable where the baseline degrades: 10 of 33 baseline runs show gradient-norm spikes, against 2 of 38 runs with X0R. In the unstable baseline runs, the norm of the residual stream grows by more than an order of magnitude in the middle layers, which does not happen with X0R. When the baseline's learning rate is limited by instability, the wider stable range turns into large gains, reaching $-0.29$ nats in a 48-layer narrow model (3 of 3 seeds). When the baseline already trains smoothly at its own optimum, the best losses of both models tie. These results position X0R as a stabilizer of the optimization rather than a universal capacity gain, at a throughput cost of 1-5%.

## 来源说明

当前保存的是来源摘要，不代表论文全文。请以原始来源为准。

> 本页只呈现已保存的来源证据，不包含基于缺失正文的扩展推断。
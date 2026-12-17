---
title: "Sampling a Language Model by Perturbing Its Weights"
date: 2026-12-17T22:26:51+08:00
draft: false
entry_kind: "auto"
tags: ["AI", "cs.AI", "ArXiv", "来源快报"]
categories: []
source: "arxiv"
content_mode: "source_brief"
publication_tier: "C"
source_capture_mode: "abstract"
source_snapshot_sha256: "sha256:ca73768a85ebc6f1dd6953349a5eae3f4841134024ee5999e78a114b5ae9f9b2"
source_payload_sha256: "sha256:d914dd5c270a35e753fdf0a19c095b4ecebd27b83396637c1c76b6d3a9a2717d"
observation_id: obs_62c7c10fa2fb29454159318c78b3ee6c85f67ab02c14d96a75ebfdac0da26c96
event_id: evt_c27e41905580674393f02c145a8ab920aec5d382722d9a6efeea86eab1f9dd82
revision_id: rev_29fd369bbb7899b57e02988ee08a8e0d800722f8cc5dfaf936079fc1870dac52
source_published_at: 2026-12-16T18:59:34Z
first_seen_at: 2026-12-17T14:25:34.333288Z
timestamp_confidence: publisher
lineage_relation: original
extractor_version: "source-contract-v1"
discovery_method: "arxiv_api"
source_completeness: "abstract_only"
source_is_truncated: false
source_support: 1.0
source_title_chars_original: 51
description: "当前保存的是来源摘要，不代表论文全文。请以原始来源为准。"
external_url: http://arxiv.org/abs/2612.27227v1
parent_observation_id: null
last_seen_at: 2026-12-17T14:25:34.333288Z
---

## 基本信息

- **来源**: arxiv
- **原始来源**: [http://arxiv.org/abs/2612.27227v1](http://arxiv.org/abs/2612.27227v1)
- **发布域名**: arxiv.org
- **分类**: cs.AI
- **作者**: Akshat Gupta、Alexander Lu、Janice May Lin 等

## 来源摘要/节选

> Language models do not have to be sampled in token space alone. They can also be sampled in weight space. Sampling from a language model usually means drawing tokens from its output distribution while the weights stay fixed. We instead do the reverse: we perturb the weights of a model, in effect drawing an entire model from a distribution of models centered around the original, and always pick its top-1 prediction. We call this process weight-space sampling, and show that the generations using weight-space sampling perform similar to standard token-space sampling. First, we define a model's top-1 distribution, the frequency with which each token is the top-1 prediction of nearby models, and show that it closely matches the original model's token distribution at some temperature. The top-1 distribution is found by adding isotropic Gaussian perturbations to the original model weights. Second, we show that larger perturbation magnitudes are best matched by higher temperatures, making weight-perturbation magnitude a direct knob for controlling the amount of stochastic variation produced by weight-space sampling. Third, we show that this correspondence extends beyond single-token sampling. In test-time scaling experiments on code and math benchmarks, weight-space sampling reaches similar accuracy to token-space sampling, solving largely the same problems. Finally, we show that perturbing only the normalization layers, which hold less than 0.01% of the parameters in the models we study, recovers most of the variation achieved by perturbing the entire model, giving a parameter-efficient path towards weight-space sampling at test time. With this work, we recast language model sampling from being a choice among tokens to a choice among nearby models.

## 来源说明

当前保存的是来源摘要，不代表论文全文。请以原始来源为准。

> 本页只呈现已保存的来源证据，不包含基于缺失正文的扩展推断。
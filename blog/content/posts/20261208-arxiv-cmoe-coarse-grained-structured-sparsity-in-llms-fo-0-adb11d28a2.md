---
title: "CMoE: Coarse-Grained Structured Sparsity in LLMs for Efficient Compute and Data Movement"
date: 2026-12-08T12:26:44+08:00
draft: false
entry_kind: "auto"
tags: ["大语言模型", "cs.LG", "ArXiv", "来源快报"]
categories: []
source: "arxiv"
content_mode: "source_brief"
publication_tier: "C"
source_capture_mode: "abstract"
source_snapshot_sha256: "sha256:eb527467596430e04aedd4e066036c4a57a2e6061bef380ba38967ee0435b808"
source_payload_sha256: "sha256:9fc20ff7172dd68eeb91298c64249d5c93f6c8a8a6bdd48d75ae891556c7ccbe"
observation_id: obs_adb11d28a2b533cbbf80df5920080fbba463b8a7c6deb8c5bc35ed368325ce08
event_id: evt_9a52d3eb0563ce58094ae0c3246a0d33ae45cbb9b23b6bf548bce56919de0c5b
revision_id: rev_17af6c5f23abf6b54107771fbeb8711fe8dbdee1ac02d33fc97ce5e8a2f2b839
source_published_at: 2026-12-06T15:27:53Z
first_seen_at: 2026-12-08T04:24:56.158250Z
timestamp_confidence: publisher
lineage_relation: original
extractor_version: "source-contract-v1"
discovery_method: "arxiv_api"
source_completeness: "abstract_only"
source_is_truncated: false
source_support: 1.0
source_title_chars_original: 88
description: "当前保存的是来源摘要，不代表论文全文。请以原始来源为准。"
external_url: http://arxiv.org/abs/2612.09817v1
parent_observation_id: null
last_seen_at: 2026-12-08T04:24:56.158250Z
---

## 基本信息

- **来源**: arxiv
- **原始来源**: [http://arxiv.org/abs/2612.09817v1](http://arxiv.org/abs/2612.09817v1)
- **发布域名**: arxiv.org
- **分类**: cs.LG
- **作者**: Ga-Chun Lin、Toshiyuki Ichiba、Sameer Deshmukh 等

## 来源摘要/节选

> We propose Column-wise Mixture of Experts (CMoE) to tackle the problem of reducing compute and data movement costs of LLM inference on multi-accelerator platforms. CMoE introduces coarse-grained structured sparsity into attention and feedforward layers of an LLM, allowing for efficient utilisation of high-speed data movement mechanisms used to move data to/from accelerators' local memories. CMoE partitions each weight matrix of a feedforward layer column-wise across E experts. A router activates k out of these E experts for each input token, thereby reducing compute and weight data movement by k/E. CMoE similarly adds a router to a multi-head attention layer, treating heads as experts, to achieve similar sparsity and reductions in compute and data movement. CMoE further introduces a logit biasing technique to encourage routers to repeat expert selections across consecutive tokens, amplifying data movement savings beyond the sparsity-induced baseline. Empirical evaluation using 1B-parameter LLaMA 2 and Falcon, at 50% and 75% sparsity levels, demonstrates the effectiveness of CMoE in realising compute and data movement savings with modest impact on model perplexity. These benefits and end-to-end inference-time speedups continue to be realised as model sizes vary from 250M to 13B parameters.

## 来源说明

当前保存的是来源摘要，不代表论文全文。请以原始来源为准。

> 本页只呈现已保存的来源证据，不包含基于缺失正文的扩展推断。
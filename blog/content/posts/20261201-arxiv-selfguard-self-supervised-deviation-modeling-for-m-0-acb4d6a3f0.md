---
title: "SelfGuard: Self-Supervised Deviation Modeling for Multi-Modal Jailbreak Detection"
date: 2026-12-01T18:54:27+08:00
draft: false
entry_kind: "auto"
tags: ["AI", "cs.AI", "ArXiv", "来源快报"]
categories: []
source: "arxiv"
content_mode: "source_brief"
publication_tier: "C"
source_capture_mode: "abstract"
source_snapshot_sha256: "sha256:91f0f4049ae1ebaa9db31a7b6e630a0e04d6ed2a2631bb920f181829c8124dd9"
source_payload_sha256: "sha256:552410dd283c5bdbdf6f8fba61e45538b83b344aa6566746ac7846bed0b76c6b"
observation_id: obs_acb4d6a3f0237809674d3b2110f714bbba83f73e2354a625f1bc907b184accc3
event_id: evt_63017c8e3c012f3b0df63089c14387633d3bb763054ae097147715c0767035d5
revision_id: rev_212d32e6433cae74bb6d2dd39c91ebe318d280ebbbd6af2ed9b449bb599c44fd
source_published_at: 2026-11-30T18:59:51Z
first_seen_at: 2026-12-01T10:53:09.772873Z
timestamp_confidence: publisher
lineage_relation: original
extractor_version: "source-contract-v1"
discovery_method: "arxiv_api"
source_completeness: "abstract_only"
source_is_truncated: false
source_support: 1.0
source_title_chars_original: 81
description: "当前保存的是来源摘要，不代表论文全文。请以原始来源为准。"
external_url: http://arxiv.org/abs/2611.41910v1
parent_observation_id: null
last_seen_at: 2026-12-01T10:53:09.772873Z
---

## 基本信息

- **来源**: arxiv
- **原始来源**: [http://arxiv.org/abs/2611.41910v1](http://arxiv.org/abs/2611.41910v1)
- **发布域名**: arxiv.org
- **分类**: cs.AI
- **作者**: Chenchen Jing、Hongli Guo、Huarong Jia 等

## 来源摘要/节选

> Multi-modal large language models (MLLMs) achieve strong vision-language reasoning ability but remain vulnerable to jailbreak attacks that exploit subtle cross-modal cues to bypass safety mechanisms. Detecting such attacks is difficult because harmful data are scarce and rapidly evolving, while detectors trained on known patterns often fail to generalize. In this paper, we cast multi-modal jailbreak detection as self-supervised deviation modeling and learn generalizable deviation signals from benign data only. We propose SelfGuard, a self-supervised framework, which models benign multi-modal regularities and learns to score structured violations via controlled pseudo-harmful deviations. SelfGuard synthesizes pseudo-harmful samples via controlled transformations that target three signature cues, cross-modal semantic inconsistency, format manipulation, and semantic toxicity. It then learns complementary deviation statistics through multi-task self-supervised learning, including misalignment discrimination, reconstruction-based toxicity modeling, and contrastive format modeling. At inference, SelfGuard performs multi-view deviation estimation by aggregating task-specific deviation scores to identify departures from benign multi-modal regularities. Extensive experiments on various benchmarks show the effectiveness of our method. The code is available at https://github.com/jingchenchen/SelfGuard.

## 来源说明

当前保存的是来源摘要，不代表论文全文。请以原始来源为准。

> 本页只呈现已保存的来源证据，不包含基于缺失正文的扩展推断。
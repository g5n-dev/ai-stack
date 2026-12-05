---
title: "Training Expressive Video Diffusion World Models from Scratch in Under 50 GPU Hours"
date: 2026-12-05T15:43:43+08:00
draft: false
entry_kind: "auto"
tags: ["生成式 AI", "计算机视觉", "cs.CV", "ArXiv", "来源快报"]
categories: []
source: "arxiv"
content_mode: "source_brief"
publication_tier: "C"
source_capture_mode: "abstract"
source_snapshot_sha256: "sha256:be755a9b0d3fb5886ddf6937f91e384a1fda6553548367f6facc707337fada1c"
source_payload_sha256: "sha256:8b53a47225aeac4389fa346df7739e7fb884a893e3fcfc80d3adb3fb7aef7a46"
observation_id: obs_9100404ecee323893e523c5bbb56d72d5f3b058444c96207a7a965f978958670
event_id: evt_0d7a0506cce2d303a965908da65dcb8d678ae722fa4bcae87589975d2b9f5639
revision_id: rev_66d52c4e22a0beb462353c30fb713ddf4005f38329a966b2aed5eb7046e8b42e
source_published_at: 2026-12-03T18:59:23Z
first_seen_at: 2026-12-05T07:42:08.391984Z
timestamp_confidence: publisher
lineage_relation: original
extractor_version: "source-contract-v1"
discovery_method: "arxiv_api"
source_completeness: "abstract_only"
source_is_truncated: false
source_support: 1.0
source_title_chars_original: 83
description: "当前保存的是来源摘要，不代表论文全文。请以原始来源为准。"
external_url: http://arxiv.org/abs/2612.06312v1
parent_observation_id: null
last_seen_at: 2026-12-05T07:42:08.391984Z
---

## 基本信息

- **来源**: arxiv
- **原始来源**: [http://arxiv.org/abs/2612.06312v1](http://arxiv.org/abs/2612.06312v1)
- **发布域名**: arxiv.org
- **分类**: cs.CV
- **作者**: Jerry Xiong、Ying Shen、Ismini Lourentzou

## 来源摘要/节选

> Autoregressive video diffusion has emerged as a promising approach for training expressive world models which can simulate complex interactions in dynamic environments. However, existing video diffusion models are typically highly expensive to train, which can often limit open-source research to fine-tuning of existing models or inference-time approaches with limited flexibility. In this work, we introduce WDDQ, a computationally efficient training recipe for a world model for Minecraft. In particular, we develop an autoencoder with a highly compressed latent space, a high-fidelity causal diffusion decoder, and a world model architecture combining an efficient masked predictor with a diffusion model that generates latent frames conditional on predictor outputs. Using this recipe, we train a world model that outperforms existing open-source models while training from scratch using less than 50 GPU hours. Unlike prior work, we accomplish this without distilling pretrained visual encoders, overfitting on specific scenes, or leveraging privileged information about 3D positions or geometry

## 来源说明

当前保存的是来源摘要，不代表论文全文。请以原始来源为准。

> 本页只呈现已保存的来源证据，不包含基于缺失正文的扩展推断。
---
title: "Accelerating Video World Models at the Edge via Defect-Adaptive Reanchoring"
date: 2026-12-19T02:07:16+08:00
draft: false
entry_kind: "auto"
tags: ["计算机视觉", "cs.CV", "ArXiv", "来源快报"]
categories: []
source: "arxiv"
content_mode: "interpreted_brief"
publication_tier: "C+"
source_capture_mode: "abstract"
source_snapshot_sha256: "sha256:3917e2c3b58a37aa31514ba4f68834e09920ec33a361f75eefca11c1b1c29b14"
source_payload_sha256: "sha256:d0bb6c4cbe3ce9b821a71b2f6ad952ac54bb0b7019b48a7c84e92e891f324b1d"
observation_id: obs_0b4e90362a377f7653f4b8ebe0c10b0a54036a0d0bd41d25f0bd946e286999e0
event_id: evt_d80dc1b56b3fb789a27ba1c718b796ca29ca6f5c61a38a293bc524c1e1e32180
revision_id: rev_46abd226088daf71a3fa2475aee391eb9189bf0ff9f54767d2a1ad609fcae22e
source_published_at: 2026-12-17T18:59:57Z
first_seen_at: 2026-12-18T18:06:03.488494Z
timestamp_confidence: publisher
lineage_relation: original
extractor_version: "source-contract-v1"
discovery_method: "arxiv_api"
source_completeness: "abstract_only"
source_is_truncated: false
source_support: 1.0
source_title_chars_original: 75
interpretation_sha256: "sha256:126e306499c793dabd034879cae6494926b3f111ee4dd56238286ca61c845d29"
description: "DARC 是一种无需训练的视频世界模型加速方法，通过复用近期锚点预测模型输出，并在误差风险过高时重新锚定，从而减少昂贵的神经网络评估。"
external_url: http://arxiv.org/abs/2612.29444v1
parent_observation_id: null
last_seen_at: 2026-12-18T18:06:03.488494Z
---

## 基本信息

- **来源**: arxiv
- **原始来源**: [http://arxiv.org/abs/2612.29444v1](http://arxiv.org/abs/2612.29444v1)
- **发布域名**: arxiv.org
- **分类**: cs.CV
- **作者**: Umair Nawaz、Ufaq Khan、Abdelrahman M. Shaker 等

## 要点解读

### 这是什么
DARC 是一种无需训练的视频世界模型加速方法，通过复用近期锚点预测模型输出，并在误差风险过高时重新锚定，从而减少昂贵的神经网络评估。

### 用在哪里
它适用于在边缘设备上运行视频世界模型的推理与采样场景，尤其适合关注端到端延迟和能耗的部署。论文称，该方法在 Jetson AGX Thor 上可实现 2.4–3.0 倍端到端加速，并将能耗降低 59%–70%。

### 可以推断的
- 推测：对于需要持续生成视频、同时受边缘算力和功耗限制的应用，这种减少重复评估的缓存策略可能比单纯压缩模型更具部署价值。
- 推测：若其他缓存方法按相同速度目标调优，DARC 在质量与未加速模型之间更接近的结果，可能使质量敏感的部署更容易兼顾效率。

## 来源摘要/节选

> Video world models require many expensive neural evaluations along their sampling trajectories. Caching skips some of them, but each approximate output alters the subsequent trajectory, and its error is unobservable precisely when the evaluation is skipped. We introduce the Defect-Adaptive Reanchoring Controller (DARC), a training-free method that uses every fresh evaluation twice: as an anchor for predicting complete model outputs, and as feedback on the forecast it replaces. DARC predicts outputs from recent anchors using latent-state and timestep geometry, calibrates this predictor from pre-call forecast errors, and reanchors once accumulated exposure indicates that further prediction is unreliable. It adds no neural evaluation on skipped steps and leaves the native schedule and solver unchanged. Its routing signal tracks the reuse error more closely than those of prior caches (Spearman $ρ{=}0.95$ against each method's own error, versus at most $0.50$, and $0.61$ against a common error, versus at most $0.36$). Across four world-model families and seven benchmarks, DARC is faster and more energy-efficient than prior caches on every family, reaching 2.4-3.0$\times$ end-to-end speedup with 59-70\% lower energy on the edge-class Jetson AGX Thor and up to 3.8$\times$ across five GPU platforms, with near-reference quality. When all caches are tuned to the same speed, DARC stays closest to the unaccelerated model on all seven benchmarks.

## 来源说明

当前保存的是来源摘要，不代表论文全文。请以原始来源为准。

> 「要点解读」由 AI Stack 依据上方已保存内容整理，不代表来源的完整表述；标注「推测：」的判断来自编辑，不是来源陈述。
---
title: "Noisy Latent Semantics Matter: Pushing the Reconstruction-Diffusability Frontier of VAEs for Multimodal Synthesis"
date: 2026-12-17T15:18:29+08:00
draft: false
entry_kind: "auto"
tags: ["生成式 AI", "计算机视觉", "cs.CV", "ArXiv", "来源快报"]
categories: []
source: "arxiv"
content_mode: "interpreted_brief"
publication_tier: "C+"
source_capture_mode: "abstract"
source_snapshot_sha256: "sha256:40753a995e11800857f72bd0c9d61703d063f4a98908fe63c0020c3875966601"
source_payload_sha256: "sha256:5d49bd4c0cdaaab3fab42d4f2d273b6e9da6ea1f391c88b74f2d35db6e74c8ce"
observation_id: obs_e0332e629da30890ba96dd08f94125f308c79903960445814c5efd16d71eaabe
event_id: evt_8989654f3dac788c0101c57c422584c996767ed414808841970a6ccbe91f91cb
revision_id: rev_360eb1539cb86b6680491b04b5eb8e096ac2d67aa52d557b73596ced8cac8c94
source_published_at: 2026-12-16T18:59:56Z
first_seen_at: 2026-12-17T07:16:47.518437Z
timestamp_confidence: publisher
lineage_relation: original
extractor_version: "source-contract-v1"
discovery_method: "arxiv_api"
source_completeness: "abstract_only"
source_is_truncated: false
source_support: 1.0
source_title_chars_original: 113
interpretation_sha256: "sha256:67adb54142497574567061c1d3833ac603a89a4602c9e3821ef01397aa4e9fff"
description: "这项工作提出 NoLA VAE，通过语义去噪器让含噪潜变量与预训练表征对齐，以改善 VAE 中重建质量与潜变量可扩散性之间的权衡，并提升图像、视频和语音等多模态合成表现。"
external_url: http://arxiv.org/abs/2612.27231v1
parent_observation_id: null
last_seen_at: 2026-12-17T07:16:47.518437Z
---

## 基本信息

- **来源**: arxiv
- **原始来源**: [http://arxiv.org/abs/2612.27231v1](http://arxiv.org/abs/2612.27231v1)
- **发布域名**: arxiv.org
- **分类**: cs.CV
- **作者**: Shilong Zhang、Shoufa Chen、Yatai Ji 等

## 要点解读

### 这是什么
这项工作提出 NoLA VAE，通过语义去噪器让含噪潜变量与预训练表征对齐，以改善 VAE 中重建质量与潜变量可扩散性之间的权衡，并提升图像、视频和语音等多模态合成表现。

### 用在哪里
适用于构建基于 VAE 或潜扩散模型的图像、视频、语音生成系统，也可用于选择、组合与具体模态任务相匹配的表征目标。

### 可以推断的
- 推测：若某个模态已有适合其理解任务的表征，该表征也可能有助于提升对应生成任务的潜变量可扩散性。
- 推测：对同时处理多种模态的系统，按模态配置表征目标，可能比统一目标更契合各生成任务。

## 来源摘要/节选

> The variational autoencoder (VAE), a core component of latent diffusion models, is widely believed to suffer from a reconstruction-diffusability dilemma. Recent work has shown that aligning its clean latents with pretrained representations mitigates this tension. We further argue that improving the representations of noisy latents is the key to pushing the reconstruction-diffusability frontier. Guided by this insight, we design noisy semantic learning, which uses a semantic denoiser to align noisy latents with pretrained representations. We identify and overcome four obstacles (information hacking, high-noise bias, clean-target confusion, and channel imbalance), unlocking its potential to shift the trade-off. Moreover, we establish a principle for choosing and even combining representation targets: a target that excels at an understanding task (e.g., text, motion, faces, or hands) helps improve the corresponding diffusability. With these designs, our NoLA (Noisy Latent Alignment) VAEs substantially raise the reconstruction-diffusability upper bound for both images and videos against community-released VAEs. The approach also extends naturally to other modalities such as speech.

## 来源说明

当前保存的是来源摘要，不代表论文全文。请以原始来源为准。

> 「要点解读」由 AI Stack 依据上方已保存内容整理，不代表来源的完整表述；标注「推测：」的判断来自编辑，不是来源陈述。
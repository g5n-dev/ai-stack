---
title: "Sphere Encoders for One-Step Text-to-Image Generation"
date: 2026-12-06T01:13:38+08:00
draft: false
entry_kind: "auto"
tags: ["生成式 AI", "计算机视觉", "cs.CV", "ArXiv", "来源快报"]
categories: []
source: "arxiv"
content_mode: "interpreted_brief"
publication_tier: "C+"
source_capture_mode: "abstract"
source_snapshot_sha256: "sha256:717fe68bfeab65c3599f6a7b34ad3ba2971cd56b9fb04ec5eb969a246b26015f"
source_payload_sha256: "sha256:6a73a28f6d0431f131e47691fda49ac2873f3aa2dc8fd0ed9775d312a2154208"
observation_id: obs_540b94edbdd225ca45a3ff52a30a7e10c9c84ca4e797e2284b51bcdea3edbbde
event_id: evt_3eb651751314d851ff8d1a465c93414392a6fe1e3c8cb7dff29474cb35aa57e8
revision_id: rev_2e2f07f74371b6e0f4a3b784c52e2bf479338142cf24d805c08bf00990553bc9
source_published_at: 2026-12-03T18:59:22Z
first_seen_at: 2026-12-05T17:12:06.265772Z
timestamp_confidence: publisher
lineage_relation: original
extractor_version: "source-contract-v1"
discovery_method: "arxiv_api"
source_completeness: "abstract_only"
source_is_truncated: false
source_support: 1.0
source_title_chars_original: 53
interpretation_sha256: "sha256:22314413518237067246368e25b14d0dd1b8ca539974e7d62733b724474b42d8"
description: "该研究提出一种面向文生图的球面编码器，通过新的自压缩损失进行从零训练，使模型在单次前向传播中生成高质量图像，并支持无反演的图像编辑。"
external_url: http://arxiv.org/abs/2612.06311v1
parent_observation_id: null
last_seen_at: 2026-12-05T17:12:06.265772Z
---

## 基本信息

- **来源**: arxiv
- **原始来源**: [http://arxiv.org/abs/2612.06311v1](http://arxiv.org/abs/2612.06311v1)
- **发布域名**: arxiv.org
- **分类**: cs.CV
- **作者**: Ruchit Rawal、Menglin Jia、Kaiyu Yue 等

## 要点解读

### 这是什么
该研究提出一种面向文生图的球面编码器，通过新的自压缩损失进行从零训练，使模型在单次前向传播中生成高质量图像，并支持无反演的图像编辑。

### 用在哪里
它适用于需要降低文生图推理开销的场景，也适用于图像修复、补全、空间控制、指令编辑及潜变量或描述插值等任务。

### 可以推断的
- 推测：单步生成有望减少扩散模型多次迭代带来的延迟，更适合实时或资源受限的应用。
- 推测：利用冻结视觉编码器的潜空间，可能使同一模型兼顾生成与多种编辑能力。

## 来源摘要/节选

> One-step text-to-image generators are typically distilled or fine-tuned from pretrained multi-step diffusion models, as training them from scratch remains challenging. Sphere encoders are an emerging alternative to diffusion that natively support fast, single-step generation. We extend the sphere approach to text-to-image generation while leveraging the latent space of a standard frozen visual encoder. To achieve strong single-pass performance, we introduce a new self-compression loss that trains the one-step prediction to match the model's current few-step generation from the same starting point, resulting in single-pass images that match the quality of a more expensive multi-step pipeline. Trained from scratch, our model achieves 0.82 on GenEval in a single forward pass without guidance. Operating on dense visual latents, the model also performs zero-shot edits on images by deleting, moving, rescaling a subject's tokens, remapping tokens to follow a painted layout, or shifting their latents along attribute directions--each in one forward pass without inversion. Interpolating captions or latents on the sphere produces coherent intermediate images. With brief fine-tuning, the same model handles one-step inpainting, outpainting, spatial control, and instruction-based editing in a single forward pass.

## 来源说明

当前保存的是来源摘要，不代表论文全文。请以原始来源为准。

> 「要点解读」由 AI Stack 依据上方已保存内容整理，不代表来源的完整表述；标注「推测：」的判断来自编辑，不是来源陈述。
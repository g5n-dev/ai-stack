---
title: "Tokens Where it Matters: Surprise-Driven Adaptive Tokenization for 3D Masked Autoencoding"
date: 2026-12-19T20:21:20+08:00
draft: false
entry_kind: "auto"
tags: ["计算机视觉", "cs.CV", "ArXiv", "来源快报"]
categories: []
source: "arxiv"
content_mode: "interpreted_brief"
publication_tier: "C+"
source_capture_mode: "abstract"
source_snapshot_sha256: "sha256:e32551b43534272febf20208e4351f1baed576110264db31fc1189103e31748a"
source_payload_sha256: "sha256:8a386bca681addd11a92906bab096aea3ce943566b694d99f6eb7d0fddb12761"
observation_id: obs_564e1a1584af84b57a67740356389571ccdbc778d2105fa688eeef5bc0c5d107
event_id: evt_4a4d654e3430b86c5d4f79a759f66bb4fc7164d6f614caa62fb0f9c7ed343902
revision_id: rev_b0bd7914c541830721c8d9ec5482d1fa72cf7bf612805de58db0b10da6058ddc
source_published_at: 2026-12-17T18:57:40Z
first_seen_at: 2026-12-19T12:20:06.533993Z
timestamp_confidence: publisher
lineage_relation: original
extractor_version: "source-contract-v1"
discovery_method: "arxiv_api"
source_completeness: "abstract_only"
source_is_truncated: false
source_support: 1.0
source_title_chars_original: 89
interpretation_sha256: "sha256:544daf73ce082e604a464828104ec9adcd0709ee32ee11b00583c018d4957db2"
description: "ATOM 是一种面向 3D 场景的自适应 tokenization 方法：依据模型对被遮挡点的预测变化来划分 token，使简单区域使用较少 token、细节丰富区域使用更多 token。"
external_url: http://arxiv.org/abs/2612.29421v1
parent_observation_id: null
last_seen_at: 2026-12-19T12:20:06.533993Z
---

## 基本信息

- **来源**: arxiv
- **原始来源**: [http://arxiv.org/abs/2612.29421v1](http://arxiv.org/abs/2612.29421v1)
- **发布域名**: arxiv.org
- **分类**: cs.CV
- **作者**: Tommaso Galliena、Austin T. Wang、Angel X. Chang

## 要点解读

### 这是什么
ATOM 是一种面向 3D 场景的自适应 tokenization 方法：依据模型对被遮挡点的预测变化来划分 token，使简单区域使用较少 token、细节丰富区域使用更多 token。

### 用在哪里
它适用于 3D 点云的自监督学习与场景表征，可用于分割、视觉定位和问答等任务，尤其适合需要兼顾表示效果与计算开销的 3D 编码器。

### 可以推断的
- 推测：按内容复杂度分配 token，可能比固定体素网格或最远点采样更适合表达几何细节。
- 推测：在保持模型性能的同时减少 token 和计算量，可能有助于降低 3D 场景理解任务的资源消耗。

## 来源摘要/节选

> Most 3D point cloud encoders split a point cloud into tokens with fixed geometric priors, such as voxel grids or farthest point sampling, so the number of tokens in a region depends on its size rather than the complexity of its content. In this work, we study how the choice of tokens affects self-supervised learning of 3D scene representations. We propose ATOM (Adaptive TOkens for Masked autoencoders), which learns tokens that adapt to the scene content without labels. A lightweight model learns to predict masked points from their surroundings, and token boundaries are placed where its predictions change, so large uniform surfaces are partitioned into few tokens while detailed regions are split into many. We train a masked autoencoder using independent voxel masking to prevent masked tokens from leaking positional information. We achieve competitive performance on segmentation, visual grounding, and question answering, matching or outperforming other MAE and adaptive tokenization methods while requiring fewer GFLOPs and tokens than existing methods. At its most accurate setting, ATOM uses 5.5x fewer tokens and 5.7x fewer GFLOPs than Volt-B on ScanNet. 3D encoders can thus use far fewer tokens when the tokens follow the scene content.

## 来源说明

当前保存的是来源摘要，不代表论文全文。请以原始来源为准。

> 「要点解读」由 AI Stack 依据上方已保存内容整理，不代表来源的完整表述；标注「推测：」的判断来自编辑，不是来源陈述。
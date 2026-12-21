---
title: "WEAVE: Warp Every Angle via 3D Geometry for Reference-Guided Image Completion"
date: 2026-12-21T13:36:40+08:00
draft: false
entry_kind: "auto"
tags: ["计算机视觉", "cs.CV", "ArXiv", "来源快报"]
categories: []
source: "arxiv"
content_mode: "interpreted_brief"
publication_tier: "C+"
source_capture_mode: "abstract"
source_snapshot_sha256: "sha256:224f5685493238402b82f0f9f235c781f37a500671ee3a6902de0c6859cb3bda"
source_payload_sha256: "sha256:413cc27595ca6b09b3bc0d5c23ba25905a517e89abdba7e9aaf73815c0901829"
observation_id: obs_ea6af28237d028fd7dfeb3d91a5d56fc4d98ed6610dda3d83751da578f1c8af8
event_id: evt_376b13d7357af306b906323e44010750af1a1d06e5afa4770900847d1bd0aec9
revision_id: rev_91321d782ab1554258e8b4cbfa0bd730457c08a5e025c78db573cb7017d131c5
source_published_at: 2026-12-18T18:59:31Z
first_seen_at: 2026-12-21T05:35:35.089079Z
timestamp_confidence: publisher
lineage_relation: original
extractor_version: "source-contract-v1"
discovery_method: "arxiv_api"
source_completeness: "abstract_only"
source_is_truncated: false
source_support: 1.0
source_title_chars_original: 77
interpretation_sha256: "sha256:d445f4a6c9b7f0618c86a5e873ade25e8aeabc8d7678d2527a2d6fa7f7218f0f"
description: "WEAVE 是一个前馈式的参考图补全框架：借助冻结的强几何模型预测相机位姿与深度，把任意数量的参考视图重投影到目标视角，再以合并的查询扭曲图与各自独立的参考扭曲图作为条件，生成缺失内容。"
external_url: http://arxiv.org/abs/2612.31360v1
parent_observation_id: null
last_seen_at: 2026-12-21T05:35:35.089079Z
---

## 基本信息

- **来源**: arxiv
- **原始来源**: [http://arxiv.org/abs/2612.31360v1](http://arxiv.org/abs/2612.31360v1)
- **发布域名**: arxiv.org
- **分类**: cs.CV
- **作者**: Kiet A. Nguyen、Aneesh Vartakavi、Serdar Cellat 等

## 要点解读

### 这是什么
WEAVE 是一个前馈式的参考图补全框架：借助冻结的强几何模型预测相机位姿与深度，把任意数量的参考视图重投影到目标视角，再以合并的查询扭曲图与各自独立的参考扭曲图作为条件，生成缺失内容。

### 用在哪里
适用于需要从若干张不同视角的照片补全目标视图缺失区域的场景，比如场景重建、视图合成等研究与工程任务；对不想为每个场景单独做微调或测试时优化的使用者尤其有吸引力。

### 可以推断的
- 推测：冻结几何模型并采用前馈结构，可能有助于降低部署成本和推理延迟，但论文未给出速度相关数据。
- 推测：在 MegaDepth 与 RealBench 上同时超过场景微调方法的说法，若被独立复现，可能意味着该基准上「无需逐场景优化」的路线更具实用竞争力。

## 来源摘要/节选

> Reference-guided image completion uses auxiliary views of a scene to reconstruct missing image content faithfully. Existing approaches often require per-scene optimization, pairwise alignment, or a fixed number of reference images, limiting their flexibility and practical use. We introduce WEAVE, a feed-forward framework that supports variable numbers of references without per-scene fine-tuning. WEAVE uses camera poses and depths predicted by a strong frozen geometry model to reproject each reference into the target view. These projections form two complementary conditioning inputs: a merged query warp (Q-Warp) providing a target-aligned estimate, and separate reference warps (R-Warps) retaining view-specific details and disagreements that merging would discard. WEAVE combines these inputs with the original references to resolve cross-view discrepancies and synthesize the missing content. Experiments on MegaDepth and RealBench show consistent improvements with both MM-DiT and U-Net backbones. WEAVE achieves state-of-the-art reconstruction performance on both benchmarks, outperforming scene-finetuned methods on RealBench without test-time optimization.

## 来源说明

当前保存的是来源摘要，不代表论文全文。请以原始来源为准。

> 「要点解读」由 AI Stack 依据上方已保存内容整理，不代表来源的完整表述；标注「推测：」的判断来自编辑，不是来源陈述。
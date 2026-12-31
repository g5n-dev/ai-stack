---
title: "Weight-Space 3D Object Localization on Real-World NeRFs"
date: 2027-01-01T02:44:32+08:00
draft: false
entry_kind: "auto"
tags: ["计算机视觉", "cs.CV", "ArXiv", "来源快报"]
categories: ["模型与学习"]
source: "arxiv"
content_mode: "source_brief"
publication_tier: "C"
source_capture_mode: "abstract"
source_snapshot_sha256: "sha256:5f529689cbb0a291da81da4d7a87260add47369ee203d5f67b2b9fbf981caa38"
source_payload_sha256: "sha256:15d867c8b5e0cf04bc54d601ec480db4b52192a450861c6fbd15781b4711620d"
observation_id: obs_d017934ad3570da68bb6611340a67293e292f3f906c9ce03618d2f3795f5e214
event_id: evt_641a4f9cbacfbce55ecf1697ae00fc7a50bb064b55a8c3eebbe1964540c87c15
revision_id: rev_8b6a71c1ad8cfa54b84947b57f491586efc9dede9c2d96f40e068d4eceaca2ab
source_published_at: 2026-12-30T18:58:13Z
first_seen_at: 2026-12-31T10:49:54.426109Z
timestamp_confidence: publisher
lineage_relation: original
extractor_version: "source-contract-v1"
discovery_method: "arxiv_api"
source_completeness: "abstract_only"
source_is_truncated: false
source_support: 1.0
source_title_chars_original: 55
description: "当前保存的是来源摘要，不代表论文全文。请以原始来源为准。"
external_url: http://arxiv.org/abs/2612.49149v1
reading_hint: {"digest": "e09ce8c227866aa2a1a939ce94d8801fe4cdd9b70e2699e5dc92cb2011a04448", "spans": [[0, 79], [1148, 139]], "outline": {"method": [860, 78], "result": [1148, 139], "limit": [1788, 127]}, "branches": [["20260909-arxiv-reflection-aware-generative-novel-view-synthesis-2-32d3a0d7cd", "5f91328533683897a7c809c5822ed3a10d81edb0493bc639b2ff90ea09850376", "三维重建"], ["20260717-arxiv-online-neural-space-time-memory-for-dynamic-novel--0-81b4f832ab", "50416853688f1e64853c9a879227db479e96af1f267eadaee7df36c9ccc201dd", "三维重建"], ["20260311-juejin-化工厂气体泄漏怎么用ai检测30张图3d重建气体泄漏场景美国国家实验室nerf新研究-0", "6fa8f2bb0d51affebe4239fb4196bcee88bb54d0c2bd8ac9aa3e649d40c7b2ba", "三维重建"], ["20260305-arxiv_ai-zipmap-linear-time-stateful-3d-reconstruction-with-4", "4f8f05f5eb932c2cae85d8b6ef53387aeec1c6ab16b9a60351a0e5d8b9a52954", "三维重建"]], "article": {"version": "source-article-v1", "spans": [[0, 79], [80, 192], [273, 144], [418, 86], [505, 211], [717, 142], [860, 78], [939, 113], [1053, 94], [1148, 139], [1288, 31], [1320, 122]], "breaks": [3, 6, 9, 12], "relations": [[1, "method", 73, 12], [2, "method", 29, 7], [3, "method", 24, 6], [6, "comparison", 0, 10], [11, "setup", 21, 7]], "adapter": "105ea1038dd724636463545696d66e5c67001096ce485e90fd1467e1eeaefb18", "digest": "009a00e129cbb3ce1eb1d5ac91fa23cb0c9b64f74ff375a359dc00611b8577b1"}}
parent_observation_id: null
last_seen_at: 2026-12-31T10:49:54.426109Z
---

## 基本信息

- **来源**: arxiv
- **原始来源**: [http://arxiv.org/abs/2612.49149v1](http://arxiv.org/abs/2612.49149v1)
- **发布域名**: arxiv.org
- **分类**: cs.CV
- **作者**: Azeez Abdikarim、Simon Matern、Olaf Hellwich

## 来源摘要/节选

> We extend weight-space learning to 3D object localization in real-world scenes. We focus on a triplane-based NeRF (Tri-MipRF) because it trains quickly, reconstructs scenes with high quality, and stores axis-aligned feature planes (mipmaps) that preserve spatial locality. Adapted image-based encoders can use these mipmaps to predict 3D bounding boxes directly from the weights of the implicit neural representation. To study this at scale, we fit 12,491 Tri-MipRF models to real-world Objectron scenes. Our best supervised weight-space reader encodes each feature plane with a separate ImageNet-initialized ResNet-50, concatenates the three embeddings with a class "query", and predicts the box with a single head. Across three seeds it reaches $0.301\pm0.002$ mean 3D IoU on 2,514 test scenes, with 60.2% of predictions above 0.25 IoU and 14.4% above 0.50. We compare this direct readout with two ways of using the fitted field itself. Render-and-detect runs MediaPipe, the image-based 3D detector released with Objectron, on 2 to 32 rendered views. On the 1,288 test scenes in the four supported categories, our reader takes 11.5 ms per scene. At four views, render-and-detect achieves higher mean 3D IoU (0.351 versus 0.301) but takes 450 ms, 39 times as long as reading the planes. At 32 views it takes about 3 s. At every view budget we test, our reader places more boxes above 0.25 IoU than render-and-detect, though fewer above 0.50. Query-and-detect instead samples the field's density on a dense grid and trains a PointNet to localize the object from those points. Our reader beats PointNet on every accuracy metric at a similar speed. The field's MLP weights also support localization, although adding an MLP reader to a shared plane encoder yields little change in mean IoU. These results quantify the tradeoff between fast localization from stored feature planes and tighter boxes from rendered views.

## 来源说明

当前保存的是来源摘要，不代表论文全文。请以原始来源为准。

> 本页只呈现已保存的来源证据，不包含基于缺失正文的扩展推断。
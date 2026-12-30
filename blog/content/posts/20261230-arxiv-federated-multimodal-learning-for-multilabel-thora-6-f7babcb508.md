---
title: "Federated Multimodal Learning for Multilabel Thoracic Disease Classification with LLaVA-Med"
date: 2026-12-30T23:06:52+08:00
draft: false
entry_kind: "auto"
tags: ["多模态", "视觉语言模型", "cs.LG", "ArXiv", "来源快报"]
categories: ["模型与学习"]
source: "arxiv"
content_mode: "source_brief"
publication_tier: "C"
source_capture_mode: "abstract"
source_snapshot_sha256: "sha256:c90ecdc11a237016431c82aff73017742543b7892402e4a81209cf28c86a3464"
source_payload_sha256: "sha256:92c77e99fa6bdc98779645abbe2aaa3f35ed03ccf4a99278b8b5195c0fa5fa75"
observation_id: obs_f7babcb50844ac2fcf45b9e4f2bc2d9ee1148c616c73e2f63b4b426eb1c2a4c8
event_id: evt_0766f74b458c2ece839f28beaeb840968f65b41d8bb19d4653423907d61d6496
revision_id: rev_b5f0766f5a68597bbf0f36a9755ff8dd6d02beb7224c39abcec4aec5bde7d638
source_published_at: 2026-12-29T18:48:09Z
first_seen_at: 2026-12-30T11:59:07.758410Z
timestamp_confidence: publisher
lineage_relation: original
extractor_version: "source-contract-v1"
discovery_method: "arxiv_api"
source_completeness: "abstract_only"
source_is_truncated: false
source_support: 1.0
source_title_chars_original: 91
description: "当前保存的是来源摘要，不代表论文全文。请以原始来源为准。"
external_url: http://arxiv.org/abs/2612.47157v1
reading_hint: {"digest": "494bfeff14813da20c649affab86e855ca3c8880730175f4f73c43f3feecba22", "spans": [[163, 217], [1016, 213]], "outline": {"problem": [0, 162], "method": [163, 217], "result": [831, 184]}, "branches": [["20261111-arxiv-medical-image-segmentation-foundation-model-adapta-0-515e0e99a5", "406462fa9d317e416a755bbe440a8b58a367a8cdc4c3c3b670171e45e72722c7", "医疗影像"], ["20260521-blogs_podcasts-intelligent-radiology-workflow-optimization-with-a-0", "284fe4b5f55793da8b5cb61c706b64efe7954624a114fe7d5da1d2981837d3db", "医疗影像"]], "article": {"version": "source-article-v1", "spans": [[0, 162], [163, 217], [381, 326], [708, 122], [831, 184], [1016, 213], [1230, 194]], "breaks": [2, 3, 5, 7], "relations": [[1, "method", 0, 10], [4, "comparison", 117, 10], [6, "result", 6, 20]], "adapter": "105ea1038dd724636463545696d66e5c67001096ce485e90fd1467e1eeaefb18", "digest": "953d49a78a730c5781dacbbd442938a60c045ab88ab7be49c3d34e1afb49d6bd"}}
parent_observation_id: null
last_seen_at: 2026-12-30T11:59:07.758410Z
---

## 基本信息

- **来源**: arxiv
- **原始来源**: [http://arxiv.org/abs/2612.47157v1](http://arxiv.org/abs/2612.47157v1)
- **发布域名**: arxiv.org
- **分类**: cs.LG
- **作者**: Deepti Gupta、Lulu Xie、Akshay Mhatre 等

## 来源摘要/节选

> Automated multilabel thoracic disease classification has substantial clinical value, yet multimodal data and patient privacy constraints complicate AI deployment. We present a federated multimodal learning framework for classifying 14 thoracic conditions using chest X-rays, free-text radiology reports, and structured patient metadata from MIMIC-CXR-JPG, MIMIC-CXR, and MIMIC-IV. We systematically benchmark two embedding pipelines across seven federated aggregation strategies (FedAvg, SCAFFOLD, FedProx, FedNova, FedAdam, FedYogi, and FedAdagrad): a baseline combining independent unimodal encoders (DenseNet-121 and BioBERT) and a medical vision-language model (LLaVA-Med) for joint image-text encoding. Both pipelines use frozen encoders and federated training of lightweight classification heads, keeping patient data local. Experiments under subject-wise client partitions demonstrate that joint vision-language representations consistently outperform independent unimodal features across federated settings. FedAvg achieves the best performance with LLaVA-Med (98.53% micro F1, 97.63% macro F1, and 98.68% AUROC), while SCAFFOLD achieves the best baseline performance (94.15% micro F1, 90.20% macro F1, and 89.26% AUROC). These findings demonstrate the effectiveness of domain-specific joint vision-language representations for privacy-conscious, report-informed federated multilabel thoracic disease classification.

## 来源说明

当前保存的是来源摘要，不代表论文全文。请以原始来源为准。

> 本页只呈现已保存的来源证据，不包含基于缺失正文的扩展推断。
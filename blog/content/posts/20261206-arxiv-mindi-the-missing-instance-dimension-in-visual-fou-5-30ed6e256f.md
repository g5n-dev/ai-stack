---
title: "MINDI: The Missing Instance Dimension in Visual Foundation Models"
date: 2026-12-06T07:16:10+08:00
draft: false
entry_kind: "auto"
tags: ["计算机视觉", "cs.CV", "ArXiv", "来源快报"]
categories: []
source: "arxiv"
content_mode: "interpreted_brief"
publication_tier: "C+"
source_capture_mode: "abstract"
source_snapshot_sha256: "sha256:dc2d6e8efd7d4624592457097fe20194a1149e5502b740f15910b9bbe522456b"
source_payload_sha256: "sha256:f88caabae8b78a0c0148418a1defdeb1aaeadf388b36984bcc945b856730200a"
observation_id: obs_30ed6e256f3fcc9bf9490b68bbf1a03d41e111fac0a251d2d0d81b2caee8344e
event_id: evt_84b15df2fa8d57c48a8e105dc329dbc79864c0de943212f4ddf3ff3f30156025
revision_id: rev_0a5c3a847e33d38f43c8b59e370d230f816098d9e1525ed371f9e14ea022b8ca
source_published_at: 2026-12-03T18:59:00Z
first_seen_at: 2026-12-05T23:15:05.260251Z
timestamp_confidence: publisher
lineage_relation: original
extractor_version: "source-contract-v1"
discovery_method: "arxiv_api"
source_completeness: "abstract_only"
source_is_truncated: false
source_support: 1.0
source_title_chars_original: 65
interpretation_sha256: "sha256:50d5baab2cd11e509ce46bc511b121ca520ab1a6c676fef1c1fc50730b5c43d2"
description: "MINDI 是一个表示学习框架，把「类别无关的实例区分」能力直接注入视觉基础模型的骨干网络，同时通过语义知识蒸馏保住原有的语义表征，让同一套冻结特征既懂物体类别又能分清同类中的不同个体。"
external_url: http://arxiv.org/abs/2612.06304v1
parent_observation_id: null
last_seen_at: 2026-12-05T23:15:05.260251Z
---

## 基本信息

- **来源**: arxiv
- **原始来源**: [http://arxiv.org/abs/2612.06304v1](http://arxiv.org/abs/2612.06304v1)
- **发布域名**: arxiv.org
- **分类**: cs.CV
- **作者**: Florent Chiaroni、Ola Ahmad

## 要点解读

### 这是什么
MINDI 是一个表示学习框架，把「类别无关的实例区分」能力直接注入视觉基础模型的骨干网络，同时通过语义知识蒸馏保住原有的语义表征，让同一套冻结特征既懂物体类别又能分清同类中的不同个体。

### 用在哪里
适合做实例分割、目标发现一类需要逐个物体分离的下游任务：无需训练专用解码器、无需梯度微调，仅靠非参数化流程即可从冻结特征中得到实例级预测，代码将公开。

### 可以推断的
- 推测：在 COCO、PASCAL VOC、Cityscapes、ADE20K、LVIS、iSAID 六个基准上的结果若成立，说明实例区分与语义能力并非必然冲突，可能为「一个骨干通吃」的设计提供参考。
- 推测：在 LVIS novel 未见类别上实例 ARI 相对 DINOv3-L/16 提升 20.7 点，若这种增益能迁移到其他视觉域，可能意味着以冻结特征加轻量后处理替代定制模型的路线会更可行。

## 来源摘要/节选

> Modern visual foundation models have demonstrated remarkable semantic representation capabilities. Yet, their dense features often lack the instance-level discrimination needed to separate individual objects, particularly those belonging to the same category. As a result, extracting instance-level predictions from frozen backbones commonly requires sophisticated task-specific decoders.
> We challenge this paradigm with MINDI, a representation-learning framework that explicitly incorporates category-agnostic instance discrimination into visual foundation models while preserving their semantic capabilities. By jointly optimizing instance discrimination and semantic knowledge distillation, MINDI learns complementary representations within a single backbone.
> Extensive experiments across six diverse benchmarks (COCO, PASCAL VOC, Cityscapes, ADE20K, LVIS, and iSAID) demonstrate improved instance separability and successful transfer to unseen categories and visual domains, while retaining competitive semantic quality. MINDI-L/16 substantially improves instance ARI over the original DINOv3-L/16 by 20.7 points on LVIS novel, whose vocabulary comprises 1,124 categories, all unseen during MINDI supervision. Crucially, the resulting frozen features support effective instance segmentation through a non-parametric procedure, without a learned downstream decoder or gradient-based adaptation. This direct usability underscores the value of learning instance-discriminative structure within the backbone itself. Code will be made publicly available.

## 来源说明

当前保存的是来源摘要，不代表论文全文。请以原始来源为准。

> 「要点解读」由 AI Stack 依据上方已保存内容整理，不代表来源的完整表述；标注「推测：」的判断来自编辑，不是来源陈述。
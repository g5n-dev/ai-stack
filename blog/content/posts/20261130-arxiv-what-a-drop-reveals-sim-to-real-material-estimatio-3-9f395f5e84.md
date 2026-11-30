---
title: "What a Drop Reveals: Sim-to-Real Material Estimation for Deformable Objects from Video"
date: 2026-11-30T08:12:19+08:00
draft: false
entry_kind: "auto"
tags: ["计算机视觉", "cs.CV", "ArXiv", "来源快报"]
categories: []
source: "arxiv"
content_mode: "interpreted_brief"
publication_tier: "C+"
source_capture_mode: "abstract"
source_snapshot_sha256: "sha256:d72138fc190ebdde0f17527d1551733ad9892e5ba83b6cff247a9309de444b48"
source_payload_sha256: "sha256:d568e1211811ef05a48ab8dbdf559f9926eaf42366d78b1ff00d956d59241e89"
observation_id: obs_9f395f5e84a66cd657feaef2249d81073fc7e576299e697db550eb1cdd4c07f6
event_id: evt_dc73d54d75b1cb4577c366883d39341d4b1a2ec4ea51f5b504052f7c4300baba
revision_id: rev_758998b2ca71e044dda77869dbd1cb7a2b4549fceb0846bbdd7fc6eff5c4f8bc
source_published_at: 2026-11-25T18:47:56Z
first_seen_at: 2026-11-30T00:10:29.406229Z
timestamp_confidence: publisher
lineage_relation: original
extractor_version: "source-contract-v1"
discovery_method: "arxiv_api"
source_completeness: "abstract_only"
source_is_truncated: false
source_support: 1.0
source_title_chars_original: 86
interpretation_sha256: "sha256:1c0ca17f034a77cd928463cab28775fb66add8822ac55ff4b9ba1fceb1103bfb"
description: "这项研究提出一种仅在仿真中训练、从单段真实跌落视频估计可变形物体材料属性的方法。模型同时利用视频与二维运动轨迹，并将材料参数归一化为刚度、屈服应力与密度的比值。"
external_url: http://arxiv.org/abs/2611.34894v1
parent_observation_id: null
last_seen_at: 2026-11-30T00:10:29.406229Z
---

## 基本信息

- **来源**: arxiv
- **原始来源**: [http://arxiv.org/abs/2611.34894v1](http://arxiv.org/abs/2611.34894v1)
- **发布域名**: arxiv.org
- **分类**: cs.CV
- **作者**: Ziyue Peng、Yanxi Hu、Junyoung Kim 等

## 要点解读

### 这是什么
这项研究提出一种仅在仿真中训练、从单段真实跌落视频估计可变形物体材料属性的方法。模型同时利用视频与二维运动轨迹，并将材料参数归一化为刚度、屈服应力与密度的比值。

### 用在哪里
适用于通过普通相机视频识别软体或易变形物体材质的场景，例如机器人抓取、物理仿真和材料参数估计。研究还构建了包含日常物体跌落实验的真实数据集 PhysReader-Real，用于评估仿真到现实的迁移效果。

### 可以推断的
- 推测：跨域应用中，域内表现更好的输入不一定更容易迁移到真实世界。
- 推测：依赖快速视频推断的材料识别系统，可能比逐场景优化的方法更适合实时或批量处理。

## 来源摘要/节选

> How an object deforms when it hits the ground reveals what it is made of. From a single real video of a drop, we estimate a deformable object's density-normalized stiffness $E/ρ$, and its yield stress $σ_Y/ρ$ when the impact causes plastic deformation, with a feed-forward predictor trained only in simulation. Real videos carry no material labels, so such predictors are developed and validated on synthetic data alone. We show that synthetic validation ranks their geometric inputs in the wrong order. Material acts through 3D deformation, and tracklets lifted to 3D with estimated depth are indeed the most accurate input in simulation. However, on real drops they are the least accurate, and better depth does not repair them: the failure persists with simulator depth in training, LiDAR depth at test time, and exact depth on rendered replays of the real drops. Short 2D optical-flow tracklets do the opposite: they improve nothing in simulation, yet they transfer best. Material is therefore better read from what perception measures consistently in both domains than from what is most informative in simulation. Our predictor, PhysReader, reads the video and 2D tracklets and learns the lift to 3D in simulation by matching a teacher that sees exact 3D deformation. To measure transfer, we introduce PhysReader-Real: 16 everyday objects dropped five times each, with reference materials fit jointly to each object's drops and checked against tensile tests. On PhysReader-Real, PhysReader is closer to the reference materials than every other input and baseline. The one exception is a per-scene optimizer started from PhysReader's prediction, which ends slightly closer but takes 49 minutes per video instead of 12 seconds.

## 来源说明

当前保存的是来源摘要，不代表论文全文。请以原始来源为准。

> 「要点解读」由 AI Stack 依据上方已保存内容整理，不代表来源的完整表述；标注「推测：」的判断来自编辑，不是来源陈述。
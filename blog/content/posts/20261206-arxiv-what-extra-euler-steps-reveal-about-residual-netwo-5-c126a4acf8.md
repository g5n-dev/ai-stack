---
title: "What Extra Euler Steps Reveal About Residual Networks: Feature Dynamics in Weight-Tied and Untied Stages"
date: 2026-12-06T11:59:18+08:00
draft: false
entry_kind: "auto"
tags: ["AI", "cs.LG", "ArXiv", "来源快报"]
categories: []
source: "arxiv"
content_mode: "interpreted_brief"
publication_tier: "C+"
source_capture_mode: "abstract"
source_snapshot_sha256: "sha256:e522600050e2c4c7cc828fe762d201ab151c312441dac304ab70dbede938a31e"
source_payload_sha256: "sha256:a9990eae40c225fd54f21380abfb7591f4d2f655d2137eeb8ff413752e098061"
observation_id: obs_c126a4acf811565bbfc9edb702252e11af697f1abb69f2ba80b0f57d1bc1da21
event_id: evt_2f2753cd8ff8eff57b00994ed6634fc5eb815fd83c085ae69d8a90a65403c481
revision_id: rev_a818d8fffd585e58e3c1023604b4413481991dc202d89ef6e404cca26bb7a90d
source_published_at: 2026-12-03T18:58:53Z
first_seen_at: 2026-12-06T03:57:55.973574Z
timestamp_confidence: publisher
lineage_relation: original
extractor_version: "source-contract-v1"
discovery_method: "arxiv_api"
source_completeness: "abstract_only"
source_is_truncated: false
source_support: 1.0
source_title_chars_original: 104
interpretation_sha256: "sha256:aea09c9e5fb7b6c2f462676e2c6d9e723d01c410eaef6d7d290c327d6ece3d14"
description: "论文研究残差网络中的特征动态，将每个残差块视为一次显式 Euler 步，并在不重新训练的情况下通过重复应用区块、提高数值分辨率来观察其行为。研究比较了 ConvNeXt、Swin 和 ResNet，并考察权重共享对阶段内特征路径的影响。"
external_url: http://arxiv.org/abs/2612.06303v1
parent_observation_id: null
last_seen_at: 2026-12-06T03:57:55.973574Z
---

## 基本信息

- **来源**: arxiv
- **原始来源**: [http://arxiv.org/abs/2612.06303v1](http://arxiv.org/abs/2612.06303v1)
- **发布域名**: arxiv.org
- **分类**: cs.LG
- **作者**: Jaume Ivars Grimalt

## 要点解读

### 这是什么
论文研究残差网络中的特征动态，将每个残差块视为一次显式 Euler 步，并在不重新训练的情况下通过重复应用区块、提高数值分辨率来观察其行为。研究比较了 ConvNeXt、Swin 和 ResNet，并考察权重共享对阶段内特征路径的影响。

### 用在哪里
这项工作适合用于分析视觉残差网络的连续动力学、数值细化效果，以及权重共享和深层特征表示之间的关系，也可为理解网络各阶段的表示演化提供方法。

### 可以推断的
- 推测：推理阶段的数值细化可以用于观察网络内部动态，但会带来额外计算，并可能牺牲少量分类精度。
- 推测：权重共享不仅减少参数，还可能使阶段内演化更平滑；不过这种设计可能在任务精度与表示能力之间形成权衡。

## 来源摘要/节选

> Residual blocks compute x + f(x), the form of one explicit Euler step, but whether trained residual networks behave as integrators of an ordinary differential equation (ODE) is still debated. We probe trained networks at inference without retraining: each block is applied R times with step 1/R, which keeps the integration horizon and only refines the resolution. On ConvNeXt, Swin and ResNet, 128-fold refinement costs less than one ImageNet top-1 point, whereas changing the horizon drops accuracy to about 1% and interpolating the weights of consecutive blocks costs 8 to 23 points. A trained stage is therefore a sequence of one ODE per block, not a single ODE with weights that vary smoothly in depth. The refined path also shows how a stage transports its features. In ConvNeXt-T, the nine blocks of stage 3 write nearly orthogonal directions that no later block undoes, so the path turns sharply at every block boundary. When the nine blocks share one set of weights, the same stage becomes a single smooth flow: with 34% fewer parameters it loses 1.40 top-1 points (two runs per model under one recipe), and the frozen later layers of the same network already classify its state at 72.2% after three of the nine blocks, against 32.5% for the standard model. We focus on vision; the probe needs no retraining, and transformer language models, looped ones in particular, are the natural next test. Code: https://github.com/jaume2000/dynamics_skip_nn

## 来源说明

当前保存的是来源摘要，不代表论文全文。请以原始来源为准。

> 「要点解读」由 AI Stack 依据上方已保存内容整理，不代表来源的完整表述；标注「推测：」的判断来自编辑，不是来源陈述。
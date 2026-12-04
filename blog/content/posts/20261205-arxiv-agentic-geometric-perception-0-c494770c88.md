---
title: "Agentic Geometric Perception"
date: 2026-12-05T01:00:48+08:00
draft: false
entry_kind: "auto"
tags: ["AI Agent", "计算机视觉", "cs.CV", "ArXiv", "来源快报"]
categories: []
source: "arxiv"
content_mode: "interpreted_brief"
publication_tier: "C+"
source_capture_mode: "abstract"
source_snapshot_sha256: "sha256:a875e046cd6387f8cbe152c8a534b42992767a663a1444e1f2a096a0aeee6fee"
source_payload_sha256: "sha256:feb4c26a835584057249c51252e48abb54cf5facce9fcae96652bf15802fe9e1"
observation_id: obs_c494770c88fac766818b9aa5ab76aea0736b13803cfd03373235b129d73a2229
event_id: evt_6da5af489636decad47f9727b6e568df0d32e3e0e719b2e9b77827f6003a5e85
revision_id: rev_1b64b36e28f65702f000bf48e07359eaa239e7429d389ac32d384c588644a5d9
source_published_at: 2026-12-03T18:59:57Z
first_seen_at: 2026-12-04T16:59:11.559009Z
timestamp_confidence: publisher
lineage_relation: original
extractor_version: "source-contract-v1"
discovery_method: "arxiv_api"
source_completeness: "abstract_only"
source_is_truncated: false
source_support: 1.0
source_title_chars_original: 28
interpretation_sha256: "sha256:fdf09b478762ed74c4a1d01264d15cd7fddd2c016a93a5e40257b0fc06505b4c"
description: "该研究提出一种“智能体式几何感知”框架：让 AI 智能体在测试时组合现有方法、检查中间结果，并针对每个样本编写和执行专用程序，以搜索更合适的推理流程。"
external_url: http://arxiv.org/abs/2612.06322v1
parent_observation_id: null
last_seen_at: 2026-12-04T16:59:11.559009Z
---

## 基本信息

- **来源**: arxiv
- **原始来源**: [http://arxiv.org/abs/2612.06322v1](http://arxiv.org/abs/2612.06322v1)
- **发布域名**: arxiv.org
- **分类**: cs.CV
- **作者**: Seokju Cho、Chan Hee Song、Abhishek Badki 等

## 要点解读

### 这是什么
该研究提出一种“智能体式几何感知”框架：让 AI 智能体在测试时组合现有方法、检查中间结果，并针对每个样本编写和执行专用程序，以搜索更合适的推理流程。

### 用在哪里
它面向从图像或视频中恢复三维结构与运动的问题，覆盖相机与物体位姿估计、点跟踪和视角合成等任务。

### 可以推断的
- 推测：该方法可能更适合输入多样、需要动态调整推理策略的几何感知任务。
- 推测：由智能体生成的可执行程序，也可能为后续几何感知方法的设计组合与改进提供参考。

## 来源摘要/节选

> AI agents enable a new paradigm of problem solving in which they dynamically compose tools, inspect intermediate results, and adapt their strategies rather than following a fixed procedure. We explore this capability in geometric perception, the recovery of 3D structure and motion from visual observations, where images and videos captured in the wild may require different sources of evidence and reasoning strategies. Existing methods, whether feed-forward, optimization-based, or their combination, follow inference procedures designed in advance, limiting their ability to handle unexpected inputs and to correct errors. We introduce Agentic Geometric Perception, a formulation in which an agent uses test-time computation to search over the inference procedure itself. We instantiate this formulation with an off-the-shelf coding agent that, given images or video, a natural language task description, and existing methods as tools, writes and executes a program tailored to each sample without task-specific training. Across 12 tasks spanning camera and object pose estimation, point tracking, and view synthesis, this minimal instantiation outperforms the strongest existing method in 15 of 16 benchmark settings, with accuracy improvements of up to 5.8x. Beyond improving accuracy, the programs constructed by the agent reveal useful combinations of information and geometric reasoning, suggesting directions for future geometric perception methods.

## 来源说明

当前保存的是来源摘要，不代表论文全文。请以原始来源为准。

> 「要点解读」由 AI Stack 依据上方已保存内容整理，不代表来源的完整表述；标注「推测：」的判断来自编辑，不是来源陈述。
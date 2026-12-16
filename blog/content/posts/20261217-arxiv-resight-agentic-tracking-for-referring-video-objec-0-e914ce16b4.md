---
title: "ReSight: Agentic Tracking for Referring Video Object Segmentation"
date: 2026-12-17T02:58:08+08:00
draft: false
entry_kind: "auto"
tags: ["AI Agent", "计算机视觉", "cs.CV", "ArXiv", "来源快报"]
categories: []
source: "arxiv"
content_mode: "source_brief"
publication_tier: "C"
source_capture_mode: "abstract"
source_snapshot_sha256: "sha256:ad6bda233ea832afea2007714fc54cf0a74534b49f5b1459bcb6ae84fd8db7bc"
source_payload_sha256: "sha256:f2e6bf935bcf6be15ed7389e6f874eac4c0aef47a789df797b6ddb1416c1a9ba"
observation_id: obs_e914ce16b4803468d2647930e863b6731ec495bc8659f9d6fe522bc733fa3dce
event_id: evt_1c87af5a009b7af4a81130ec50559b817668d93f4541f387fe5f226c4e97bde9
revision_id: rev_dd9fc9e0eef90cd1cc6e623947dd5aa97f6473db10a92ef0a1b94823eb148715
source_published_at: 2026-12-15T18:59:39Z
first_seen_at: 2026-12-16T18:56:19.873319Z
timestamp_confidence: publisher
lineage_relation: original
extractor_version: "source-contract-v1"
discovery_method: "arxiv_api"
source_completeness: "abstract_only"
source_is_truncated: false
source_support: 1.0
source_title_chars_original: 65
description: "当前保存的是来源摘要，不代表论文全文。请以原始来源为准。"
external_url: http://arxiv.org/abs/2612.25148v1
parent_observation_id: null
last_seen_at: 2026-12-16T18:56:19.873319Z
---

## 基本信息

- **来源**: arxiv
- **原始来源**: [http://arxiv.org/abs/2612.25148v1](http://arxiv.org/abs/2612.25148v1)
- **发布域名**: arxiv.org
- **分类**: cs.CV
- **作者**: Ardalan Aryashad、Parsa Razmara、Tina Khezresmaeilzadeh 等

## 来源摘要/节选

> Referring video object segmentation aims to segment and follow the object described by a sentence throughout a video. A tracker must preserve the target's identity through motion, disappearance, and interactions with similar objects, since a mistaken association can persist across many frames. We present a training-free agentic framework that equips a multimodal large language model with tools to look, track, and reconsider. The agent combines visual inspection, point-based mask editing, track propagation, and editable written memory to follow the original referring expression. Current predictions and a short visual history inform its decisions, while its notes record observations, uncertainty, and plans for subsequent checks. It can review a corrected mask, reconsider its target choice, mark the target as absent, and choose when to inspect again. The tracker produces a mask for every frame between inspections. During inference, the agent uses only current and past observations, receives no annotations, and cannot revise predictions already emitted. Unlike approaches that select evidence from the complete video before answering, our framework allows the agent to reconsider its track as the video unfolds. We evaluate the framework on ReasonVOS, MeViS, and Long-RVOS. The framework achieves 79.6% J&amp;F on ReasonVOS, 88.1% on MeViS, and 77.1% on Long-RVOS. In a controlled study on a set of ReasonVOS videos with Qwen3-VL-8B, later decisions yield an absolute J&amp;F gain of 7.5 percentage points over propagating the same initial selection without further intervention. This result highlights the value of revisiting target identity and acting on new visual evidence throughout a video.

## 来源说明

当前保存的是来源摘要，不代表论文全文。请以原始来源为准。

> 本页只呈现已保存的来源证据，不包含基于缺失正文的扩展推断。
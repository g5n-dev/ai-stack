---
title: "AHa-3D: 3D-Based Feedback and Refinement Loop for Agentic Real2Sim"
date: 2026-12-11T08:09:27+08:00
draft: false
entry_kind: "auto"
tags: ["大语言模型", "AI Agent", "计算机视觉", "cs.CV", "ArXiv", "来源快报"]
categories: []
source: "arxiv"
content_mode: "source_brief"
publication_tier: "C"
source_capture_mode: "abstract"
source_snapshot_sha256: "sha256:025c0d71b5dbcbf6d5340e7b2430d20f3a025173bd84adf60ca80098be6c6d61"
source_payload_sha256: "sha256:bbfd8bc938c2e000f3e3da1e7b2bb90ae0970001c81d28a99d5de3923fe546a9"
observation_id: obs_2e407bc6de358b28cdfa40741358fdd5e03b9999a2139562abb59a4e2c2473f6
event_id: evt_c0c709d33dc474e1eb845c6defbe16a54112089aa9a09f5df1005970d150a002
revision_id: rev_40f70fea454ac63921009365872a63f73a75b12be480690a0b3911f5246581b9
source_published_at: 2026-12-09T18:58:34Z
first_seen_at: 2026-12-11T00:08:01.620795Z
timestamp_confidence: publisher
lineage_relation: original
extractor_version: "source-contract-v1"
discovery_method: "arxiv_api"
source_completeness: "abstract_only"
source_is_truncated: false
source_support: 1.0
source_title_chars_original: 66
description: "当前保存的是来源摘要，不代表论文全文。请以原始来源为准。"
external_url: http://arxiv.org/abs/2612.15487v1
parent_observation_id: null
last_seen_at: 2026-12-11T00:08:01.620795Z
---

## 基本信息

- **来源**: arxiv
- **原始来源**: [http://arxiv.org/abs/2612.15487v1](http://arxiv.org/abs/2612.15487v1)
- **发布域名**: arxiv.org
- **分类**: cs.CV
- **作者**: Congrong Xu、Siyuan Bian、Jun Gao

## 来源摘要/节选

> Frontier coding agents such as GPT-6 Astra can now write a whole room as a Blender program, which makes them a promising route to real-to-sim (Real2Sim) reconstruction from a photo or a video. These agents work in a feedback-refinement loop: they render the scene, compare it with the input and edit the scene program. We systematically study this loop and find a problem in each of its two parts. In feedback, the agent struggles to locate errors: it does not know which objects and frames to inspect, and can overlook small misalignments. In refinement, it predicts numerical values, such as object poses and light powers, by trial and error, which is slow and imprecise. Both, however, are well-studied problems in 3D vision. We present AHa-3D, a harness that brings 3D vision into the agentic loop as tools and leaves the judgments to the agent. For feedback, we leverage 3D-based priority queues and frame proposals to tell the agent what to inspect and from which frames, and X-Ray overlays the depth difference and the object's edges on the input, so that even a few-pixel offset becomes visible. For refinement, numerical solvers fit object poses and light powers, and the agent accepts or rejects each fit. AHa-3D lowers the Chamfer Distance of the best prior method on HARMONY300 by 20% and its photometric loss by half, outperforms all the baselines on two video benchmarks, and builds complete rooms from in-the-wild RGB videos. The project page is at https://kevinxu02.github.io/real2sim-indoor-site/aha3d/.

## 来源说明

当前保存的是来源摘要，不代表论文全文。请以原始来源为准。

> 本页只呈现已保存的来源证据，不包含基于缺失正文的扩展推断。
---
title: "SoPhy: Physically Plausible Video Generation via Self-Distillation"
date: 2026-12-13T08:07:02+08:00
draft: false
entry_kind: "auto"
tags: ["生成式 AI", "计算机视觉", "cs.CV", "ArXiv", "来源快报"]
categories: []
source: "arxiv"
content_mode: "source_brief"
publication_tier: "C"
source_capture_mode: "abstract"
source_snapshot_sha256: "sha256:0139c052b0357fad11550dab8dc18fbd3b2fb361a53735f7d2fcd017dd58217c"
source_payload_sha256: "sha256:49833da712a3ec5da890975407ac7b943d197d09364914bc99b44bce6680af84"
observation_id: obs_8b64a72aeb1998061ec9044454f5aaa838c56c6471d283b45dc84d77ba133fdd
event_id: evt_c1a118d92c58a7d1d771d51f9d667f8bf9b9609bad4ee2b53fedd5da32800bc6
revision_id: rev_89a88ff61984ef6546a3372a877572a9d39593a9fd2e9920c171b1593df7aaa8
source_published_at: 2026-12-10T18:59:55Z
first_seen_at: 2026-12-13T00:05:13.317977Z
timestamp_confidence: publisher
lineage_relation: original
extractor_version: "source-contract-v1"
discovery_method: "arxiv_api"
source_completeness: "abstract_only"
source_is_truncated: false
source_support: 1.0
source_title_chars_original: 66
description: "当前保存的是来源摘要，不代表论文全文。请以原始来源为准。"
external_url: http://arxiv.org/abs/2612.17344v1
parent_observation_id: null
last_seen_at: 2026-12-13T00:05:13.317977Z
---

## 基本信息

- **来源**: arxiv
- **原始来源**: [http://arxiv.org/abs/2612.17344v1](http://arxiv.org/abs/2612.17344v1)
- **发布域名**: arxiv.org
- **分类**: cs.CV
- **作者**: Md Haider Zama、David Romero、Salman Khan 等

## 来源摘要/节选

> Video diffusion models can synthesize visually realistic scenes but often struggle to generate physically plausible motion and interactions. Recent approaches address this limitation by transferring knowledge from separately pretrained video understanding models. We investigate whether useful physical guidance can instead be obtained from the generative model itself. Our approach builds on a simple observation: conditioning a video model on sparse keyframes improves the physical plausibility of the videos generated through interpolation. Motivated by this property, we introduce SoPhy, a method for improving physical plausibility with self-distillation. We first adapt a pretrained video diffusion model to keyframe interpolation and use it as a teacher for a student without the additional keyframe information. By aligning pairwise relations between their intermediate features, we transfer the physical plausibility benefits of interpolation to video generation. We update the teacher through an exponential moving average of the student to benefit from improved physical plausibility. Our experiments demonstrate improved physical plausibility over representation alignment baselines using large pretrained models.

## 来源说明

当前保存的是来源摘要，不代表论文全文。请以原始来源为准。

> 本页只呈现已保存的来源证据，不包含基于缺失正文的扩展推断。
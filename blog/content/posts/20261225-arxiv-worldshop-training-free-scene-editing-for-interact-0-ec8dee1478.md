---
title: "WorldShop: Training-Free Scene Editing for Interactive World Models"
date: 2026-12-25T18:28:33+08:00
draft: false
entry_kind: "auto"
tags: ["计算机视觉", "cs.CV", "ArXiv", "来源快报"]
categories: []
source: "arxiv"
content_mode: "source_brief"
publication_tier: "C"
source_capture_mode: "abstract"
source_snapshot_sha256: "sha256:868539f389be10b95e5850f60396006a384b7e3f31e431f00ad25925dee73c0c"
source_payload_sha256: "sha256:7add80637709a92d2d47349a1e28eeb8963ee63128282dfca0108aa37c3c02ff"
observation_id: obs_ec8dee14789297d0ae208418bd459d99348032eb967635c7a81169993f6340a6
event_id: evt_bc0490241088ed44c2c054e2d2571a3335fb3ab764fa465ac1c7c0bf3b875c4c
revision_id: rev_cc7f35c1eb9d3b677652d8b99e120f575d7be0614e2b01b2e17a4102dc2ec5fd
source_published_at: 2026-12-24T18:59:54Z
first_seen_at: 2026-12-25T10:27:06.188784Z
timestamp_confidence: publisher
lineage_relation: original
extractor_version: "source-contract-v1"
discovery_method: "arxiv_api"
source_completeness: "abstract_only"
source_is_truncated: false
source_support: 1.0
source_title_chars_original: 67
description: "当前保存的是来源摘要，不代表论文全文。请以原始来源为准。"
external_url: http://arxiv.org/abs/2612.41455v1
parent_observation_id: null
last_seen_at: 2026-12-25T10:27:06.188784Z
---

## 基本信息

- **来源**: arxiv
- **原始来源**: [http://arxiv.org/abs/2612.41455v1](http://arxiv.org/abs/2612.41455v1)
- **发布域名**: arxiv.org
- **分类**: cs.CV
- **作者**: Kiymet Akdemir、Yusuf Dalva、Pinar Yanardag

## 来源摘要/节选

> Autoregressive world models turn a single reference image into an explorable environment, generating unseen content chunk by chunk as the user navigates. However, while these models allow users to control how a world is explored, revising content that has already been generated remains challenging. Existing approaches either require specialized training or rely on offline editing pipelines that disrupt interactive generation. We introduce WorldShop, a training-free framework for in-rollout world editing, enabling persistent modifications to previously generated content during ongoing exploration. Our key insight is to treat the model's context memory as the editing interface. WorldShop projects overlapping memory observations into a unified panorama, applies the requested edit, and synchronizes the changes across the stored latent history. The updated memory then guides subsequent generations through the model's existing autoregressive retrieval mechanism, allowing edits to persist across camera motion and revisits. Without requiring additional training or architectural modifications, WorldShop supports object replacement, insertion, removal, and restyling guided by text or reference images. Experiments demonstrate substantial improvements over existing baselines, achieving 97.0% local and 99.0% global edit success, compared with 80.0% and 38.0% for the strongest baseline, respectively.

## 来源说明

当前保存的是来源摘要，不代表论文全文。请以原始来源为准。

> 本页只呈现已保存的来源证据，不包含基于缺失正文的扩展推断。
---
title: "Atlas: Persistent Spatial Memory for Map-Grounded World Generation"
date: 2026-12-22T19:35:08+08:00
draft: false
entry_kind: "auto"
tags: ["计算机视觉", "cs.CV", "ArXiv", "来源快报"]
categories: []
source: "arxiv"
content_mode: "source_brief"
publication_tier: "C"
source_capture_mode: "abstract"
source_snapshot_sha256: "sha256:26ecd8665033b3ef583f8c42f889eb5462cdae588dde673fc3374f35a2d5143b"
source_payload_sha256: "sha256:b710755b6af137e887cafbccc4ddb9cb58ec41dfed66f0f00837b5ffd2413bdd"
observation_id: obs_952f137460f1528ac9b7fe007aa3452f9fda476b853131f78cc057e1d6d8a384
event_id: evt_00e876b04acdc0ff0ca6051df80a9a42a3fe130f2cf155d36950e95d4ed1ca3b
revision_id: rev_acc060fe77d079ec665f8f7dc2f8366ddefa799390ea5329b0cc91a2f82d6465
source_published_at: 2026-12-21T18:59:59Z
first_seen_at: 2026-12-22T11:33:22.020926Z
timestamp_confidence: publisher
lineage_relation: original
extractor_version: "source-contract-v1"
discovery_method: "arxiv_api"
source_completeness: "abstract_only"
source_is_truncated: false
source_support: 1.0
source_title_chars_original: 66
description: "当前保存的是来源摘要，不代表论文全文。请以原始来源为准。"
external_url: http://arxiv.org/abs/2612.35528v1
parent_observation_id: null
last_seen_at: 2026-12-22T11:33:22.020926Z
---

## 基本信息

- **来源**: arxiv
- **原始来源**: [http://arxiv.org/abs/2612.35528v1](http://arxiv.org/abs/2612.35528v1)
- **发布域名**: arxiv.org
- **分类**: cs.CV
- **作者**: Alexander Pondaven、Jenny Seidenschwarz、Sirish Srinivasan 等

## 来源摘要/节选

> Recent developments in video world modeling allow for interactive exploration of generated environments. However, those models struggle to maintain a consistent memory of the world: when returning to a previously explored area, they generate a different world from the one observed before. Retrieving past frames only partially solves this issue as its cost grows with generation length rather than world size, and stored frames become stale as the world changes. We propose Atlas to learn an implicit, map-grounded world memory. Atlas jointly generates the first-person view and an abstract top-down map of the world, conditioned on an expandable memory that spans the explored world. Because the model generates its own map, memory cells can be tied to map locations, so the memory is read and updated recurrently by location rather than by time. On Minecraft villages, Atlas outperforms baselines based on frame retrieval, 3D world states and latent registers, restoring the identity of the mob seen before in 77% of returns within the map, against at most 21% for the baselines. We further show that Atlas extends to dynamic scenes, updating its memory as the world changes. Anchored to the map, the same memory can also be shared between multiple characters.

## 来源说明

当前保存的是来源摘要，不代表论文全文。请以原始来源为准。

> 本页只呈现已保存的来源证据，不包含基于缺失正文的扩展推断。
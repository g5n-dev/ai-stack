---
title: "LaFree World Model: Label-Free Pretraining for Action-Conditioned JEPA World Models"
date: 2027-01-02T19:29:12+08:00
draft: false
entry_kind: "auto"
tags: ["世界模型", "AI Agent", "计算机视觉", "cs.CV", "ArXiv", "来源快报"]
categories: ["模型与学习", "智能体与检索"]
source: "arxiv"
content_mode: "source_brief"
publication_tier: "C"
source_capture_mode: "abstract"
source_snapshot_sha256: "sha256:61c8f70d4fdc8f06e7c94d22372ed51c3422783e72f2314a694fd28e8ad5969a"
source_payload_sha256: "sha256:081fab5ddfe2c020118d9cb89b1d9c5adb88eec5c2a00f5f61ba1adf905a2996"
observation_id: obs_602c1b67ca6e113e83a10eb18f031c412ba1531faa750a8a4449b8bdcd084d44
event_id: evt_883ed74227603194c4800330b2c5537e02fa8c26f0154d53412048b8debfd24f
revision_id: rev_38bce31d319eaddf966f4f9b1fa707a135eebba59eb8bcce5e6512883fe6fe9a
source_published_at: 2026-12-31T18:42:34Z
first_seen_at: 2027-01-01T08:15:06.496446Z
timestamp_confidence: publisher
lineage_relation: original
extractor_version: "source-contract-v1"
discovery_method: "arxiv_api"
source_completeness: "abstract_only"
source_is_truncated: false
source_support: 1.0
source_title_chars_original: 83
description: "当前保存的是来源摘要，不代表论文全文。请以原始来源为准。"
external_url: http://arxiv.org/abs/2612.51122v1
reading_hint: {"digest": "289d610da328fc57336757d56341f782a8f406afe94a7ebbf52c61ea82034999", "spans": [[97, 157], [975, 80]], "branches": [["20261205-arxiv-training-expressive-video-diffusion-world-models-f-2-9100404ece", "8b42d2f5c0c1b5ec8029cb440597af245aa757082f20e43c3ad5f6d92974ec77", "世界模型"], ["20260925-arxiv-ad-wm-action-discriminative-world-models-for-count-0-ca8e22822c", "1ba2129ae4f82c32de1c4c3bd77ae90f3bbbb0bf891a779dafef9c8e08d51d8d", "世界模型"], ["20260922-arxiv-worldcrafter-consistent-video-world-model-with-imp-1-068d1ed02c", "d82ba151ab57aa01ccf415b446d682917e50a093252de010ce48e5ed0b10b7e5", "世界模型"], ["20260904-arxiv-discriminative-world-models-for-web-agents-1-d1a20e5253", "1eaf4ed1e7001df585f592af23cfbc43b8fa98f51fb7d58fe83208682d66048d", "世界模型"], ["20260831-arxiv-clap-cross-embodiment-video-world-models-are-zero--4-d1d6ccf500", "5d34691346fa8ebb0d8d339c9df6d815a94b82282ac1f97da8f8768accc547ed", "世界模型"], ["20260812-arxiv-energy-structured-latent-world-models-with-neural--3-78bbdc6c6f", "cb5354cf4a0a3a05ede64156e9a400855d244117ccdc71ea573b3f0848a99d82", "世界模型"], ["20260217-arxiv_ai-cold-start-personalization-via-training-free-prior-7", "11b519b62b3b1ed2e841a3ecf9aff51d54abd8cebee9e13728a752024e49fd4e", "世界模型"], ["20260211-arxiv_ai-olaf-world-orienting-latent-actions-for-video-worl-1", "4f3bbe010a74b33fca2b9f0341ef9de50068fe6f05878061b8103e7fbe9c0fab", "世界模型"]], "article": {"version": "source-article-v1", "spans": [[0, 96], [97, 157], [255, 162], [418, 97], [516, 104], [621, 75], [697, 118], [816, 158], [975, 80]], "breaks": [3, 6, 9], "relations": [[4, "setup", 19, 10]], "perspective": {"key": "benchmark_choice", "rows": [3, 3], "digest": "a155abb1790bac1a70a0748577102a41007b53440cd2caad3da7593aa7680ada"}, "adapter": "105ea1038dd724636463545696d66e5c67001096ce485e90fd1467e1eeaefb18", "digest": "865fd3d9571fb413bbecb4e273ec22ceaa7e93dc8fe620db4ba49a748bb6f666"}}
parent_observation_id: null
last_seen_at: 2027-01-02T00:00:00Z
---

## 基本信息

- **来源**: arxiv
- **原始来源**: [http://arxiv.org/abs/2612.51122v1](http://arxiv.org/abs/2612.51122v1)
- **发布域名**: arxiv.org
- **分类**: cs.CV
- **作者**: Ciem Cornelissen、Sam Leroux、Pieter Simoens

## 来源摘要/节选

> World models that plan from images usually need an action label for every step of every episode. LaFreeWM needs labels for only a few: it trains a compact encoder and latent dynamics model end to end on unlabeled video and learns real actions afterwards. An inverse model names the change between two frames with a discrete code, which takes the place of the action and teaches the encoder to keep track of the agent. With labels for 1% of the episodes, LaFreeWM solves 75% of planning tasks across four benchmarks. The LeWM baseline, trained on labeled episodes alone, reaches 64 to 66%, even with all episodes labeled. On PushT, where the agent is small, LaFreeWM more than doubles its success. When every episode has its own background photo, such models learn the photo instead of the agent, and planning fails. A second label-free target, the visible change between two frames, fixes this: on three benchmarks, average success returns close to the level without photos. The model is as compact as LeWM and plans at least 70 times faster than DINO-WM.

## 来源说明

当前保存的是来源摘要，不代表论文全文。请以原始来源为准。

> 本页只呈现已保存的来源证据，不包含基于缺失正文的扩展推断。
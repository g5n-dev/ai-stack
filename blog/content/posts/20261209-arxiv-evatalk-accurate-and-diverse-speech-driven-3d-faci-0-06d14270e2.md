---
title: "EVATalk: Accurate and Diverse Speech-driven 3D Facial Animation Synthesis with Empirical Variational Autoencoders"
date: 2026-12-09T00:43:34+08:00
draft: false
entry_kind: "auto"
tags: ["计算机视觉", "cs.CV", "ArXiv", "来源快报"]
categories: []
source: "arxiv"
content_mode: "interpreted_brief"
publication_tier: "C+"
source_capture_mode: "abstract"
source_snapshot_sha256: "sha256:52311d1ecc542ea8d81a222f1400bbb17f6bda9d42f12153f2a8bac02ed8d777"
source_payload_sha256: "sha256:3ee58677359db3f4aa65b902c591548e3b44ade72c6691cab8568598f89ec9bd"
observation_id: obs_06d14270e2fae99eb20a297cf9f93b353c0b426ef9bde8a1ff683e1994d718ab
event_id: evt_3532195f613833abea4bdd5766f6d0fffbb11d8929761eae5479bde3d184532a
revision_id: rev_d937950fccdcf46a04910b50c80c2fd61510e1c2c4d2c877b827c8708dbe4ac7
source_published_at: 2026-12-07T18:59:56Z
first_seen_at: 2026-12-08T16:41:41.479510Z
timestamp_confidence: publisher
lineage_relation: original
extractor_version: "source-contract-v1"
discovery_method: "arxiv_api"
source_completeness: "abstract_only"
source_is_truncated: false
source_support: 1.0
source_title_chars_original: 113
interpretation_sha256: "sha256:d7d885d5b2b869b2468e16eb344f4bc3c77e28516d4104719bddfa14264244b6"
description: "EVATalk 是一种语音驱动的三维面部动画生成方法，借助经验变分自编码器（EVA）和音频条件先验，自回归采样连续运动潜变量。它通过按头部、上半脸和唇部运动分别调整采样温度，在保持唇形精度的同时提升表情与姿态多样性。"
external_url: http://arxiv.org/abs/2612.11716v1
parent_observation_id: null
last_seen_at: 2026-12-08T16:41:41.479510Z
---

## 基本信息

- **来源**: arxiv
- **原始来源**: [http://arxiv.org/abs/2612.11716v1](http://arxiv.org/abs/2612.11716v1)
- **发布域名**: arxiv.org
- **分类**: cs.CV
- **作者**: Ananta R. Bhattarai、Helge Rhodin、Vladislav Golyanik 等

## 要点解读

### 这是什么
EVATalk 是一种语音驱动的三维面部动画生成方法，借助经验变分自编码器（EVA）和音频条件先验，自回归采样连续运动潜变量。它通过按头部、上半脸和唇部运动分别调整采样温度，在保持唇形精度的同时提升表情与姿态多样性。

### 用在哪里
该方法适用于需要根据语音实时生成三维角色面部动画的场景，尤其适合数字人、虚拟形象和游戏角色等需要兼顾口型准确度、表情丰富度与生成延迟的应用。

### 可以推断的
- 推测：针对不同面部区域进行采样控制，可能比统一采样更容易平衡口型精度与动作多样性。
- 推测：流式版本若降低延迟但略微增加唇形误差，实际使用时可能需要在响应速度与视觉准确性之间取舍。

## 来源摘要/节选

> Speech-driven 3D facial animation is a one-to-many problem. Speech largely determines the lip motion, whereas upper-face expressions and head pose vary freely. Deterministic methods cannot model this one-to-many mapping. Generative methods can, but they trade lip accuracy against sample diversity, and latency against animation quality. We propose EVATalk, which builds on the Empirical Variational Autoencoder (EVA) and samples continuous motion latents autoregressively from a learned, audio-conditioned prior. We find that a subset of our latents is largely specific to head, upper-face, or lip motion. Sampling these groups at their own temperatures, which we call latent-informed sampling, increases diversity without compromising lip accuracy. Experiments show that EVATalk reduces lip vertex error by 20% over DiffPoseTalk at similar diversity, and by 4% over ARTalk while generating 1.8$\times$ the expression diversity and 2.7$\times$ the head-pose diversity. Our streaming variant, EVATalk-RT, reduces latency 12$\times$ relative to ARTalk at the cost of 5% higher lip vertex error.

## 来源说明

当前保存的是来源摘要，不代表论文全文。请以原始来源为准。

> 「要点解读」由 AI Stack 依据上方已保存内容整理，不代表来源的完整表述；标注「推测：」的判断来自编辑，不是来源陈述。
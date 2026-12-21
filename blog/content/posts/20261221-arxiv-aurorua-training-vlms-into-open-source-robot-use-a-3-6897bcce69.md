---
title: "AuroRUA: Training VLMs into Open-Source Robot-Use Agents with Reflective Fine-Tuning"
date: 2026-12-21T23:13:11+08:00
draft: false
entry_kind: "auto"
tags: ["AI Agent", "cs.RO", "ArXiv", "来源快报"]
categories: []
source: "arxiv"
content_mode: "source_brief"
publication_tier: "C"
source_capture_mode: "abstract"
source_snapshot_sha256: "sha256:d66fdcf4f5934fcaa07d627796af90237993ce0c1ff3c7f14398c465c5f63e8f"
source_payload_sha256: "sha256:2686bde9cf84cdafdfacc3dffbf23eb8fcfc83beaf713df9f394410d075d6483"
observation_id: obs_6897bcce694648b1e13ec1fd4053a33530ac2e7a2f2562d534318b4f56d99dcc
event_id: evt_a929ec77f1e67dc9438430e21f2c006851b2548b510224c286afecbede8afeac
revision_id: rev_b80683a4188c256e37d6d50415a49952920375cd9b16f6387c2d44841f866ba3
source_published_at: 2026-12-18T18:53:37Z
first_seen_at: 2026-12-21T15:11:53.346880Z
timestamp_confidence: publisher
lineage_relation: original
extractor_version: "source-contract-v1"
discovery_method: "arxiv_api"
source_completeness: "abstract_only"
source_is_truncated: false
source_support: 1.0
source_title_chars_original: 84
description: "当前保存的是来源摘要，不代表论文全文。请以原始来源为准。"
external_url: http://arxiv.org/abs/2612.31345v1
parent_observation_id: null
last_seen_at: 2026-12-21T15:11:53.346880Z
---

## 基本信息

- **来源**: arxiv
- **原始来源**: [http://arxiv.org/abs/2612.31345v1](http://arxiv.org/abs/2612.31345v1)
- **发布域名**: arxiv.org
- **分类**: cs.RO
- **作者**: Rui Li、Zexin He、Chengkai Jin 等

## 来源摘要/节选

> While proprietary vision-language models (VLMs) have demonstrated remarkable performance in robot manipulation, the recipe for training a corresponding open-source robot-use agent remains an open question. To this end, we present AuroRUA, a robot-use agent trained with a proper harness and an effective self-training scheme. We design a harness comprising a complementary toolset, offering alternative perception and execution solutions in challenging tasks while remaining simple to learn. We further propose reflective fine-tuning (ReF$^2$T), a reflection-guided self-training method that improves the agent by learning from its own mistake-recovery trajectories. Unlike unguided self-exploration from the beginning of a task, ReF$^2$T guides the agent on both where to explore, by resuming exploration from the turn at the root of the failure, and how to explore, by leveraging reflections from an audit agent to discover more promising solutions. This enables more effective and targeted learning from failures. Trained with LIBERO assets in pure simulation with a single Franka arm, AuroRUA generalizes effectively to real-world unseen objects and tasks, using previously unseen AgileX Piper single-arm and bimanual setups. Quantitatively, AuroRUA achieves an 80.9% success rate on all four suites of LIBERO-PRO, with better generalization on ManiSkill3 than prior methods. Additionally, AuroRUA executes 5-50$\times$ faster than prior methods with extensive reasoning.

## 来源说明

当前保存的是来源摘要，不代表论文全文。请以原始来源为准。

> 本页只呈现已保存的来源证据，不包含基于缺失正文的扩展推断。
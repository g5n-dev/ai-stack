---
title: "PLAMI: Efficient Robot Agents for Long-Horizon Manipulation"
date: 2026-12-15T06:35:35+08:00
draft: false
entry_kind: "auto"
tags: ["AI Agent", "cs.RO", "ArXiv", "来源快报"]
categories: []
source: "arxiv"
content_mode: "source_brief"
publication_tier: "C"
source_capture_mode: "abstract"
source_snapshot_sha256: "sha256:12aff15c08ef89341746a4dbee8d29c2c334dfaeaa5ef9461a4cd23495408353"
source_payload_sha256: "sha256:d38963d4be8dd655234f025d8fdf0846537759b8b58741949a6bca49e00be3a6"
observation_id: obs_b25f6a8e0a009894283b0b8bb0192f9a7fd525b8dc373b6dcd81b0fd5051022c
event_id: evt_1d536dc842863e76f5129e7a23039f5a4d8749a86f94fbaa2d48c5b3d70259ab
revision_id: rev_2ca4a5e5004747372f759833e62110ede7862ad08e160cfa8106928b0381a924
source_published_at: 2026-12-11T18:59:41Z
first_seen_at: 2026-12-14T22:34:16.956253Z
timestamp_confidence: publisher
lineage_relation: original
extractor_version: "source-contract-v1"
discovery_method: "arxiv_api"
source_completeness: "abstract_only"
source_is_truncated: false
source_support: 1.0
source_title_chars_original: 59
description: "当前保存的是来源摘要，不代表论文全文。请以原始来源为准。"
external_url: http://arxiv.org/abs/2612.19034v1
parent_observation_id: null
last_seen_at: 2026-12-14T22:34:16.956253Z
---

## 基本信息

- **来源**: arxiv
- **原始来源**: [http://arxiv.org/abs/2612.19034v1](http://arxiv.org/abs/2612.19034v1)
- **发布域名**: arxiv.org
- **分类**: cs.RO
- **作者**: Sara Pieri、Paul Pacaud、Josef Sivic 等

## 来源摘要/节选

> Vision-language-action models (VLAs) provide efficient action execution but remain limited in long-horizon reasoning and failure recovery. General-purpose agents offer complementary reasoning and adaptation capabilities, yet direct robot control incurs substantial inference overhead. Combining these approaches requires an effective interface for coordinating execution, feedback, and recovery. We introduce PLAMI, an agentic framework that PLAns, Monitors, and Intervenes with a frozen VLA policy. It delegates subtasks to the policy and constructs structured execution reports and compact visual summaries to assess progress and diagnose failures. When execution fails, the agent decides whether to retry the policy or make targeted corrections through direct control. This enables our approach to exploit efficient learned motor skills while selectively engaging more costly agent-driven manipulation. All decisions rely solely on robot-accessible information, without privileged environment state or task success signals. We evaluate PLAMI on RoboCasa365, RoboVoLo, and a real UR5 robot. Our approach achieves state-of-the-art performance, with particularly strong gains on long-horizon tasks. On RoboCasa365, PLAMI improves task success by 16.7 points while reducing inference cost by a factor of 3.6 compared with an agent using basic observation and control tools. Extensive ablations demonstrate the benefits of execution feedback for monitoring and selective intervention.

## 来源说明

当前保存的是来源摘要，不代表论文全文。请以原始来源为准。

> 本页只呈现已保存的来源证据，不包含基于缺失正文的扩展推断。
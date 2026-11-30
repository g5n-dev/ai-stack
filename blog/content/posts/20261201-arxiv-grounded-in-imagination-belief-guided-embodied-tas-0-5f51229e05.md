---
title: "Grounded in Imagination: Belief-Guided Embodied Task Planning in Uncertain, Dynamic Environments"
date: 2026-12-01T05:28:57+08:00
draft: false
entry_kind: "auto"
tags: ["大语言模型", "AI Agent", "cs.AI", "ArXiv", "来源快报"]
categories: []
source: "arxiv"
content_mode: "interpreted_brief"
publication_tier: "C+"
source_capture_mode: "abstract"
source_snapshot_sha256: "sha256:eca8a932f6b802136ed880dd744e2ff3d7fbaeae95c4dc831a1d4c8456cd2e59"
source_payload_sha256: "sha256:2a7ceda50f1fb6a75d5d174ffa7c301b4df97399e2e8bbf6f195f9871d1db30c"
observation_id: obs_5f51229e05556e41017060111982ef97406007bf6db2f74621e5aca0403d8c7c
event_id: evt_4d16b982495933506c2cf397b73239ecab3f9b4e56349cdcbdb2e51b4821dde8
revision_id: rev_360ea34e7203ef955feeb41769ea690df73f416e281a6737ace35ffb774d0ab1
source_published_at: 2026-11-27T18:59:52Z
first_seen_at: 2026-11-30T21:27:33.523375Z
timestamp_confidence: publisher
lineage_relation: original
extractor_version: "source-contract-v1"
discovery_method: "arxiv_api"
source_completeness: "abstract_only"
source_is_truncated: false
source_support: 1.0
source_title_chars_original: 96
interpretation_sha256: "sha256:c3cfe960eb361bd8a9034c6084c72f9abe6ea5136ae73c761d1aafa279f49312"
description: "BeliefAct 是一种基于大语言模型的具身任务规划框架，通过维护带概率权重的问题式信念，并在新观测出现后修正信念，以应对环境中的不确定性和变化。论文还提出 DUET-Bench，用于系统评估机器人在多种家庭任务中的规划表现。"
external_url: http://arxiv.org/abs/2611.37955v1
parent_observation_id: null
last_seen_at: 2026-11-30T21:27:33.523375Z
---

## 基本信息

- **来源**: arxiv
- **原始来源**: [http://arxiv.org/abs/2611.37955v1](http://arxiv.org/abs/2611.37955v1)
- **发布域名**: arxiv.org
- **分类**: cs.AI
- **作者**: Anqi Li、Yijia Weng、Yang You 等

## 要点解读

### 这是什么
BeliefAct 是一种基于大语言模型的具身任务规划框架，通过维护带概率权重的问题式信念，并在新观测出现后修正信念，以应对环境中的不确定性和变化。论文还提出 DUET-Bench，用于系统评估机器人在多种家庭任务中的规划表现。

### 用在哪里
它适用于机器人需要处理物体位置未知、目标安排不明确或环境被他人动态改变的家庭场景。具身智能研究者、机器人规划系统开发者，以及评估不确定环境下任务完成效率的团队可参考这一工作。

### 可以推断的
- 推测：把“未知事项”表示成可随观测更新的问题与概率，可能比固定枚举环境状态更适合对象和布局持续变化的场景。
- 推测：让每个假设对应验证行动及预期结果，可能有助于机器人减少无效交互，尤其适用于交互次数或距离受限的应用。

## 来源摘要/节选

> A robot in a household faces heterogeneous uncertainty: unknown object locations, unstated arrangement preferences, and a housemate who might move things by unclear habits. Such settings require planning that is grounded in imagination: driven not only by the observed state, but also by beliefs about task-relevant unknowns. This leads to two challenges: identifying and representing the task-relevant unknowns among the unbounded possibilities of an open world and revising them from new observations. To address these challenges, we propose BeliefAct, an LLM-based planning framework that identifies and represents task-relevant beliefs as free-form questions with probability-weighted answers, a representation that generalizes beyond a fixed set. To facilitate belief updates, it pairs each hypothesis with a test action that would settle it and the outcome expected if it holds, and updates hypothesis weights by comparing these predictions against subsequent observations. To systematically test planning under heterogeneous uncertainty, we introduce DUET-Bench, a benchmark built on BEHAVIOR-1K with eight household task families, where the initial configuration, the goal interpretation, or an external process is uncertain. On DUET-Bench, BeliefAct achieves the highest overall success rate of 86.7%, the fewest rounds at 61.4 versus 65.3-71.7 for baselines, and the lowest interaction cost of 169.7 m. Under a tighter 60-round budget, it completes 75.0% of episodes versus 65.0-67.5% for all four baselines. Qualitative analysis finds that on dynamic tasks, round savings emerge after the robot first observes an external change, highlighting the role of evidence-driven belief revision. It also transfers to two-agent Communicative Watch-and-Help, maintaining 100% completion with the fewest steps and shortest travel distance.

## 来源说明

当前保存的是来源摘要，不代表论文全文。请以原始来源为准。

> 「要点解读」由 AI Stack 依据上方已保存内容整理，不代表来源的完整表述；标注「推测：」的判断来自编辑，不是来源陈述。
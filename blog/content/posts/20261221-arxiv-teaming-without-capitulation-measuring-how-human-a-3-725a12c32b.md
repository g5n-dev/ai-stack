---
title: "Teaming Without Capitulation: Measuring How Human-AI Teams Co-Adapt"
date: 2026-12-21T04:04:12+08:00
draft: false
entry_kind: "auto"
tags: ["AI Agent", "cs.AI", "ArXiv", "来源快报"]
categories: []
source: "arxiv"
content_mode: "interpreted_brief"
publication_tier: "C+"
source_capture_mode: "abstract"
source_snapshot_sha256: "sha256:0f92b7e9c8fc8d41be20921ce6a61db8fca22a970fa13e08480955b76c578834"
source_payload_sha256: "sha256:b673480b50042328baf8c84eab57b7ddc5d3c5b2220141c0ce201ff983804626"
observation_id: obs_725a12c32b2846e8bf4bfc9e1fc7718b35aaf304d54402504390849a4d43815f
event_id: evt_50be474f7429212d51516672c0b59dc532743a5cb14b20b5a365653391b066a1
revision_id: rev_aa2e7cb2502d1cc5e771959cde332a7717b1d8596814e141738be3eae6111cd9
source_published_at: 2026-12-17T18:52:19Z
first_seen_at: 2026-12-20T20:02:31.342560Z
timestamp_confidence: publisher
lineage_relation: original
extractor_version: "source-contract-v1"
discovery_method: "arxiv_api"
source_completeness: "abstract_only"
source_is_truncated: false
source_support: 1.0
source_title_chars_original: 67
interpretation_sha256: "sha256:5549920607f946be0b11fdb958081516ba2cab824d4ca7a7a9cb90c77ed500d2"
description: "论文提出一套数学框架，分析人类与 AI 在相互适应过程中为何可能表现不佳。框架区分了协作趋于稳定、修复认知模型与保持响应三种状态，并给出由机器人单独实施的纠偏方法。"
external_url: http://arxiv.org/abs/2612.29398v1
parent_observation_id: null
last_seen_at: 2026-12-20T20:02:31.342560Z
---

## 基本信息

- **来源**: arxiv
- **原始来源**: [http://arxiv.org/abs/2612.29398v1](http://arxiv.org/abs/2612.29398v1)
- **发布域名**: arxiv.org
- **分类**: cs.AI
- **作者**: Matthew Gombolay

## 要点解读

### 这是什么
论文提出一套数学框架，分析人类与 AI 在相互适应过程中为何可能表现不佳。框架区分了协作趋于稳定、修复认知模型与保持响应三种状态，并给出由机器人单独实施的纠偏方法。

### 用在哪里
适合用于设计、评估人机协作系统，尤其关注双方持续相互适应时的稳定性与任务表现。研究者也可据此检验模型能否解释实际的人类与智能体协作过程。

### 可以推断的
- 推测：评价人机团队不能只看最终任务成绩，还可能需要考察双方适应过程是否稳定、是否存在认知模型偏差。
- 推测：当团队持续互动却效果变差时，纠偏设计可能比单纯提升单方能力更值得优先考虑。

## 来源摘要/节选

> A long-standing goal of human--machine teaming is a team that performs better than its best member. Yet, a meta-analysis of 106 experiments found that human--AI teams, on average, outperform the human alone (Hedges' g = 0.64) while underperforming the better of the human and the AI (g = -0.23). We propose a novel mathematical framework for human--machine teaming in which co-adaptation itself can make teaming hard. We model a team as two partners who each adapt to the other through a mental model of the other. We build on a decomposition of game dynamics from the study of learning in multi-agent systems. Our key insight is that the team's joint update splits into a pull toward equilibrium and a curl, a rotation that appears when the two mental models disagree, even when both partners share the goal. Misaligned goals also create curl when the partners' models of the task let their actions interact. When the disagreement is large enough, the curl turns the team around its equilibrium on every round, and with large enough steps the team spirals outward. We show that settling, model repair, and continued responsiveness are distinct properties of a team. We derive a correction that the robot alone applies, which lets the team settle at larger step sizes under stated conditions without changing either partner's model. We also construct two teams whose object settles at the same final position, one in which both partners keep adapting and one in which the human holds a fixed push. These results motivate evaluating how a team adapted alongside its task performance. We propose a model-dependent teaming index and call for experiments that test whether the model describes how people and agents adapt. Connections to over-reliance, sycophancy, and algorithm aversion, the tendency to abandon an algorithm after seeing the algorithm err, remain hypotheses rather than explanations of prior findings.

## 来源说明

当前保存的是来源摘要，不代表论文全文。请以原始来源为准。

> 「要点解读」由 AI Stack 依据上方已保存内容整理，不代表来源的完整表述；标注「推测：」的判断来自编辑，不是来源陈述。
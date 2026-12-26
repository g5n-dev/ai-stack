---
title: "Ramulus: A Multi-Agent System for Sustained Research, from First Idea to Closure"
date: 2026-12-26T17:55:46+08:00
draft: false
entry_kind: "auto"
tags: ["AI Agent", "cs.AI", "ArXiv", "来源快报"]
categories: []
source: "arxiv"
content_mode: "interpreted_brief"
publication_tier: "C+"
source_capture_mode: "abstract"
source_snapshot_sha256: "sha256:e70b3d411e4d438cccf8b2fedb8771f3060b0b2ee3814c010d4ab0aa49a13159"
source_payload_sha256: "sha256:81f88ea86464a703c16f3ad1e0cae8a42578cc88ff57d18cdc497126dd257fa6"
observation_id: obs_9dc1d600598fc8629e7b7fd614588f56880bb2cecf654e94bf1f5a1b557efe50
event_id: evt_e86650d3f8782109e381738eb78b2d422633ad545cd6b22be6c3a33e020e1e74
revision_id: rev_adcc7bb5a80ce7b7e6fc5be9b8489e1b139dbadadf8b9ee704def22effdf9631
source_published_at: 2026-12-24T18:57:07Z
first_seen_at: 2026-12-26T09:54:20.225953Z
timestamp_confidence: publisher
lineage_relation: original
extractor_version: "source-contract-v1"
discovery_method: "arxiv_api"
source_completeness: "abstract_only"
source_is_truncated: false
source_support: 1.0
source_title_chars_original: 80
interpretation_sha256: "sha256:fa087e5c29c8b9c522c0e241707a34bcfb08592fe0dbcd7095484861a947f913"
description: "Ramulus 是一种面向长期科研的多智能体系统，通过程序维护由各项主张组成的研究树，使研究能在不同智能体和阶段之间接续。它完成了平面 Delaunay 三角剖分最坏拉伸因子的精确求解，并对两种证明及数值步骤进行了核验。"
external_url: http://arxiv.org/abs/2612.41435v1
parent_observation_id: null
last_seen_at: 2026-12-26T09:54:20.225953Z
---

## 基本信息

- **来源**: arxiv
- **原始来源**: [http://arxiv.org/abs/2612.41435v1](http://arxiv.org/abs/2612.41435v1)
- **发布域名**: arxiv.org
- **分类**: cs.AI
- **作者**: Guanlin Mo、Kangke Cheng、Hu Ding

## 要点解读

### 这是什么
Ramulus 是一种面向长期科研的多智能体系统，通过程序维护由各项主张组成的研究树，使研究能在不同智能体和阶段之间接续。它完成了平面 Delaunay 三角剖分最坏拉伸因子的精确求解，并对两种证明及数值步骤进行了核验。

### 用在哪里
该系统适合需要持续推进复杂研究课题的团队与智能体开发者，尤其适用于研究问题难以在一次会话内完成、且需要积累并复用中间结论的任务。它也能从简短的研究描述出发，生成候选问题并评估其影响、新颖性与可行性。

### 可以推断的
- 推测：以结构化保存主张和核验步骤，可能比仅依赖长对话记录更适合追踪复杂科研的完整证据链。
- 推测：将问题提出、阶段性求解和最终闭环纳入同一系统，可能降低不同智能体交接研究时的信息损失。

## 来源摘要/节选

> Hard research problems are solved over the long term. A question is posed, partial results accumulate over years, and the line of research ends only when the question is closed. Agents built on large language models can now prove research-level theorems, but one agent covers only a short part of such a line: its judgment degrades over a long session, and its work ends with the session. Here we present Ramulus, a multi-agent system for sustained research. Ramulus keeps each line of research in a tree of claims that an ordinary program maintains, so the research continues from one agent to the next and from one campaign to the next. Ramulus determined the worst-case stretch factor of planar Delaunay triangulations, a problem that had been open for nearly four decades. The best known bounds were 1.5932 from below and 1.5949 from above. Ramulus proved in two different ways that the value is exactly 1.5934986... The first proof took two campaigns: one found a candidate for the exact value, together with constructions that approach it from below, and the next started from its claims and proved the value. The second proof works directly on the triangulations, without the chains of disks through which the best bounds had been proved since 2011. We have checked both proofs, and their numerical steps are verified with interval arithmetic. Ramulus also starts lines of research. From one paragraph that describes a topic, it poses research questions and assesses the impact, novelty and feasibility of each question after a first attempt to answer it. A campaign on one of these questions produced a complete study that certifies, query by query, what a dense retrieval index cannot retrieve. Together, these results span every stage of a line of research, from the first idea to closure.

## 来源说明

当前保存的是来源摘要，不代表论文全文。请以原始来源为准。

> 「要点解读」由 AI Stack 依据上方已保存内容整理，不代表来源的完整表述；标注「推测：」的判断来自编辑，不是来源陈述。
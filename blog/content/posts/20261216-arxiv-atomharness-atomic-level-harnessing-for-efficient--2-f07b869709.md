---
title: "AtomHarness: Atomic-Level Harnessing for Efficient Agentic Robots"
date: 2026-12-16T00:48:46+08:00
draft: false
entry_kind: "auto"
tags: ["大语言模型", "AI Agent", "cs.RO", "ArXiv", "来源快报"]
categories: []
source: "arxiv"
content_mode: "interpreted_brief"
publication_tier: "C+"
source_capture_mode: "abstract"
source_snapshot_sha256: "sha256:26b6217281a786bef6ab20226c71ab19d812f4c8a5f7972150b04be95745935b"
source_payload_sha256: "sha256:bfebf3ca1ffc7ec44755495e3aab59fcb14e76982951643eece83b60ec23dbcd"
observation_id: obs_f07b8697094654c5df7f11ce977621f9ddb1856bcf6d4cb78308d4efc5d055b7
event_id: evt_0b0108ec3ef73fe4496f3278ea5972da6afc48dd2915aac23d5029e586d6575c
revision_id: rev_4f2e8a517a2000ae993c77ebe17c0dbdb7acb28ba46321ddedd580992ecf2ee9
source_published_at: 2026-12-14T18:59:36Z
first_seen_at: 2026-12-15T16:47:23.252813Z
timestamp_confidence: publisher
lineage_relation: original
extractor_version: "source-contract-v1"
discovery_method: "arxiv_api"
source_completeness: "abstract_only"
source_is_truncated: false
source_support: 1.0
source_title_chars_original: 65
interpretation_sha256: "sha256:d65134cf03d1c8eeccfb709be5e94bb31de11098cacfead93446313202d1b14f"
description: "AtomHarness 将机器人操作任务拆成可校验的原子动作，由解析式控制或冻结的视觉-语言-动作模型执行，仅在规划与失败恢复时调用大语言模型。作者报告其在 LIBERO-PRO 和 RoboTwin 2.0 上显著提升冻结的 π₀.₅ 成功率，并大幅减少大语言模型调用与输入令牌。"
external_url: http://arxiv.org/abs/2612.22959v1
parent_observation_id: null
last_seen_at: 2026-12-15T16:47:23.252813Z
---

## 基本信息

- **来源**: arxiv
- **原始来源**: [http://arxiv.org/abs/2612.22959v1](http://arxiv.org/abs/2612.22959v1)
- **发布域名**: arxiv.org
- **分类**: cs.RO
- **作者**: Wenrui Bao、Anh Dao、Chetan Choudhary 等

## 要点解读

### 这是什么
AtomHarness 将机器人操作任务拆成可校验的原子动作，由解析式控制或冻结的视觉-语言-动作模型执行，仅在规划与失败恢复时调用大语言模型。作者报告其在 LIBERO-PRO 和 RoboTwin 2.0 上显著提升冻结的 π₀.₅ 成功率，并大幅减少大语言模型调用与输入令牌。

### 用在哪里
该方法面向大语言模型逐步驱动的机器人操作流程，尤其适合关注执行效率、调用成本和失败恢复能力的机器人研究者与系统开发者。

### 可以推断的
- 推测：把复杂任务拆成效果可检查的原子动作，可能有助于定位失败环节并实施针对性恢复。
- 推测：让大语言模型负责高层规划、专用模块负责精确执行，可能比每一步都依赖大语言模型更适合实时机器人系统。

## 来源摘要/节选

> Agentic robots have rapidly gained traction in robot manipulation. An LLM agent perceives the scene through tools and controls the arm with analytic primitives, often with a frozen vision-language-action model (VLA) as one more primitive. Such systems are robust where end-to-end policies are not. However, this robustness comes from calling the LLM at every step, which makes them expensive and slow. We ask whether the LLM is actually needed at every step. To answer this, we split a task into atomic actions (atoms), short motions with one checkable effect. We find that executing an atom requires precise control rather than reasoning, and that analytic primitives and the VLA have different strengths across atom types. Based on this finding, we propose AtomHarness, an agentic robot organized around atoms instead of per-step LLM calls. An LLM planner translates the instruction into a task-level plan, each atom is executed by an analytic primitive or the frozen VLA according to their strengths, and an LLM agent is invoked only to recover from failures. Without task memory or fine-tuning, AtomHarness raises the success rate of a frozen $π_{0.5}$ by 48.0 points on LIBERO-PRO and 15.8 points on RoboTwin 2.0, and matches Harness VLA on LIBERO-PRO with one seventh of the LLM calls and about 80 times fewer input tokens.

## 来源说明

当前保存的是来源摘要，不代表论文全文。请以原始来源为准。

> 「要点解读」由 AI Stack 依据上方已保存内容整理，不代表来源的完整表述；标注「推测：」的判断来自编辑，不是来源陈述。
---
title: "FrontierCutBench: Benchmarking AI Agents for Professional Video Editing and Creation"
date: 2026-12-19T14:18:40+08:00
draft: false
entry_kind: "auto"
tags: ["大语言模型", "AI Agent", "生成式 AI", "cs.AI", "ArXiv", "来源快报"]
categories: []
source: "arxiv"
content_mode: "interpreted_brief"
publication_tier: "C+"
source_capture_mode: "abstract"
source_snapshot_sha256: "sha256:04bb7e8972a4229540e5a9e1c3713a5073c8786bc557dc3fcd9cb1a85064a61f"
source_payload_sha256: "sha256:97801695fd595e69c1f0639001240ac38c178b6604380b1a5a67c3d6d0eb79f8"
observation_id: obs_5bb7e1516f9b1deeeee26bf42a1a5e84401fd779055ed439e50642fcbbae4c4f
event_id: evt_6992db808653293bfbd866500ca3b64ffac3106a254adcd10857c818dd1b8a2a
revision_id: rev_360211ab67277c665654442eebb5f829d21e7fbbd063f3cf35b8f21b5ec4c6b9
source_published_at: 2026-12-17T18:58:00Z
first_seen_at: 2026-12-19T06:17:04.576175Z
timestamp_confidence: publisher
lineage_relation: original
extractor_version: "source-contract-v1"
discovery_method: "arxiv_api"
source_completeness: "abstract_only"
source_is_truncated: false
source_support: 1.0
source_title_chars_original: 84
interpretation_sha256: "sha256:9c9b86858757b84aef3d654336a8cc41c122a65c58bccb794579b8f4070f1fd1"
description: "FrontierCutBench 是一个面向专业视频编辑与创作的端到端基准，覆盖 225 项真实任务和 9 类场景，考察智能体理解素材、规划剪辑、调用工具并完成渲染的全流程能力。任务按结果确定性分为程序化校验、参考引导和开放式评分三个层级。"
external_url: http://arxiv.org/abs/2612.29424v1
parent_observation_id: null
last_seen_at: 2026-12-19T06:17:04.576175Z
---

## 基本信息

- **来源**: arxiv
- **原始来源**: [http://arxiv.org/abs/2612.29424v1](http://arxiv.org/abs/2612.29424v1)
- **发布域名**: arxiv.org
- **分类**: cs.AI
- **作者**: Qingle Liu、Chunyu Liu、Wenyi Li 等

## 要点解读

### 这是什么
FrontierCutBench 是一个面向专业视频编辑与创作的端到端基准，覆盖 225 项真实任务和 9 类场景，考察智能体理解素材、规划剪辑、调用工具并完成渲染的全流程能力。任务按结果确定性分为程序化校验、参考引导和开放式评分三个层级。

### 用在哪里
它可用于比较不同 AI 智能体在日常后期制作、长视频剪辑、程序化视频生成等任务上的表现，尤其适合视频工具开发者和智能体研发团队参考。当前评测显示，没有智能体达到 60/100 的综合成绩。

### 可以推断的
- 推测：评估重点已经从单一视觉子任务转向多工具协作、长流程规划和最终成片交付，这更接近实际视频生产环境。
- 推测：不同智能体存在明显专长差异，实际选型时可能需要结合叙事创作、精确修复或代码生成等具体任务，而非只看综合排名。

## 来源摘要/节选

> Real-world video production requires an agent to close the entire loop: comprehend raw multimodal footage, plan cuts, invoke code or editing tools, and render a finished video. Existing benchmarks, however, isolate visual subtasks, short-clip diffusion edits, or text-only proxies. We introduce FrontierCutBench, an end-to-end benchmark of 225 real-world tasks across 9 categories spanning everyday post-production on short-to-long audiovisual footage alongside frontier Code2Video and programmatic creation, with editable project delivery and an analyzable evaluation protocol. Tasks are organized into three tiers of ground-truth determinacy: Deterministic tasks graded programmatically against exact targets (L1), Reference-Guided tasks combining reference checks with independent defect deduction (L2), and Open-Ended tasks evaluated through evidence-grounded rubrics calibrated to human judgment (L3). Across 13 evaluated agents, no system reaches 60/100 overall. Manus 2.0 ranks first overall, followed closely by GPT-6.3-astra and Gemini 4 Neon in the leading tier, with clear specialization across creative narrative editing (Manus 2.0), exact restoration and Code2Video synthesis (GPT-6.3-astra), and balanced cross-tier execution (Gemini 4 Neon). Across the vast majority of evaluated agents, programmatic video creation consistently outpaces real-footage post-production and long-horizon cutting, revealing fine-grained spatiotemporal precision and sustained narrative control as the decisive bottlenecks ahead.

## 来源说明

当前保存的是来源摘要，不代表论文全文。请以原始来源为准。

> 「要点解读」由 AI Stack 依据上方已保存内容整理，不代表来源的完整表述；标注「推测：」的判断来自编辑，不是来源陈述。
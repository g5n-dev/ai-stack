---
title: "$μ$-Bench: Benchmarking Multi-User Task Completion in Shared Interaction Voice Agents"
date: 2026-11-29T02:57:07+08:00
draft: false
entry_kind: "auto"
tags: ["AI Agent", "cs.CL", "ArXiv", "来源快报"]
categories: []
source: "arxiv"
content_mode: "interpreted_brief"
publication_tier: "C+"
source_capture_mode: "abstract"
source_snapshot_sha256: "sha256:4a1e5c8f540b579b2549147f4dd696083a5f8ba1ae1812a6a78ec802dfc0d1ab"
source_payload_sha256: "sha256:001086c5b56f1bb1a144ee07cb3b3cd5f82ace86e0c1cef588f4533ece01e10f"
observation_id: obs_2477e7048eea6d9384d1e2c8574b1e5e8ca061b9391a74a9eb243edfa442ea02
event_id: evt_bd9b3bcc00ea5604dc7b707ac62cca2be7ed666daf8249d2d6edfd9667a74d03
revision_id: rev_9722ede72bf5e7c96aaa79b1314cfe419f56535d37f5a3e48886d02ded092628
source_published_at: 2026-11-25T18:58:42Z
first_seen_at: 2026-11-28T18:55:45.472757Z
timestamp_confidence: publisher
lineage_relation: original
extractor_version: "source-contract-v1"
discovery_method: "arxiv_api"
source_completeness: "abstract_only"
source_is_truncated: false
source_support: 1.0
source_title_chars_original: 85
interpretation_sha256: "sha256:7cb02ae6ba28d943373d5febc6b8597628318361759d7af4ad972c45d8b9a1c4"
description: "μ-Bench 是一种面向共享交互语音代理的多用户任务完成基准，模拟具备不同目标、知识与权限的参与者在全双工对话中动态回应，并通过联合任务成功率和诊断指标评估代理表现。"
external_url: http://arxiv.org/abs/2611.34920v1
parent_observation_id: null
last_seen_at: 2026-11-28T18:55:45.472757Z
---

## 基本信息

- **来源**: arxiv
- **原始来源**: [http://arxiv.org/abs/2611.34920v1](http://arxiv.org/abs/2611.34920v1)
- **发布域名**: arxiv.org
- **分类**: cs.CL
- **作者**: Qihao Lin、Guanxu Chen、Shuhang Zheng 等

## 要点解读

### 这是什么
μ-Bench 是一种面向共享交互语音代理的多用户任务完成基准，模拟具备不同目标、知识与权限的参与者在全双工对话中动态回应，并通过联合任务成功率和诊断指标评估代理表现。

### 用在哪里
它适用于共享空间中的语音代理开发与评测，覆盖 20 个领域、100 个场景和 800 个测试案例，既考察工具调用，也考察无工具场景下的协作、隐私与任务完成情况。

### 可以推断的
- 推测：多用户语音代理在实际部署前，可能需要重点检验不同用户之间的权限隔离、任务归属和会话状态管理。
- 推测：该基准或可用于比较不同语音代理系统在多轮交互、群体规模变化及工具调用场景下的可靠性。

## 来源摘要/节选

> Voice agents in shared spaces must satisfy interdependent multi-user requests while upholding per-user authority, privacy, and task constraints. Existing evaluations offer limited coverage when participants react throughout a session. We introduce $μ$-Bench, a benchmark for joint task completion in closed-loop, full-duplex multi-user voice interaction. Simulated participants act from isolated profiles of goals, knowledge, and permissions, adapting to the agent's speech and tool outcomes. Across 20 domains, 100 scenarios vary group size, acoustics, and follow-up demands to form 800 cases (408 tool-augmented, 392 tool-free). Joint Task Success (JTS) requires all user goals, privacy boundaries, and terminal states to hold jointly, while Pure JTS further disallows unauthorized tool calls; Attribution, Threading, and Coordination (ATC) diagnostics localize failures. Across 13 voice agents, proprietary systems peak at 62.24\% tool-free and 65.44\% tool-augmented success, while open-weight models remain below 20\%. ATC diagnostics show that open-weight models lag primarily in multi-turn attribution and threading, and controlled contrasts reveal that larger groups consistently degrade joint task success across capable systems. By coupling reactive multi-user simulation with verifiable session-level outcomes, $μ$-Bench provides a rigorous testbed for shared voice agents.

## 来源说明

当前保存的是来源摘要，不代表论文全文。请以原始来源为准。

> 「要点解读」由 AI Stack 依据上方已保存内容整理，不代表来源的完整表述；标注「推测：」的判断来自编辑，不是来源陈述。
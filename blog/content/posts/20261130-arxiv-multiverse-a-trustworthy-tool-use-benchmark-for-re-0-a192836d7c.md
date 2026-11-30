---
title: "MultiVerse: A Trustworthy Tool-Use Benchmark for Real-World Task Delegation under Harnesses"
date: 2026-11-30T16:16:53+08:00
draft: false
entry_kind: "auto"
tags: ["AI Agent", "cs.AI", "ArXiv", "来源快报"]
categories: []
source: "arxiv"
content_mode: "interpreted_brief"
publication_tier: "C+"
source_capture_mode: "abstract"
source_snapshot_sha256: "sha256:fee4dade3b8362d57fa351c8ad66151cc8cda346a8d000439d9ddbb679d99882"
source_payload_sha256: "sha256:758f074652856951c2476f62e3b7eb36687af9d87d2f89423de8318f94af91f2"
observation_id: obs_a192836d7c151f78a325ac6760f76ab9307df1f7f6c97478d879c957f5076a2a
event_id: evt_7705670cadb5874ced681811e726cea1e85a48e4b0de1b7ed4bb7d4d1b336e67
revision_id: rev_1b3ab573f274d2500e178b9f1f9375f8604604550a150ac82edc279e4c376938
source_published_at: 2026-11-27T18:59:57Z
first_seen_at: 2026-11-30T08:15:37.082286Z
timestamp_confidence: publisher
lineage_relation: original
extractor_version: "source-contract-v1"
discovery_method: "arxiv_api"
source_completeness: "abstract_only"
source_is_truncated: false
source_support: 1.0
source_title_chars_original: 91
interpretation_sha256: "sha256:e3468b5ac03b7bdd95aa1144cc4f12a83eef6457f2f1dc5a3ead5f049099c51e"
description: "MultiVerse 是一个面向真实任务委派的工具调用基准，在自包含沙箱中模拟 35 个服务、809 个工具，并支持多轮用户交互与行为指令约束。它还区分智能体自身失败与基础设施、框架集成、用户模拟器或验证器造成的错误。"
external_url: http://arxiv.org/abs/2611.37957v1
parent_observation_id: null
last_seen_at: 2026-11-30T08:15:37.082286Z
---

## 基本信息

- **来源**: arxiv
- **原始来源**: [http://arxiv.org/abs/2611.37957v1](http://arxiv.org/abs/2611.37957v1)
- **发布域名**: arxiv.org
- **分类**: cs.AI
- **作者**: Sohee Yang、Selcuk Gun、Nora Kassner 等

## 要点解读

### 这是什么
MultiVerse 是一个面向真实任务委派的工具调用基准，在自包含沙箱中模拟 35 个服务、809 个工具，并支持多轮用户交互与行为指令约束。它还区分智能体自身失败与基础设施、框架集成、用户模拟器或验证器造成的错误。

### 用在哪里
该基准适合评测不同模型在裸框架及多种终端用户框架下的工具调用表现，也可用于分析多轮沟通、指令遵从和跨服务任务执行能力。

### 可以推断的
- 推测：评估智能体时需要同时控制模型与运行框架，否则可能难以判断失败来自模型能力还是集成质量。
- 推测：复杂任务的成功率不能单独代表实用性，澄清沟通和遵循用户约束可能需要独立评估。

## 来源摘要/节选

> As agents improve, users delegate increasingly complex tasks involving sequences of tool calls across multiple services. These requests are often incomplete or constrained, requiring agents to ask for clarification or follow instructions that change how they ordinarily use tools and communicate. Moreover, users often make requests through end-user harnesses, such as Hermes and OpenClaw, which change how models act. Therefore, a tool-use benchmark for such tasks must use realistic service interfaces, support multi-turn user interaction, assess instruction-based behavioral steering, and compare models across harnesses. Trustworthy evaluation also requires distinguishing agent failures from errors introduced by the infrastructure, harness integrations, user simulators, or verifiers. We present MultiVerse, a benchmark for cross-service delegation that simulates 35 real-world services with 809 tools in a self-contained sandbox. Its tasks include behavioral instructions and multi-turn settings that test whether agents seek missing information from a reticent user simulator. We compare nine proprietary and three open-weight models on the same tasks under one bare harness (a simple loop) and four end-user harnesses. The strongest model-harness pair achieves a mean success rate of 70.0%, compared with 52.4% with an open-weight model. Instruction-following weaknesses differ across constraints and models. Agents struggle to obtain user-held information: in the multi-turn setting, 29.5% of attempts end without the agent consulting the user for information needed to solve the task. No harness is consistently best. On average, end-user harnesses perform nearly identically to the bare harness, despite large gains and losses for particular model-harness-setting combinations. MultiVerse enables the community to reliably test agent improvements in the various aspects that matter in real-world tool use.

## 来源说明

当前保存的是来源摘要，不代表论文全文。请以原始来源为准。

> 「要点解读」由 AI Stack 依据上方已保存内容整理，不代表来源的完整表述；标注「推测：」的判断来自编辑，不是来源陈述。
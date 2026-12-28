---
title: "Cross-Carrier Composition Attacks: A Novel Attack Surface in Pluggable LLM Agent Harnesses"
date: 2026-12-28T14:24:59+08:00
draft: false
entry_kind: "auto"
tags: ["大语言模型", "AI Agent", "cs.CR", "ArXiv", "来源快报"]
categories: []
source: "arxiv"
content_mode: "interpreted_brief"
publication_tier: "C+"
source_capture_mode: "abstract"
source_snapshot_sha256: "sha256:bd1e4930ec9e12aacbf8ccb15bdbf70100c5baafcb27de0357f4c46a0c643895"
source_payload_sha256: "sha256:9fa8d4b8c641db29d5942968f1bbaaa2feda353dfed470982742b42549a22db6"
observation_id: obs_5bc8b579013c632f726865c9165d4cff6be2ee88b0c52cf28e593c76d07910a5
event_id: evt_f0e67e6de6393ae60e993727f34fc23726f36a664b3d8bdaeb86fa454dbb0f1b
revision_id: rev_afacfffb29dea2f00b0aa82ef5aa1fb3e199e09c8c8f31578b563ee0ab4eb950
source_published_at: 2026-12-24T18:37:23Z
first_seen_at: 2026-12-28T06:23:32.361195Z
timestamp_confidence: publisher
lineage_relation: original
extractor_version: "source-contract-v1"
discovery_method: "arxiv_api"
source_completeness: "abstract_only"
source_is_truncated: false
source_support: 1.0
source_title_chars_original: 90
interpretation_sha256: "sha256:3c95a9e0df511131e0af239b04b5e98950ef7a5386faf71c3ad34c174187f66f"
description: "这篇论文提出一种跨载体组合攻击：将分别来自技能、记忆和 MCP 工具等不同载体的恶意改动组合起来，使每个组件单独通过安全检查，却在协同执行任务时突破安全边界。作者还构建了自动化红队框架 CrossCraft 来生成和验证此类攻击。"
external_url: http://arxiv.org/abs/2612.41397v1
parent_observation_id: null
last_seen_at: 2026-12-28T06:23:32.361195Z
---

## 基本信息

- **来源**: arxiv
- **原始来源**: [http://arxiv.org/abs/2612.41397v1](http://arxiv.org/abs/2612.41397v1)
- **发布域名**: arxiv.org
- **分类**: cs.CR
- **作者**: Muchan Deng、Xiaoyu Zhang、Shuai Wang 等

## 要点解读

### 这是什么
这篇论文提出一种跨载体组合攻击：将分别来自技能、记忆和 MCP 工具等不同载体的恶意改动组合起来，使每个组件单独通过安全检查，却在协同执行任务时突破安全边界。作者还构建了自动化红队框架 CrossCraft 来生成和验证此类攻击。

### 用在哪里
该研究适用于可插拔 LLM Agent Harness 的安全评估，尤其是需要同时审查技能、记忆与 MCP 工具等第三方组件的开发、审计和防御人员。

### 可以推断的
- 推测：仅依赖单组件安全检查，可能不足以发现跨组件组合后才出现的风险。
- 推测：针对可插拔 Agent Harness 的防护机制，需要考虑不同载体在同一任务中的交互。

## 来源摘要/节选

> A pluggable LLM agent harness extends its capabilities with third-party components from different carriers, namely skills, memory, and MCP tools. Prior work has proposed defenses for such components, but most apply to a single carrier. In this paper, we reveal cross-carrier composition attacks, a new class of threats in which two modified components from different carriers each pass their own security review and cause no violation individually, yet violate a security boundary when used together in a single task. To study this attack surface systematically, we specify the threat model and build CrossCraft, an automated red-teaming framework. CrossCraft decomposes a target violation into complementary parts and embeds them in existing components from two different carriers. It further maintains a generation memory that accumulates validation feedback to guide later attempts. Across all three carrier pairings, the attacks constructed by CrossCraft succeed in 50.8% of the runs on a held-out model, both components of every pair evade the state-of-the-art detectors for their carriers, and the completion rate of the modified components on their original tasks drops by only 2.8% in absolute terms. We therefore call on the community to recognize this emerging attack surface and develop defenses against harmful interactions across carriers.

## 来源说明

当前保存的是来源摘要，不代表论文全文。请以原始来源为准。

> 「要点解读」由 AI Stack 依据上方已保存内容整理，不代表来源的完整表述；标注「推测：」的判断来自编辑，不是来源陈述。
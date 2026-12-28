---
title: "Memory in the Last Place: Stored Records for Coding Agents with a Bounded Net Loss"
date: 2026-12-28T07:51:33+08:00
draft: false
entry_kind: "auto"
tags: ["大语言模型", "AI Agent", "cs.AI", "ArXiv", "来源快报"]
categories: []
source: "arxiv"
content_mode: "interpreted_brief"
publication_tier: "C+"
source_capture_mode: "abstract"
source_snapshot_sha256: "sha256:34bf558e65f778df52cd4c4190f738f207bcd87aa54350ba25c8a9f9df57e031"
source_payload_sha256: "sha256:bd8ddaddb7863ffce433bece05442ee8ee723bfe7ea1d207fa8cb61a9e702dcf"
observation_id: obs_09f908e03ea046352d885307b20150ba4ed8f4246be607fc2a594d294a74af7f
event_id: evt_8e98742afcfc05a5828f0dc5cf9433cc33b901e245281ae4b8e29918c6388dd3
revision_id: rev_bbf29e4644d608e4fce0df2143361988ce991101159e21fe877a6c5e2b9adb81
source_published_at: 2026-12-24T18:43:14Z
first_seen_at: 2026-12-27T23:50:14.648214Z
timestamp_confidence: publisher
lineage_relation: original
extractor_version: "source-contract-v1"
discovery_method: "arxiv_api"
source_completeness: "abstract_only"
source_is_truncated: false
source_support: 1.0
source_title_chars_original: 82
interpretation_sha256: "sha256:1ffacc82d18ebb48a9a7ebb82534f779178defa97cd9b59337af50755f14bd50"
description: "这项研究提出一种“最后一次尝试”记忆机制：编码代理先独立解题，全部尝试失败后才读取历史修复记录，并让所有末次尝试共享预付损失预算。离线实验显示，合适的记录能增加通过测试的函数，而错误记录造成的额外损失可由预算约束。"
external_url: http://arxiv.org/abs/2612.41406v1
parent_observation_id: null
last_seen_at: 2026-12-27T23:50:14.648214Z
---

## 基本信息

- **来源**: arxiv
- **原始来源**: [http://arxiv.org/abs/2612.41406v1](http://arxiv.org/abs/2612.41406v1)
- **发布域名**: arxiv.org
- **分类**: cs.AI
- **作者**: Mehmet Iscan

## 要点解读

### 这是什么
这项研究提出一种“最后一次尝试”记忆机制：编码代理先独立解题，全部尝试失败后才读取历史修复记录，并让所有末次尝试共享预付损失预算。离线实验显示，合适的记录能增加通过测试的函数，而错误记录造成的额外损失可由预算约束。

### 用在哪里
它适用于需要检索历史故障与修复经验、又希望限制记忆调用成本和风险的编码代理。开发者也可借此评估：是否值得在常规重试失败后，再给代理一次使用历史记录的补救机会。

### 可以推断的
- 推测：对于代码修复、故障排查等测试结果相对可靠的场景，这种设计可能比无限重试或无条件使用记忆更容易控制风险。
- 推测：只有记录包含可操作的修复信息时，末次尝试才更可能带来收益；仅描述故障可能不足以帮助代理通过测试。

## 来源摘要/节选

> Large language model (LLM) coding agents retrieve records of earlier issues as memory. An unsuitable record can make an agent fail tasks it would solve alone. For agents with memory, known guarantees hold in expectation or with high probability, not in every run. In this study, a last-place memory rule with a prepaid loss account is developed. The LLM first works without memory. Only when all its attempts fail the tests is one record placed in a clean context for a last attempt, kept only if it passes. Last attempts share an account, whose budget covers the cost and worst-case harm of each until a person or hidden tests assess it. The rule was evaluated offline on outputs of Qwen3.5-4B and Qwen2.5-1.5B for 274 faulty MBPP+ and 108 HumanEvalFix functions. To test the gain on MBPP+, the larger LLM was given constructed records with the repair. Over another retry, the last attempt gained a net 0.461 solved functions per failed one (95% CI 0.346 to 0.576). Records only describing the fault gave the smaller LLM no such significant gain. To test the harm, it was given incorrect patches that tests mostly rejected. Any loss against stopping was below 0.05, but against another retry it was 0.082. In 400 streams replayed from 16 HumanEvalFix functions with incorrect patches that pass tests, a budget of 5 held the maximum net loss of the larger LLM to 4.0 functions, against 30.8 without one. Three properties are proved for any record, if assessments are correct, cost and harm are bounded, and no issue affects another. A solution that passed the tests is never replaced. While the budget lasts, even an oracle selector of the same retry or last attempt gains at most the cost of one per failed issue over making both, apart from test errors. In every run, the net loss of last attempts stays within the budget. Memory can add solutions within a preset loss limit, without learning which records to trust.

## 来源说明

当前保存的是来源摘要，不代表论文全文。请以原始来源为准。

> 「要点解读」由 AI Stack 依据上方已保存内容整理，不代表来源的完整表述；标注「推测：」的判断来自编辑，不是来源陈述。
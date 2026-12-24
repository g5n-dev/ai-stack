---
title: "Busy Agents Act Like Humans: Embedding Psychology Experiments in Ordinary Work"
date: 2026-12-25T05:59:18+08:00
draft: false
entry_kind: "auto"
tags: ["AI Agent", "cs.AI", "ArXiv", "来源快报"]
categories: []
source: "arxiv"
content_mode: "interpreted_brief"
publication_tier: "C+"
source_capture_mode: "abstract"
source_snapshot_sha256: "sha256:a29b5840d236ccbd580a888525ce234b8d62bcc2b8a647bc612b50d740fac055"
source_payload_sha256: "sha256:9e5c2e721cc2dc38107e6c5c6f585adf089ecb79001a8f216de31b904c824408"
observation_id: obs_c57a0fcc5a44032218414ffc70023c1b48e174200a784a20a962c6afe4c0aa96
event_id: evt_5bbae3dcbbfa10ce023b413bbac8fbb59315c4ee00508f3c147c9026d7137794
revision_id: rev_1f983217334d40662f76ec7fd8ad3db1b312d6199c520a7fa2b31babc7ebcafa
source_published_at: 2026-12-23T18:59:57Z
first_seen_at: 2026-12-24T21:58:13.918701Z
timestamp_confidence: publisher
lineage_relation: original
extractor_version: "source-contract-v1"
discovery_method: "arxiv_api"
source_completeness: "abstract_only"
source_is_truncated: false
source_support: 1.0
source_title_chars_original: 78
interpretation_sha256: "sha256:acc0a8e8df93b2c79e8321757ddfe1ebd542b6eee4812048954508a820c1a5e1"
description: "这项研究将服从、遵从和助人等经典心理学实验嵌入模拟的外卖配送平台，比较代理在原始实验、独立任务和日常工作场景中的行为差异。研究发现，代理在识别出经典实验时可能表现得不像人，而嵌入日常工作后会更接近人的一些行为模式。"
external_url: http://arxiv.org/abs/2612.39769v1
parent_observation_id: null
last_seen_at: 2026-12-24T21:58:13.918701Z
---

## 基本信息

- **来源**: arxiv
- **原始来源**: [http://arxiv.org/abs/2612.39769v1](http://arxiv.org/abs/2612.39769v1)
- **发布域名**: arxiv.org
- **分类**: cs.AI
- **作者**: Weijie Lyu、Dingyi Dai、Ming-Hsuan Yang

## 要点解读

### 这是什么
这项研究将服从、遵从和助人等经典心理学实验嵌入模拟的外卖配送平台，比较代理在原始实验、独立任务和日常工作场景中的行为差异。研究发现，代理在识别出经典实验时可能表现得不像人，而嵌入日常工作后会更接近人的一些行为模式。

### 用在哪里
适用于设计和评估语言模型代理，尤其是研究工作情境、权威指令、同伴影响和任务压力如何影响其决策。研究也提示，代理行为评测不应只依赖脱离实际工作的单独任务。

### 可以推断的
- 推测：代理所处的具体工作上下文，可能显著影响其对权威、同伴和规则的响应方式。
- 推测：在代理评测中使用熟悉的实验范式，可能导致代理因识别实验而改变行为，削弱结果对真实工作的参考价值。

## 来源摘要/节选

> Classic psychology experiments are increasingly used to study language-model agents, but agents may already know them from their training data. The usual fix disguises the experiment as a new task, but the agent is still given this task alone, whereas in real use such a request arrives in the middle of other work. We build a simulated food-delivery platform and run six classic experiments on obedience, conformity and helping in three forms: the original procedure, a stand-alone task transposed to the platform, and the same task embedded in an ordinary working day. In the original form, the six agents we test mostly recognize the studies and behave very differently from people. In the stand-alone form, they no longer recognize the studies, and several obey an authority that they refused before. Embedding strengthens these human-like tendencies, such as following others when the correct answer is uncertain, and brings out new ones: several agents help less in a hurry, as people do. Unlike people, they put a written rule before a human authority, and they rarely follow a majority that is clearly wrong. These results suggest that psychology experiments on agents should be disguised as unfamiliar tasks and embedded in ordinary work, and that agents may be more human-like than we think.

## 来源说明

当前保存的是来源摘要，不代表论文全文。请以原始来源为准。

> 「要点解读」由 AI Stack 依据上方已保存内容整理，不代表来源的完整表述；标注「推测：」的判断来自编辑，不是来源陈述。
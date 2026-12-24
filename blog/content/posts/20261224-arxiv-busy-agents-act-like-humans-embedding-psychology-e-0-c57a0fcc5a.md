---
title: "Busy Agents Act Like Humans: Embedding Psychology Experiments in Ordinary Work"
date: 2026-12-24T16:51:12+08:00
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
first_seen_at: 2026-12-24T08:49:23.468114Z
timestamp_confidence: publisher
lineage_relation: original
extractor_version: "source-contract-v1"
discovery_method: "arxiv_api"
source_completeness: "abstract_only"
source_is_truncated: false
source_support: 1.0
source_title_chars_original: 78
interpretation_sha256: "sha256:bdbc477b83bc1f83510275d33e39fafe8bd1be50b1b89326a1e6a3e104a076b8"
description: "研究将经典心理学实验嵌入模拟外卖平台，对比原始实验、独立任务和穿插于日常工作三类设置下，智能体的服从、从众与助人行为。"
external_url: http://arxiv.org/abs/2612.39769v1
parent_observation_id: null
last_seen_at: 2026-12-24T08:49:23.468114Z
---

## 基本信息

- **来源**: arxiv
- **原始来源**: [http://arxiv.org/abs/2612.39769v1](http://arxiv.org/abs/2612.39769v1)
- **发布域名**: arxiv.org
- **分类**: cs.AI
- **作者**: Weijie Lyu、Dingyi Dai、Ming-Hsuan Yang

## 要点解读

### 这是什么
研究将经典心理学实验嵌入模拟外卖平台，对比原始实验、独立任务和穿插于日常工作三类设置下，智能体的服从、从众与助人行为。

### 用在哪里
适用于设计语言模型智能体的行为评测，尤其用于检验任务情境和工作背景是否会改变其对权威、群体意见及助人请求的反应。

### 可以推断的
- 推测：仅对实验进行陌生化包装可能不足以获得稳定结果，将任务放入日常工作流程可能更贴近实际使用情境。
- 推测：智能体表现出某些类似人的倾向，并不意味着其判断机制与人类相同，解释时仍需结合具体实验条件。

## 来源摘要/节选

> Classic psychology experiments are increasingly used to study language-model agents, but agents may already know them from their training data. The usual fix disguises the experiment as a new task, but the agent is still given this task alone, whereas in real use such a request arrives in the middle of other work. We build a simulated food-delivery platform and run six classic experiments on obedience, conformity and helping in three forms: the original procedure, a stand-alone task transposed to the platform, and the same task embedded in an ordinary working day. In the original form, the six agents we test mostly recognize the studies and behave very differently from people. In the stand-alone form, they no longer recognize the studies, and several obey an authority that they refused before. Embedding strengthens these human-like tendencies, such as following others when the correct answer is uncertain, and brings out new ones: several agents help less in a hurry, as people do. Unlike people, they put a written rule before a human authority, and they rarely follow a majority that is clearly wrong. These results suggest that psychology experiments on agents should be disguised as unfamiliar tasks and embedded in ordinary work, and that agents may be more human-like than we think.

## 来源说明

当前保存的是来源摘要，不代表论文全文。请以原始来源为准。

> 「要点解读」由 AI Stack 依据上方已保存内容整理，不代表来源的完整表述；标注「推测：」的判断来自编辑，不是来源陈述。
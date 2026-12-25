---
title: "Strongly Language-Centric Causal World Models"
date: 2026-12-26T06:52:55+08:00
draft: false
entry_kind: "auto"
tags: ["计算机视觉", "Prompt 工程", "cs.CV", "ArXiv", "来源快报"]
categories: []
source: "arxiv"
content_mode: "interpreted_brief"
publication_tier: "C+"
source_capture_mode: "abstract"
source_snapshot_sha256: "sha256:4d774c383912b38622ed66e2ab0c255225197070424897564e77472543d56413"
source_payload_sha256: "sha256:ee4f37078940dc4bc6aef196c7303af39a16e375b87a07cb2ea10ee0599c69ac"
observation_id: obs_1e46333236c0bd12f89c21bdb60f8b9ad06ec7f26c22e3c44c488d9cc628e17f
event_id: evt_85374784bb7556414bf6c033273073dda36050dfea2d58b9b0d767af6b775396
revision_id: rev_9fbf4672232c5acbc0f0dadfde4b84ad84df0494a7e595050cfd05c12e6ab503
source_published_at: 2026-12-24T18:59:21Z
first_seen_at: 2026-12-25T22:51:38.367637Z
timestamp_confidence: publisher
lineage_relation: original
extractor_version: "source-contract-v1"
discovery_method: "arxiv_api"
source_completeness: "abstract_only"
source_is_truncated: false
source_support: 1.0
source_title_chars_original: 45
interpretation_sha256: "sha256:9b17720755f764c98e83e92df0c9b4194903f0339df6e6bce02902c0e83f5070"
description: "这篇论文提出一种以语言为核心的世界模型：语言模型持续生成细粒度场景状态，视频生成器主要负责将文本未覆盖的部分渲染成画面。两种模块共享交错历史的注意力并进行联合训练。"
external_url: http://arxiv.org/abs/2612.41447v1
parent_observation_id: null
last_seen_at: 2026-12-25T22:51:38.367637Z
---

## 基本信息

- **来源**: arxiv
- **原始来源**: [http://arxiv.org/abs/2612.41447v1](http://arxiv.org/abs/2612.41447v1)
- **发布域名**: arxiv.org
- **分类**: cs.CV
- **作者**: Shengqu Cai、Jiuhai Chen、Zhiyang Xu 等

## 要点解读

### 这是什么
这篇论文提出一种以语言为核心的世界模型：语言模型持续生成细粒度场景状态，视频生成器主要负责将文本未覆盖的部分渲染成画面。两种模块共享交错历史的注意力并进行联合训练。

### 用在哪里
它面向需要根据动作或指令预测场景变化的世界模型研究，尤其适用于关注长时视频 rollout 稳定性、长期记忆以及文本与视觉协同的系统。

### 可以推断的
- 推测：把语言从一次性提示提升为连续状态描述，可能有助于减少长时生成中的累积漂移。
- 推测：让视频生成器专注于补充文本难以表达的信息，可能使文本与画面的一致性更容易维护。

## 来源摘要/节选

> World models predict how a scene progresses given actions, instructions, or goals. Much of this progression can be effectively modeled in text, yet today's video world models mostly use language as a shallow prompt or a plan written once per clip. We define language centricity along two dimensions: language granularity, measured by text tokens per frame and text update frequency, and language integration, how closely the language model and video generator work together. Arguing that language is a more effective way than pixels for a world model to handle cause and effect, we push language centricity along both dimensions: every few frames, a language model generates the next dense state, a fine-grained description that tries to capture as much as possible, and a flow-matching video generator acts only as a renderer for whatever the text leaves out. The two share attention over the interleaved history and are trained jointly, narrowing the information gap between text and video. We evaluate on the two central challenges of world models, rollout stability (drifting) and memory, and find that this strongly language-centric design greatly improves both.

## 来源说明

当前保存的是来源摘要，不代表论文全文。请以原始来源为准。

> 「要点解读」由 AI Stack 依据上方已保存内容整理，不代表来源的完整表述；标注「推测：」的判断来自编辑，不是来源陈述。
---
title: "The Future of Computing Is a Conversation — Kwindla Hultman Kramer, Deepgram"
date: 2026-12-30T07:36:32+08:00
draft: false
entry_kind: "auto"
tags: ["AI Agent", "大语言模型", "博客与播客", "来源快报"]
categories: ["智能体与检索", "模型与学习"]
source: "blogs_podcasts"
content_mode: "interpreted_brief"
publication_tier: "C+"
source_capture_mode: "excerpt"
source_snapshot_sha256: "sha256:7f17f1581c19d5c5d389ef8bca2ede21eefbd24aed35c65fd09d32f5e8cae608"
source_payload_sha256: "sha256:c9c135030f46cdc3eb1836990d9bfb8b91d80b3483ebd8dc1a91343c21823eb0"
observation_id: obs_ec7ba34467225292d5006ed82f435c0d304bac13ae61df0a8276502b53c8f0af
event_id: evt_604bad01d45029ed05e70e80a1d9613850f8b523cc7dcd20ba472c87e01961e3
revision_id: rev_8c1253ef99ce47b6cc971791fef492535b1d68f29290871fce0796a3a8fd01e7
source_published_at: 2026-12-29T21:57:06Z
first_seen_at: 2026-12-29T23:34:39.440428Z
timestamp_confidence: feed
lineage_relation: original
extractor_version: "source-contract-v1"
discovery_method: "rss_excerpt"
source_completeness: "partial"
source_is_truncated: false
source_support: 1.0
source_title_chars_original: 76
interpretation_sha256: "sha256:e4266455abd735e0eab5056ef2652c8e4e299af2ef34d2f1728c3a1f40cec814"
description: "这期访谈围绕实时语音智能展开，并介绍面向会议指引场景的语音基准，重点衡量模型开始回答前需要等待多久。讨论还涵盖语音到语音与流水线方案、上下文整理、通话中断，以及转录正确但用户实际听不清答案等问题。"
external_url: https://latent.space/p/dailygram
parent_observation_id: null
last_seen_at: 2026-12-29T23:34:39.440428Z
---

## 基本信息

- **来源**: blogs_podcasts
- **原始来源**: [https://latent.space/p/dailygram](https://latent.space/p/dailygram)
- **发布域名**: latent.space

## 要点解读

### 这是什么
这期访谈围绕实时语音智能展开，并介绍面向会议指引场景的语音基准，重点衡量模型开始回答前需要等待多久。讨论还涵盖语音到语音与流水线方案、上下文整理、通话中断，以及转录正确但用户实际听不清答案等问题。

### 用在哪里
适合正在开发语音客服、会议助手和其他实时语音应用的团队，可用于选择模型、设计延迟指标与评测交互体验。

### 可以推断的
- 推测：实时语音产品的体验瓶颈可能不仅来自文本生成速度，也来自首个音频片段的输出延迟。
- 推测：在嘈杂环境中，仅检查转录结果可能不足以确认用户是否真正获得了完整、清晰的答案。

## 来源摘要/节选

> You ask a conference concierge which talk to go to next. It finds the right session and gives you the right room number. How long did you spend listening to dead air?
>
> Kwindla Hultman Kramer, co-founder of Daily and Head of Open Source at Deepgram, built a voice benchmark around the AI Engineer World’s Fair concierge. His target is a first answer token within 1.5 seconds at the 95th percentile. Some of the most accurate models miss it. And the caller still has to wait for the first word of audio.
>
> Three moments to listen for
>
> 31:48 Which model would you pick if you sorted the leaderboard by time to first answer?
>
> 46:00 A coding agent can pause to compact its context. What happens if you stop a phone call mid-sentence?
>
> 1:07:24 An ambulance passes. The transcript looks fine. Did the caller hear the answer?
>
> Kwindla’s benchmark · His AI Engineer talk · Daily’s announcement
>
> In the intro, watch Skydive play 2048 and revisit our DevDay conversation with Ari Weinstein.
>
> Our sponsor · GiveDirectly sends cash directly to people living in poverty.
>
> Chapters
>
> 00:00 Skydive plays 2048
>
> 02:30 Ari Weinstein at DevDay
>
> 03:45 Kwindla’s demos
>
> 05:42 GiveDirectly
>
> 06:32 Why people bet against video calls
>
> 07:27 Daily joins Deepgram
>
> 11:06 What a global network buys you
>
> 14:44 Customer support finds a use for voice
>
> 19:44 How long can a caller wait?
>
> 22:15 Building a conversation in Pipecat
>
> 25:54 Why GPT-4.1 stuck around
>
> 27:43 Speech-to-speech versus a pipeline
>
> 31:48 The AI Engineer concierge benchmark
>
> 37:12 What disappears from a transcript?
>
> 40:50 Two founders from the same YC batch
>
> 43:47 What the early web got right
>
> 46:00 Why voice agents can’t stop to compact
>
> 47:04 Kwindla’s five software primitives
>
> 50:55 When a simulated caller gets it wrong
>
> 55:13 The Newton, the PalmPilot and the iPhone
>
> 57:49 How to train for interruptions
>
> 1:06:23 Getting the first sentence out
>
> 1:07:24 An ambulance goes by mid-call
>
> 1:11:20 Inside Apriel Voice
>
> 1:13:12 An independent Pipecat Foundation

## 来源说明

当前保存的是 RSS 或来源节选，不代表原文全文。请以原始来源为准。

> 「要点解读」由 AI Stack 依据上方已保存内容整理，不代表来源的完整表述；标注「推测：」的判断来自编辑，不是来源陈述。
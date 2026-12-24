---
title: "The Death of Human Code Review? — Greptile CEO Daksh Gupta"
date: 2026-12-25T05:59:18+08:00
draft: false
entry_kind: "auto"
tags: ["AI Agent", "博客与播客", "来源快报"]
categories: []
source: "blogs_podcasts"
content_mode: "interpreted_brief"
publication_tier: "C+"
source_capture_mode: "excerpt"
source_snapshot_sha256: "sha256:1c7f1a8213115daae949355713f83621f45ec8e1a4ece141741071b49bcba94e"
source_payload_sha256: "sha256:bc3a4e1b21716a3c17566e95de56ac69ca2724759752ecd28c278920a7335dde"
observation_id: obs_0e22d903f4b1962074e08a4f68d0536d39019b467aa8bb2643e44e7fbb4ef3bc
event_id: evt_eb724c63af8303c6f0a003d1e28e14af590677c7d49984ac2683b604850ffcef
revision_id: rev_46bab44828c5e2cc534d6b76573162524a15ef8463fc597442d5cbbe3d4cf8d8
source_published_at: 2026-12-24T19:22:22Z
first_seen_at: 2026-12-24T21:58:17.436360Z
timestamp_confidence: feed
lineage_relation: original
extractor_version: "source-contract-v1"
discovery_method: "rss_excerpt"
source_completeness: "partial"
source_is_truncated: false
source_support: 1.0
source_title_chars_original: 58
interpretation_sha256: "sha256:3e91be778ea2a78caf99af59177de8a5fee94e6e2f3d9e27117aee6f41dbf040"
description: "Greptile CEO Daksh Gupta 介绍 AI 代码审查的发展、评测方法与自动合并实践，并讨论 Grep Loop 如何让审查工具与编码代理形成“发现问题—修复—复查”闭环。"
external_url: https://latent.space/p/greptile
parent_observation_id: null
last_seen_at: 2026-12-24T21:58:17.436360Z
---

## 基本信息

- **来源**: blogs_podcasts
- **原始来源**: [https://latent.space/p/greptile](https://latent.space/p/greptile)
- **发布域名**: latent.space

## 要点解读

### 这是什么
Greptile CEO Daksh Gupta 介绍 AI 代码审查的发展、评测方法与自动合并实践，并讨论 Grep Loop 如何让审查工具与编码代理形成“发现问题—修复—复查”闭环。

### 用在哪里
适合正在评估 AI 代码审查、代码代理协作、自动合并方案或相关采购成本的研发团队与技术负责人，也可用于理解多代理复核和审查质量衡量。

### 可以推断的
- 推测：评估代码审查工具时，需要同时考察建议是否值得执行、能发现多少严重问题、审查成本，以及第二个代理能否独立纠正错误。
- 推测：涉及计费等高风险代码的改动，可能需要比普通代码更严格的审查与放行策略。

## 来源摘要/节选

> Greptile’s customers gave the bot permission to merge pull requests before Greptile did. The people who built it knew all the ways it could be wrong.
>
> If you can, watch the annotated episode on YouTube to see Daksh’s slides, the review comments and Greptile’s flash mob at AI Engineer World’s Fair.
>
> We sat down with Daksh Gupta (@dakshgup), cofounder and CEO of Greptile, to ask which changes he’d let through today. His answer depends a lot on whether the diff touches billing.
>
> The first review bot was a customer project
>
> In the summer of 2024, a developer at a London medtech company used Greptile’s API to review PRs. By the end of the year, review bots accounted for most of the API usage. Then customers started wiring the reviewer back into their coding agents. Greptile would flag a bug, the agent would push a fix, and Greptile would check again. After watching customers build that loop, the team shipped it as Grep Loop.
>
> What does a bad comment cost?
>
> A human can roll their eyes at a nitpick and move on. An agent might dutifully rewrite working code. That changes how you’d score a reviewer.
>
> Precision. How many of those suggestions were worth acting on?
>
> Recall. If you turn down reasoning to get an $8 review down to 50 cents, which bugs slip through?
>
> Independence. Will a second agent catch the mistake the first one made?
>
> Since we recorded, Greptile released v6. On its own Validation Bench, Greptile reports that the $1 Base review caught 69.8% of severe and critical bugs. We cover the new numbers in the intro.
>
> Further reading · How to Build a Code Review Agent · Greptile’s $50M Series B · How to Kill the Code Review
>
> Thanks to our sponsor GiveDirectly, which sends cash directly to families living in poverty so they can decide how to use it.
>
> Chapters
>
> 00:00 Cold open
>
> 00:44 Greptile v6 and Validation Bench
>
> 02:25 GiveDirectly · sponsor
>
> 03:57 Daksh Gupta on validating code
>
> 05:23 Independent review
>
> 08:11 Precision &amp; cost
>
> 10:28 What counts as a bug?
>
> 12:01 The first prototype
>
> 14:36 The customer pivot
>
> 18:14 Finding pull
>
> 22:48 Benchmark’s bet
>
> 27:57 Picking a winner
>
> 32:29 The agent rewrite
>
> 37:40 Codebase context
>
> 40:44 A semantic cache
>
> 44:08 Tools for agents
>
> 46:20 Build vs. buy
>
> 49:39 Measuring quality
>
> 53:06 Competing with labs
>
> 55:43 Buying inference
>
> 58:51 Pricing &amp; auto-merge
>
> 1:01:34 Author intent
>
> 1:04:21 Series B
>
> 1:06:41 Scaling engineering
>
> 1:10:36 Teams of agents
>
> 1:13:28 Grep Loop
>
> 1:15:21 Software factories
>
> 1:17:33 Security checks
>
> 1:19:02 Making work fun
>
> 1:21:46 Beyond coding

## 来源说明

当前保存的是 RSS 或来源节选，不代表原文全文。请以原始来源为准。

> 「要点解读」由 AI Stack 依据上方已保存内容整理，不代表来源的完整表述；标注「推测：」的判断来自编辑，不是来源陈述。
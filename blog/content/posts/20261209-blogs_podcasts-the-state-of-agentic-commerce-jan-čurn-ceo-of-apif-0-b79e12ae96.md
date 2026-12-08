---
title: "⚡️ The State of Agentic Commerce — Jan Čurn, CEO of Apify"
date: 2026-12-09T00:43:34+08:00
draft: false
entry_kind: "auto"
tags: ["大语言模型", "AI Agent", "博客与播客", "来源快报"]
categories: []
source: "blogs_podcasts"
content_mode: "interpreted_brief"
publication_tier: "C+"
source_capture_mode: "excerpt"
source_snapshot_sha256: "sha256:173062f7684b9e448eb9c5c197485c3558df13cf315fe8af8924f558e2295a9d"
source_payload_sha256: "sha256:555aad4e6d292b13593448262282e370bd64f506ce107646dec88dc391e954fe"
observation_id: obs_b79e12ae96f93647a6cf1142254dee2dde0bb44005c708b7f63c272e540a2c6f
event_id: evt_b8f9bd1fe810fdd3948f2956507b407cf631f00f2db187e5007d0c8bdb21e0e0
revision_id: rev_8c787f4a1d75dcef95b53752698fff780428df57e59749bc23037414c13195c2
source_published_at: 2026-12-08T16:00:00Z
first_seen_at: 2026-12-08T16:41:45.598349Z
timestamp_confidence: feed
lineage_relation: original
extractor_version: "source-contract-v1"
discovery_method: "rss_excerpt"
source_completeness: "partial"
source_is_truncated: false
source_support: 1.0
source_title_chars_original: 57
interpretation_sha256: "sha256:b866991b7354ea44dfa441fb48db9976c75c4e6b8beabf6fc232e62eb18f5109"
description: "这是一期围绕“代理商业”的访谈，探讨 AI 代理如何为网络抓取器等工具自主付款，以及开发者如何通过工具商店获利。内容涉及 MCP、x402 机器支付、钱包与 API 密钥、动态定价、计费系统及安全设计。"
external_url: https://latent.space/p/apify
parent_observation_id: null
last_seen_at: 2026-12-08T16:41:45.598349Z
---

## 基本信息

- **来源**: blogs_podcasts
- **原始来源**: [https://latent.space/p/apify](https://latent.space/p/apify)
- **发布域名**: latent.space

## 要点解读

### 这是什么
这是一期围绕“代理商业”的访谈，探讨 AI 代理如何为网络抓取器等工具自主付款，以及开发者如何通过工具商店获利。内容涉及 MCP、x402 机器支付、钱包与 API 密钥、动态定价、计费系统及安全设计。

### 用在哪里
适合关注 AI 代理应用、工具商业化、MCP 接入和机器支付的人，也能帮助开发者思考如何销售可被代理调用的服务。

### 可以推断的
- 推测：当工具的实际成本取决于尚未确定的结果时，预算上限和自动停止条件可能是代理支付机制的重要能力。
- 推测：代理能够自主购买工具后，身份验证、权限控制和支付边界会成为工具商业化必须处理的问题。

## 来源摘要/节选

> What if the first thing your agent buys is an API call?
>
> Say you want a list of events on Luma. Your agent finds a scraper that charges by the result. How much money should you give it when the whole point of running the scraper is to find out how many events there are?
>
> At AI Engineer CODE, swyx sat down with Jan Čurn (@jancurn), cofounder and CEO of Apify. In October alone, Apify paid developers over $2 million, four times what it paid a year earlier. We wanted to know what those developers sell and what changes when an agent picks up the tab.
>
> If you can, watch the annotated episode on YouTube. At 11:21 you can see the agent pay for the Luma scraper.
>
> In this Lightning Pod
>
> How Jan got into the AI Engineer MCP track using MCP
>
> Why a scraper with just 20 customers can be worth maintaining
>
> When an agent needs a wallet even though it has an API key
>
> How x402 and the Machine Payments Protocol handle payment
>
> The three-digit invoice number that capped Apify at 1,000 invoices a day
>
> Is Apify the OpenRouter for tools?
>
> Thanks to Jira by Atlassian for sponsoring this episode.
>
> Show notes
>
> Apify Store — browse the tools developers sell as Actors
>
> Jan’s Run by Apify keynote — creator payouts and the agent demo
>
> Jan’s AI Engineer talk on building tools for agents
>
> Chapters
>
> 00:00 $2 million a month to creators
>
> 00:21 Are agents actually buying anything?
>
> 01:28 Jira by Atlassian
>
> 01:44 Jan Čurn and the MCP application
>
> 02:28 What’s an Apify Actor?
>
> 04:12 Getting a two-sided marketplace started
>
> 04:32 What Apify pays creators
>
> 05:30 Why web scraping sells
>
> 06:49 Lead generation and automated workflows
>
> 08:37 How agents pay for tools
>
> 09:21 x402 and the Machine Payments Protocol
>
> 10:06 One API key in Claude
>
> 11:21 Watch an agent pay for a Luma scraper
>
> 12:20 Pricing a job with an unknown cost
>
> 13:10 Building a billing system
>
> 14:44 Running out of invoice numbers
>
> 15:25 The OpenRouter analogy
>
> 17:46 Rethinking security
>
> 20:22 Designing for agents with MCP and plain text
>
> 21:59 The case for smaller engineering events

## 来源说明

当前保存的是 RSS 或来源节选，不代表原文全文。请以原始来源为准。

> 「要点解读」由 AI Stack 依据上方已保存内容整理，不代表来源的完整表述；标注「推测：」的判断来自编辑，不是来源陈述。
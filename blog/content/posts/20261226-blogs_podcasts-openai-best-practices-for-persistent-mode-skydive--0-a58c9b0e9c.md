---
title: "OpenAI Best Practices for Persistent Mode, Skydive and Dots"
date: 2026-12-26T06:52:55+08:00
draft: false
entry_kind: "auto"
tags: ["大语言模型", "AI Agent", "博客与播客", "来源快报"]
categories: []
source: "blogs_podcasts"
content_mode: "interpreted_brief"
publication_tier: "C+"
source_capture_mode: "excerpt"
source_snapshot_sha256: "sha256:2a3a5efa3979410f279eb067481e1b015f8bf2bb5b951304b1931bcf20900f9c"
source_payload_sha256: "sha256:f7c0f004e66f75288070a64c07271a6f63dbdafd9486546936acb565e4f2eaf7"
observation_id: obs_a58c9b0e9cd2f8a76eb9926a401972d4c9555955e86291f5be92bcb192571c29
event_id: evt_8a12c8f89383aacaf063c86d5c86693f1793652319a7ffb267a3b6c09d3f0e1e
revision_id: rev_8918942c982c1d876eedb4056e0b18aaeb37e785477c6e4cef4b1592651bbd01
source_published_at: 2026-12-23T15:00:00Z
first_seen_at: 2026-12-25T22:51:41.950251Z
timestamp_confidence: feed
lineage_relation: original
extractor_version: "source-contract-v1"
discovery_method: "rss_excerpt"
source_completeness: "partial"
source_is_truncated: false
source_support: 1.0
source_title_chars_original: 59
interpretation_sha256: "sha256:ecaa2f8185b7af0a975f18349b7838b449662afc0bdf34360640bd5e0cc07150"
description: "内容围绕 OpenAI GPT-6.3 Astra 的 Persistent Mode、语音优化的 Computer Use 产品 Skydive，以及个人代理 dots 展开，重点是开发者如何让智能体持续处理长时间任务，并通过人工定义验收标准来控制结果。"
external_url: https://latent.space/p/openai-agentic-modes
parent_observation_id: null
last_seen_at: 2026-12-25T22:51:41.950251Z
---

## 基本信息

- **来源**: blogs_podcasts
- **原始来源**: [https://latent.space/p/openai-agentic-modes](https://latent.space/p/openai-agentic-modes)
- **发布域名**: latent.space

## 要点解读

### 这是什么
内容围绕 OpenAI GPT-6.3 Astra 的 Persistent Mode、语音优化的 Computer Use 产品 Skydive，以及个人代理 dots 展开，重点是开发者如何让智能体持续处理长时间任务，并通过人工定义验收标准来控制结果。

### 用在哪里
Persistent Mode 适合代码迁移、代码库升级、安全审计、文档重构等需要长时间自主执行的工作。Skydive 则面向需要实时操作桌面、编排同步流程的场景，例如清理文件、跨版本 QA，以及从不同用户视角检查设计。

### 可以推断的
- 推测：任务越复杂、运行时间越长，开发者越需要在启动前明确“什么算好结果”，并准备相应的测试、护栏和上下文材料。
- 推测：如果桌面实时传输的成本和隐私风险能够被有效控制，Skydive 可能更适合被当作可对话的桌面协作工具，而非单纯的自动化脚本。

## 来源摘要/节选

> It’s been a busy month for OpenAI, with the release of GPT-6.3 Astra (including ‘persistent mode’ for long-running agents), a new voice-optimized Computer Use product called Skydive, and the global spread of dots (its personal agents). In all these products, OpenAI has provided more ways for developers to change their workflows.
>
> So we thought who better to talk to than Vaibhav “VB” Srivastav, OpenAI’s Developer Experience and Community Lead for EMEA. We discuss best practices for long-running agentic workloads in GPT-6.3, how Skydive might change how developers create apps in 2027, and how VB uses his dot every day.
>
> Sponsored by Union.ai
>
> 2027 will be the year of sovereign AI. Are you ready?
>
> Build a sovereign AI factory in your own cloud, where you control your agents, models and data. Process data, train models and evaluate performance on infrastructure you own
>
> Union.ai’s infrastructure-aware runtime adapts to available compute resources and enables workflows to recover from failures without re-running completed work.
>
> Try Union.ai free for 30 days through Google Cloud or AWS Marketplace.
>
> How best to use Persistent Mode
>
> The most interesting feature in GPT-6.3 Astra was the new ‘persistent mode’ in Codex (also available in the Responses API). It allows developers to spin up a single task that can “work independently for hours, sometimes for more than a day,” reasoning about the task’s progress while it works.
>
> Srivastav argued that ‘persistent mode’ represents a substantial evolution in how agentic coding has been done up till now.
>
> “A year back, models had this issue wherein they would — no matter what task you give to them — they would at best spend like half an hour, or 45 minutes, on a particular task, and then just give up…or just sort of early stop,” he said.
>
> The “bandaid solution,” he continued, had been goal mode in agentic coding, which involved an agent working towards a pre-defined outcome through turns.
>
> But as Srivastav explained, this approach “is quite lossy,” because you lose context between turns. Persistent mode aims to solve that by removing the need to do regular small turns.
>
> “What persistent mode essentially does is it spans the entire task into one singular gigantic turn,” he explained.
>
> In terms of use cases, we’re all familiar with the 3D video generation examples that AI influencers on X trot out with each new model release.
>
> View post on X ↗
>
> Srivastav also mentioned those use cases for persistent mode, but added that “we're also seeing a lot of inflection in more sort of boring tasks — like code migration, upgrading code bases, making sure that you perform a proper security audit for your [...] legacy code base [or] a new code base that you're thinking about.”
>
> As an example of how he himself has used persistent mode, Srivastav said he’d been able to remove 20,000-30,000 lines of code from OpenAI’s developer documentation.
>
> “There were a lot of abstractions that we had created for components [...] and 6.3 Astra was able to essentially match all of those components and make sure that we can reuse code wherever possible.”
>
> How to test on long-running tasks
>
> Now that ‘persistent mode’ can work much longer within a single turn, I asked whether that means developers should put more effort into thinking about what verification checks will be needed while it runs across potentially many hours?
>
> Srivastav replied that it’s about defining what is a good output. For visual use cases, that’s easy — it should look like X or Y. But for things like code refactoring, he said, it takes more upfront effort.
>
> View post on X ↗
>
> “Let's say we're talking about shaving off seconds on a cold boot for a particular web service, or it could be for an API engine, or for a model inference engine, and so on and so forth. For these, you really need to go down to the details of what exactly is the thing that you're measuring. What exactly is the thing [that is] a good output? What is a bad output? And once I’ve spent enough time [on this], I just let the agent do its own thing.”
>
> This is in addition to other best practices — such as putting guidance and guardrails in a project’s AGENTS.md file, and giving the agent access to relevant discussions (on Slack, GitHub, Linear, and similar apps).
>
> Skydive for synchronous workflows
>
> Skydive, also launched this month, is a 10x faster version of Computer Use and is available for some paid plans in the ChatGPT desktop apps for Mac and Windows (availability is more limited in the UK and Europe). It’s designed for voice commands, but you can use text as well. The product uses GPT‑6.1 Terra, a model released in October 2026 that was built for fast computer use.
>
> To illustrate one use case, Srivastav said he asked Skydive to find and delete a bunch of large files he’d recently downloaded — “which would have taken me quite a lot of time if I was going through folder by folder.”
>
> How Skydive works compared to previous computer use; video and audio streaming instead of screenshots. Image from OpenAI.
>
> However, there are some potentially very big gotchas with Skydive. One is privacy, since you need to stream a live feed of your desktop to use Skydive. The other is cost — it’s very token-intensive.
>
> Assuming the cost (in particular) goes down over 2027, how might developers use Skydive? Srivastav said that OpenAI is already seeing engineers use it to explore and orchestrate workflows, such as QA across app versions.
>
> Where it really shines, he said, is in synchronous workflows — things that can happen all at the same time. He gives the example of creating a new design and then having Skydive view it from different user perspectives.
>
> View post on X ↗
>
> Srivastav likens Skydive to having a teammate you can chat to about your entire codebase, and at the same time give them various instructions which they do in “a really fast synchronous way.”
>
> Of course, that’s impossible with a human teammate. But to Srivastav, Skydive feels like “the next step of having this always-on agent right there in front of you.”
>
> Dots as your assistant — and for boring code tasks
>
> Personal agents have been a big trend over 2026, with products like Claude Duet, SpaceXAI’s Grok Bot, and of course OpenAI’s dots. I asked Srivastav how he uses dots in his daily developer role?
>
> He firstly noted that everyone at OpenAI uses their dot differently. But personally, he starts the day by “calling” his dot (which he’s named Max, after his 12-year-old Labrador).
>
> “I just give it a call for five minutes, and I'm like, hey, walk me through [...] what has happened in the last 12 hours, right? Or walk me through what has happened in the last 24 hours. What PRs have been merged in, what is still missing? Are there any things on Slack that are a priority for me? Is there any email that I need to respond to right now?”
>
> View post on X ↗
>
> Then he goes through, with Max, the list of things that require a response. Although he added that he only gets his dot to draft responses — he waits till he’s in the office to actually send them. Max will continue to monitor his Slack channels throughout the day.
>
> He also has a personal ChatGPT site that his dot helps organize. It includes PRs he needs to review, people he needs to get back to, ideas he has to follow up on. Even better, he gets his dot to block off time to actually get those things done.
>
> “It will look through my calendar and find 15-minute blocks and just block my calendar, and say, like, this is the time that you're reviewing this thing, this is the time that you are talking to a person.”
>
> VB showing how he uses Max to set up meetings; via LinkedIn
>
> Srivastav points out that all of these tasks are things you might previously have handed off to an EBP (executive business partner) or an assistant. So that’s primarily how he uses his dot in his work life.
>
> But he added that he also uses his dot for coding drudgery, such as dealing with CI [continuous integration].
>
> “I just have Max babysit all of my PRs on CIs. And it has this standing instruction that if there's any error on CI, just fix those within my PR.”
>
> 3 new modes of interaction
>
> While dots aren’t brand new, the way people use them is still being worked out. It’s fascinating to learn how Srivastav uses them in his daily developer workday. In particular, calling and checking in with your dot every morning is worth trying if you’re struggling with PR and code review overload.
>
> Persistent mode is shaping up to be a major AI engineering trend of 2027, whichever harness you’re using. Srivastav’s key point here was to ensure that you define what a good output is, before setting the agent off on its long run.
>
> As for Skydive, it’s the least mature of these new agentic interaction modes. But if the cost decreases over the coming year, and privacy concerns are alleviated a little, we expect voice mode and fast computer use to make synchronous workflows much more common.

## 来源说明

当前保存的是 RSS 或来源节选，不代表原文全文。请以原始来源为准。

> 「要点解读」由 AI Stack 依据上方已保存内容整理，不代表来源的完整表述；标注「推测：」的判断来自编辑，不是来源陈述。
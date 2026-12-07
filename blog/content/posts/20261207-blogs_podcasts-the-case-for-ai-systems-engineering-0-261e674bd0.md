---
title: "The Case for AI Systems Engineering"
date: 2026-12-07T11:29:52+08:00
draft: false
entry_kind: "auto"
tags: ["大语言模型", "RAG", "AI Agent", "博客与播客", "来源快报"]
categories: []
source: "blogs_podcasts"
content_mode: "interpreted_brief"
publication_tier: "C+"
source_capture_mode: "excerpt"
source_snapshot_sha256: "sha256:a9a4ed019dd3dadd73740a2514f1c2e59f53368429101b7129378c1282298f9c"
source_payload_sha256: "sha256:b93fe7d6295751f468d3f555f3bd86851d80483338503acbb9cbfd461c915e0a"
observation_id: obs_261e674bd00772137d02bac9ad2778b1a21b746e1a68c2d310a855e7bca8e646
event_id: evt_62bd29620e07017ced5167e563b3a905d70d7e9d724ea06c7ff9c3bd55ff63a7
revision_id: rev_9858bcf7f639584cd43d6aa87a459c5472a7f71f25c26843bfdcff0e7e2a22aa
source_published_at: 2026-12-06T21:52:58Z
first_seen_at: 2026-12-07T03:28:38.013978Z
timestamp_confidence: feed
lineage_relation: original
extractor_version: "source-contract-v1"
discovery_method: "rss_excerpt"
source_completeness: "partial"
source_is_truncated: false
source_support: 1.0
source_title_chars_original: 35
interpretation_sha256: "sha256:af5390fe0f72459928e9e98515a0bdc20e6c1c6ccb6821c9cc7cd3a38df97ad2"
description: "这篇演讲稿把 AI 系统不达预期归因于四类约束：智能、效率、上下文和吞吐量，并借用约束理论，将“先识别瓶颈、再围绕瓶颈优化”转化为 AI 工程方法。作者同时反思了只追逐模型能力、生产率叙事和“人人都是产品工程师”等讨论方式。"
external_url: https://latent.space/p/aisys
parent_observation_id: null
last_seen_at: 2026-12-07T03:28:38.013978Z
---

## 基本信息

- **来源**: blogs_podcasts
- **原始来源**: [https://latent.space/p/aisys](https://latent.space/p/aisys)
- **发布域名**: latent.space

## 要点解读

### 这是什么
这篇演讲稿把 AI 系统不达预期归因于四类约束：智能、效率、上下文和吞吐量，并借用约束理论，将“先识别瓶颈、再围绕瓶颈优化”转化为 AI 工程方法。作者同时反思了只追逐模型能力、生产率叙事和“人人都是产品工程师”等讨论方式。

### 用在哪里
适合 AI 工程师、架构师和技术负责人诊断代理或模型系统为何无法落地，例如判断任务失败源于模型能力不足、成本过高、上下文缺失，还是算力与限流限制。该框架也可用于安排优化顺序，避免在非瓶颈环节投入资源。

### 可以推断的
- 推测：将复杂问题压缩为四类约束，有助于把模糊的“效果不好”转成可验证、可分工的工程问题。
- 推测：在组织引入 AI 时，系统瓶颈可能从模型本身转移到上下文供给、任务编排或基础设施，因此单一模型升级未必是首要解法。

## 来源摘要/节选

> Essay form of my keynote for AI Engineer Sydney at NeurIPS 2026.
>
> It’s been 3.5 years since the Rise of the AI Engineer, and, one million AI Engineers later, I confess that I’ve become a bit disillusioned with typical AI Engineering discourse:
>
> Software engineering is solved! Or it’s not!
>
> Try my skill! It’ll change your life!
>
> Here’s our new personal agent! It’s done with taste!
>
> Introducing our {NEW_MODEL}! The numbers went up!
>
> A lot of social-media-driven hyperbole seeking adoption and validation, that nevertheless tracks real progress. At the same time, as Satya noted in our pod, where is the impact?
>
> If you’re so much more productive, why isn’t it showing up?
>
> While there’s a lot of ”Canadian Girlfriend” AI Productivity theater out there, I will defend that it -IS- showing up - in model labs that have tripled revenue per employee, in agent labs that are growing faster than any startup in history, in tiny teams like Jeff Dean’s new Discovery Loop that are nimble enough to replace git in a day.
>
> Great for them, but for the broader world, CFOs can’t show ROI on exploding AI spend, and Goldman Sachs and the Federal Reserve estimate AI lifting GDP by just 0.1% in 2026.
>
> The common answer is some kind of hot poteto blame game — “everyone is a product engineer now”, or taste is the bottleneck, understanding is the bottleneck, or ambition is the bottleneck, or, if you’re feeling particularly spicy, “LLMs and RLHF were a mistake”. It’s vibes based, which is authentic and truthful, but anecdotal, unscientific, and unserious. I would consider our field a failure if the only thing we do at AIEs is point fingers at {strawman of the day}.
>
> The Four Bounds
>
> Real “engineers” and “architects” think that what we do is sloppy by comparison. You need only look at some awesome engineering stories to remind yourself what the best engineering does: identify and break through constraints.
>
> Per Amdahl’s Law, whatever you are currently bottlenecked by is the thing that actually limits how well you can scale and grow. In classic software engineering, you typically pendulum between two “bounds” - at any given point in time you are either CPU bound (processing within your system) or I/O bound (waiting for data transfer in/out of your system). I find a system of “bounds” a useful simple mental model for quickly identifying what is holding you back.
>
> For AI Engineering, I focused on the question “when I feel that I can’t use AI to do something today, what is the reason?” I sketched out four bounds:
>
> Intelligence-bound: Models not smart enough to do a task, regardless of budget. “Even if I gave it everything it needed, could it figure it out?”
>
> With models now proving Riemann, increasingly untrue
>
> A subset of this is open-model-intelligence, which is important for the many customers for whom this is non-negotiable or very very strategic, like agent labs
>
> Efficiency-bound: It is too expensive to do a task within a realistic budget
>
> Cost can be time OR money (single agent: task cost, multi agent: tokens)
>
> Model routing and posttraining open models are a very
>
> I considered introducing a “reliability-bound” - aka “I don’t use AI because it is not reliable enough” - but this also reduces to an efficiency problem - often you can throw more agents at a problem to increase reliability, which increases cost, and then you can eval/posttrain to make more efficient.
>
> Context-bound: agent isn’t given what it needs to do a task under any budget
>
> Org-wide: RAG, knowledge graph, context layer
>
> Personal: Memory, Continual Learning
>
> Throughput-bound: agent isn’t given enough compute/infra to do ALL tasks within a realistic budget
>
> If running owned models, this is often a GPU-bound, if using closed models, then you are rate-limit-bound
>
> But also memory and CPU sandboxing are infra bounds
>
> Usually a multitenant issue, but also burstiness is useful
>
> Cerebras, Groq, Etched, Taalas, Jalapeno and other custom asics are solving tok/s throughput bounds
>
> In theory if your agent isn’t doing what you want, AI Engineers should be able to track it down to one of these, and use the standard toolkit of solutions to problem solve; or make new solutions.
>
> These are four constraints, so I originally called this my “AI Theory of Constraints”… until I researched the real Theory of Constraints.
>
> Theory of Constraints applied to AI
>
> Eliyahu M. Goldratt in his 1984 book titled The Goal introduced an overall process for finding constraints, rather than a strict number of constraints:
>
> Identify the system's constraint(s).
>
> Decide how to exploit the system's constraint(s).
>
> Subordinate everything else to the above decision.
>
> Elevate the system's constraint(s).
>
> Repeat &amp; prevent inertia (once elevated, the constraint is broken).
>
> He illustrates his concepts through a fictional factory robot automation story, but his Drum-Buffer-Rope story echoes a lot of things that we have heard from larger software factories like Uber’s merge queue problem and our popular Code Review piece:
>
> How to Kill the Code Review — Latent Space
>
> Human-written code died in 2025. Code reviews will die in 2026.
>
> Latent Space
>
> The other useful thing that Goldratt points out is that most constraints in real life aren't physical “speed of light” type constraints — they're policy (org charts, batching rules, rituals, role handoffs) constraints, which is often why our engineering advice often veers nontechnical/sociotechnical.
>
> Most people think about underutilization problems when it comes to Theory of Constraints, and bottleneck theory does apply there, but there are subtle OVER-utilization problems that create underutilization problems:
>
> Little’s Law: If throughput is capped at the bottleneck and AI floods WIP (PRs, prototypes, branches), cycle time doesn’t shrink — it explodes.
>
> Kingman’s Formula shows that cycle time grows non-linearly as utilization approaches 100%, multiplied by variance… the exact thing that LLMs give us, particularly on longer and longer horizon tasks.
>
> Russell Ackoff distinguished solving a problem inside the existing system from dissolving it by redesigning the system so the constraint ceases to exist. ("The righter we do the wrong thing, the wronger we become.")
>
> Elon applies ToC’s out of order, but roughly in the 5 steps:
>
> View post on X ↗
>
> and a humans-management version of this is Andy Grove’s High Output Management:
>
> View post on X ↗
>
> Systems Thinking applied to AI Engineering
>
> While Theory of Constraints introduced basic examples of Buffers and Feedback, the more modern, “world model” version of Theory of Constraints is called Systems Thinking, a field often credited to Donella Meadows, who first wrote Thinking in Systems, the most famous of which are her Twelve Leverage Points:
>
> PLACES TO INTERVENE IN A SYSTEM
>
> (in increasing order of effectiveness)
>
> 12. Constants, parameters, numbers (such as subsidies, taxes, standards).
>
> 11. The sizes of buffers and other stabilizing stocks, relative to their flows.
>
> 10. The structure of material stocks and flows (such as transport networks, population age structures).
>
> 9. The lengths of delays, relative to the rate of system change.
>
> 8. The strength of negative feedback loops, relative to the impacts they are trying to correct against.
>
> 7. The gain around driving positive feedback loops.
>
> 6. The structure of information flows (who does and does not have access to information).
>
> 5. The rules of the system (such as incentives, punishments, constraints).
>
> 4. The power to add, change, evolve, or self-organize system structure.
>
> 3. The goals of the system.
>
> 2. The mindset or paradigm out of which the system — its goals, structure, rules, delays, parameters — arises.
>
> 1. The power to transcend paradigms.
>
> With basic concepts of parameters, stocks, delays, flows, feedback, and so forth laid out:
>
> Which have been later grouped by four main groups:
>
> These points bear a closer reading than we can afford in this post, but the basic idea is that spending your time at a lower point of leverage (eg, tweaking reasoning efforts, or skills, or harnesses) can be far lower ROI than tweaking higher steps like:
>
> Missing Information Flows and Feedback Loops (items 6-8): Meadows’ most famous anecdote: identical Dutch homes used 30% less electricity simply because the electric meter was mounted in the front hallway instead of the dark basement. No rules changed, no prices changed — just putting feedback right where the decision happens.
>
> In other words, giving agents, or humans, access to their own performance/production/build/token efficiency logs is often effective enough to have them improve themselves
>
> Self-Organization (Items 1-4): the ability to change goals, structures, and paradigms is immensely powerful - we have argued in our OpenClaw, Pi, Omnigent, Exo, and Metaharness coverage that harnesses that can write their own code and call themselves and Autoresearch toward a goal, and yet change goals when needed, are much more powerful than static workflows.
>
> AI Systems vs ML Systems
>
> In the way that AI Engineer was first conceived as a complement to the ML Engineer in 2023, I am now also pitching AI Systems Engineering in contrast to ML Systems Engineering. If MLSys is successful as the name for a conference and community for very technical model-level engineering concepts — then perhaps AI Systems Engineering applies systems thinking and process engineering concepts to the design and management of AI Engineering systems itself. My hope is that this kicks off discussions in a positive direction toward more useful frameworks for objective engineering, and away from "just vibes”.

## 来源说明

当前保存的是 RSS 或来源节选，不代表原文全文。请以原始来源为准。

> 「要点解读」由 AI Stack 依据上方已保存内容整理，不代表来源的完整表述；标注「推测：」的判断来自编辑，不是来源陈述。
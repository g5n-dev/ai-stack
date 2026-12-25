---
title: "Seattle’s inaugural AWS Quick User Group: smarter workdays with agentic AI"
date: 2026-12-26T01:44:39+08:00
draft: false
entry_kind: "auto"
tags: ["大语言模型", "AI Agent", "生成式 AI", "Prompt 工程", "AWS Quick", "Foundational (100)", "Thought Leadership", "博客与播客"]
categories: []
source: "blogs_podcasts"
content_mode: "interpreted_brief"
publication_tier: "C+"
source_capture_mode: "excerpt"
source_snapshot_sha256: "sha256:9eb940423ab72cd89718155ce5ab326de6ca138603832ec97f689c6390be7465"
source_payload_sha256: "sha256:7d222fe888d0bb8c33b066ffa9b25d971f6833c61edec1087daf9a1cb815c33d"
observation_id: obs_88968487788986926ec32f8658e798d14b97603360d1cb50bd598055fe9a3eb3
event_id: evt_00e0ef8aa964b25bdd01f7e648db46f7a65c56ce6a68983e762bd5aeddab6493
revision_id: rev_eb903b647098608f876753ec5f01a1cd677b9af629cfbb13c5fa71c0192424f9
source_published_at: 2026-12-23T21:52:19Z
first_seen_at: 2026-12-25T17:43:26.125759Z
timestamp_confidence: feed
lineage_relation: original
extractor_version: "source-contract-v1"
discovery_method: "rss_excerpt"
source_completeness: "partial"
source_is_truncated: false
source_support: 1.0
source_title_chars_original: 74
interpretation_sha256: "sha256:efb29e1db96ae3b39d861d5831d3aca95baaf648ca43b38e0812d68adbdbf954"
description: "这是一篇 AWS 社区活动回顾，介绍西雅图首届 AWS Quick 用户聚会的实践案例，包括搭建个人“第二大脑”、连接日历和邮件，以及用自然语言构建并发布应用。"
external_url: https://aws.amazon.com/blogs/machine-learning/seattles-inaugural-aws-quick-user-group-smarter-workdays-with-agentic-ai
parent_observation_id: null
last_seen_at: 2026-12-25T17:43:26.125759Z
---

## 基本信息

- **来源**: blogs_podcasts
- **原始来源**: [https://aws.amazon.com/blogs/machine-learning/seattles-inaugural-aws-quick-user-group-smarter-workdays-with-agentic-ai](https://aws.amazon.com/blogs/machine-learning/seattles-inaugural-aws-quick-user-group-smarter-workdays-with-agentic-ai)
- **发布域名**: aws.amazon.com

## 要点解读

### 这是什么
这是一篇 AWS 社区活动回顾，介绍西雅图首届 AWS Quick 用户聚会的实践案例，包括搭建个人“第二大脑”、连接日历和邮件，以及用自然语言构建并发布应用。

### 用在哪里
适合希望用 AI 整合日常工作信息、安排会议准备或晨间简报，以及希望不写代码快速制作内部工具的用户。

### 可以推断的
- 推测：这类工作流能否长期有效，可能取决于个人数据接入是否准确，以及权限、边界和上下文规则是否设置得当。
- 推测：以文件持续修正上下文，可能比反复修改单次对话更有利于保持任务表现稳定。

## 来源摘要/节选

> On October 13, 2026, more than 120 customers, partners, and Amazonians joined the inaugural meetup of the Seattle AWS Quick User Group to learn and build with agentic AI using AWS Quick. In this post, we share what attendees built so you can follow along: a personal “second brain” that runs on your own calendar and email, and an AWS Quick app built and published in a single session.
>
> AWS Quick is an AI workspace for work. It connects to your applications, tools, and data, and uses AI agents to research, analyze, automate tasks, and build apps through natural-language chat. The Seattle AWS Quick User Group is a community-led group for people who use AWS Quick or want to get started. We meet every quarter to discuss what’s working well with AWS Quick, network with other professionals using AWS Quick, build things together in hands-on workshops, and shape the future of the group.
>
> Figure 1: Attendees at the inaugural Seattle AWS Quick User Group meetup
>
> A community learning together
>
> Isabela Huggins, Senior Manager of Operations and Enablement, and Satya Vinod Kantipudi, Solutions Architect at AWS, opened the afternoon with an icebreaker that sent attendees looking for someone who had used AWS Quick in a real project or was at their first meetup. Jigar Thakkar, VP of Agentic AI for Business, then shared his excitement for where AWS Quick is headed: a workspace where people and agents get work done together. To read more about that direction, see Jigar’s latest post One AI workspace for work, starting on your PC.
>
> The rest of the afternoon included product updates from the AWS Quick team, two partner stories, and two hands-on workshops for different skill levels. Attendees held a mix of technical and business roles, and about 60% described themselves as intermediate users and 40% as beginners.
>
> Figure 2: A full room at the inaugural Seattle AWS Quick User Group meetup
>
> Build your own second brain
>
> Almudena Capell, Director of HR at AWS, opened her session with “I work in technology. I’m not an engineer. I’m a user.” She pointed to the EY 2025 Work Reimagined Survey of 15,000 employees across 29 countries. The survey found that 88% of employees use AI at work, but only 5% use it in ways that transform how they work. The tools aren’t the problem. Making them part of daily work is.
>
> Her answer is a system, not a chatbot. She talks to one “chief of staff” agent that works out what she needs, routes the request to a specialist agent, and brings back one response. Each specialist agent has one job, such as a morning briefing, meeting prep, hiring, or drafting in her voice. All of them read from and write to one source of truth that she controls, which is why the output is about her actual week.
>
> Figure 3: Almudena’s second brain, with a chief-of-staff agent routing to specialist agents
>
> In the second brain workshop, attendees built the foundation of their own in four steps:
>
> Onboard it like a new teammate. “Context is king.” Ask AWS Quick to interview you, for example: “Interview me one question at a time about my values, my role and goals, and how I write. Then create three context files from my answers.” You end up with a personal constitution with your values and how you decide, an org context with your role, goals, and stakeholders, and a writer profile that captures how you write. Next, create an agent for your second brain. In AWS Quick, an agent is a configurable AI with its own instructions, knowledge, and tools. Then ask AWS Quick to save each context file as a Markdown file in that agent, or the next chat starts from scratch.
>
> Set the rules. Decide how direct it should be, what it must never do without asking, and when to flag something to you. Add honesty rules so it tells you when it doesn’t know instead of guessing.
>
> Connect your world. Connect your calendar and email first, which deliver most of the value on day one, and add documents and chat later.
>
> Run your first briefing, then fix the file. Ask for your morning briefing against your real calendar. When it gets something wrong, update the context file, not the chat.
>
> “Correct the chat and it forgets. Correct the file and it never makes that mistake again.”
>
> — Almudena Capell
>
> Figure 4: Connect calendar and email first. Add documents and chat later
>
> Almudena’s own briefing runs on a schedule at 6:30 every morning and pulls in insights from her AWS Quick dashboards. Once your first briefing works, she suggests growing the system one specialist at a time: add an agent for a single job, such as meeting prep or drafting in your voice, and point it at the same three context files so every response reflects your real week. To decide what to build next, she suggests asking AWS Quick: “What job would I never hire a human for?”
>
> Hands-on workshop: Build and publish an app without writing code
>
> You don’t need code or an AWS account to build and publish an app with AWS Quick. In the second track, Josh Anderson, Senior Solutions Architect for AWS Quick, had attendees build a working AI trivia game. First, they used AWS Quick Research, which produces AI-generated research reports with citations, to gather 8–10 sourced facts on a topic of their choice. Next, they described the app in a single prompt, including questions, a timer, scoring, and a live leaderboard. Then they tested the app and published it. The room submitted 33 apps to a live showcase, on topics from Bollywood songs to the Seattle Seahawks. The session closed in the AWS Quick desktop app, where attendees connected their own tools and created a morning catch-up agent. To try it yourself, sign up for a free AWS Quick account, research a topic you know, describe your app, then test and publish it. Then open the desktop app, connect your own tools, and ask it to create an agent that catches you up each morning.
>
> Figure 5: Attendees build apps without writing code during the AWS Quick in Action workshop
>
> What’s new with AWS Quick
>
> At the meetup, John Brock and Shekhar Kopuri, Principal Product Managers for AWS Quick, walked through recent launches and how customers are already using them to change how work gets done. Those launches covered four areas:
>
> Desktop and mobile: The desktop app is generally available on macOS and Windows. A redesigned activity feed brings email, chat, customer relationship management (CRM), and calendar into one prioritized view.
>
> Analytics and data: Multi-dataset analytics with existing access controls, catalog integration with AWS Glue Data Catalog and Databricks Unity Catalog (preview), and dashboards built from natural language.
>
> Security and administration: Mobile device management (MDM) and data loss prevention (DLP) policies, automatic update policies for the desktop app, and approval workflows for publishing.
>
> Apps and connectivity: Publishable apps, a catalog for sharing agents and skills, Microsoft 365 add-ins, and new connectors.
>
> Since the meetup, AWS has announced more updates to AWS Quick, including Quick Docs, Quick Sheets, and Quick Slides, and an industry catalog of agents, skills, and connectors. For details, see One AI workspace for work, starting on your PC.
>
> Figure 6: Recent AWS Quick launches across four areas
>
> Partner stories
>
> From Slalom, a consulting firm, Jamie Vann (Director of Strategic Initiatives), Jake DeBoer (Senior Product Manager, Strategic Initiatives), and Maria Matlick (Senior Data &amp; AI Engineer) presented From Intake to Impact: Managing AI Solutions with AWS Quick. Here’s what Slalom shared about the work:
>
> Slalom helped a client manage and govern the AI tools being shared across its organization. Teams were building AI tools quickly, but nothing managed or governed them. Skills, templates, and files were shared ad hoc, which led to duplicate work of uneven quality and value. Using AWS Quick, Slalom built a way for the team to submit, document, track, and govern its AI tools. AWS Quick supported rapid iteration and personalization, and Slalom reports that it deployed the solution to production in 4 weeks instead of the typical 12. The solution is now rolled out across a 1,200-person organization, where, according to Slalom, 10 teams use it actively. So far, teams have made about 62 submissions and published 56 tools, and the organization can verify that each one meets a quality bar.
>
> From SeekOut, a talent intelligence platform, Aravind Bala, Co-Founder and CEO, and Madhan Sivakumar, SVP of Engineering and Product, showed how recruiters can work in AWS Quick. In SeekOut’s words:
>
> Recruiters should spend their time finding great people, not chasing context across a dozen tools. SeekOut is bringing its recruiting intelligence to where enterprise work already happens: AWS Quick. Through the Model Context Protocol (MCP), recruiters can run their whole workflow inside AWS Quick: prepare for intake meetings with market and talent intelligence, source candidates, see exactly why each one fits, and reach out with personalized messages, all without switching tools. AWS Quick provides a strong foundation for this. It gives enterprises a secure, well-governed AI workspace that connects their knowledge, tools, and teams. Together, SeekOut and AWS help recruiters move faster. With SeekOut MCP, recruiters have gone from a job description to 50 evaluated, strong-match candidates in under an hour, and one enterprise customer grew from about 18 to nearly 300 shortlisted candidates a month.
>
> “AWS Quick gives enterprises a secure, trusted foundation for AI. With SeekOut MCP, we’re bringing SeekOut’s recruiting intelligence right into it, so recruiters can go from intake to outreach in one place.”
>
> — Madhan Sivakumar, SVP of Engineering and Product, SeekOut
>
> Get involved
>
> Figure 7: Members of the Seattle AWS Quick User Group leadership team
>
> Seattle is part of a growing network of AWS Quick User Groups across North America, Europe, and Asia. Here’s how to stay connected:
>
> Join our next Seattle meetup on February 17, 2027: register.
>
> Join the Seattle AWS Quick User Group on LinkedIn.
>
> Find AWS Quick User Groups in other cities.
>
> Interested in leading a group? Start a User Group by completing the interest form.
>
> Join the AWS Quick Community to get help with your projects, learn from other users, and access 500+ learning resources, Q&amp;A, and weekly live sessions.
>
> Try AWS Quick for free.
>
> We hope to see you at the next meetup. Come build with us!
>
> About the authors
>
> Rhid Wagley
>
> Rhid is a Tech Leader for a Solutions Architect team at AWS, based in Seattle. He helps customers build securely on AWS, with a focus on cloud and AI operations and governance. Rhid is part of the leadership team for the Seattle AWS Quick User Group.
>
> Satya Vinod Kantipudi
>
> Satya is a Solutions Architect at AWS, based in Seattle. Satya works with independent software vendor (ISV) customers to design and build solutions on AWS, including generative AI and agentic AI workloads. Satya is part of the leadership team for the Seattle AWS Quick User Group.
>
> Disha Jayswal
>
> Disha is a Solutions Architect at AWS based in Seattle, where she helps independent software vendor (ISV) customers design and scale their workloads on AWS, with a focus on generative AI. Outside of work, she’s active in the builder community and part of the leadership team for the Seattle AWS Quick User Group.
>
> Emily Lu
>
> Emily is a Solutions Architect at AWS who specializes in AWS Quick. She helps small and medium-sized businesses turn AI use cases into working solutions and runs hands-on enablement sessions on AWS Quick.

## 来源说明

当前保存的是 RSS 或来源节选，不代表原文全文。请以原始来源为准。

> 「要点解读」由 AI Stack 依据上方已保存内容整理，不代表来源的完整表述；标注「推测：」的判断来自编辑，不是来源陈述。
---
title: "From pilot to production: What it takes to deploy AWS Quick at enterprise scale"
date: 2026-12-15T06:35:35+08:00
draft: false
entry_kind: "auto"
tags: ["AI Agent", "AWS Quick", "Best Practices", "Intermediate (200)", "博客与播客", "来源快报"]
categories: []
source: "blogs_podcasts"
content_mode: "source_brief"
publication_tier: "C"
source_capture_mode: "excerpt"
source_snapshot_sha256: "sha256:4558c6363e95ad2918dc18d4f5abffaea7322c443a26d28051a6733993a1b991"
source_payload_sha256: "sha256:e4895a36e56ce3d43767175cc8896dce4c7f617210bf5275bc84ad968d728ad4"
observation_id: obs_3ed42d96398929bee573cd40d7fcab12a14aaef231b254051bafd5b950b9029f
event_id: evt_f64fda25cfecbb53b0b3229b747c739422881287d172fa0e55cb02d0f20eae12
revision_id: rev_309db2d25f6170e3354b72c5a1560f9b1625ef9e3937bb1ef3d7b376d7a91962
source_published_at: 2026-12-14T20:02:11Z
first_seen_at: 2026-12-14T22:34:24.223468Z
timestamp_confidence: feed
lineage_relation: original
extractor_version: "source-contract-v1"
discovery_method: "rss_excerpt"
source_completeness: "partial"
source_is_truncated: true
source_truncation_reason: "crawler_feed_content_limit"
source_support: 1.0
source_title_chars_original: 79
description: "当前保存的是 RSS 或来源节选，不代表原文全文。请以原始来源为准。"
external_url: https://aws.amazon.com/blogs/machine-learning/from-pilot-to-production-what-it-takes-to-deploy-aws-quick-at-enterprise-scale
parent_observation_id: null
last_seen_at: 2026-12-14T22:34:24.223468Z
---

## 基本信息

- **来源**: blogs_podcasts
- **原始来源**: [https://aws.amazon.com/blogs/machine-learning/from-pilot-to-production-what-it-takes-to-deploy-aws-quick-at-enterprise-scale](https://aws.amazon.com/blogs/machine-learning/from-pilot-to-production-what-it-takes-to-deploy-aws-quick-at-enterprise-scale)
- **发布域名**: aws.amazon.com

## 来源摘要/节选

> After a successful pilot of AWS Quick, leadership usually asks two new questions: “How do we roll this out to thousands of employees?” and “How will we know it’s delivering value and making their work better?” Behind both questions is a familiar tension. Employees want AI that understands their work and is straightforward to use. Leaders need to know that data stays under their control and that they define who has access. A production deployment needs to deliver both. Quick is an AI workspace that connects to the tools and data people already use, so they can find answers, build agents and apps, and automate work in one place. It runs on Amazon Web Services (AWS) with enterprise security and governance from day one.
>
> The guidance in this post comes from multiple hands-on AWS Quick production deployments with enterprise customers, including DXC Technology, which scaled Quick to 115,000 employees in 70 countries. Across these deployments, the lessons fall into four dimensions: Govern, Integrate, Enable, and Measure. They aren’t steps in order. You work on all four together and return to each one with every new team or use case.
>
> Figure 1: Four dimensions you revisit with every new team or use case, leading to reimagined work
>
> This post covers what changes after the pilot, walks through each dimension, and closes with how to rethink the work itself, not only speed it up. This approach was also presented at AWS re:Invent 2026 in session BIZ215, From pilot to enterprise scale with AWS Quick.
>
> What changes after the pilot
>
> A pilot proves value in a limited scope: a few use cases, a small group of users, and often non-production data. Moving to production changes more than the number of users. It changes how decisions get made, who the users are, which systems they need, where they go for help, and what counts as success. The following table compares the two.
>
> Area
>
> In a pilot
>
> In production
>
> Decisions
>
> Answered case by case by a small team
>
> Written as standing rules that every team follows
>
> Users
>
> A small group of users in one or two teams
>
> People across the enterprise, in every role and at every level of comfort with AI
>
> Data and tools
>
> A few sources prepared for the pilot
>
> Production systems where teams do their daily work
>
> Support
>
> A dedicated project team, often central
>
> Shared across teams, each owning part of the rollout and post-launch support
>
> Success
>
> Did the pilot meet its criteria?
>
> Is the work getting better, and which parts of the business do you focus on next?
>
> At AWS re:Invent 2026, DXC shared in session BIZ112 how its rollout changed after the pilot, and most of the changes weren’t technical. A central AI council slowed new use cases, so DXC added AI advisors to keep teams moving. It also gave employees dedicated time to learn, aiming for AI fluency, not only adoption. The goal was to find the AI moments in each person’s day where Quick changes how the work gets done. Its main lesson: scaling Quick was more a mindset shift than a technology shift. The same pattern shows up across other production deployments. The setup matters, but so do the way people work and how decisions get made. The four dimensions that follow cover both, starting with how you govern access as more teams join.
>
> Govern: Scale access with confidence
>
> As Quick reaches more teams, leaders want to know who can build, connect, and share, and whether their data stays secure. In the HyperFRAME Research Lens: State of the Enterprise AI Stack 1H 2026, 63 percent of 544 surveyed enterprises rated security a very significant challenge to scaling their AI stack.
>
> Security is only part of it. Governance in production starts with the setup choices you can’t easily undo. It also sets the controls for access, sensitive data, sharing, agent actions, capacity, and auditing. And it decides how much review each use case needs and who’s responsible for what. Quick includes built-in controls for each, and the rollout work is deciding how they apply to each team, in line with your organization’s requirements.
>
> For the security review, your security and compliance teams can start from AWS security in Quick and Security, privacy, and architecture of AWS Quick.
>
> Settle the hard-to-change choices first
>
> A few setup choices are hard or impossible to change later, so make them before the pilot grows. You can’t change the identity method, such as AWS IAM Identity Center, after you create the Quick account. Choose the home AWS Region deliberately too, because it anchors sign-in and index capacity billing. If you need a customer managed key in AWS Key Management Service (AWS KMS), register it as the account default before anyone creates a knowledge base, space, agent, or chat. Quick sets one account-level key for that data the first time it is created. After that, you can’t change it, even by changing the default key. Before you build on the pilot account, check all three choices, including which key Quick has already set.
>
> Answer key governance questions with native Quick features
>
> In a pilot, a small team answers governance questions as they come up. In production, agree on shared answers up front and update them as you learn, so each team doesn’t work through the same decisions alone. The following table pairs common questions with the Quick feature that answers each one and the decisions teams make most often.
>
> Governance question
>
> Quick feature
>
> Key decisions
>
> How do we control who can use, build, share, and export in Quick?
>
> Custom permissions
>
> Which AI, business intelligence (BI), and connector capabilities to turn off for the account, a role, an identity provider (IdP) group, or a user, and whether to turn on Restrict AI capabilities (Deny by Default), which keeps new AI features off until you allow them
>
> How do we keep sensitive information and unsafe content out of prompts?
>
> Enterprise Guardrails (preview)
>
> Which content filters, denied topics, blocked words, and types of personal information to screen, for which groups, and whether to test in detect-only mode first
>
> How do we stop sensitive files from being shared into Quick?
>
> Data loss prevention with Microsoft Purview
>
> Which sensitivity labels to block or warn on in chat, spaces, and knowledge bases, the default action for labels you haven’t mapped, and what happens if Purview is unavailable
>
> How do we check what gets shared before it reaches everyone?
>
> Approval workflows
>
> Which assets and teams need approval to share, and which group signs off
>
> How do we keep a person in the loop when agents take actions?
>
> Connector action permissions and Smart Approvals
>
> Which actions ask first (such as sending email) and which run on their own, whether Smart Approvals can approve low-risk actions, and which automations pause for review
>
> How do we keep shared capacity fair and costs predictable?
>
> Limit profiles
>
> Which agent-hour and index storage caps apply to each user, role, or IdP group
>
> How do we keep track of who owns what, and hand it off when people leave?
>
> Manage assets
>
> Who reviews access to shared agents, dashboards, and other assets, how often, and who takes them over when an owner changes teams or leaves
>
> How do we see and audit what people and agents do in Quick?
>
> AWS CloudTrail and vended logs
>
> Which logs to turn on, where they go, how long you keep them, and whether to mask sensitive chat content
>
> Each feature has more options than the table shows. Use the linked pages to go deeper, and practice the setup in the AWS Quick Administration Workshop. These features are available in AWS Quick Enterprise edition.
>
> Match the review to the risk
>
> As you expand to more use cases, set review tiers based on the data, the audience, and the actions each use case involves. A team using an approved, read-only connector for a familiar task can usually start on its own. A new data source, or a connector that writes to another system, needs a closer look. Unattended flows and automations need the most attention: check what they can reach and change, and where a person reviews the result before it goes out. When you publish the tiers, teams know what they can start right away and what needs a review first, so governance doesn’t become a bottleneck.
>
> Define shared responsibilities
>
> Scaling Quick needs clarity on who is responsible for what. Under the AWS Shared Responsibility Model, AWS protects the service and the infrastructure it runs on, and your organization is responsible for how it configures and uses Quick.
>
> Inside your organization, the platform team owns technical setup and operation. Business teams and domain experts make sure use cases and shared resources meet employees’ needs, because they understand the work, the information, and what a useful result looks like. This split means the platform team doesn’t have to own every business use case, and business teams don’t have to solve the technical setup on their own.
>
> Integrate: Connect Quick to the work
>
> While Govern decides the rules, Integrate decides what Quick can reach: the systems and documents people work in. A pilot often takes shortcuts to move fast, such as a connector that runs on one shared credential, or a knowledge base that doesn’t check who can see each document. That’s only safe in a pilot that uses test data or content every participant can already see. In production, those shortcuts can expose data to people who shouldn’t see it. Fix them before you scale, and build the connections centrally, so every new team starts from the same setup and adds its own agents and use cases.
>
> Figure 2 shows the main parts of a production setup. Users sign in through your identity provider and AWS IAM Identity Center, and governance controls apply to each user according to the policies you configure. Action connectors reach work applications, and knowledge bases bring in documents with document-level access control. Shared agents and skills build on both. Quick records API activity in AWS CloudTrail and, after you configure vended logs, sends usage logs to Amazon CloudWatch Logs in your AWS account. An optional development account promotes tested resources to production.
>
> Figure 2: The main parts of an example production AWS Quick setup
>
> Decide what to keep from the pilot
>
> Compare the pilot’s setup with your production requirements, and sort what you find into keep, rebuild, and missing. A knowledge base created without document-level access control goes on the rebuild list because you can’t turn that control on later. Log delivery that nobody turned on goes on the missing list.
>
> AWS recommends a single production Quick account for each organization. One account gives you one place to connect apps and data, manage users, and set fine-grained permissions, so governance and auditing stay consistent. It also makes it more straightforward to share assets such as agents, knowledge bases, and spaces across teams. To control what each team can reach and share, use groups from your identity provider with resource permissions and custom permissions. If your account uses AWS Identity and Access Management (IAM) federation instead of IAM Identity Center, you can also use namespaces to isolate groups of users. To keep Quick subscriptions centralized on your approved account, use service control policies in AWS Organizations.
>
> If you also run a separate development account, you can script how tested resources move to production through the Quick API, as Making AWS Quick enterprise-ready: Automated, auditable cross-account resource promotion shows.
>
> Connect to the apps and knowledge teams rely on
>
> Much of people’s time goes into switching between tools. Quick provides over 100 pre-built action connectors for applications such as Microsoft Outlook, Slack, and Jira. You can also add custom connectors from representational state transfer (REST) API, OpenAPI, or Model Context Protocol (MCP) specifications. Set up the most widely used systems centrally, so each new team has them on its first day.
>
> Each connector’s authentication decides whose permissions apply. With user authentication, each person reaches only what they can already open in that system. With service authentication, everyone shares one credential’s access, and not every connector supports it. Reserve service authentication for system-to-system work with a tightly scoped credential, and grant edit rights only where the task needs them.
>
> For knowledge bases, decide at creation whether to turn on document-level access control. It’s available for Amazon Simple Storage Service (Amazon S3), Google Drive, Microsoft SharePoint, Atlassian Confluence Cloud, and Microsoft OneDrive. With it on, Quick enforces the document permissions it synced from the source on every retrieval, and returns no documents when it can’t evaluate them. Some integrations also check access against the source in real time. Permission changes reach Quick on the knowledge base refresh schedule, every 24 hours by default, so set a schedule that matches how quickly access changes must take effect.
>
> Domain experts build on the foundation
>
> Building centrally doesn’t mean the platform team builds everything. Domain experts can extend the foundation to the systems only their team uses. For example, the platform team connects Outlook, Slack, and SharePoint for everyone. A finance expert then connects the team’s planning system through a custom connector, builds a knowledge base of approved policies, and shares an agent that uses both with the finance team.
>
> With custom permissions, you can limit who creates and shares agents, skills, and spaces. Delegating the work doesn’t mean delegating the rules. What domain experts build follows the same governance baseline: permissions, approvals, and review tiers. Give every connection and knowledge base a named owner, usually the expert who built it, who keeps it current and fixes sync problems quickly.
>
> Plan for owners who leave. Give shared agents, knowledge bases, and other assets at least two owners, because Quick does not delete an asset that still has another owner. Add Quick to your offboarding process, so an administrator transfers a departing owner’s assets in Manage assets and removes the person from knowledge base access lists. What happens to assets nobody transfers depends on how the user is removed. For the differences, see User lifecycle and data handling in AWS Quick.
>
> Test with real users and set up observability
>
> Before a new team relies on the foundation, test it the way that team will use it. Administrator accounts usually see everything, so tests run only with those accounts can hide the access problems that regular users run into. Ask a few people from each job to run their own tasks with their own access. For example, a sales analyst can check that the monthly forecast pulls from the right, current customer relationship management (CRM) and finance sources. Use Check permissions in the admin console to confirm which custom permissions profile applies to each test user. Also test that removing someone’s access in the source removes it in Quick after the next refresh.
>
> After real users arrive, observability shows how the foundation holds up. Best practice is to turn on vended logs when you turn on AI features, because they only capture activity from that point on. With the AWS Quick usage datasets, you can ask questions about that activity and build analyses in natural language.
>
> 3. Enable: Change how teams work
>
> Govern and Integrate get Quick ready for more teams, while Enable gets those teams ready to use it. That’s less about learning a new tool and more about changing how people work: trusting the answers, trying Quick on real tasks, and making it part of their day. That change lasts when it starts from work people already do, with support from colleagues who know their jobs.
>
> 3.1 Start from tasks people already do
>
> People forget a feature tour, but they remember a familiar task. In a guided session, take one weekly task, such as preparing for a customer meeting, from start to finish in Quick. Then have people try it on their own work while help is still in the room. Aim these first sessions at business users, because builders tend to find their way on their own.
>
> Starter agents, skills, and flows make the first week faster. Build them for the most common tasks, or start from the system skills that come pre-installed. Teams can build, share, and improve these resources together in Quick, and most people can get value without building anything themselves. Work that repeats can become a shared flow, so the process runs the same way for everyone. With multi-agent orchestration, one agent can also bring in other specialized Quick agents for parts of a task. Teams can combine agents they already share instead of building one large agent.
>
> You can also use Quick to teach Quick. Load your FAQs and how-to guides into a space and share an agent built on it, so people learn while they work. Champions can go further with apps in Quick, building a learning plan or use case library right inside Quick.
>
> Build a champion network
>
> The best person to answer new questions is often a colleague in the same job. Choose champions from a mix of teams and roles, for how well they know their team’s work. Technical skill comes second. Give them a regular slot, such as weekly office hours, to walk their team through real tasks.
>
> Champions know the real challenges and hear about friction first, such as an example that doesn’t fit a job or a missing source. Give them a direct line to the platform team and domain experts, and let them know when an issue is fixed. When champions share how they used Quick in their own work, ideas spread and others get past their first hesitation.
>
> Expand what works
>
> When one team finds a way of working that lasts, package it for the next team with a similar job: the task, the starter agent or skill, and a champion who can show it. That’s how one team’s success becomes a repeatable approach.
>
> As usage grows, keep learning questions and technical problems apart, or champions become a help desk. The how-to agent from your FAQs answers “how do I” questions. A troubleshooting agent built on your runbooks can suggest fixes and, if needed, open a ticket in a system such as ServiceNow or Jira.
>
> Measure: Focus on improvement
>
> Measure asks whether the rollout is paying off, and that’s a hard question to answer. The active user count shows that people use Quick, not whether the work got faster or better. No single metric captures this, so ask the question early and build better evidence with each team that joins.
>
> Start with adoption, and add context
>
> Adoption is the evidence you can collect first. It’s a starting point, not the answer. For a quick view, IAM administrators can use the AWS Quick analytics dashboard. It shows active users, feature adoption, the most used agents and spaces, feedback, and blocked and failed messages. To go deeper, set up the AWS Quick usage datasets to analyze Quick with Quick. You can build your own analyses of how each team uses it and ask questions about that activity in natural language. Whichever view you use, pair the numbers with what support, office hours, and champions hear. Thumbs-down reasons and unanswered questions are an early signal of what to fix.
>
> Measure the work, one task at a time
>
> Showing that the work got better is harder, so start small. Ask about specific tasks with a short form: which task, how much effort Quick saved, and whether the output needed rework. Send it beyond the champions, and welcome “it didn’t help” as an answer.
>
> Then measure a few tasks closely with the business teams that own them. Take a weekly report that a business team assembles, reviews, and hands to leadership. Record the full time before and after, including review and rework, and count reviewer corrections. If the report takes less time and needs fewer fixes over several weeks, you have evidence a sponsor can trust. Label estimates as estimates. Report hours saved as a productivity gain, not as money saved or new revenue, because business value depends on what teams do with the time they get back.
>
> Turn evidence into decisions
>
> Evidence only helps if it changes what you do next. Hold a regular review, such as monthly, with the business owners of each use case, the platform team, and the champions. Beforehand, put the feedback forms, task measurements, support tickets, and dashboard trends in one space. Ask Quick to group the comments by task and link each one to its source, so the discussion starts from patterns instead of anecdotes.
>
> Sort what you find into two lists. The fix list covers what’s holding a task back. For example, if the weekly report still needs manual edits because the finance data isn’t connected, the platform team owns that fix. The spread list covers what’s working. If one sales team built a skill that speeds up report prep, its champion shows it to similar teams. Give every item an owner and a date, and start the next review by checking whether last cycle’s changes helped.
>
> Also watch for tasks where one step got faster but the whole task still takes as long. That’s a sign the process itself needs to change, which the next section covers.
>
> Reimagine the work
>
> When factories first adopted electric power, many swapped the steam engine for an electric motor and kept the old layout. As economic historian Paul David showed in The Dynamo and the Computer (1990), the bigger gains came only after factories rearranged production around the flow of work.
>
> AI follows the same pattern. For the AWS Reimagine: Turning AI into Value report, AWS interviewed 154 leaders, including 128 executives across 27 countries. As the report announcement describes, a rebuild of an AWS service scoped for 30 engineers over a year took 5 engineers 70 days with AI. The code still didn’t reach production faster, because security review and deployment hadn’t changed. The work got cheaper, but deciding, approving, and coordinating it didn’t.
>
> The same thing happens with the weekly report mentioned earlier. Quick might cut the drafting time, but if the draft still waits through several review rounds, most of the delay remains. After the faster draft works, ask who reads the report and which decision it supports, then which steps exist only because the old process was slow. Unlike factories, a team doesn’t need to rebuild anything to change its review steps. The saved hours are the starting point. The bigger gains come when the people around the work rethink how they pass it between them. Figure 3 shows the same pattern in both settings.
>
> Figure 3: Then and now, speeding up one step isn’t the same as redesigning the work
>
> That’s the real payoff of scaling Quick: not only faster tasks, but work designed around what’s now possible.
>
> Next steps for your rollout
>
> Before each new team joins, run a short readiness check across the four dimensions, then review the results after launch. The following table suggests who signs off on each one and the evidence they review.
>
> Dimension
>
> Who signs off
>
> Evidence they review
>
> Govern
>
> Platform team, with security and compliance
>
> Security review done, hard-to-change choices settled, governance answers set in Quick (permissions, guardrails, data loss prevention, approvals, agent actions, limits, and logs), review tiers published, an owner for every shared resource and limit, and capacity checked against limit profiles
>
> Integrate
>
> Platform team, with the identity team and the owner of each connection
>
> Pilot rebuild and missing items done, authentication and edit rights scoped for each connector, knowledge base access control set as intended, named builders and an owner for every connection, tests by people in each job, including a check that access removed in the source is also removed in Quick, logs flowing, a named owner for incidents, and a fallback plan, such as turning off a connector or knowledge base, if something goes wrong
>
> Enable
>
> Business sponsor of the incoming team, with its champion
>
> A familiar starting task and first guided session, shared starter agents and skills, a named champion with a regular slot and a direct line to the platform team, a way to share what works, and separate routes for learning and support
>
> Measure
>
> Business owner of the incoming team, with the platform team
>
> Before launch: a baseline for the tasks you will measure, success criteria, an owner, and a first review date. After launch, at the

## 来源说明

当前保存的是 RSS 或来源节选，不代表原文全文。请以原始来源为准。

> 本页只呈现已保存的来源证据，不包含基于缺失正文的扩展推断。
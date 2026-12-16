---
title: "Trust in Depth at work: Let agents do more, on your terms"
date: 2026-12-17T02:58:08+08:00
draft: false
entry_kind: "auto"
tags: ["AI Agent", "Prompt 工程", "Announcements", "Intermediate (200)", "Thought Leadership", "博客与播客", "来源快报"]
categories: []
source: "blogs_podcasts"
content_mode: "source_brief"
publication_tier: "C"
source_capture_mode: "excerpt"
source_snapshot_sha256: "sha256:baa617302a437184289be7e70ab453dc832bd75ab4e3902087d010545e27197d"
source_payload_sha256: "sha256:c1b4268c200c143bd54a76399a88c1f1d0ab307e2982925c213f266c97dac944"
observation_id: obs_653d71324fd85fc9536e35ceccb795dd1a93ab0da5c1b15353a9d17fab0f7f8e
event_id: evt_1ac258d8956b6b06556ea54a8445fd1434c2ed8fe37c91c3dd59ea2975a47761
revision_id: rev_8599763a1986dc17b93d06a54b7ca64c418c8b5a31041a9c838f3cb1fe4f7563
source_published_at: 2026-12-16T16:43:51Z
first_seen_at: 2026-12-16T18:56:29.985450Z
timestamp_confidence: feed
lineage_relation: original
extractor_version: "source-contract-v1"
discovery_method: "rss_excerpt"
source_completeness: "partial"
source_is_truncated: false
source_support: 1.0
source_title_chars_original: 57
description: "当前保存的是 RSS 或来源节选，不代表原文全文。请以原始来源为准。"
external_url: https://aws.amazon.com/blogs/machine-learning/trust-in-depth-at-work-let-agents-do-more-on-your-terms
parent_observation_id: null
last_seen_at: 2026-12-16T18:56:29.985450Z
---

## 基本信息

- **来源**: blogs_podcasts
- **原始来源**: [https://aws.amazon.com/blogs/machine-learning/trust-in-depth-at-work-let-agents-do-more-on-your-terms](https://aws.amazon.com/blogs/machine-learning/trust-in-depth-at-work-let-agents-do-more-on-your-terms)
- **发布域名**: aws.amazon.com

## 来源摘要/节选

> AI agents can now move money, make consequential decisions, and act on a company’s behalf. Their value grows with the responsibility we can safely give them. So what work are we ready to trust agents with?
>
> In my first post, I introduced Trust in Depth, a way to earn the confidence to give agents more autonomy without losing control. Earning that confidence starts with understanding what makes an agent’s work hard to trust.
>
> Giving an agent a job means trusting more than a single decision. Agents work in loops: taking a step, seeing what happened, and deciding what to do next. They might repeat that process hundreds or thousands of times on the way to a goal, and they can take different paths.
>
> Say an agent gets each step right 99.9 percent of the time. That sounds great. But if none of its mistakes were caught, a 1,000-step task would finish correctly only about 37 percent of the time. Agents can catch many of their own mistakes, but not all, and some steps, like canceling a reservation, can’t be undone. The system must account for what happens when a step goes wrong.
>
> One response is keeping a person in the loop to approve every step. But approvals slow the work and can become a rubber stamp. Writing the rules into the prompt isn’t enough either. A prompt guides the agent. It does not enforce a rule.
>
> It’s tempting to think the answer is a sandbox: put the agent on one machine and lock it down. For one agent, that can work, but no company runs one agent. A company runs thousands, built by different teams, calling each other and the same systems, while the models, prompts, and rules around them keep changing. One agent’s mistake can become the next agent’s input. Trusting agents at that scale is a different problem from trusting one. No single control solves this.
>
> Trust in Depth answers this at four points across an agent’s lifecycle. Scope sets what the agent can reach and the rules it must follow. Know ties every action to a specific agent and who authorized it. Bound enforces those rules outside the agent, where it can’t change them. Observe shows what the agent did so the team can learn from it.
>
> Let’s look at how this works in practice, using the airline rebooking example from the AWS re:Invent keynote by AWS CEO Matt Garman.
>
> What an airline can hand to an agent
>
> A family of four needs to rebook a flight: two parents and two small kids, one of them an infant. The airline’s AI rebooking agent takes the change. It has a lot to get right. The parents want to sit with their kids. Status benefits and paid bags should carry over to the new booking, and layovers can’t run too long. But one thing matters more than the rest: All four of them end up on the same plane.
>
> A person at the ticket counter brings experience to these decisions. An AI agent working through many possible combinations, and able to take different paths, needs rules it can rely on. One risk is the order of operations. If the agent cancels the original reservation first and the new booking then fails, the family is stranded at the gate.
>
> Scope the job you are ready to delegate
>
> The airline wants an agent to rebook travelers when their plans change, using its flight search, reservation, seating, and baggage tools. When building the agent, the airline’s team defines what the agent can access, the conditions it must meet before changing the reservation, and when it should ask for help. That turns a request to rebook a family into a job with clear authority and limits. The hard part is stating those conditions precisely, including the order the agent can act in, because that’s where a rebooking can go wrong.
>
> Turning those conditions into rules is where AWS Greenlight (preview), a new automated reasoning service, comes in. Greenlight uses AI to draft the rules an agent must follow and automated reasoning to check how they combine before the agent goes live. It starts from a deny-by-default baseline and builds rules from what the airline already has: its rebooking procedures, its security standards, and the calls the agent has already made.
>
> Figure 1: AWS Greenlight drafts and reconciles the rebooking rules before the agent goes live
>
> Testing covers the cases someone thought to try, and across thousands of rules, roles, and tools, no one can think of them all. Automated reasoning uses mathematical logic to check whether a rule holds across the paths the agent’s tools and rules allow. AWS has used automated reasoning for more than a decade to prove that AWS Identity and Access Management (IAM), Amazon Virtual Private Cloud (Amazon VPC), and other critical systems work as intended.
>
> For the rebooking agent, automated reasoning found the path that strands the family, where the agent cancels the original reservation before the new booking is confirmed. Each call was allowed on its own. Greenlight recommended a new rule: never cancel the original reservation until every passenger is confirmed on the new flight. Before the team accepts the rule, Greenlight shows the scenarios and recorded calls it would block, so they can confirm it won’t stop work the agent should do.
>
> Not every requirement becomes a rule. “Seat the infant with a parent” can be stated precisely. “Handle an upset traveler with care” can’t, so it stays with evaluation and human judgment.
>
> Know which agent acted and who authorized it
>
> The rebooking agent is unlikely to be the airline’s only agent. A large company might run thousands of agents, plus the assistants running on employees’ laptops while they sit in meetings. Each one acts on someone’s behalf. An agent no one knows about is an agent no one controls.
>
> With AWS IAM for agents (preview), each agent gets a verifiable identity of its own, issued at runtime. The airline can use the IAM roles and policies it already has to scope access to that specific agent, and the identity ties each action to the agent that took it. Because IAM for agents issues industry-standard credentials, the same identity follows the agent when it calls services outside AWS.
>
> AWS CloudTrail already records AWS API calls for compliance and auditing. Now those records include agent identity for supported activity, so security and compliance teams can see which agent acted, who authorized it, and what it was authorized to do.
>
> Together, the identity and the record are how you govern thousands of agents rather than one box. That matters when a traveler calls to ask what happened to their reservation, and it matters more when an auditor asks.
>
> Bound the agent with rules it can’t change
>
> Approved rules do nothing until something enforces them. When the team turns them on, Greenlight adds them to an enforcement point outside the agent: the policy engine in Amazon Bedrock AgentCore Gateway, or Strands Box, an open source sandbox that runs the agent and decides each action it takes. The gateway or sandbox checks each call against the rules before it runs, and blocks calls that break them. Greenlight writes and checks the rules but does not enforce them.
>
> Figure 2: The enforcement point blocks the agent’s cancel-first call until every passenger is confirmed on the new flight
>
> Here is the rebooking with the rules in place. The agent, working fast, tries to cancel the family’s original reservation first. The enforcement engine denies the call because no new booking is confirmed for all four passengers. The agent changes course. It books the new flight for the whole family, confirms all four tickets, and seats the infant with a parent. Then it cancels the original reservation, and that call goes through.
>
> No one had to approve those steps. The airline’s people could focus on the cases that needed their judgment. The agent kept the freedom to find its own path, and the one path that strands a family was closed. Because the agent can reach the booking tools only through the gateway or sandbox, the rule holds no matter who asks. If the family asks the agent to cancel their original flight first, or a crafted message tries to talk it into canceling early, the call is still denied. The agent cannot override the rule through its own prompt or plan.
>
> The agent’s inputs and responses need boundaries too. Amazon Bedrock Guardrails filters what the agent tells the traveler, whereas the gateway or sandbox governs what it does. The two work together.
>
> Observe what happened and decide what comes next
>
> After each run, the team needs to see what the agent did and why. With tracing turned on, AgentCore Gateway records each decision in Amazon CloudWatch Omni, including the reason and the rule that decided it. That lets the team reconstruct the run: each call the agent tried, what was allowed or refused, and the final itinerary. Omni brings those decisions together with the agent’s tool calls and quality in one view, and CloudTrail shows which agent made each AWS API call.
>
> An agent’s behavior can change even when no one touches its code. Swap in a new model, rewrite a prompt, or add a tool, and the same agent can act differently. At scale, no team can audit its agents by hand, so the evidence must keep up on its own. AWS Assurance, an AI-powered compliance service, provides continuous or daily monitoring across more than 600 AWS resource types, including AI agents built on Amazon Bedrock AgentCore. It records how each agent is set up and what it can reach, versions that evidence, and maps it to more than 15 compliance frameworks and the airline’s custom ones. When an auditor asks whether the rebooking agent meets a requirement, the supporting evidence is already assembled for review.
>
> The rules must keep up with those changes too. When the agent takes on new tools or new kinds of work, the team can bring Greenlight its latest traces. Greenlight proposes updated rules for the team to compare and approve. A new case, such as a child flying alone, gets a rule the same way the first one did: drafted, checked, and approved by a person.
>
> Safety you design, trust you earn
>
> For the family, success is a new itinerary that keeps them together. For the airline, success is work it can confidently hand over to its rebooking agent. Trust in Depth makes that possible: a defined job, clear authority, rules that hold while the agent works, and evidence the team can act on.
>
> I think of safety as a property of the system, and trust as a property of the relationship between an agent’s operators and the people who rely on it. You can design protections into a system. Trust you must earn, by showing again and again that your agents did what you approved.
>
> Getting one agent to stay within the rules is a demo. Keeping thousands of agents within the rules, on every call, as the models, tools, and rules around them change, is the real work. The next hard part is the handoffs. A rebooking agent might call a payments agent, which calls a loyalty agent, and the rules must hold across the whole chain. That’s the bar we’re building toward: evidence that every agent, and every handoff, stayed within the rules you set.
>
> Start with work you want an agent to take on. Find an action that’s hard to undo and the rule that controls it. If that rule only lives in the prompt, move it somewhere the agent can’t change or get around. Then give the agent more room as the evidence builds.
>
> About the author
>
> Shawn Bice
>
> Shawn is Vice President of AI Trust Services at Amazon Web Services (AWS), where he leads the Automated Reasoning Group, the team behind AWS Greenlight, which uses mathematical proof to show that AI agents stay within the rules their teams set. He has spent nearly 30 years leading security, data, and product organizations, including as Corporate Vice President at Microsoft and President of Products &amp; Technology at Splunk. He began his career as a U.S. Army officer in the 25th Infantry Division.

## 来源说明

当前保存的是 RSS 或来源节选，不代表原文全文。请以原始来源为准。

> 本页只呈现已保存的来源证据，不包含基于缺失正文的扩展推断。
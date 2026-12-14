---
title: "Introducing Claude Managed Agents for Amazon Bedrock (preview)"
date: 2026-12-14T13:05:11+08:00
draft: false
entry_kind: "auto"
tags: ["大语言模型", "AI Agent", "生成式 AI", "Prompt 工程", "Amazon Bedrock", "Announcements", "Intermediate (200)", "博客与播客"]
categories: []
source: "blogs_podcasts"
content_mode: "source_brief"
publication_tier: "C"
source_capture_mode: "excerpt"
source_snapshot_sha256: "sha256:46ede49888f209162b2a3bee90525057b4148ba3de82474f1e54ec717d670842"
source_payload_sha256: "sha256:436bbcf2763d2eb0a21965cd1710f273e81b11f3a37dae117ecb44f1e7c481a6"
observation_id: obs_e27a1dbbe2b6f08aae198154b99afb25bc40589623d6070bc975412982e481b8
event_id: evt_236d3abab945f9d2d5c7dc158c240367464bcc3719a2f717a42f110766be7cc2
revision_id: rev_198750d653448caef84b28e030c969155e8772217ef7736bd145b63ed993921f
source_published_at: 2026-12-11T16:12:47Z
first_seen_at: 2026-12-14T05:04:02.983427Z
timestamp_confidence: feed
lineage_relation: original
extractor_version: "source-contract-v1"
discovery_method: "rss_excerpt"
source_completeness: "partial"
source_is_truncated: false
source_support: 1.0
source_title_chars_original: 62
description: "当前保存的是 RSS 或来源节选，不代表原文全文。请以原始来源为准。"
external_url: https://aws.amazon.com/blogs/machine-learning/introducing-claude-managed-agents-for-amazon-bedrock-preview
parent_observation_id: null
last_seen_at: 2026-12-14T05:04:02.983427Z
---

## 基本信息

- **来源**: blogs_podcasts
- **原始来源**: [https://aws.amazon.com/blogs/machine-learning/introducing-claude-managed-agents-for-amazon-bedrock-preview](https://aws.amazon.com/blogs/machine-learning/introducing-claude-managed-agents-for-amazon-bedrock-preview)
- **发布域名**: aws.amazon.com

## 来源摘要/节选

> On December 1st we announced the preview of Claude Managed Agents for Amazon Bedrock. Amazon Bedrock customers can now build and run long-running autonomous agents, with AWS operating the service and processing the data.
>
> Teams that build agents write and run the agent loop, sandboxing infrastructure, and the session state management around them. Claude Managed Agents for Amazon Bedrock provides that loop and infrastructure as a managed service on AWS, with tools running in an environment you control, and with the AWS controls and services you already use.
>
> In this post, we explain what an agent is, show how Claude Managed Agents for Amazon Bedrock works and walk through setting up your first agent.
>
> What an agent is
>
> A single model call answers a single message. An agent works through a task in steps, using tools such as running a command, reading a file, or calling an API. The model keeps no memory between calls, so each call sends the whole conversation so far: the task, every tool request, and every tool result. The cycle the agent repeats until the task is done is called the agent loop, shown in Figure 1.
>
> Figure 1: The agent loop
>
> Your application sends the Claude model a task.
>
> The model decides the next step and asks for a tool.
>
> The tool runs and returns its result to the model. Steps 2 and 3 repeat as many times as the task needs.
>
> The model returns the answer to your application.
>
> Why build agents on managed infrastructure
>
> Running the agent loop yourself means writing code to call the model, executing the tools it asks for in a safe environment, keeping the conversation between steps, and streaming progress back to the user. Every team building an agent writes much of this same code, none of it specific to what the agent does for the business, and it needs upkeep as models and tool needs change. A prototype often works fine. Running it reliably in production is where this work grows.
>
> Anthropic built Claude Managed Agents to take over this layer, and tunes it for Claude. Now, with Claude Managed Agents for Amazon Bedrock, AWS operates the service and processes the data. The service runs the loop and keeps each session’s state, so your code sends messages and reads the agent’s progress. You can steer or interrupt an agent while it runs, and prompt caching is built in. The agent runs inside your AWS account’s controls: Tools run in an environment you control. AWS operates the agent loop and stores session history and memory until you delete them. AWS Identity and Access Management (IAM) decides who can use them. Tool runners can connect through AWS PrivateLink, and model usage is billed through your AWS account. What’s left for your team is what the agent should do, which tools it gets, and what good looks like.
>
> How Claude Managed Agents for Amazon Bedrock works
>
> Claude Managed Agents for Amazon Bedrock runs in two places, which match the two zones in Figure 2. A managed service on AWS runs the agent loop, calls the Claude model, and keeps each conversation. Your side, which is your AWS account or a machine you run, holds your application and the tool runner that runs the agent’s tools. Your application calls the service through an API that follows the Claude API, and signs its requests with your AWS credentials instead of an API key.
>
> You work with four building blocks:
>
> Agent – The definition of the agent: the Claude model, its instructions (the system prompt), and the tools it can use. You create an agent once, and configuration changes create new versions.
>
> Environment – Where the agent’s tools run. This is your Amazon Bedrock AgentCore runtime, or your own compute if you run the tool runner yourself. You name it when you start a session.
>
> Session – One conversation with one agent. A session keeps its history across messages, so you can ask follow-up questions. You start a session for each task.
>
> Events – The messages between you and a session. You send a message as an event, and the session reports its progress as events, such as each tool call and the agent’s replies. You can stream events as they happen or list them afterward.
>
> Two more parts do the work for each session:
>
> Tool runner – The process in the environment that runs the agent’s tools, such as shell commands and file edits. You open no network ports for it. On Amazon Bedrock AgentCore runtime, the service starts the container, and the tool runner then connects out to the service and receives tool calls over that connection, as it does on compute you run.
>
> Agent role – An IAM role in your account that you give the agent. Sessions run as this role by default: the service uses it to call the Claude model on Amazon Bedrock and to start the tool runner. The role must carry the tag ManagedAgentsExecutionRole with the value enabled. You set it when you create the agent and can change it when you edit the agent. A session can name a different role with the same tag if the caller has iam:PassRole on it. A session’s role can’t be changed after the session is created.
>
> Agents can also use tools and skills, call other agents, and keep a memory store across sessions. The following sections cover each, followed by security, data control, and observability.
>
> Figure 2: Architecture of Claude Managed Agents for Amazon Bedrock
>
> Your application sends a message to a session.
>
> The service calls the Claude model on Amazon Bedrock using the agent’s role.
>
> The model decides the next step and, when it needs a tool, returns a tool call.
>
> The service sends the tool call to the tool runner.
>
> The tool runner runs the tool in your environment and returns the result. Steps 2–5 repeat until the task is done.
>
> The service streams the agent’s progress and final answer back to your application.
>
> Choosing where the tool runner lives
>
> You choose where the tool runner runs when you start a session. In both options, every command runs as the tool runner’s user, and the tool runner does not restrict what a command can do. Give it only the files, network access, and credentials the agent’s task needs.
>
> Amazon Bedrock AgentCore runtime
>
> The service runs the tool runner for you. When a session gets its first message, the service uses the session’s role to start a fresh container on your Amazon Bedrock AgentCore runtime. The service then sends the session’s tool calls to the tool runner inside the container through AgentCore runtime. Each session gets its own container in your AWS account, so sessions stay isolated and you run no servers. Commands in the container can use the runtime’s AWS Identity and Access Management (IAM) role, network, and storage.
>
> Figure 3: Tool runner on Amazon Bedrock AgentCore runtime
>
> Compute you run
>
> You can also run the tool runner yourself, on any compute that can run its container image or binary, such as Amazon Elastic Compute Cloud (Amazon EC2), Amazon Elastic Container Service (Amazon ECS), Amazon Elastic Kubernetes Service (Amazon EKS), AWS Lambda MicroVMs, or your laptop.
>
> Your application requests an activation for the session and starts the tool runner with it. The tool runner then connects out to the service, signed with an AWS IAM role whose only permission is bedrock:CreateAnthropicSessionConnection, so it can connect to the session and nothing else. You start one tool runner for each session, before you send the first message. Choose this option when the agent needs files or tools that exist only on that machine or environment, and keep anything the task doesn’t need out of its reach.
>
> Figure 4: Tool runner on compute you run
>
> What agents can use
>
> An agent does its work through tools. Claude Managed Agents for Amazon Bedrock supports three kinds of tools: built-in tools, custom tools, and Model Context Protocol (MCP) tools. They differ in who runs them. For built-in and MCP tools, you choose each tool’s access control. Auto, the default, has a Claude model check calls before they run. You can also choose Always ask, Always allow, or Always deny.
>
> Tool type
>
> What it does
>
> Who runs it
>
> Built-in tools
>
> Run shell commands, and read, write, edit, and search files
>
> The tool runner
>
> Custom tools
>
> Call code you write, such as a lookup in your own database
>
> Your application. The session waits until you send the result back
>
> MCP tools
>
> Use tools from MCP servers placed behind Amazon Bedrock AgentCore Gateway
>
> The MCP server. The service calls the gateway using the agent’s role
>
> MCP tools reach the agent through Amazon Bedrock AgentCore Gateway, a capability of Amazon Bedrock AgentCore, in your AWS account. The service calls the gateway instead of the tool runner and signs each call with the agent’s role, so there are no client secrets to manage. Each target behind the gateway, such as an MCP server, an AWS Lambda function, or a managed connector, shows up to the agent as a tool. Amazon Bedrock AgentCore Gateway can also enforce its own policies on every call it receives.
>
> Agents can also use skills. A skill is a folder of instructions, and optionally scripts, that teaches the agent a specific task, such as writing release notes from a git log. Skills live in the tool runner, or in an Amazon Simple Storage Service (Amazon S3) folder that you name in the agent’s configuration, and the agent reads them when a task needs them.
>
> Working with multiple agents
>
> Some tasks work better when agents with different jobs share them, such as one agent that writes a draft and another that reviews it. For these, you make one agent a coordinator and list the agents it can call. The coordinator sends each agent its part of the task, and each agent works with its own instructions and tools in the same session and the same tool runner, as Figure 5 shows. A coordinator can call up to 20 agents, and those agents cannot call agents of their own.
>
> Figure 5: A coordinator agent and the agents it calls in one session
>
> Remembering across sessions
>
> A session keeps its own history, but a new session starts empty. A memory store holds text files that agents carry from one session to the next, such as a user’s preferences or what an earlier run learned. You create a memory store once, add the memory tools to the agent, and attach the store to a session. The agent then reads and writes memories during the session, and any later session with the same store can read them. Claude Managed Agents for Amazon Bedrock runs the memory tools itself, so they work with either runtime option.
>
> Figure 6: A memory store shared across sessions
>
> The agent decides when to save a memory. You can also seed its memories with your own bespoke content.
>
> Security, data control, and observability
>
> Claude Managed Agents for Amazon Bedrock works with the AWS controls you already use:
>
> Identity – Only IAM roles can call the API, and requests are signed with AWS Signature Version 4, so there is no separate API key to manage. AWS IAM policies decide who can create agents, start sessions, or read events, down to a single agent or session.
>
> Model calls – Model calls run as the session’s role, which is the agent’s role by default, so they appear in AWS CloudTrail in your account, and Amazon Bedrock model invocation logging can record each call with its session ID.
>
> Observability – Every tool call and every reply from the agent is recorded as a session event, so you can review what an agent did. On AgentCore runtime, the tool runner’s logs go to Amazon CloudWatch Logs in your account.
>
> Data – AWS is the data processor for Claude Managed Agents for Amazon Bedrock. By design, session transcripts, events, and memory stores persist until you delete them. This lets agents maintain context as they work. Your existing Amazon Bedrock data retention settings apply to model inputs and outputs.
>
> Encryption – The content the service stores is encrypted at rest. To use your own AWS Key Management Service (AWS KMS) key for a project’s stored content, set it on the project before its first agent, session, or memory store.
>
> Getting started with Claude Managed Agents for Amazon Bedrock
>
> You can create your first agent and session in the Amazon Bedrock console with a guided setup of three steps: configure the agent, configure its session, and review and create. This walkthrough creates a technical writing agent from a starter template and starts a session that runs two shell commands, so you can see the agent loop at work.
>
> Prerequisites
>
> An AWS account in an AWS Region where the preview is available.
>
> An IAM role with permissions to use Claude Managed Agents. The documentation lists the permissions you need.
>
> A tool runner container image in a private Amazon Elastic Container Registry (Amazon ECR) repository in the same Region. To build one, see Create the repository and push the image. Step 3 uses this image to create an Amazon Bedrock AgentCore runtime with Quick create runtime, or you can use an existing runtime.
>
> Step 1: Open Claude Managed Agents
>
> In the Amazon Bedrock console, choose Agent solutions &gt; Claude Managed Agents. The page lists your agents, sessions, and memory stores. Choose Create agent and session.
>
> Step 2: Configure the agent
>
> Pick a starter template first, because a template fills in the agent’s name, model, system prompt, and description. This walkthrough uses Technical writer. Then name the agent getting-started-demo. Choose the model from the model picker. The template sets Claude Sonnet 5.5. Edit the system prompt if you want the agent to behave differently.
>
> Figure 7: Configuring the agent with a starter template, name, and model in the Amazon Bedrock console
>
> Then set the agent’s tools and permission:
>
> Under Tools, leave Claude built-in tools turned on. This setting gives the agent 13 tools. The six tools for commands and files (bash, read, write, edit, glob, grep) are set to Auto, where a Claude model reviews each call before it runs. The seven memory tools are set to Always allow. To approve a tool’s calls yourself, change its access control to Always ask. Leave AgentCore Gateway off; this agent needs no tools outside the tool runner.
>
> Keep Multiagent empty. You can add subagents later.
>
> Under Permission, choose the IAM role that this agent’s sessions run as by default:
>
> Option
>
> When to use it
>
> Create default role
>
> You have no role yet. The console creates one with the permissions the service needs.
>
> Use another role
>
> You already have a role. It must trust Amazon Bedrock and carry the tag ManagedAgentsExecutionRole with the value enabled.
>
> Choose Next.
>
> Step 3: Configure the session
>
> Give the session a name and an initial message, so the agent starts working as soon as the session is created. Here the message asks the agent to run uname -a and df -h and describe the machine.
>
> Under Environment, choose AgentCore Runtime and select an existing runtime, or choose Quick create runtime to create a new one. Choose Next.
>
> Figure 8: Configuring the session name, initial message, and environment in the Amazon Bedrock console
>
> Step 4: Review and create
>
> Check the agent and session settings, then choose Create agent and session.
>
> The console opens the new session. Its status shows Running while the agent works through the initial message, and Idle when it finishes and waits for the next message.
>
> Open the agent from the session’s Agent name link. The agent’s page shows its configuration, its sessions, and a Versions list. Each edit saves a new version.
>
> View invocation code on the agent’s page gives a ready-to-run snippet in Python, TypeScript, or Java that starts a session and streams the agent’s replies with the Anthropic SDK and your AWS credentials.
>
> Figure 9: The agent page showing View invocation code with a ready-to-run snippet
>
> Step 5: Send the agent a task from code
>
> The console creates agents and sessions, but it doesn’t show the agent’s replies. To see the whole flow, send the agent a task from code and print its reply. This Python snippet uses the Anthropic SDK with its Amazon Bedrock client, which signs requests with your AWS credentials. It opens a new session for the agent you created, sends one task, asks you to approve any tool call that Auto pauses, and prints the agent’s reply when it finishes:
>
> # pip install "anthropic[bedrock]"
>
> from anthropic import AnthropicBedrock
>
> client = AnthropicBedrock(aws_region="us-west-2")
>
> # The session runs as the agent's IAM role by default.
>
> session = client.beta.sessions.create(
>
> agent="&lt;agent ID from the agent's page&gt;",
>
> environment_id="&lt;your AgentCore Runtime ARN&gt;",
>
> )
>
> with client.beta.sessions.events.stream(session.id) as stream:
>
> client.beta.sessions.events.send(
>
> session.id,
>
> events=[{"type": "user.message", "content": [
>
> {"type": "text", "text": "Run uname -a and df -h and describe this machine."}]}],
>
> )
>
> for event in stream:
>
> if event.type == "agent.message":
>
> for block in event.content:
>
> if block.type == "text":
>
> print(block.text, end="")
>
> elif event.type == "agent.tool_use" and event.evaluated_permission == "ask":
>
> # Auto paused this call for your approval
>
> answer = input(f"\nAllow {event.name}? [y/N] ")
>
> client.beta.sessions.events.send(
>
> session.id,
>
> events=[{
>
> "type": "user.tool_confirmation",
>
> "tool_use_id": event.id,
>
> "result": "allow" if answer.lower() == "y" else "deny",
>
> }],
>
> )
>
> elif event.type == "session.status_idle":
>
> if event.stop_reason.type != "requires_action":
>
> break
>
> elif event.type == "session.status_terminated":
>
> break
>
> The agent runs both commands in the tool runner and replies. Its answer, trimmed:
>
> This machine is an ARM64 (aarch64) Linux container. It looks like a lightweight sandbox or microVM, not a full host.
>
> System (uname -a)
>
> - Kernel: Linux 6.1.161, built Feb 13 2026 (SMP).
>
> - Distro: the kernel string says amzn2023, so the host is Amazon Linux 2023.
>
> - Architecture: aarch64, for example AWS Graviton.
>
> Disk (df -h)
>
> - Root (/): an overlay filesystem of 8.8 GB, with 117 MB used (2%) and 8.2 GB free.
>
> [...]
>
> Disk usage is minimal and there is plenty of free space.
>
> The Claude Managed Agents for Amazon Bedrock documentation covers the full API and SDK, and the sample repository has worked examples, starting with the quickstart. From there, try adding a memory store, custom tools, or an AgentCore Gateway to your agent.
>
> Preview availability
>
> The preview is available in select AWS Regions. For the full list, see supported Regions in the Amazon Bedrock User Guide. Set the agent’s model to an Amazon Bedrock inference profile ID for the Region: us. IDs such as us.anthropic.claude-sonnet-5-5 in the US Regions, eu. IDs such as eu.anthropic.claude-sonnet-5-5 in the EU Regions, or a global. ID such as global.anthropic.claude-sonnet-5-5.
>
> Pricing
>
> There is no separate charge for Claude Managed Agents for Amazon Bedrock. Your agents’ use of Claude models is charged at existing Amazon Bedrock pricing. The AWS resources they create or use are charged at those services’ existing pricing, such as Amazon Bedrock AgentCore runtime for the time sessions run and Amazon S3 for files.
>
> Amazon ECR storage for the tool runner image and Amazon CloudWatch Logs storage for its logs are charged even when no session is running, until you delete them. Everything is billed through your AWS account. For details, see Amazon Bedrock pricing and Amazon Bedrock AgentCore pricing.
>
> Conclusion
>
> Claude Managed Agents for Amazon Bedrock runs the agent loop for Claude models as a managed service, with tools in your environment and access through AWS IAM. You define the agent and start sessions, and the service handles the loop, the model calls, and the conversation state. To get started, see the Claude Managed Agents for Amazon Bedrock documentation and the sample repository.
>
> About the authors
>
> Dani Mitchell
>
> Dani is a Senior Specialist Solutions Architect for Generative AI at AWS, working on go-to-market for Anthropic on Amazon Bedrock. He helps enterprises across the world design and deploy generative AI solutions using Anthropic’s models and capabilities on Amazon Bedrock to build scalable, production-ready applications.
>
> Nirmal Kumar
>
> Nirmal is a Senior Product Manager at AWS who helps lead product for Anthropic on Amazon Bedrock, spanning model launches, the Anthropic partnership and Claude Managed Agents. He works with customers and Anthropic to make it simple to build, deploy and scale secure, production-ready agentic AI applications on AWS. Outside of work, he enjoys traveling and reading non-fiction.
>
> Mike Schrag
>
> Mike is a Senior Principal Engineer at AWS with over 30 years of industry experience spanning both infrastructure and consumer software development. He currently leads the engineering team for Claude Managed Agents on Amazon Bedrock.
>
> Alfredo Castillo
>
> Alfredo is a Senior Specialist Solutions Architect for Generative AI at AWS, focusing on Anthropic models go-to-market on Amazon Bedrock. He works with Financial Services customers to design and scale generative AI solutions across distributed systems and turn generative AI experiments into production workloads. Outside of work, he is passionate about family and endurance sports.
>
> Ayan Ray
>
> Ayan Ray is a Principal Partner Solutions Architect and AI Tech Lead at AWS, serving as the Worldwide Tech Lead for Anthropic at AWS. He works at the intersection of cloud architecture and Artificial Intelligence, helping organizations adopt and scale Anthropic’s technologies on AWS.
>
> Sofian Hamiti
>
> Sofian is a technology leader with over 12 years of experience building AI solutions, and leading high-performing teams to maximize customer outcomes. He is passionate about empowering diverse talents to drive global impact and achieve their career aspirations.

## 来源说明

当前保存的是 RSS 或来源节选，不代表原文全文。请以原始来源为准。

> 本页只呈现已保存的来源证据，不包含基于缺失正文的扩展推断。
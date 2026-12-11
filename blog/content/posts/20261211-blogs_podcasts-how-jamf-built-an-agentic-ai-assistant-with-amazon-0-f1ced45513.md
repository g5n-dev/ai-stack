---
title: "How Jamf built an agentic AI assistant with Amazon Bedrock AgentCore"
date: 2026-12-11T08:09:27+08:00
draft: false
entry_kind: "auto"
tags: ["大语言模型", "RAG", "AI Agent", "Prompt 工程", "Advanced (300)", "Amazon Bedrock", "Amazon Bedrock AgentCore", "Customer Solutions"]
categories: []
source: "blogs_podcasts"
content_mode: "source_brief"
publication_tier: "C"
source_capture_mode: "excerpt"
source_snapshot_sha256: "sha256:864836e2de53c20a04258a1afaba7b5a85376b73395f3ffdc0420257212fc3d8"
source_payload_sha256: "sha256:f20f1545105b0889123c04767e3202c2bc351af895d3f092091be534dc89f68b"
observation_id: obs_f1ced45513c8b7d64e737d3e6bfd79472c8800a29132ed51fae1c8de3581925d
event_id: evt_9cc6cc1e7b652b3290056e0e0a552f0912e3a4eab8114a0a77c879b2519b22e6
revision_id: rev_49fd65444fe73d8aa6bffdcea35187c810443971b14846565e83d611b7207d73
source_published_at: 2026-12-10T22:29:27Z
first_seen_at: 2026-12-11T00:08:08.994102Z
timestamp_confidence: feed
lineage_relation: original
extractor_version: "source-contract-v1"
discovery_method: "rss_excerpt"
source_completeness: "partial"
source_is_truncated: false
source_support: 1.0
source_title_chars_original: 68
description: "当前保存的是 RSS 或来源节选，不代表原文全文。请以原始来源为准。"
external_url: https://aws.amazon.com/blogs/machine-learning/how-jamf-built-an-agentic-ai-assistant-with-amazon-bedrock-agentcore
parent_observation_id: null
last_seen_at: 2026-12-11T00:08:08.994102Z
---

## 基本信息

- **来源**: blogs_podcasts
- **原始来源**: [https://aws.amazon.com/blogs/machine-learning/how-jamf-built-an-agentic-ai-assistant-with-amazon-bedrock-agentcore](https://aws.amazon.com/blogs/machine-learning/how-jamf-built-an-agentic-ai-assistant-with-amazon-bedrock-agentcore)
- **发布域名**: aws.amazon.com

## 来源摘要/节选

> IT administrators who manage large Apple device fleets face a common challenge: the fleet data they depend on for compliance, configuration, and security is spread across APIs and management consoles. Learning these configuration layers can take months, even for experienced administrators. As Apple accelerates the transition to Declarative Device Management (DDM), the shift changes how administrators configure fleets at a foundational level. This widens the gap between what administrators need to understand and what their existing tools make visible.
>
> Jamf manages and secures over 33.6 million Apple devices for more than 76,600 organizations through its Jamf Pro and Jamf Protect products. Its customers include 7 of the 10 largest technology companies in the world. To address this challenge, Jamf built a natural language AI assistant on AWS serverless infrastructure and Amazon Bedrock, now generally available across its customer base. According to Jamf’s internal usage data, weekly usage has grown approximately 3x since general availability. IT administrators ask a question in plain language, and the assistant queries their Jamf environment through existing APIs, respects their access controls, and returns a sourced answer. This collapses hours of manual investigation into a single interaction.
>
> As the product matured, the architecture grew from a custom orchestration layer on AWS Lambda into a managed agent stack that runs across multiple AWS Regions with multi-tenant data isolation. It uses Strands Agents SDK for orchestration, Amazon Bedrock for inference, and Amazon Bedrock AgentCore to run the agents. Amazon Bedrock AgentCore is a platform to build, connect, and optimize agents at scale with any framework or model. Jamf uses the AgentCore runtime, a capability of Amazon Bedrock AgentCore, to host the agents.
>
> This post walks through how Jamf built, migrated, and scaled that product on AWS: starting with custom orchestration, then adopting Strands Agents SDK and Amazon Bedrock AgentCore as the product matured, alongside the multi-tenant security model and observability that keep it running.
>
> Solution overview
>
> At a high level, the assistant authenticates each request at the gateway, plans the work in an AgentCore runtime, calls Amazon Bedrock and a set of read-only Jamf tools, and returns a sourced answer. Figure 1 shows the high-level architecture.
>
> Figure 1: High level architecture of Jamf’s AI Assistant
>
> The following steps trace a single request through the architecture:
>
> An IT administrator asks a question in natural language from within Jamf Pro, Jamf Protect, Elevate, or Jamf Account.
>
> The request passes through Jamf’s API gateway layer, where a dedicated authorizer validates the caller’s token and identifies their organization and tenant.
>
> API Gateway passes the request to a streaming proxy function, which invokes the main assistant: a FastAPI application running in an AgentCore runtime. A middleware layer carries the authenticated user’s context to the agent.
>
> Orchestrated by the Strands Agents SDK, the assistant plans the steps needed to answer and calls Amazon Bedrock (Anthropic’s Claude) for inference. Bedrock Application Inference Profiles keep the conversational model and the tool-execution model on separate cost and throughput tracks. For model availability by Region, refer to Supported models by AWS Region in Amazon Bedrock.
>
> Two sub-agents translate the request into the right query language, GraphQL for Jamf Protect or RSQL (a query language for filtering RESTful resources) for Jamf Pro, and a third summarizer sub-agent condenses large API responses.
>
> Tools make read-only calls to the customer’s Jamf APIs, running under the user’s own Jamf session and permissions. Amazon Bedrock Guardrails detect prompt injection in user input and harmful content in inputs and outputs.
>
> For knowledge questions, the assistant calls Jamf’s reference service over the Model Context Protocol (MCP), a Retrieval Augmented Generation (RAG) pipeline that draws on Jamf documentation indexed with pgvector on Amazon Relational Database Service (Amazon RDS) for PostgreSQL. For conversation threads, Amazon DynamoDB holds conversation state in a single-table, multi-tenant design, retained on a rolling 30-day basis and then automatically deleted.
>
> The assistant streams a sourced answer back to the administrator. Throughout, OpenTelemetry exports traces to AWS X-Ray, and Amazon CloudWatch, Amazon Simple Notification Service (Amazon SNS), and Amazon CloudWatch Application Signals provide metrics, alerting, and service level objectives (SLOs). The stack runs independently in each Region: US East (N. Virginia), Europe (Frankfurt), and Asia Pacific (Tokyo). Stored data is not replicated across Regions. Availability of Amazon Bedrock AgentCore and Amazon Bedrock varies by Region. For current availability, see the AWS Regional Services List.
>
> What Jamf’s AI Assistant does
>
> The IT administrators who use Jamf Pro and Jamf Protect span retail, healthcare, finance, technology, government, education, and the Fortune 500. They work with large volumes of fleet data: configuration profiles, OS versions, security alerts, compliance benchmarks, and app inventories.
>
> An administrator responsible for thousands of devices who needs to understand the fleet’s compliance posture has traditionally needed API expertise or hours on the console. An experienced administrator inheriting a fleet someone else built might spend weeks learning what is configured and why. AI Assistant reduces this effort. The administrator asks a question in natural language: “What is the distribution of macOS versions across my fleet? Which devices in the Sales department are running macOS 15.2.1? How many of my devices fail the Production Security benchmark?”
>
> As Apple moves the industry from legacy mobile device management (MDM) toward DDM, the assistant helps administrators understand and optimize Jamf’s Blueprints, compare them against legacy configuration profiles, and evaluate compliance benchmarks. Blueprints are reusable sets of management rules that administrators create once and deploy to many devices at the same time. They use DDM, so each device checks its own state against the blueprint and makes adjustments itself.
>
> One administrator managing approximately 50,000 devices said: “Asking questions is easier than navigating the tool.”
>
> One large enterprise customer put the assistant to an unplanned test. A passerby found a company device on the ground, photographed it, and tagged the company on social media. The social team passed it to IT, and an administrator narrowed it down in a few questions: how many devices of that model were in the fleet, how many of those were in Lost Mode, and which had last reported a location near the town in the post. The answer was a single device, which IT verified and recovered.
>
> “The fastest adopters in the beta were the admins who’ve been using Jamf the longest. They know what they want to ask and they want to stop spending an hour getting to the answer.”
>
> — Beth Tschida, CEO at Jamf
>
> The original architecture: A custom build with Amazon Bedrock
>
> Jamf began building in 2024. At the time, the available agent frameworks were nascent. Adopting one would have meant depending on an environment that had not yet matured. Jamf built a lightweight orchestration layer that handled the agent loop, streaming responses and tool execution. The team kept the layer thin: if a framework eventually matured into a clear fit, less custom code meant a more cost-effective migration. The layer ran within a FastAPI application on AWS Lambda, backed by Amazon DynamoDB for conversation state, using Anthropic’s Claude models through Amazon Bedrock. Jamf chose Amazon Bedrock because it runs models in AWS-owned accounts that model providers cannot access, does not store prompts or responses for the models Jamf uses, and does not use them for training. It also fit the controls the team already ran on AWS: IAM and virtual private cloud (VPC) governance carried over. Amazon Bedrock Guardrails gave the team a managed control for prompt injection and harmful content.
>
> The team designed for simplicity and isolation by following three principles:
>
> Keep the implementation thin enough to understand completely.
>
> Keep customer data cleanly separated without unnecessary complexity.
>
> Build so the product could grow without infrastructure getting in the way.
>
> Deployment followed the same approach. Jamf built continuous integration (CI) pipelines for multi-Region deployment from the start, so that as AWS expanded service availability, the infrastructure could follow without rework. When the team evaluated Strands Agents SDK, the tool setup mapped cleanly onto the Strands model, the streaming event customization they’d built translated directly into the Strands event model, and the migration became a straightforward reconfiguration.
>
> Bedrock Application Inference Profiles separated the conversational model from tool-execution workloads, giving each independent cost tracking and throughput tuning. Amazon DynamoDB stored conversation history in a single-table design, with organization, tenant, and user identifiers in the partition keys, so multi-tenant isolation lives in the schema itself.
>
> The assistant first shipped as a beta with read-only tools for Jamf Pro, expanding steadily through the beta period to cover configuration analysis, fleet inventory, compliance benchmarks, blueprints, and mobile app risk assessment. By the time it reached general availability, it was serving customers across multiple Regions with a Retrieval Augmented Generation (RAG) pipeline built on pgvector and Amazon RDS for PostgreSQL. Jamf first built that pipeline for an internal Jamf assistant, which still relies on it, before bringing it to customers. Treating vector search as another PostgreSQL workload kept the pipeline straightforward to run and evolve. Grounding answers in Jamf’s own documentation rather than the model’s training keeps the guidance specific enough for an admin to act on.
>
> Adopting Strands Agents SDK
>
> Strands Agents is an open source SDK released by AWS in May 2025 for building AI agents using a model-driven approach. Rather than requiring developers to define complex workflows, it relies on the reasoning capabilities of modern large language models (LLMs) to plan steps and call tools, with support for multiple model providers, including Amazon Bedrock.
>
> The team had already built working agent orchestration, stream cancellation, and sub-agent coordination with their custom implementation. Strands Agents SDK provided a maintained framework for the common orchestration work, freeing the team to focus on what made the assistant valuable: the tools, the multi-tenant security model, and the domain-specific intelligence for Apple device management.
>
> The migration replaced the custom orchestration layer with the Strands tool framework and agent loop. Tools moved to the Strands decorator-based approach with dependency injection through the framework’s context mechanism. The three sub-agents, two query translators and the response summarizer, carried over unchanged and now run through Strands. Stream cancellation, which the team had already designed and partially implemented, was completed using the Strands native cancellation capability combined with a DynamoDB-based signaling mechanism.
>
> Jamf integrated Bedrock Guardrails through the Strands hook system. Guardrails run in production across environments, detecting prompt injection and harmful content, with every detection logged.
>
> The assistant reached general availability on March 31, 2026 with the Strands migration complete: 16 tools, a main agent coordinating three sub-agents, and stream cancellation working in production.
>
> Adopting Amazon Bedrock AgentCore
>
> After general availability, the team moved the main assistant onto AgentCore, carrying the FastAPI application into an AgentCore runtime with a middleware layer for authentication context. The migration took agent execution out of a single Lambda function. Thin proxy functions at API Gateway now validate each request and stream the response back, while the agent loop, tools, and sub-agents run in the AgentCore runtime. Three things made AgentCore the right fit. Each request runs in a runtime session keyed to the caller’s organization, tenant, and user, so one customer’s agent work doesn’t share a session with another’s. The runtime accepted the team’s existing FastAPI application and its custom server-sent event stream, so the move changed where the assistant runs, not how it works. And the runtime fit the team’s existing OpenTelemetry tracing into AWS X-Ray and Amazon CloudWatch. The main assistant also uses AgentCore Code Interpreter, a capability of Amazon Bedrock AgentCore that provides an isolated sandbox with no public internet access. It analyzes fleet data the assistant has already retrieved: computing distributions, building charts, and producing downloadable reports, without Jamf operating that execution environment. Its use has grown since it reached production, as administrators moved from single questions to analysis of their fleet.
>
> Observability for agentic workloads
>
> Monitoring an AI agent differs from monitoring a web service. A single user request can expand into multiple model invocations, tool calls against external APIs, sub-agent coordination, and a streaming response, all happening within one logical operation. Traditional request-response monitoring misses the internal structure of that work entirely. If a sub-agent stalls or a tool call returns an error mid-stream, the team needs to see exactly where in the chain the problem occurred, not just that the request was slow.
>
> The team instruments the full request path with OpenTelemetry, exporting distributed traces to AWS X-Ray from both AWS Lambda functions and AgentCore runtimes. Amazon CloudWatch metric filters extract operational signals from structured logs: time-to-first-response and tool error rates. Over 25 Amazon CloudWatch alarms monitor AWS Lambda, Amazon Bedrock, Amazon DynamoDB, and Amazon API Gateway health, with Amazon SNS routing alerts to the team’s incident management workflow. Application Signals SLOs track latency and availability across a dozen external dependencies, so the team knows when a downstream service degrades before customers report it.
>
> Security: Layered controls
>
> A general-purpose AI model can answer questions about Apple device management. What it cannot do is query a specific customer’s fleet, respect their access controls, and return answers grounded in their actual configuration data. The assistant’s value comes from its deep integration with Jamf’s APIs, and that integration requires security controls that go beyond what prompt-level instructions can enforce.
>
> The runtimes, Lambda functions, and data stores run in private subnets with no inbound access from the internet. The assistant has no tool to fetch arbitrary URLs. Its outbound calls go to Jamf APIs, AWS services, and a few named public services such as Apple’s software update catalog. At the transport layer, a Lambda authorizer at Amazon API Gateway authenticates each request.
>
> Authorization is separate: Every tool runs under the user’s own Jamf session and permissions, so the assistant is designed to reach only what the user can. Tools are also gated by product. Until an organization accepts the AI skill agreement for a product, those tools are absent from the model’s list.
>
> Every tool that touches a customer’s Jamf environment is a read operation. None can create, change, or delete anything there. The assistant holds no credentials of its own that can read a customer’s Jamf data. The infrastructure secrets it does hold are stored in AWS Secrets Manager and encrypted AWS Systems Manager parameters, and loaded at runtime, not kept in code or environment variables.
>
> Conversation data is stored in the customer’s assigned Region. Each Region has its own Amazon DynamoDB table, Amazon Simple Storage Service (Amazon S3) storage, and AgentCore runtimes with isolated data residency. Stored data is not replicated across Regions. Amazon Bedrock does not use customer data for model training.
>
> “Our multi-layer approach to security is designed so that our customers can use our AI Assistant with confidence, and it upholds the commitment to trust and privacy that is the foundation of the Apple ecosystem.”
>
> — Mike Campin, Senior Vice President, Engineering at Jamf
>
> What’s next
>
> Since general availability, weekly active organizations have grown by approximately 65% across all three Regions, according to Jamf’s internal usage data. Administrators use the assistant to query policies, analyze configuration profiles, and investigate compliance posture, all generally available in Jamf Pro. The Jamf Protect tools entered beta in mid-April, and early users adopted them within days. They reached general availability in November 2026. As Jamf added tools that analyze each customer’s own data, the assistant’s calls to fleet data per answer roughly tripled between August and October 2026, while documentation lookups stayed flat. New customers who used AI Assistant during Elevate trials converted at roughly three times the rate of those who didn’t, according to Jamf’s internal data. Elevate is Jamf’s administrator experience for getting set up quickly, orchestrating its management and security capabilities in a single workflow.
>
> Jamf designed the architecture to absorb new AWS capabilities as they become available, and the team continues to evolve it.
>
> “Two things are already in motion. Hosted MCP, so the tools behind the assistant can also serve the AI clients administrators already use. And evaluation infrastructure, so we can promote new tools and prompts based on measured quality rather than intuition.”
>
> — Matt Benyo, Director, AI Initiatives at Jamf
>
> Conclusion
>
> Jamf’s AI Assistant demonstrates how an enterprise SaaS company can build, migrate, and scale an agentic AI product on AWS, moving from custom orchestration to a managed agent stack without disrupting a production workload.
>
> Jamf simplifies Apple at work, managing and securing an Apple experience that enterprise users love and organizations trust. Learn more at jamf.com.
>
> To learn more about building AI agents with AWS, see Amazon Bedrock AgentCore and Strands Agents SDK.
>
> The authors would like to thank Joe Bond, Chris Ball, Mike Levenick, John Dassow, Lucinda Forbes, Ilketra Giassa, Mike VanDelinder, Jamison Schmidt, Ijeoma Unachukwu, and Mignon Wagner for their contributions to this post.
>
> About the authors
>
> Ty Borrell
>
> Ty is a Product Manager on AI Initiatives at Jamf, responsible for AI Assistant and Jamf’s internal AI assistant. Ty focuses on helping IT admins and security teams at every experience level do work that time, staffing, or expertise used to put out of reach. Based in Minneapolis, Ty is a Timberwolves fan still waiting (mostly patiently) on an NBA championship.
>
> Summer Phillips
>
> Summer is a Staff Software Engineer and tech lead on AI Initiatives at Jamf, where she has worked since 2017 and guides the architecture of AI Assistant, its MCP integrations, and the backend services and micro-frontends behind them. She led the assistant’s migrations to Strands Agents and Amazon Bedrock AgentCore. Based in Columbia, Maryland, she is an aspiring potter.
>
> Kevin Riste
>
> Kevin is a Staff Software Engineer on AI Initiatives at Jamf, where he has worked since 2025. He took AI Assistant into the EU and Asia Pacific and built its code interpreter and file tools on Amazon Bedrock AgentCore, and is carrying that foundation into Jamf’s next agentic products. Based in Minneapolis, he is always building; when his AI coding agents hit their usage limits, he switches to home renovation.
>
> Nabil Ezzarhouni
>
> Nabil is a Senior Specialist Solutions Architect, AI/ML, at AWS helping customers build and scale agentic AI solutions. He has 25 years of experience in digital transformation, holds all AWS certifications, and has spoken multiple times at AWS re:Invent. Based in Austin, TX, he loves spending time with his family and eating tacos.
>
> Mehak Mann
>
> Mehak is a Senior Cloud Operations Architect at AWS with a background in on-premises networking. Specialising in Security, with a focus on Threat Detection and Incident Response, she provides technical guidance to help customers architect and operate secure, resilient cloud environments. She loves taking the stage, whether a tech talk or a thoughtful discussion. Outside work, she practices Pilates and plays (admittedly bad) polo.
>
> Cami Persson
>
> Cami is a Principal Account Manager at AWS, partnering with Independent Software Vendors to drive value creation through cloud adoption and AI integration. She focuses on accelerating partners’ revenue growth and platform modernization at scale. Based in Minneapolis, Cami resides with her husband.

## 来源说明

当前保存的是 RSS 或来源节选，不代表原文全文。请以原始来源为准。

> 本页只呈现已保存的来源证据，不包含基于缺失正文的扩展推断。
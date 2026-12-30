---
title: "How Senpex built a logistics MCP server on Amazon Bedrock AgentCore"
date: 2026-12-31T04:16:32+08:00
draft: false
entry_kind: "auto"
tags: ["MCP", "Amazon Bedrock AgentCore", "AI Agent", "博客与播客", "来源快报"]
categories: ["智能体与检索", "平台与应用"]
source: "blogs_podcasts"
content_mode: "source_brief"
publication_tier: "C"
source_capture_mode: "excerpt"
source_snapshot_sha256: "sha256:dc4463f6dc145bd5e035b8e8a6a67dbb6a87d5ac8364df847d45ad96fd45fbec"
source_payload_sha256: "sha256:c2d964a5c1531aa38d0a12d5d32cf3119fcfc2094803f3f6b18f3d74dc2fd4c0"
observation_id: obs_6e70aac713bf980f6c4be445ea5f3d3b7fbf18c4f78ed67b5d49fe9a7e341b5a
event_id: evt_8bd8e78e48560badd7d09844932a8ee1ab4ce68862c025b008b3e51e390bc62d
revision_id: rev_176f72e36f218c98e95d1a718c73a95626b9e73ab5986f04efc8e0031b1a4014
source_published_at: 2026-12-30T19:26:23Z
first_seen_at: 2026-12-30T20:15:13.906681Z
timestamp_confidence: feed
lineage_relation: original
extractor_version: "source-contract-v1"
discovery_method: "rss_excerpt"
source_completeness: "partial"
source_is_truncated: false
source_support: 1.0
source_title_chars_original: 67
description: "当前保存的是 RSS 或来源节选，不代表原文全文。请以原始来源为准。"
external_url: https://aws.amazon.com/blogs/machine-learning/how-senpex-built-a-logistics-mcp-server-on-amazon-bedrock-agentcore
reading_hint: {"digest": "87334ed545ff9c9bf084686799a322f1267608a14dd1311c3e28dee41e8dfa78", "spans": [[0, 148]], "branches": [["20261117-blogs_podcasts-how-moengage-built-agentic-customer-engagement-on--0-38a73038f4", "c18efba8a6018b2984aa04c241ae17089aa92d7a83f660ea63078fb67b4474f6", "MCP"], ["20260925-blogs_podcasts-build-a-multi-account-ai-agent-with-agentcore-gate-0-cca310b8dc", "066de704ad086da32ea675c505c694e9c7abd5e9583986412726569bc2186ebc", "MCP"], ["20260901-blogs_podcasts-connect-an-agentcore-runtime-hosted-mcp-server-to--0-7a560348d1", "1910f5dc5dfbd63a7d4d716f01ab370509e51cddb87c5c05f42e4b38ede7d3e3", "MCP"], ["20260826-blogs_podcasts-agentic-observability-with-amazon-opensearch-servi-0-ec596dac47", "769367b8b7ccf36c5eeebb7104a379e045518485247795c7da2641e1f8b50a7a", "MCP"], ["20260730-blogs_podcasts-generate-autonomous-business-insights-with-ai-agen-0-89bc6f5296", "dca1c55f14b4911fff67090754da9e23e8d14bcd55b74bafb918b58ea7153545", "MCP"], ["20260601-blogs_podcasts-extending-mcp-support-for-amazon-bedrock-agentcore-0", "062528d0932626bc96ecd89fad85c5cf818c9650a7188ca8ca181eed627b8b19", "MCP"], ["20260521-blogs_podcasts-integrating-aws-api-mcp-server-with-amazon-quick-u-0", "7608d8597aee4fb9c561954ec9de9ae62c66743440d00a73d713b45d1d765bb2", "MCP"], ["20260212-blogs_podcasts-build-long-running-mcp-servers-on-amazon-bedrock-a-1", "5002b2b0599144cb213c027790c8a8ff20e64321926619acb288e9d8fa90c0d6", "MCP"]], "article": {"version": "source-article-v1", "spans": [[0, 148], [149, 104], [254, 72], [327, 143], [471, 97], [573, 163], [741, 168], [910, 103], [1014, 128]], "breaks": [3, 6, 9], "relations": [[8, "method", 49, 4]], "digest": "cd6c2b2476fc5dcb6cdedf2a5e3f4e2eac214fffc839061dcdd03ad09825436d"}}
parent_observation_id: null
last_seen_at: 2026-12-30T20:15:13.906681Z
---

## 基本信息

- **来源**: blogs_podcasts
- **原始来源**: [https://aws.amazon.com/blogs/machine-learning/how-senpex-built-a-logistics-mcp-server-on-amazon-bedrock-agentcore](https://aws.amazon.com/blogs/machine-learning/how-senpex-built-a-logistics-mcp-server-on-amazon-bedrock-agentcore)
- **发布域名**: aws.amazon.com

## 来源摘要/节选

> Senpex, a last-mile delivery platform operating across the United States and Canada, built a self-serve logistics agent on Amazon Bedrock AgentCore. Its dispatchers now get answers from live operational data in plain language, often in under 60 seconds. Senpex manages hundreds of active drivers and thousands of daily orders. At that scale, knowing which orders are at risk of breaching their service-level agreement (SLA) can decide whether a delivery arrives on time. Before this project, getting that answer meant waiting for a developer to write a database query.
>
> Senpex’s dispatch and operations teams had no way to query operational data without SQL knowledge or developer support, and driver performance tracking was manual.
>
> In this post, we describe what New Math Data, an AWS Premier Tier Services Partner, built for Senpex: a Model Context Protocol (MCP) server on Amazon Bedrock AgentCore. AgentCore is the platform to build, connect, and optimize agents at scale, with any framework or model. We share the high-level architecture, how Senpex uses each AgentCore capability, and the outcomes Senpex has seen in production.
>
> Background
>
> Senpex’s business depends on meeting delivery SLAs. Delayed or missed deliveries result in penalties and customer churn, so SLA compliance ties directly to retention and revenue.
>
> Senpex stored its operations data in an Amazon Redshift data warehouse and accessed it through internal business intelligence (BI) tools. The process for getting an answer worked as follows:
>
> Operations staff submitted ad hoc requests to the data team.
>
> A developer or analyst wrote and ran a SQL query against the warehouse.
>
> Results came back minutes to hours later, often after the operational moment had passed.
>
> Senpex had no conversational interface, no self-serve analytics for operations staff, and no automated way to compute, rank, and communicate driver performance metrics.
>
> Current state and problem
>
> The manual-query model created two bottlenecks, described in the following sections.
>
> Limited operational visibility during peak windows
>
> Dispatchers were reactive rather than proactive. Identifying orders at risk of breaching an SLA, or ranking the month’s top-performing drivers, required a developer and took minutes to hours. By the time an issue surfaced, it was often too late to reassign a driver or prevent a missed delivery.
>
> No data-driven basis for driver management
>
> Driver performance tracking required manual reporting. Without transparent, consistent metrics, Senpex had no reliable foundation for incentives, coaching, or operational decisions.
>
> The core limitation was structural. Data access depended on scarce technical resources, which made real-time, self-serve intelligence impossible.
>
> Why Senpex chose AWS
>
> Compared with building the agent infrastructure in-house, Amazon Bedrock AgentCore and Amazon Bedrock gave Senpex and New Math Data four advantages:
>
> Managed hosting instead of custom infrastructure – Building in-house would have meant running container hosting, scaling, health checks, and MCP protocol handling for the server. AgentCore runtime, a capability of Amazon Bedrock AgentCore, manages all of this. New Math Data could focus on the logistics tools that dispatchers use.
>
> Built-in identity and observability – AgentCore Identity, a capability of Amazon Bedrock AgentCore, integrates with Auth0, the OAuth provider the solution uses. The team didn’t need to build a custom authentication layer. AgentCore Observability, a capability of Amazon Bedrock AgentCore, sends traces and logs to Amazon CloudWatch without a separate monitoring stack.
>
> Freedom to choose frameworks and models – Because AgentCore works with any framework or model, New Math Data built the server with FastMCP and uses Anthropic Claude on Amazon Bedrock. The team can add other frameworks or models later without changing how the server is hosted.
>
> Amazon Bedrock capabilities that extend the existing warehouse – Amazon Redshift was already Senpex’s data warehouse of record. Amazon Bedrock Knowledge Bases, the fully managed Retrieval Augmented Generation (RAG) capability, turns natural language into SQL against it without a custom RAG pipeline. Amazon Bedrock also provides Anthropic Claude for SQL generation and report writing, and Amazon Bedrock Guardrails for content filtering. All of these run under the same AWS Identity and Access Management (IAM) controls as the rest of the pipeline.
>
> The team paired these with Amazon EventBridge, AWS Lambda, Amazon Simple Queue Service (Amazon SQS), Amazon Simple Storage Service (Amazon S3), and Amazon Elastic Container Registry (Amazon ECR). The full stack is provisioned as code with Terraform.
>
> Solution overview
>
> New Math Data built a Logistics Intelligence MCP server in Python with FastMCP. The server exposes two categories of AI-powered tools to Senpex staff, and each MCP-compatible client (such as Claude, Cursor, or Kiro) connects using the runtime URL.
>
> The following diagram shows the request flow. A dispatcher signs in through Auth0 (OAuth) from an MCP-compatible client such as Anthropic Claude (step 1). The client sends the request to the MCP server hosted on AgentCore runtime, which authorizes it through its inbound OAuth (JWT) authorizer federated with Auth0 before a tool runs. The runtime then routes the request to the server’s tools (step 2). A tool calls foundation models on Amazon Bedrock and processes the output. It either generates SQL from a question through the Amazon Bedrock SQL knowledge base or writes a driver report. A tool can also return a presigned Amazon S3 link to a stored report (step 3). For analytics questions, the tool runs the generated query against the Amazon Redshift data warehouse through the Amazon Redshift Data API (step 4). The formatted answer then goes back to the dispatcher in the client (step 5). Throughout the flow, AgentCore Identity authorizes access and AgentCore Observability captures traces and logs to Amazon CloudWatch.
>
> Figure 1: Request flow from the MCP client through Amazon Bedrock AgentCore runtime to Amazon Bedrock and the Amazon Redshift data warehouse
>
> The solution delivers two functional categories, described in the following sections.
>
> Conversational operational analytics
>
> Dispatchers and operations managers ask natural language questions about orders, customers, couriers, SLA status, and revenue. The system converts each question to SQL, runs it against the data warehouse, and returns a formatted answer. It also shows the SQL it ran, so users can verify the result. An Amazon Bedrock SQL knowledge base, seeded with curated query examples and schema context, generates the queries so users don’t need to know the database structure.
>
> Automated driver performance intelligence
>
> A scheduled pipeline runs on daily, weekly, and monthly cycles and computes a performance rating for every active driver. Each rating is based on on-time arrivals, pickups, dropoffs, cancellations, and delivery volume. The results are stored in Amazon Redshift.
>
> Amazon Bedrock then generates a narrative HTML report for each driver and stores it in Amazon S3. Through the MCP tools, users can query the latest rankings, explore historical trends, look up a driver by name or ID, and view the full report through a presigned link.
>
> Architecture and implementation details
>
> The solution uses three capabilities of Amazon Bedrock AgentCore, supported by data and reporting services on AWS. The following sections describe how Senpex uses each one and why.
>
> AgentCore runtime
>
> New Math Data hosts the Logistics Intelligence MCP server on AgentCore runtime. The team packaged the FastMCP server as a Docker container, stored the image in Amazon ECR, and deployed it to the runtime. Senpex dispatchers connect from Claude using the runtime URL, and the runtime handles scaling as usage changes through the day. Because the runtime also manages cold starts, health checks, and MCP protocol compliance, New Math Data spends its time on dispatcher tools rather than on hosting. The server speaks MCP over streamable HTTP, exposes a health endpoint for the runtime’s liveness checks, and registers five read-only tools, each annotated so clients know it only reads data.
>
> AgentCore Identity
>
> Senpex wanted staff to connect from an MCP-compatible client without distributing credentials manually. AgentCore Identity authorizes every request through an inbound OAuth (JWT) authorizer federated with Auth0, validating the token’s issuer and audience before a tool runs. With Auth0 Dynamic Client Registration (DCR), a new client registers and obtains credentials automatically, and each user signs in with their identity provider on first connect. As a result, no credentials are distributed or embedded in client configuration.
>
> Separate least-privilege IAM roles are scoped for the knowledge base service, the runtime, and the driver-ranking pipeline.
>
> AgentCore Observability
>
> When a dispatcher gets a slow or unexpected answer, New Math Data needs to see what happened in that request. OpenTelemetry instrumentation built into the container sends traces and logs to Amazon CloudWatch through the AgentCore-managed OpenTelemetry Protocol (OTLP) pipeline. The team can follow each request across tool calls, model invocations, and latency without running a separate monitoring stack.
>
> Data and reporting services
>
> For conversational analytics, Anthropic Claude on Amazon Bedrock generates SQL grounded in the Amazon Bedrock SQL knowledge base. The knowledge base holds curated query examples and schema context for the Amazon Redshift star schema. To check where this model is available, see Regional availability by models in the Amazon Bedrock User Guide. The server runs each query through the Amazon Redshift Data API with SecretArn authentication, which keeps database credentials out of application code. Amazon Bedrock Guardrails blocks self-harm topics and prompt-injection attempts in model outputs.
>
> The driver-ranking pipeline is event-driven and serverless. Amazon EventBridge cron rules trigger it on daily, weekly, and monthly schedules, and AWS Lambda computes per-driver ratings and writes them to Amazon Redshift. Amazon SQS fans out the work so that reports generate in parallel. Amazon Bedrock then produces a narrative HTML report for each driver, which is stored in Amazon S3 and opened through a presigned URL. The full stack is provisioned as code with Terraform.
>
> Results
>
> The solution has been in production since August 2026 and is used by Senpex’s operations and dispatch team. Senpex and New Math Data report the following outcomes:
>
> Routine operational questions that previously required a developer and took an estimated 30–60 minutes are now answered in under 60 seconds through natural language. That is roughly a 30–60x reduction in time-to-answer. The 30–60 minute estimate reflects the old manual path. An ops staffer filed a request, then a developer queried multiple databases, ran the calculations, and aggregated the results by hand before an answer came back.
>
> Driver performance reports are generated automatically for every active driver on daily, weekly, and monthly cycles. Previously this work was manual or not done at all.
>
> The dispatch team self-serves operational analytics without SQL knowledge or developer support. With AgentCore runtime, Senpex has no infrastructure to manage for the MCP server.
>
> Consistent, transparent driver performance tracking gives Senpex a data-driven basis for coaching, incentives, and operational decisions.
>
> Senpex measures return on investment (ROI) through reduced time-to-answer, fewer manual reporting hours, improved SLA compliance from faster issue detection, and better driver retention.
>
> Conclusion
>
> Senpex replaced developer-dependent SQL queries with a conversational interface and automated its driver performance reporting. By building on Amazon Bedrock AgentCore, New Math Data delivered the MCP server without Senpex taking on agent infrastructure to operate. Connecting a managed agent runtime to an existing data warehouse gave Senpex’s non-technical teams faster access to operational data, an approach other operations-heavy organizations can also consider.
>
> To learn more about building agent-native applications, visit the Amazon Bedrock AgentCore documentation. To learn more about New Math Data, an AWS Premier Tier Services Partner, visit the New Math Data website or New Math Data on AWS Marketplace.
>
> About the authors
>
> Prachi Doshi
>
> Prachi is a Partner Solutions Architect at AWS, working with partners across the Americas. She helps AWS Partners build AI and data solutions and leads multi-party initiatives that bring partners together to solve customer problems. Prachi cares about helping partners deliver measurable outcomes for their customers, from architecture to customer success story.
>
> Noor Sabahi
>
> Noor is the GAI Practice Manager at New Math Data, an AWS Ambassador, community builder, and Golden Jacket holder. She specializes in agentic and cloud solutions. Noor’s background includes roles in application analysis, development, transformation, data modeling, machine learning, and management. She draws on this experience to lead her team as they work with clients to develop roadmaps. These roadmaps identify ongoing opportunities to increase the value of digital solutions and enterprise systems.
>
> Arturo Ochoa Gonzalez
>
> Arturo is a GTM Specialist for Generative AI and Agentic AI at AWS. He has more than 15 years of experience launching successful technology products in Blockchain and AI, taking them from idea to revenue generation at AWS, Microsoft, and IBM. Arturo cares about helping organizations turn new technologies into real business results. He works with AWS customers and partners to bring generative AI and agentic AI solutions to customers and scale their use in production.

## 来源说明

当前保存的是 RSS 或来源节选，不代表原文全文。请以原始来源为准。

> 本页只呈现已保存的来源证据，不包含基于缺失正文的扩展推断。
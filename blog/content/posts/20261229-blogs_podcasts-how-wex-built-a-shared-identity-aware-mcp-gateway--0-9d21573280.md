---
title: "How WEX built a shared, identity-aware MCP Gateway for people and agents with Amazon Bedrock AgentCore"
date: 2026-12-29T09:53:50+08:00
draft: false
entry_kind: "auto"
tags: ["MCP", "Amazon Bedrock AgentCore", "AI Agent", "生成式 AI", "Amazon Bedrock", "博客与播客", "来源快报"]
categories: ["智能体与检索", "平台与应用"]
source: "blogs_podcasts"
content_mode: "interpreted_brief"
publication_tier: "C+"
source_capture_mode: "excerpt"
source_snapshot_sha256: "sha256:6376a2cfc334bd059a6b4d2c74e1c2d44363a472397370334eee4cdb9a39fe30"
source_payload_sha256: "sha256:bec6ac311771d8466517452b7eaed01f986f4a32ae9655cb0e502228858ca4cf"
observation_id: obs_9d21573280f4457b3c9aa10fa5cdf0aa982a9ed78bc10f3a0be796fd8db38459
event_id: evt_910a5ad2b14c15b8840d7a66a2c7ac04a67d454e4f5d1d76c57bcfa717313671
revision_id: rev_7ca48c597b8bf28777ca98cfa503f409485688b13b57faaab50eb6b05d24f760
source_published_at: 2026-12-28T18:05:17Z
first_seen_at: 2026-12-29T01:52:01.710465Z
timestamp_confidence: feed
lineage_relation: original
extractor_version: "source-contract-v1"
discovery_method: "rss_excerpt"
source_completeness: "partial"
source_is_truncated: false
source_support: 1.0
source_title_chars_original: 102
interpretation_sha256: "sha256:184c61eadd80751a370094d23fd5dc923c9077db78cfffe0495bce99ca4b819d"
description: "WEX 与 AWS Professional Services 构建了基于 Amazon Bedrock AgentCore 的共享 MCP Gateway，将人员、开发者及 AI 代理接入 Jira、GitHub、Google Workspace 和内部服务，并统一处理身份、授权、凭据与审计。"
external_url: https://aws.amazon.com/blogs/machine-learning/how-wex-built-a-shared-identity-aware-mcp-gateway-for-people-and-agents-with-amazon-bedrock-agentcore
parent_observation_id: null
last_seen_at: 2026-12-29T01:52:01.710465Z
---

## 基本信息

- **来源**: blogs_podcasts
- **原始来源**: [https://aws.amazon.com/blogs/machine-learning/how-wex-built-a-shared-identity-aware-mcp-gateway-for-people-and-agents-with-amazon-bedrock-agentcore](https://aws.amazon.com/blogs/machine-learning/how-wex-built-a-shared-identity-aware-mcp-gateway-for-people-and-agents-with-amazon-bedrock-agentcore)
- **发布域名**: aws.amazon.com

## 要点解读

### 这是什么
WEX 与 AWS Professional Services 构建了基于 Amazon Bedrock AgentCore 的共享 MCP Gateway，将人员、开发者及 AI 代理接入 Jira、GitHub、Google Workspace 和内部服务，并统一处理身份、授权、凭据与审计。其核心是以 Okta 为信任锚，让代理代表用户调用工具时继承该用户权限。

### 用在哪里
适用于企业将多个 AI 代理接入受治理的内部系统，尤其是金融科技等需要明确身份传播、权限控制、凭据管理和审计的环境。架构还支持代理自主运行，以及确定性、非确定性的多代理工作流。

### 可以推断的
- 推测：统一网关可能减少各团队重复建设工具连接和认证逻辑的负担。
- 推测：在代理数量增加后，集中式身份与策略控制可能比依赖各代理自行实现更适合审计和治理。

## 来源摘要/节选

> This post is co-written with Dan DeLauro from WEX.
>
> When an AI agent opens a Jira ticket, searches a shared drive, or runs a Splunk query, a security team needs to know whose identity made that call and how it was proven. For a regulated financial technology company, a shared service account is not an acceptable answer.
>
> WEX is a global leader in intelligent payment solutions serving the mobility, corporate payments, and benefits industries. Today, nearly 6,500 team members, along with a growing number of AI agents, reach enterprise systems through one shared Model Context Protocol (MCP) service built on Amazon Bedrock AgentCore. AgentCore is a service to build, connect, and optimize agents at scale, with any framework or model. Requests are designed to carry an identity issued by Okta, the WEX enterprise identity provider, and calls that act on a person’s behalf run with that person’s own permissions.
>
> In this post, we share how WEX and AWS Professional Services built the WEX MCP Gateway on AgentCore gateway, a capability of Amazon Bedrock AgentCore, and AgentCore identity. We cover the architecture, a single governed tool call, how WEX onboards new services, and results and lessons from production.
>
> The challenge: From assistants to agents
>
> WEX adopted Amazon Bedrock early in its generative AI journey. Two internal assistants anchor that work: ChatGTS, which supports technology operations, and Finn, which supports employee productivity. At AWS re:Invent 2025, WEX showcased how it brought generative AI into those operations and productivity workflows.
>
> As those assistants, and the teams building on them, moved from answering questions to taking action in enterprise systems, three problems surfaced:
>
> Duplicated integration work – Teams were building their own connections to Jira, GitHub, Google Workspace, and internal services, with inconsistent authentication and personal access tokens on laptops.
>
> Many kinds of callers – Requests come from developers in IDEs, people in web applications and assistants, and agents. Some agents act for a signed-in user. Others act as themselves on an event or schedule.
>
> Agents WEX does not centrally control – Teams build and run agents on their own platforms, so governance has to live at a shared control point rather than inside each agent.
>
> WEX needed one place that authenticates every caller, decides what it can do, obtains the right downstream credential, and records the result.
>
> Working with AWS Professional Services
>
> WEX engaged AWS Professional Services as an early adopter of Amazon Bedrock AgentCore. The team began with discovery and architecture planning across WEX assistants, enterprise systems, and identity requirements, treating authentication and authorization as first-class concerns from the start. Before building shared services, the team validated two agentic patterns that would stress the solution in different ways.
>
> Pattern 1: Automated alert resolution
>
> The first pattern is a deterministic workflow, where a predefined task graph runs as a single, non-conversational process. An Amazon Elastic Compute Cloud (Amazon EC2) maintenance alert triggers an agent that retrieves the relevant runbooks, assesses severity, connects to the instance through AWS Systems Manager, remediates the issue (for example, by expanding an Amazon Elastic Block Store volume), validates the fix, and documents the incident. It showed that an agent can run a policy-bound operational workflow with the auditing a regulated environment requires.
>
> Pattern 2: Accelerated agent building
>
> The second pattern is a non-deterministic, multi-agent workflow with user identity propagation. A coordinator agent refines requirements, a specification agent works with source control and issue tracking through MCP servers, and a developer agent produces working code. Because these agents act for a developer across several systems, this pattern made the identity requirement concrete: every downstream call had to run as the person who asked for it.
>
> Together, the patterns showed that the hard problem was not any single agent. It was governed access to many systems, under an identity a security team could trace. That became the WEX MCP Gateway.
>
> The engagement also worked in the other direction. As an early adopter, WEX shared enterprise requirements: private connectivity for gateways and targets, a central registry for agents and tools, and identity propagation to downstream systems. These requirements gave AWS early validation for AgentCore capabilities now available to all customers, such as AWS Agent Registry, a capability of Amazon Bedrock AgentCore and on-behalf-of token exchange in AgentCore identity.
>
> Why WEX chose AgentCore gateway
>
> AgentCore gateway provides WEX the managed capabilities for that control point without operating its own MCP infrastructure:
>
> Custom JSON Web Token (JWT) authorization, so Okta is the single inbound trust anchor for people and agents.
>
> Flexible targets: MCP servers, including servers on AgentCore runtime, OpenAPI-described REST APIs, and private resources through Amazon VPC Lattice.
>
> Request and response interceptors, AWS Lambda functions for identity mapping and consent handling.
>
> AgentCore identity, with OAuth 2.0 credential providers and a per-user token vault.
>
> AgentCore policy, which evaluates Cedar policies for each tool call outside agent code.
>
> Built-in Amazon CloudWatch metrics for every AgentCore gateway, target, and tool.
>
> Solution overview
>
> The WEX MCP AgentCore gateway is a shared service: teams across WEX connect their MCP clients and agents to it, and the solution team operates gateways, identity configuration, and targets as code. The following diagram shows the architecture.
>
> Figure 1: WEX MCP Gateway architecture on Amazon Bedrock AgentCore
>
> Get a token – People sign in to Okta with OpenID Connect (OIDC) and Proof Key for Code Exchange (PKCE). Agents use their own Okta identity, or OAuth 2.0 token exchange to act on behalf of a user.
>
> Send the request – The MCP client calls a service-specific hostname through Amazon CloudFront protected by AWS WAF.
>
> Route – One CloudFront distribution per environment routes each hostname to that service’s gateway. Lambda@Edge serves OAuth metadata so clients discover Okta automatically.
>
> Validate and authorize – The gateway validates the token, runs optional interceptors, and evaluates Cedar policies.
>
> Get the credential – AgentCore identity returns a credential scoped to the caller.
>
> Invoke the target – Targets include FastMCP servers on AgentCore runtime, vendor-hosted MCP servers, OpenAPI targets, and private services through Amazon VPC Lattice.
>
> Call the system – The target calls Jira, GitHub, Google Workspace, or an internal service with that credential.
>
> Observe – Metrics flow to CloudWatch and on to Grafana Cloud for dashboards and alarms.
>
> Key design decisions
>
> One gateway per service domain – Dedicated gateways for Atlassian, GitHub, Google Workspace, Splunk, and others isolate failures and policy changes, keep tool lists focused, and let each domain deploy independently. One CloudFront distribution and one Okta audience per environment keep client setup to one URL per service and one sign-in.
>
> Separate inbound identity from downstream credentials – A token the gateway accepts is not a credential that Jira or GitHub accepts. Okta proves who is calling. AgentCore identity supplies the downstream credential. That separation lets one pattern serve developers, web applications, and agents.
>
> Match the credential model to the system – Where actions must be attributed to a person, such as in Atlassian, GitHub, Google Workspace, Workday, Snowflake, and Splunk, each user consents once and calls run with that user’s permissions. Read-only solution services such as observability and directory lookups use a scoped, solution-managed credential in AWS Secrets Manager, and the caller’s Okta identity is still validated and recorded.
>
> Everything as code – Gateways, credential providers, targets, interceptors, and Cedar policies are Terraform modules in one repository. Policies live next to the targets they govern, so a new tool and its policy ship in the same pull request.
>
> Walkthrough: A single governed tool call
>
> The following diagram traces one tool call from sign-in to the downstream system.
>
> Figure 2: A single governed tool call through AgentCore gateway and AgentCore identity
>
> Authenticate – A person signs in with OIDC and PKCE. An agent acting for that person exchanges the user’s token for one scoped to the MCP audience, and an agent acting as itself uses its own Okta identity. Each receives a short-lived JWT.
>
> Call the tool – The MCP client sends a tools/call request with the JWT.
>
> Route – CloudFront forwards the request to the AgentCore gateway for that service domain.
>
> Validate – The gateway checks the JWT’s signature, issuer, audience, and client before any tool logic runs.
>
> Transform (optional) – A REQUEST interceptor maps verified claims, such as the Okta subject, to trusted headers and drops identity headers supplied by the client.
>
> Authorize – The gateway evaluates Cedar policies over the principal, tool, and inputs. WEX runs them in log-only mode today and is enabling enforcement one service domain at a time.
>
> Get the credential – On first use, AgentCore identity returns a consent URL that a RESPONSE interceptor surfaces to the client. After one consent, the token is stored in the vault and refreshed automatically.
>
> Invoke – The gateway calls the target with the downstream credential.
>
> Execute and record – The enterprise system sees the user, or the agent, as the actor, and the call is recorded in CloudWatch.
>
> An action in Jira or GitHub appears under the name of the person who triggered it, with no shared bot account and no personal access tokens on laptops.
>
> Adding a new service
>
> Because identity, routing, and observability are shared, onboarding a system is mostly configuration: create an AgentCore identity credential provider, deploy a gateway from the shared Terraform module, register its targets, and add the hostname route and a smoke test. WEX also packaged this checklist as a skill for coding agents, so engineers can scaffold a consistent gateway from a prompt.
>
> For example, onboarding the WEX Copilot Engagement Dashboard took a credential provider for per-user Okta consent, a target pointing at the dashboard’s existing MCP server over VPC Lattice, and a route. The dashboard team wrote no authentication code.
>
> Results
>
> Broad adoption – Nearly 6,500 team members, plus agents built by teams across WEX, use the gateway, both on behalf of users and as themselves.
>
> Growing usage – Production AgentCore gateways have run since May 2026. In the 90 days ending December 1, 2026, production gateways handled about 14.2 million MCP requests, including about 994,000 tool calls. About 691,000 of those came in the last 30 days.
>
> Reliability – AgentCore gateway recorded no system errors in that period. Client-side errors, such as expired tokens or invalid input, were about 2.6 percent of requests.
>
> Breadth – More than 20 production gateways cover Atlassian, GitHub, Google Workspace, Splunk, Grafana, Workday, Snowflake, LaunchDarkly, and internal WEX services. The most-used tools, directory lookup, Google Chat, Jira search, and Gmail, show that the gateway serves everyday work, not only developer tooling.
>
> Attributable by design – Actions in user-delegated systems are attributed to a named person running with their own permissions, with one consent per user per provider.
>
> Faster onboarding – What used to be a custom integration for each team is now a templated deployment. Once the system owner signs off on access and scopes, a new service goes live in production in a couple of hours.
>
> Lessons learned
>
> Keep inbound identity and downstream credentials separate – Never assume that a token the gateway accepts is valid downstream. That rule lets WEX add agent identities without changing how downstream credentials work.
>
> Split gateways by service domain early – Independent failures, policies, and tool lists outweighed the cost of running more gateways, especially with one hostname pattern and one Okta audience.
>
> Roll out policy in log-only mode first – Log-only Cedar policies showed what enforcement would block before they blocked anything. WEX enables enforcement per domain after defining the Okta custom scopes that policies rely on.
>
> Make consent a one-time step – First-run OAuth prompts inside a chat or IDE are easy to miss. Completing consent once, ahead of time, lets every client that shares the user’s Okta identity skip the prompt.
>
> A pull request is the last mile, not the whole job – Choosing the access path, scopes, tools, and policy, and agreeing on who maintains the service, takes work with the system owner. Standardizing those decisions per pattern is what will make self-service possible.
>
> What’s next: The WEX AI Directory
>
> The gateway answers how a caller reaches a system. The next question is which agents, tools, skills, and MCP servers exist at WEX, who owns them, and who can find them. WEX is building the WEX AI Directory, a governed control plane that works as a registry of registries.
>
> Rather than replacing the places where resources are registered, the Directory ingests records from them. When a resource is published to AWS Agent Registry, an Amazon EventBridge event triggers an ingest function that posts it to the Directory API. The Directory keeps a canonical record with the source of each fact, applies a qualification review, and makes the resource discoverable to the people and agents allowed to see it. Local approval makes a resource valid where it was built. Directory qualification makes it discoverable across the enterprise.
>
> WEX also plans to enable Cedar enforcement across service domains, expand agent identity patterns, and offer self-service onboarding for standardized integration patterns.
>
> Conclusion
>
> By putting one shared, identity-aware MCP layer in front of its enterprise systems, WEX gave people and agents governed access to the tools they need, without each team rebuilding authentication, credential handling, and observability. Amazon Bedrock AgentCore gateway and Amazon Bedrock AgentCore identity provide the managed building blocks. WEX adds one gateway per service domain, Okta as the single inbound trust anchor, per-user credentials wherever actions must be attributed, and everything as code.
>
> To get started, see the Amazon Bedrock AgentCore product page, the Amazon Bedrock AgentCore Developer Guide, and the Amazon Bedrock AgentCore samples on GitHub.
>
> About the authors
>
> Dan DeLauro
>
> Dan is a Principal Solutions Architect at WEX, where he leads the enterprise agentic AI solution, including the WEX MCP Gateway and the WEX AI Directory. He focuses on giving people and AI agents secure, identity-aware access to enterprise systems, and on turning one-off integrations into shared solution services.
>
> Vladi Salomon
>
> Vladi is a Principal Delivery Consultant at AWS Professional Services, where he helps enterprise customers design and implement generative AI solutions on AWS. He works with customers of all sizes and industries on end-to-end solutions, with a recent focus on using generative AI to solve complex business problems.
>
> Ram Konchada
>
> Ram is an Analytics Specialist at AWS who partners with insurance and financial services executives to turn data into AI results, with lower solution costs, less lock-in and agents that reach production on data the business trusts.

## 来源说明

当前保存的是 RSS 或来源节选，不代表原文全文。请以原始来源为准。

> 「要点解读」由 AI Stack 依据上方已保存内容整理，不代表来源的完整表述；标注「推测：」的判断来自编辑，不是来源陈述。
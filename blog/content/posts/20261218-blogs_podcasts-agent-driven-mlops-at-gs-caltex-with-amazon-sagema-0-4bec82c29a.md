---
title: "Agent-driven MLOps at GS Caltex with Amazon SageMaker AI, part 2"
date: 2026-12-18T03:45:32+08:00
draft: false
entry_kind: "auto"
tags: ["大语言模型", "AI Agent", "生成式 AI", "机器学习", "自然语言处理", "Prompt 工程", "Advanced (300)", "Amazon SageMaker AI"]
categories: []
source: "blogs_podcasts"
content_mode: "source_brief"
publication_tier: "C"
source_capture_mode: "excerpt"
source_snapshot_sha256: "sha256:89513891df4b038dfa43c386ead06a446718623fb1f5c9aa0e80e51220f188b8"
source_payload_sha256: "sha256:722dbf500b6981134c1c21149e6609f8b6b335f980b215b7ee8372d66bdcda4b"
observation_id: obs_4bec82c29a7bd808b9d772c54b8b69e98bdf29c51a3c3d9f74a4d031fba98070
event_id: evt_761e84ab292ae506789976ff278a2471c651edcc04a0b169f6469c5b5687fd1d
revision_id: rev_064527a4073f9d23f0b6f5fec339abbb3f3c59277a35711f88a4ad4637241ec0
source_published_at: 2026-12-17T18:31:34Z
first_seen_at: 2026-12-17T19:44:32.837037Z
timestamp_confidence: feed
lineage_relation: original
extractor_version: "source-contract-v1"
discovery_method: "rss_excerpt"
source_completeness: "partial"
source_is_truncated: true
source_truncation_reason: "crawler_feed_content_limit"
source_support: 1.0
source_title_chars_original: 64
description: "当前保存的是 RSS 或来源节选，不代表原文全文。请以原始来源为准。"
external_url: https://aws.amazon.com/blogs/machine-learning/agent-driven-mlops-at-gs-caltex-with-amazon-sagemaker-ai-part-2
parent_observation_id: null
last_seen_at: 2026-12-17T19:44:32.837037Z
---

## 基本信息

- **来源**: blogs_podcasts
- **原始来源**: [https://aws.amazon.com/blogs/machine-learning/agent-driven-mlops-at-gs-caltex-with-amazon-sagemaker-ai-part-2](https://aws.amazon.com/blogs/machine-learning/agent-driven-mlops-at-gs-caltex-with-amazon-sagemaker-ai-part-2)
- **发布域名**: aws.amazon.com

## 来源摘要/节选

> GS Caltex, a Korean energy and petrochemical company, runs machine learning (ML) models on Amazon SageMaker AI that predict product quality and yield across its refining and petrochemical processes. Process engineers build some of them in Amazon SageMaker Canvas, and data scientists write others in code. Their predictions feed real operating decisions at the plant, and new models keep arriving.
>
> That growth came with a catch: every new model brought its own share of operational work. GS Neotek, an AI and cloud solutions company, worked with GS Caltex to break that pattern. Repeated code work and deployment now run through a standard template and a single Jenkins pipeline. Judgment calls that differ from project to project go to a GitLab issue board and an agent built on Claude Code that calls Anthropic Claude models on Amazon Bedrock. Decisions that are hard to undo, such as production deployments, still need a human sign-off. When the agent looks up internal AWS resources, it goes through Model Context Protocol (MCP) servers hosted in Amazon Bedrock AgentCore runtime, a capability of Amazon Bedrock AgentCore, and those servers offer only read tools.
>
> As a result, GS Caltex and GS Neotek measured from git history that onboarding a new model to the pipeline with the template dropped from a week of work to a median of 4.3 hours across 11 projects. On the team’s issue board, issues that the agent filed took a median of about 7 minutes to resolve.
>
> Our previous post, Production MLOps at GS Caltex with Amazon SageMaker Canvas, part 1, showed how models that process engineers built in SageMaker Canvas reach production through Amazon SageMaker Pipelines. In this post, we show how GS Caltex moved its existing models onto the same pipeline, and how the team designed one agent to look after many ML projects at once.
>
> In particular, we cover how much the team trusts the agent to do, where it stops, and how tool configuration and permission settings enforce that boundary instead of prompt wording. We also share how the team measured the agent’s impact from git history.
>
> The challenge
>
> Models could be built two ways, in SageMaker Canvas or in code, but running all of them was the machine learning operations (MLOps) engineers’ job. As the project count grew, so did the list of things they had to watch. The following diagram shows the continuous integration and continuous delivery (CI/CD) setup before the migration.
>
> Figure 1: CI/CD before the migration. Code was spread across three repositories, and engineers synced it to the deployment repository by hand (red line). Training and serving were handled separately by two AWS CodePipeline pipelines deployed with AWS Cloud Development Kit (AWS CDK)
>
> Three areas needed hands-on work again and again.
>
> Manual sync – Engineers moved code from GitLab to AWS CodeCommit and then on to the deployment repository. With three repositories in play, every new model added more points to keep in sync.
>
> Manual refactoring – Turning a data scientist’s notebook code into deployable form fell to an MLOps engineer every time. Each new model meant the same job again.
>
> Project-by-project troubleshooting – Build failures, training errors, and deployment problems were checked and diagnosed separately in each model repository. How a problem got fixed lived only in someone’s memory.
>
> All three bottlenecks had the same root: the work that needed attention was spread across as many places as there were projects. That made the goal clear. Keep the existing model deployment on AWS as it was, and cut the number of things the MLOps team had to look after.
>
> Solution overview
>
> The team pulled that scattered work into three places. The template and Jenkins handle repeated code and deployment, the issue board and the agent handle judgment calls that vary by project, and the MLOps engineer owns decisions that are hard to undo. The following diagram shows the overall architecture.
>
> Figure 2: Overall architecture. Work from N model repositories converges on three places: template plus Jenkins, issue board plus agent, and people. Jenkins handles pipeline triggers and deployment automation (CI/CD orchestration), and Amazon SageMaker AI handles training and inference
>
> A standard template and a single Jenkins pipeline
>
> Every model follows one standard template. A push to GitLab starts a single Jenkins pipeline that carries the work from training through production deployment. Inside that pipeline, a person approves exactly once, right before production.
>
> The team now manages one template plus whatever deviates from it, instead of separate code and pipelines for N models.
>
> An agent and an issue board
>
> Some work can’t be templated away. Model-specific build failures, code that drifts from the template, and training errors all need judgment. That work lands on a single GitLab group issue board, and the Claude Code agent works from the board across the model repositories. When the same fix turns up in several projects, a person reviews it and promotes it into the template or a skill (a work procedure the agent follows).
>
> People still make the important calls
>
> The first design question was where automation should stop. The test was one question: is the decision hard to reverse, or does it affect how the plant runs? Three kinds of work met that bar, and people handle them directly.
>
> Infrastructure provisioning – A person creates Amazon Elastic Container Registry (Amazon ECR), AWS Lambda, Amazon EventBridge Scheduler, and Amazon API Gateway resources in advance by running scripts in AWS CloudShell. Jenkins only updates resources that already exist, so the pipeline can’t create or delete them.
>
> Production deployment approval – Merges to the main branch go through a GitLab merge request. Before the worker that serves live traffic goes out, an engineer signs off at a Deploy Approval step in Jenkins, because predictions feed straight into plant operations.
>
> Creating, changing, or deleting AWS resources – People do all write operations on the AWS Management Console or the AWS Command Line Interface (AWS CLI). None of the MCP servers the agent uses expose write tools, and hooks plus human confirmation add a second check on shell commands. The section “Drawing permission boundaries with Amazon Bedrock AgentCore runtime” explains how this boundary holds.
>
> Walkthrough
>
> This section walks through the solution in four parts: the standard template and pipeline, the shared issue board, the agent configuration, and the permission boundaries around the agent.
>
> The standard template and pipeline
>
> Every model starts from the same template. Training (Amazon SageMaker Pipelines) and inference (AWS Lambda) share one preprocessing module, so preprocessing can’t drift between the two. Training runs on Amazon SageMaker Pipelines. A model that passes preprocessing, training, evaluation, and a condition check is registered in Amazon SageMaker Model Registry. Experiments are tracked in an MLflow App, the serverless MLflow capability in Amazon SageMaker AI.
>
> Each training run logs the git commit, the dataset digest (a content-based hash), and the data range to MLflow. When the pipeline finishes, the model version registered in SageMaker Model Registry is attached to the run as a tag. Starting from a model version, you can find the code and data it was trained on. Going the other way, you can find every model version trained on a given piece of code or data.
>
> CI/CD is a single 14-stage Jenkins pipeline running on Amazon Elastic Kubernetes Service (Amazon EKS). A push to GitLab triggers it through a webhook, and the work runs in one pass from training through endpoint updates and worker deployment. Nobody has to sync repositories by hand anymore. Scheduled retraining is started by a Jenkins timer on the same pipeline, so it goes through the same evaluation conditions. The following diagram shows the pipeline after the migration.
>
> Figure 3: CI/CD after the migration. A single push flows through training (Train), validation serving (Serve Train), and production deployment (Serve Deploy). Training Approval only sends a notification, and a person approves only at Deploy Approval, right before production
>
> Deployed models are served by AWS Lambda workers that call Amazon SageMaker Serverless Inference endpoints. In Part 1, the SageMaker Canvas models launched an Amazon SageMaker Batch Transform job for every run. The models in this migration had different needs. They needed scheduled predictions every 1–10 minutes and real-time predictions that answer each request as it arrives, so the team split the workers into two kinds, batch and real-time. The following diagram shows how the two workers serve predictions.
>
> Figure 4: Serving after the migration. The batch worker handles scheduled and bulk runs, and the real-time worker handles real-time predictions. The batch worker reads data from the internal process data system, loads it into Amazon Aurora MySQL-Compatible Edition tables, and sends predictions to the process operations system through Apache Kafka
>
> One board, many projects
>
> The team didn’t attach an agent to each project. One board became the shared state between people and the agent, and a single agent follows that board across all the model repositories. The issue board serves as the agent’s task list and progress log, in effect its control plane. The following diagram shows how an issue moves across the board and how fix labels decide who finishes the work.
>
> Figure 5: Issue states and fix labels. A single label decides where the agent stops
>
> A group board, and an agent that files its own issues
>
> The board lives at the GitLab group level, which ties the model repositories together. Different repositories, one screen. The agent does more than pick up tasks. It files the errors it finds along the way as issues from a group bot account, and leaves a summary comment once they are resolved. The following screenshot shows the group board.
>
> Figure 6: GitLab group issue board. Issues from several model repositories land on one board, and each card carries comp:, type:, and fix: labels. Every issue here was filed by the agent (source:agent). Project names are masked
>
> Every issue the agent files follows the same structure, as the following example shows.
>
> Figure 7: An issue filed by the agent. The body follows a fixed issue template, and a resolution summary is added at the end. Project names are masked
>
> A label state machine
>
> Board columns move through four stages: Open, state:in-progress, state:in-review, and Closed. Separately from that state, labels record which area a problem belongs to, who filed it, what type it is, and how it was fixed.
>
> Label axis
>
> Values
>
> What the agent decides
>
> comp:
>
> jenkins, training, endpoint, provisioning, serving, db
>
> Which area’s skills and docs to consult
>
> source:
>
> agent
>
> Whether the agent filed the issue
>
> type:
>
> error, feedback
>
> Error or human feedback
>
> fix:
>
> skill, template, model-decision, no-fix
>
> How it gets fixed, and whether the model owner needs to decide
>
> The label that matters most is fix:model-decision. Changes to model code can affect performance, so the agent doesn’t finish them on its own and hands them to the model owner. Where the agent stops is visible right on the board.
>
> promote-candidate: Closing the loop
>
> When the same fix shows up across projects, the issue gets a promote-candidate label. After a person reviews and approves it, the fix goes into the template or a skill. A problem solved once on the board becomes part of the template, and the next project starts with less to manage.
>
> Agent configuration: CLAUDE.md, invariants, skills, and hooks
>
> The agent is a Claude Code session that an engineer opens in an Amazon SageMaker Studio space. Claude Code calls Anthropic Claude models on Amazon Bedrock, so model calls are governed by the same AWS Identity and Access Management (IAM) permissions as every other AWS resource. For model availability by AWS Region, refer to Supported models by AWS Region in Amazon Bedrock. Claude Code acts as a harness. It decides what context the model sees, binds the tools it can use, and enforces limits through permissions and hooks. Instead of polishing prompt wording, the team split the knowledge on top of this harness into four layers, each with a different level of enforcement. The following diagram shows how the four layers fit around the agent.
>
> Figure 8: One agent moves across the board, model repositories, and AWS by following four layers on the Claude Code harness (map, invariants, skills, hooks). Lookups of internal AWS resources go through read-only tools on MCP servers in Amazon Bedrock AgentCore runtime
>
> Layer
>
> Role
>
> Enforcement
>
> Our setup
>
> CLAUDE.md (map)
>
> Points to where things are. Details are delegated to docs and skills
>
> Low (reference)
>
> Table of references per task, branch and environment rules
>
> Invariants
>
> Rules that no task may break
>
> High (the agent alerts a person first if one would be violated)
>
> 4: keep model performance, require approval for production deployment, no AWS writes, keep every model pipeline on the template
>
> Skills
>
> Procedures for repeated work
>
> Medium (loaded on demand)
>
> 8: new project intake, issue filing and handling, template comparison, code review, pre-commit verification, deployment, performance-gated cutover, resource lookup
>
> Hooks
>
> Checks that run regardless of what the agent decides
>
> Highest (enforced by the harness)
>
> Secret protection, production change confirmation, git verification gate, Jenkinsfile lint, session summary
>
> Two design decisions are worth calling out.
>
> One agent
>
> There is no separate agent per project or per task. Whichever engineer opens a session, it runs on the same set of CLAUDE.md, skills, and hooks, and pulls in skills and MCP tools as it needs them. When rules change, the team updates that one set. Coordination across projects happens on the issue board, so no orchestrator agent is needed.
>
> Flexible checks that can’t be skipped
>
> Before anything reaches git, the agent runs verification inside the /git skill and returns BLOCK or PASS. These rules change often, and hard-coding them in scripts would quickly leave them out of date. The pre-git-verify hook catches any commit or push that skipped verification and asks a person to confirm. The agent makes the call, and the harness makes sure the check happens.
>
> Drawing permission boundaries with Amazon Bedrock AgentCore runtime
>
> The rule that people do all AWS writes is enforced through MCP configuration and IAM, not requested in a prompt. The agent uses three MCP servers. Two of them, ml-dev and dl-dev, query internal resources and run in Amazon Bedrock AgentCore runtime. Amazon Bedrock AgentCore is a platform to build, connect, and optimize agents at scale, with any framework or model. The team runs these two servers in AgentCore runtime so the agent can reach internal resources only through tools the team implemented. The caller’s IAM policy decides who can invoke them. In practice, a request that reaches AWS through them has to pass two gates: who is calling (invoke permission) and what is being called (tools).
>
> The third is the AWS MCP Server (aws-mcp), which AWS manages. The team connects to it through MCP Proxy for AWS (mcp-proxy-for-aws) with the --read-only option. That option hides any tool not marked as read-only, which keeps tools that run AWS APIs out of the agent’s sight. The agent uses aws-mcp only to look up AWS documentation and Region information, and queries internal resources through ml-dev and dl-dev.
>
> Server
>
> What it queries
>
> Where it runs
>
> Tool behavior
>
> aws-mcp
>
> AWS documentation, Region information
>
> AWS MCP Server (AWS managed)
>
> Documentation search and lookup. API execution tools hidden by the proxy’s read-only setting
>
> ml-dev
>
> SageMaker, Lambda, ECR, API Gateway, Scheduler, IAM
>
> AgentCore runtime
>
> Read-only: pipeline runs and failures, training jobs, Lambda errors, IAM roles
>
> dl-dev
>
> Data lake (Amazon Aurora MySQL)
>
> AgentCore runtime
>
> Table lists, data ranges and latest timestamps, query plans. Returns counts and timestamps, not value columns
>
> The following diagram shows the path the agent takes to AWS and the path people take.
>
> Figure 9: Agent path and human path. The agent calls read-only tools in AgentCore runtime with requests signed by AWS Signature Version 4 (SigV4) (③). On the aws-mcp path (②), the read-only setting in mcp-proxy-for-aws keeps API execution tools hidden from the agent. People handle create, update, and delete operations on the console or CLI (④)
>
> The agent has no credentials of its own. The mcp-proxy-for-aws client runs in the engineer’s SageMaker Studio space and adds a SigV4 signature to each request using that space’s credentials. So the caller’s IAM policy decides who can invoke the runtime. The MCP servers inside the runtime, on the other hand, query AWS resources with a single execution role (IAM role). In short, invoke permission is per caller, and query permission sits with one execution role.
>
> Even with a single execution role, the agent has no write operation to call on this path, because the servers implement only read tools. The ml-dev server only reads ML infrastructure. The dl-dev server protects an operational database that several teams share, so it doesn’t read the value columns that hold actual data and returns only counts and timestamps. The data_coverage tool, for example, reports only row counts and timestamps per tag, and checking actual values is left to an engineer who is allowed to see them. The tools themselves draw the boundary. The following screenshot shows one data_coverage call and its result.
>
> Figure 10: The agent calling a dl-dev tool. Only row counts, timestamps, and missing tags come back, along with a note that value columns were not read
>
> The following table summarizes these mechanisms by layer.
>
> Layer
>
> Mechanism
>
> What it guards against
>
> 1. Tool boundary
>
> MCP servers in AgentCore runtime implement only read tools (dl-dev doesn’t read value columns), and aws-mcp hides API execution tools through the proxy’s read-only setting
>
> Any write through the agent’s MCP tools
>
> 2. Invoke permission (IAM)
>
> Only SigV4-signed requests can invoke the runtime, and the caller’s IAM policy decides whether they are allowed
>
> Access to resources outside granted permissions, gaps in auditing
>
> 3. Hooks
>
> The prd-deploy-confirm hook detects commands that target production and requires human confirmation
>
> Automatic progress through the shell
>
> 4. Account separation
>
> The DEV and PRD Jenkins controllers each hold only their own account’s ID, and account numbers never appear in code or docs
>
> Reaching the other account if branch detection goes wrong
>
> Each layer covers a different risk, so no single layer carries the whole boundary. Layers 1 and 2 work at the infrastructure level, independent of anything the agent decides.
>
> Together with the Deploy Approval step in Jenkins, these layers form the production safety layer for the agent. The tools limit what the agent can do, IAM limits who can call those tools, hooks stop production changes that a person hasn’t confirmed, and a person approves production deployments.
>
> Results
>
> The first question people ask about an agent is how to measure its impact. The team picked one yardstick, the time it takes to move a new model onto the template, and that time went from days to hours.
>
> To get numbers instead of impressions, the team measured from git history. Each migration began with a work start commit, and net working time was summed by day from that commit, excluding nights. Inside that window the agent wrote and committed the code while people only approved and made decisions, and the team cross-checked the window against the agent’s session logs. The measured time is effectively the time the agent spent working on each project.
>
> Bottleneck
>
> Metric
>
> Source
>
> Before
>
> After
>
> Manual refactoring
>
> Net working time to onboard one new model
>
> git history (from the work start commit, summed by day, excluding nights)
>
> 1 week
>
> Median 4.3 hours (1.1–9.8 hours, 11 projects)
>
> Project-by-project troubleshooting
>
> Time to resolve one issue
>
> Issue board (creation to Closed)
>
> About 1 week (estimated)
>
> Median about 7 minutes, mean 1.5 hours
>
> The 11 migrated projects took 1.1–9.8 hours each, with a median of 4.3 hours. Work that used to take a week stayed under 10 hours even on the slowest project. Across the seven closed issues, the median resolution time was about 7 minutes, whereas the mean was 1.5 hours. What pushed the mean up were issues where the model owner had to confirm a logic or data change, and issues in projects whose Jenkins builds take a long time.
>
> Conclusion
>
> GS Caltex and GS Neotek gathered each project’s operational work into three places: a standard template and Jenkins pipeline, an issue board and agent, and human approval gates. As a result, one agent now helps run many model projects.
>
> Three lessons came out of this work. First, decide where people stop before you expand what gets automated. Second, use the issue board as the agent’s memory. Third, let the agent judge rules that change often, and use hooks only to make sure checks aren’t skipped.
>
> Some challenges remain. When a data scientist’s original code moves onto the template, model performance has to stay the same, so any change to preprocessing or prediction logic still needs a conversation with the model owner. The team deliberately left AWS resource provisioning and production deployment approval to people, so it can’t remove the wait at those steps. And the measurements cover 11 projects and seven closed issues, still a small sample.
>
> Next, the team plans to build up a record of fixes promoted from the board into templates and skills, and use it to measure how much the template actually reduces the work.
>
> One idea runs through both Part 1 and Part 2. The people who know the plant best build the models, and the pipeline and the agent take on the work of running them. A standard template, a single control plane, and guardrails can work for any organization that runs many similar projects, ML or not.
>
> Starting small is enough: apply a standard template and pipeline to one model. To define and run pipelines, see the Amazon SageMaker Pipelines developer guide. To host MCP servers, see Deploy MCP servers in Amazon Bedrock AgentCore runtime. Check that AgentCore runtime is available in your AWS Region before you start. For other examples of Claude-based agents on AWS, see From Claude Code to Company-Wide AI: How LEGIC Built on Amazon Bedrock and Democratizing business intelligence: BGL’s journey with Claude Agent SDK and Amazon Bedrock AgentCore.
>
> GS Caltex, GS Neotek, and AWS are continuing this journey together, where expertise from the plant floor meets operational automation.
>
> About the authors
>
> Sangmin Song
>
> Sangmin is an AI Research Engineer at GS Neotek who designs and builds AI solutions, from AI agents to MLOps and LLMOps pipelines. Backed by ongoing research in NLP and LLMs, he turns advanced AI into production services that deliver business outcomes.
>
> Dongyeop Ryu
>
> Dongyeop is an AI Research Engineer at GS Neotek who builds production MLOps platforms and generative AI. He designs end-to-end pipelines that take models from training on Amazon SageMaker to production serving, with automated deployment, quality gates, and monitoring. He also develops generative AI and agentic AI services that put LLMs to work on real business workflows.
>
> Kyoungsu Kim, Ph.D.
>
> Kyoungsu is a Data Scientist at GS Caltex’s DAX Lab, where he develops and operationalizes machine learning models and enterprise AI agents. His work spans data analysis, model optimization, MLOps, and the integration of AI workflows with enterprise systems and data pipelines. He partners with business teams to identify high-impact use cases and turn them into reliable AI services that improve operational efficiency and support data-driven decision-making.
>
> WonGu Rho
>
> WonGu is a Data Scientist at GS Caltex’s DAX Lab. He specializes in data analysis, machine learning model development and operations, model performance optimization, and MLOps. In addition, he drives operational efficiency and data-informed decision-making for business teams by designing and integrating enterprise AI agents, workflows, and data pipelines.
>
> Hyunsoo Kim, Ph.D.
>
> Hyunsoo is a Senior APJ GTM Specialist Solutions Architect for generative AI at Amazon Web Services. Based in

## 来源说明

当前保存的是 RSS 或来源节选，不代表原文全文。请以原始来源为准。

> 本页只呈现已保存的来源证据，不包含基于缺失正文的扩展推断。
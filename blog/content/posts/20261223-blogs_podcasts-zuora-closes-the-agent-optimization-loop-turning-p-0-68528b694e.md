---
title: "Zuora closes the agent optimization loop: Turning production traces for agentic RL with Amazon Bedrock AgentCore and Amazon SageMaker AI"
date: 2026-12-23T08:29:55+08:00
draft: false
entry_kind: "auto"
tags: ["大语言模型", "AI Agent", "生成式 AI", "机器学习", "Prompt 工程", "Amazon Bedrock AgentCore", "Amazon SageMaker AI", "Customer Solutions"]
categories: []
source: "blogs_podcasts"
content_mode: "source_brief"
publication_tier: "C"
source_capture_mode: "excerpt"
source_snapshot_sha256: "sha256:e1d530adc82304a277eac0c282e696124a62ab888dac2a506715ca087f9bf2d7"
source_payload_sha256: "sha256:599045019ddd64078b71558fb1d4ec9c4920b4fef74252f2178e33632b4a7571"
observation_id: obs_68528b694e405a53ce2f98b40bf51ce1afb6f133c48a7308c8082342a822b83b
event_id: evt_83d115951722497b6e13c074006d9840352ca54c8bfe37c8d8ef6896f7de83c2
revision_id: rev_d5ef40f42c3600f681b76b28a03c7a608badbc1f82c163f7f3fe6c68e4f89222
source_published_at: 2026-12-22T23:26:22Z
first_seen_at: 2026-12-23T00:28:19.256340Z
timestamp_confidence: feed
lineage_relation: original
extractor_version: "source-contract-v1"
discovery_method: "rss_excerpt"
source_completeness: "partial"
source_is_truncated: false
source_support: 1.0
source_title_chars_original: 136
description: "当前保存的是 RSS 或来源节选，不代表原文全文。请以原始来源为准。"
external_url: https://aws.amazon.com/blogs/machine-learning/zuora-closes-the-agent-optimization-loop-turning-production-traces-for-agentic-rl-with-amazon-bedrock-agentcore-and-amazon-sagemaker-ai
parent_observation_id: null
last_seen_at: 2026-12-23T00:28:19.256340Z
---

## 基本信息

- **来源**: blogs_podcasts
- **原始来源**: [https://aws.amazon.com/blogs/machine-learning/zuora-closes-the-agent-optimization-loop-turning-production-traces-for-agentic-rl-with-amazon-bedrock-agentcore-and-amazon-sagemaker-ai](https://aws.amazon.com/blogs/machine-learning/zuora-closes-the-agent-optimization-loop-turning-production-traces-for-agentic-rl-with-amazon-bedrock-agentcore-and-amazon-sagemaker-ai)
- **发布域名**: aws.amazon.com

## 来源摘要/节选

> Zuora’s on-call engineers rely on an AI agent to help triage telemetry anomalies across thousands of customer tenants, so the agent’s incident recall matters most. Zuora powered this agent with Claude Sonnet 4.5 in production. Zuora wanted to run the same agent on Qwen3.6-27B, an open-weight model, to fit its requirements for model customization. Getting there required improving the model for a multi-turn, tool-using agent without human-labeled data, against a live telemetry database that changed every minute.
>
> In this post, we show the three steps that Zuora took, starting with a replayable mock environment built from production traces. Next, we used Amazon Bedrock AgentCore, a platform to build, connect, and optimize agents at scale with any framework or model. With AgentCore optimization recommendations (a capability of Amazon Bedrock AgentCore), we improved the agent’s system prompt from traces in AgentCore observability, without any training. Finally, we fine-tuned the Qwen3.6-27B model with multi-turn reinforcement learning (RL) in Amazon SageMaker AI, a service to build, train, and deploy machine learning models. In Zuora’s testing, these steps raised P2 incident recall from 55.6% to 95.7% in offline evaluation and from 45.3% to 93.3% in online production evaluation. Zuora’s data stayed within its AWS data boundary, and we didn’t share it with the model provider or use it to train foundation models.
>
> Zuora’s CRE agent and the challenge of improving it
>
> Zuora runs Ananta, an internal multi-agent platform built by its Cloud and Customer Reliability Engineering team. Engineers interact with Ananta in Slack, and it routes requests to specialized sub-agents. One of the most critical components is the Customer Reliability Engineering (CRE) agent. When the monitoring stack detects an anomaly for a tenant’s service metric (volume, errors, p95 latency, and so on), the CRE agent investigates it. The agent finds the relevant dashboards and query templates, computes analysis windows, and runs SQL queries against Zuora’s telemetry database. It then returns a structured verdict: P2, P3, P4, or no incident.
>
> A complete agent session has about 6–9 turns and 20–30 tool calls, and the agent handles 80–100 alerts per day. The agent has read-only access to telemetry and returns one of four fixed verdicts. On-call engineers review the incidents that it raises and decide what action to take. See the complete workflow of the CRE agent in the following figure.
>
> Figure 1: Workflow of Zuora’s CRE agent on AgentCore runtime
>
> Zuora’s top priority is to avoid missing real P2 incidents, whether the agent labels them P2, P3, or P4. Zuora has no human labels at scale, so we treat the production agent’s verdicts as the reference. To test the Qwen3.6-27B model safely, Zuora deployed a shadow agent on AgentCore runtime that received each production request alongside the production agent. Both agents sent their traces to AgentCore observability, but the shadow agent’s verdicts didn’t reach on-call engineers. We measure P2 recall rate: the fraction of the Sonnet 4.5 production agent’s P2 incidents that the shadow agent flags as P2, P3, or P4. With the base Qwen3.6-27B model, the shadow agent’s P2 recall rate was only 45.3%, and raising it required solving three challenges:
>
> No replayable environment. The agent runs SQL queries against Zuora’s telemetry database, which changes every minute. Offline RL training and evaluation need a static mock environment and database.
>
> Slow manual harness tuning. The harness of the agent is complex and hard to tune by hand. For instance, the agent’s system prompt includes a long instruction playbook. Finding the instruction that causes the model to miss a P2 incident means manually reading agent traces, rewriting the prompt, and evaluating again.
>
> No RL training pipeline. RL training needs a task dataset, a reward function, and GPU infrastructure for both model inference and weight updates. All of these must be in place before running RL training.
>
> Solution overview
>
> The solution has three steps, and each step addresses one of the challenges. All three steps start from the production traces already in AgentCore observability. The following diagram shows the architecture.
>
> Figure 2: Solution architecture feeding production traces into the mock environment, prompt optimization, and multi-turn RL training
>
> Step 1: Build a replayable mock environment from production traces
>
> For each production session, we built a snapshot of the CRE agent’s environment and database, so that we could replay any past session offline. The lookup tools, such as tenant details, dashboards, and query-template memories, return the results that the production traces recorded. For the telemetry database, we reconstructed a frozen snapshot of the tenant’s data that matches the SQL query results in the production traces. A real SQL engine runs on this snapshot, so new but valid SQL queries also return valid results. The mock environment exposes the same tool interface as the production environment. When we replayed about 6,000 production sessions with Sonnet 4.5, the mock environment preserved about 85% of the production agent’s P2 incident patterns.
>
> Step 2: Optimize the system prompt with AgentCore optimization recommendations
>
> AgentCore optimization recommendations replace manual harness tuning with an automated, evaluator-driven loop. You point the service at your agent’s traces, either directly from AgentCore observability or as uploaded session spans. You also provide your current system prompt and one target evaluator. The service analyzes the traces, finds the failure patterns that lower the evaluator’s score, and returns a revised system prompt that explains each change. The same workflow can also recommend improved tool descriptions.
>
> You can use a built-in evaluator, a large language model (LLM) as a judge, or a code-based evaluator, if it returns a numerical score. This means that you can optimize for your own business metric instead of a generic quality score. For the CRE agent, we used a code-based evaluator that compares each verdict with the Sonnet 4.5 production agent’s verdict, weighted toward catching P2 incidents. You no longer need to read traces and guess which instruction caused a missed incident. Instead, you review the proposed prompt and its rationale, then test it in the mock environment before you deploy it. Because you don’t retrain the model, prompt optimization is a fast, low-risk way to improve an agent.
>
> Step 3: Train the model with multi-turn RL in SageMaker AI
>
> Prompt optimization changes the model’s input instructions. RL changes how the model behaves: it updates the model’s weights to reward correct verdicts over the whole investigation. A correct verdict depends on decisions such as which windows to query, how to break down errors, and when to escalate. SageMaker AI manages the policy model, rollout orchestration, and weight updates, so you don’t need to provision GPU capacity. To use it, you add a decorator to your agent’s entry point on AgentCore runtime and prepare a training dataset and a reward function. The following diagram shows the RL training system that we built for Zuora’s CRE agent.
>
> Figure 3: Multi-turn RL training loop across SageMaker AI and AgentCore runtime
>
> Training data in Amazon Simple Storage Service (Amazon S3). From production traces, we created a dataset of 3,098 training tasks and a telemetry database snapshot for each task. We stored them in an S3 bucket.
>
> Training job in SageMaker AI Managed Trainer. In each training step, the job reads a batch of tasks and sends each one to the mock agent on AgentCore runtime as a rollout.
>
> Mock agent sessions in AgentCore runtime. Each task runs in its own isolated session, and many sessions run in parallel. Each session loads its telemetry database snapshot from Amazon S3 into the mock agent environment. The mock agent harness then runs the CRE investigation turn by turn. On each turn, it sends a prompt to the policy model, receives the next action, and runs the resulting tool calls against the mock environment. The session ends when the agent reaches a final verdict.
>
> Policy model in SageMaker AI. SageMaker AI serves Qwen3.6-27B, the model being trained, through an OpenAI-compatible endpoint. The agent calls it the same way that it calls any chat model.
>
> Reward function in AWS Lambda. The agent sends its final verdict to a reward function in AWS Lambda. The function compares the verdict with the Sonnet 4.5 production agent’s verdict on the same alert and returns a reward score.
>
> Weight update in SageMaker AI. The trainer uses the rewards from each batch of rollouts to update the policy model’s weights. The next batch then runs with the updated policy.
>
> We provided the training data and the reward function, and SageMaker AI and AgentCore runtime handled rollouts, model serving, and training.
>
> Results
>
> We evaluated the P2 recall rate of each Qwen3.6-27B configuration in two settings:
>
> Offline test. We held out 1,000 past production sessions from training and replayed them in the mock environment with each configuration. This test gives a reproducible comparison before we deploy a model to production.
>
> Online test. We deployed each configuration to the shadow agent, which receives the same requests as the production agent and queries Zuora’s real telemetry database. This test shows how the model performs on new, real-world alerts.
>
> The following table shows the P2 recall rates from both tests.
>
> Configuration
>
> P2 recall rate (offline)
>
> P2 recall rate (online)
>
> Qwen3.6-27B (base)
>
> 55.6%
>
> 45.3%
>
> + optimized system prompt
>
> 74.2%
>
> 60.0%
>
> + multi-turn RL
>
> 92.5%
>
> 89.7%
>
> + both
>
> 95.7%
>
> 93.3%
>
> In Zuora’s offline testing, prompt optimization alone raised P2 recall from 55.6% to 74.2%, and multi-turn RL alone raised it to 92.5%. Combining both raised it to 95.7%. In online testing, the combined configuration caught 93.3% of the production agent’s P2 incidents, compared with 45.3% for the base model. These results reflect Zuora’s agent, dataset, and evaluator, and can differ for other setups. In addition, further trace analysis showed the following behavior changes over the base model:
>
> The optimized system prompt made the agent check history consistently and efficiently. The share of sessions that queried the last 30 days of history rose from 30% to 99%. The agent also sent more queries in parallel, which cut the average number of turns from 7.6 to 6.8.
>
> RL training taught the model to act on the anomalies that it found. The base model often detected anomalies, such as repeated metric spikes, but didn’t treat them as incidents. After RL training, the model escalated these patterns as incidents.
>
> RL training made the investigation more thorough and the reasoning more concise. The model made about 44% more metric queries per session and searched dashboards more often, while writing about 36% less reasoning text. Its analysis was also more evidence-based, citing about 70% more numbers.
>
> Lessons learned
>
> Though results can differ for other agents and models, Zuora’s work with the CRE agent and Qwen3.6-27B taught us three lessons:
>
> Make the environment replayable first. Offline evaluation and RL both depend on rerunning past sessions with new prompts or models. A mock environment built from production traces made every later step measurable and repeatable.
>
> Combine prompt optimization and RL as complementary techniques. Use prompt optimization to improve the agent’s input instructions without training and add RL to adapt the model’s behavior with your own reward signal. In Zuora’s testing, prompt optimization raised P2 recall rate by an absolute 15%-20%, and adding RL raised it by another absolute 20-30%.
>
> Start RL from production traces and a trusted reference. Many teams assume that RL requires a hand-built dataset. Zuora’s production traces supplied the training tasks, and the production agent’s verdicts supplied the reward signal. Because the agent already ran on AgentCore runtime, SageMaker AI multi-turn RL trained it without changes to its tools or a separate training harness.
>
> Conclusion
>
> In this post, we showed how Zuora improved its CRE agent on an open-weight model in three steps, using production traces and no human labels. First, we built a replayable mock environment from those traces. Next, we used AgentCore optimization recommendations to improve the system prompt without any training. Finally, we fine-tuned Qwen3.6-27B with SageMaker AI multi-turn RL, using the mock agent on AgentCore runtime. In Zuora’s testing, these steps raised P2 recall rate from 55.6% to 95.7% in offline evaluation and from 45.3% to 93.3% in online production evaluation.
>
> To get started with prompt optimization, see Start a system prompt recommendation in the Amazon Bedrock AgentCore Developer Guide. To train your own agent with RL, see Multi-turn reinforcement learning in the Amazon SageMaker AI Developer Guide. To learn more about running agents on AgentCore runtime, see the Amazon Bedrock AgentCore Developer Guide.
>
> About the authors
>
> Youzhi Luo
>
> Youzhi is an applied scientist from the AgentCore team. His recent research focuses on reinforcement learning and data synthesis for AI agents. His work has been incorporated into multiple AWS products and published at top-tier research conferences.
>
> Achint Naveen
>
> Achint is a Sr. Account Manager with AWS ISV Private Equity team. He helps software companies adopt AWS services, including generative AI and agentic workflows, and move their AI experiments into production.
>
> Danylo Vashchilenko
>
> Danylo is a senior applied scientist with the AgentCore team. His research focuses on machine learning efficiency during training and inference. Danylo’s recent work involves improving agentic systems with Reinforcement Learning.
>
> Panpan Xu
>
> Panpan is a principal applied scientist from the AgentCore team. Her latest research focuses on self-evolving agents and continuous learning, helping customers customize models and use agentic reinforcement learning in their agent-development workflows.
>
> Sean Lu
>
> Sean is a Sr Principal Architect at Zuora, working on cloud infrastructure, the agentic platform, and security.

## 来源说明

当前保存的是 RSS 或来源节选，不代表原文全文。请以原始来源为准。

> 本页只呈现已保存的来源证据，不包含基于缺失正文的扩展推断。
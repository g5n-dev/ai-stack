---
title: "Reuse Layer: What compounds when AI engineers leave the room"
date: 2026-12-30T14:57:25+08:00
draft: false
entry_kind: "auto"
tags: ["AI 编程", "AI Agent", "生成式 AI", "Amazon Bedrock", "Amazon Bedrock AgentCore", "博客与播客", "来源快报"]
categories: ["编程与工具", "智能体与检索"]
source: "blogs_podcasts"
content_mode: "source_brief"
publication_tier: "C"
source_capture_mode: "excerpt"
source_snapshot_sha256: "sha256:5f9a03414c5931d7ae1ddd2fdacfd2588099f2f9f3a57187d39d5428b4552301"
source_payload_sha256: "sha256:e8d53772bebdac3bde246914b86539460f7fbf21acc2c5478197b6fb5e3d1030"
observation_id: obs_53b74e514f92212dc748d551152b36e0d2fd16d76c831ea64e1956628dd46165
event_id: evt_55e9c78eb59ddaaa3a23fed1d0b22e1293a9d76b50804496b56578c288b0689d
revision_id: rev_6a28d4fd7d3cd02d946a305cf3ce834648f714e3dc6cf97a0885cf55318f569e
source_published_at: 2026-12-29T16:52:04Z
first_seen_at: 2026-12-30T02:41:50.859981Z
timestamp_confidence: feed
lineage_relation: original
extractor_version: "source-contract-v1"
discovery_method: "rss_excerpt"
source_completeness: "partial"
source_is_truncated: false
source_support: 1.0
source_title_chars_original: 60
description: "当前保存的是 RSS 或来源节选，不代表原文全文。请以原始来源为准。"
external_url: https://aws.amazon.com/blogs/machine-learning/reuse-layer-what-compounds-when-ai-engineers-leave-the-room
scenarios: ["AI 编程"]
reading_hint: {"digest": "10c3b0c591a0221aff6c5706c361d6752dea39af640ccf479c727a0ddc9f017e", "spans": [[1492, 274]], "article": {"version": "source-article-v1", "spans": [[379, 175], [555, 153], [709, 36], [746, 72], [819, 234], [1054, 158], [1217, 55], [1273, 56], [1330, 58], [1389, 49], [1439, 52], [1492, 274]], "breaks": [1, 4, 6, 9, 12], "relations": [[4, "method", 76, 13], [5, "method", 36, 8], [11, "method", 0, 8]], "perspective": {"key": "shared_tools", "rows": [4, 4], "digest": "e636da95af5f0b34b77cc3fcf93633e771c8b0da75caf88b8cea7e26823aa184"}, "adapter": "105ea1038dd724636463545696d66e5c67001096ce485e90fd1467e1eeaefb18", "digest": "c93839c754af9dda30c8d2f2aff0c419ee453f8dad79d155f96393e46b515763"}}
parent_observation_id: null
last_seen_at: 2026-12-30T02:41:50.859981Z
---

## 基本信息

- **来源**: blogs_podcasts
- **原始来源**: [https://aws.amazon.com/blogs/machine-learning/reuse-layer-what-compounds-when-ai-engineers-leave-the-room](https://aws.amazon.com/blogs/machine-learning/reuse-layer-what-compounds-when-ai-engineers-leave-the-room)
- **发布域名**: aws.amazon.com

## 来源摘要/节选

> Forward-deployed AI engineering embeds engineers and AI agents directly with customers to ship production systems in days. The appeal is straightforward: knowledge compounds across teams, and each engagement should make the next one faster for every engineer, not only the one who did the work. In practice, when engineers rotate off, most of what they learned leaves with them. The next team rebuilds a frontend, authentication, an API layer, an agent runtime, memory, observability, and a security review before writing a single line of business logic. Not because a reusable starting point didn’t exist, but because they couldn’t find it, verify it was security-reviewed, or confirm it fit their use case. AI coding agents didn’t help either. They generate code without security review or cross-project consistency. In a recent post, Accelerating generative AI delivery with reusable assets, we introduced a catalog of 23 open source building blocks that have helped companies like DoorDash and Ricoh compress delivery timelines from months to weeks. This post lays out the architecture we built, the AWS services we chose and why, and lessons learned so you can build a Reuse Layer for your own organization.
>
> The question isn’t whether to build AI reusable assets. It’s whether you have a system that makes them compound. How do you surface the right asset by intent, not keyword? How do you know builders are reusing what exists? How do you measure whether reuse is driving revenue? We built what we call a Reuse Layer: a governed system that ingests assets from wherever they’re built, enriches them with trust metadata like security-review status, summaries, and usage history, and makes them discoverable by intent for both human engineers and AI agents. With this approach, we can manage over 100 assets across our catalog, measure and maintain a high reuse rate, and trace the revenue influenced by each reusable asset back to the engagements that used it. Our AI-native discovery and recommendation system matches customer opportunities to the right asset with high accuracy, scored by comparing recommendations against actual assets selected by engineers. Each engagement builds on the last instead of repeating it.
>
> How to build a Reuse Layer: the architecture
>
> The Reuse Layer we built is a governed catalog and discovery system. It ingests assets from wherever they’re built and enriches them with trust metadata, such as security-review status, summaries, and usage history. It makes assets discoverable by intent and recommends the right asset for a given use case, while enforcing access control throughout.
>
> With AWS Service Catalog, you can govern and share approved Infrastructure as Code products, and it works well when your reusable assets are products that you provision. A Reuse Layer addresses a broader set of assets, including agent frameworks, prompt libraries, and evaluation datasets, and adds discovery by intent, trust metadata, and access for AI agents. You can still use AWS Service Catalog to provision the IaC assets that your Reuse Layer recommends.
>
> The architecture has four layers, each with a distinct job. Authorization is enforced in the API, not by a model.
>
> The following diagram shows the Reuse Layer architecture as a left-to-right flow across four layers, with a feedback loop that returns usage data to the catalog.
>
> Figure 1: The Reuse Layer architecture
>
> In the diagram, assets move from left to right through four layers. In the Sources and Ingestion layer, repositories, code artifacts, and registries flow through an Ingestion Pipeline into a Metadata store. In the Intelligence layer, the catalog adds summarization, embeddings and vectors, and classification and tagging. In the Discovery and Recommendation layer, hybrid retrieval combines BM25 keyword search, approximate nearest neighbor (ANN) search, and filters. Ranking and scoring then weigh relevance, freshness, and security, and asset understanding lets builders examine a recommendation in detail. In the Access and Consumption layer, a Catalog UI, an API, Model Context Protocol (MCP) servers, and agent skills pass through an authorization step before they serve engineers, reviewers, and AI agents. A dashed Feedback Path returns usage, outcome, and adoption data from the Access and Consumption layer to classification and tagging.
>
> Sources, ingestion, and the metadata foundation
>
> The system ingests assets from internal and external open source repositories. The system ingests additional metadata from CRMs, wikis, internal catalogs, Sales Playbooks, customer references and engagements to provide full context to both builders and agents. A scheduled Ingestion Pipeline using Amazon EventBridge, AWS Step Functions, and AWS Lambda pulls from each source, normalizes records, and lands them in the catalog. Ingestion should be lightweight and decoupled, so a slow source doesn’t block the rest.
>
> The Metadata Foundation uses polyglot storage. Amazon DynamoDB holds core asset records with flexible schemas. Amazon Simple Storage Service (Amazon S3) holds larger artifacts, such as readmes, diagrams, and deployment packages. Amazon OpenSearch Service handles faceted queries over asset metadata. Event-driven enrichment using Amazon Simple Queue Service (Amazon SQS) and Lambda handles scoring and summarization asynchronously, so writes are not blocked on a model call.
>
> Intelligence layer
>
> This layer makes the catalog understand what it holds. It has three jobs:
>
> Summarization
>
> Amazon Bedrock generates natural-language summaries through multi-pass processing: file level to module level to asset level, with structured metadata extraction covering tech stacks, design patterns, and dependency graphs alongside prose summaries.
>
> Semantic embeddings
>
> Foundation model embeddings go into a Vector Store (Amazon Bedrock Knowledge Bases, Amazon OpenSearch Serverless, or Amazon Aurora pgvector). This makes assets findable by intent, such as “a conversational agent with memory and a secure frontend,” not only by keyword. With chunk-level embeddings and hierarchical retrieval, you can find the right asset and then the right part of it.
>
> Classification
>
> Automated tagging assigns assets to taxonomies by domain, pattern, and maturity. Amazon Comprehend handles entity extraction. Amazon Bedrock-powered classifiers cover domain-specific taxonomies.
>
> All three feed back into the metadata layer, enriching records continuously.
>
> Model availability and AWS Region support vary. Before you choose models for summarization, embeddings, and classification, check the Amazon Bedrock documentation to confirm which models are available in your Region.
>
> Discovery and recommendation, including asset understanding and detailed examination
>
> This layer answers the question every builder has: “What’s the best validated starting point for the thing I’m about to build?”
>
> The following diagram shows the AWS services that power intent-based asset discovery.
>
> Figure 2: Building the discovery engine: AWS services that power intent-based asset discovery
>
> In the diagram, clients (a web app, CLI, IDE, MCP, and chat) authenticate through Amazon Cognito and reach Amazon API Gateway and AWS Lambda. Requests then reach an AgentCore intelligence and discovery tier. In this tier, an Advisor Agent built with Strands Agents runs on AgentCore runtime. The agent works with AgentCore memory, Amazon Bedrock Guardrails, and Amazon Bedrock model inference, specifically Anthropic’s Claude Sonnet and Amazon Nova Lite. It also calls agent tools for asset search, knowledge base search, document search, marketplace, and MCP. AgentCore runtime and AgentCore memory are capabilities of Amazon Bedrock AgentCore. The tools query Amazon Kendra for lexical search and Amazon Bedrock Knowledge Bases for semantic retrieval, which uses Amazon Titan Text Embeddings V2. Both draw on an ingestion and enrichment pipeline. In that pipeline, sources land in Amazon S3, Amazon EventBridge triggers a Lambda function that enriches and summarizes each asset, and the results land in Amazon DynamoDB as asset metadata.
>
> Retrieval
>
> Hybrid retrieval combines lexical search, semantic vector search, and structured filters. In the architecture in Figure 2, Amazon Bedrock Knowledge Bases provides hybrid retrieval, combining lexical and semantic search natively. If you prefer to manage your own search index, you can use BM25 keyword search and approximate nearest neighbor (ANN) search in Amazon OpenSearch Service instead. Amazon Bedrock runs two parallel searches on your query and merges their results based on score and ranking before sending the top chunks to the model.
>
> Ranking
>
> A Scoring Function combines semantic relevance, freshness, security posture, reuse count, and outcome data. Start with weighted scoring and evolve toward learned-to-rank Amazon Personalize or Amazon SageMaker as usage data accumulates. Ranking should be transparent because builders need to understand why the Reuse Layer recommended an asset.
>
> Recommendation
>
> The system proactively recommends assets when a builder starts an engagement, or a coding agent begins scaffolding. An Advisor Agent, built with Strands Agents and running on AgentCore runtime, orchestrates a multi-step workflow. It parses intent, retrieves candidates, compares them against requirements, and returns a ranked shortlist with explanations.
>
> Asset understanding and detailed examination
>
> A recommendation is only useful if the builder can interrogate what’s being recommended. This means a system that reads an entire codebase and its project artifacts, builds a structured index, and answers natural-language questions grounded in actual code. It handles multi-file reasoning, detects drift between documentation and actual implementation, and serves both technical and non-technical users.
>
> Access, consumption, and the trust boundary
>
> A React Catalog UI (Amazon CloudFront and Amazon S3) and an API (Amazon API Gateway and Lambda) serve both people and AI agents. See Figure 3. The API enforces authorization through Amazon Cognito and SigV4. The model does not decide access.
>
> Figure 3: Example of an intelligent advisor that understands your needs and connects you with reusable assets. Our open source asset links: FAST and Agentic Chatbot
>
> Three properties separate a Reuse Layer from a shared drive:
>
> The catalog is machine-readable. Agents query it the same way people browse it. If it isn’t queryable by agents, they regenerate scaffolding each time, which defeats the purpose.
>
> Governance is baked in, not bolted on. Security-review status, test coverage, and compliance certifications are first-class metadata. A builder decides in seconds whether an asset is ready to use.
>
> A feedback loop keeps it alive. Usage and outcomes flow back into ranking. Frequently reused assets surface first. Stale assets drop naturally. Without this, the catalog decays into a graveyard of links.
>
> Responsible AI considerations
>
> The Reuse Layer uses generative AI to summarize, classify, and recommend assets, so apply responsible AI practices to those components from the start.
>
> Evaluate before you trust. Test summaries, classifications, and recommendations against a labeled sample of your own assets and repeat the evaluation when you change models or prompts.
>
> Apply guardrails from the beginning. Use Amazon Bedrock Guardrails on the Advisor Agent’s inputs and outputs to filter harmful content and help protect sensitive information.
>
> Keep people in the loop. Treat model-generated summaries and tags as advisory. Have a human reviewer set security-review status instead of deriving it from model output and show builders how each recommendation was ranked so they can verify it.
>
> How the Reuse Layer works in practice
>
> Here is how the Reuse Layer works in practice across engagements.
>
> Finding the right starting point
>
> When one of our engineers starts a new engagement that needs a production agent with a secure frontend, authentication, memory, and tool access, they query the Reuse Layer. The discovery layer returns the best match, an asset like FAST (Full Stack AgentCore Solution Template). FAST is a security-reviewed baseline with a React frontend, Amazon Cognito authentication, AgentCore runtime, AgentCore memory, AgentCore Gateway (a capability of Amazon Bedrock AgentCore), and AWS Cloud Development Kit (AWS CDK) and Terraform deployment.
>
> Understanding before building
>
> The engineer starts a detailed examination of the asset. Within minutes, they query the CDK stacks, Cognito config, and Cedar policies. “How does frontend auth connect to the AgentCore Gateway?” is answered with file paths and line references. The security reviewer asks, “What IAM permissions does this template grant?” in a browser, with no terminal needed. The team understands the asset before writing custom code.
>
> The reuse payoff
>
> The engineer deploys the baseline and writes only the engagement-specific logic. Customer-specific code stays with the customer. What flows back into the catalog are improvements to the shared foundation: bug fixes, security patches, and hardened configurations that are not tied to any single customer’s data or business logic. When the next engineer on a different engagement queries the Reuse Layer, they get a template that reflects every upstream improvement, same runtime, same auth, same deployment pattern, but more proven in production. With the Reuse Layer tracking reuse and outcomes, every deployment makes the next one faster.
>
> The assets that compound
>
> The Reuse Layer’s value shows up when the same building block drives results across multiple engagements. The GenAI IDP Accelerator is one example. It provides serverless document processing with Amazon Textract OCR, Amazon Bedrock classification and extraction, and human-in-the-loop review. Five different customers built production systems on the same accelerator, each with different document types and business logic, but the same security-reviewed foundation to start with, hardened with learnings from each engagement along the way:
>
> Ricoh built a scalable intelligent document processing solution.
>
> Myriad Genetics achieved fast, accurate, and cost-efficient document processing.
>
> Associa transformed document classification.
>
> Built Technologies built an AI-powered document intelligence solution across real estate finance.
>
> WellRithms achieved 30 times faster bill processing.
>
> That is one asset, five engagements having the same building blocks. Without a shared starting point, each team would have rebuilt the same document processing infrastructure independently. The same pattern repeats across our catalog with assets like FAST (Full Stack AgentCore Solution Template), Agentic Chatbot Accelerator, AgentCore Deep Research, and IRIS (Indexed Repository Intelligence System), each described earlier in this post or in detail in our related post: Accelerating generative AI delivery with reusable assets.
>
> These assets are built on Amazon Bedrock AgentCore, a service to build, connect, and optimize agents at scale.
>
> Lessons learned
>
> Building the Reuse Layer for our own teams taught us three things.
>
> First, trust metadata matters more than search quality. Builders’ first question was whether an asset had been security-reviewed and deployed in production, not how well it matched their query. Until we made security-review status, deployment history, and maintenance state visible on every asset, adoption stayed flat regardless of how good discovery was.
>
> Second, centralizing model configuration paid off early. By abstracting model selection into configuration, we can change summarization or embedding models with a configuration change instead of a code change. When a new foundation model launches on Amazon Bedrock, we evaluate and swap it without redeploying the pipeline.
>
> Third, AI coding agents only reuse validated assets when the catalog is exposed to them. Agents that can’t query the catalog regenerate scaffolding from scratch every time. Exposing the catalog through MCP servers with the same authorization as the API made reuse automatic instead of optional.
>
> How to get started
>
> To get started building your own reusable asset solution, we recommend building it up in the same four phases we used when building ours. Each phase delivers value on its own, so you can start small and add capability as your catalog grows.
>
> Phase 1: Catalog Foundation – Get your assets into a single searchable registry with consistent metadata: what it does, who built it, last updated, security-reviewed or not. This alone was the single highest-impact change we made. Most rebuilds happened not because an asset didn’t exist, but because no one could find it.
>
> Phase 2: Intelligence and Discovery – Add summarization, embedding, hybrid retrieval, and classification. Assets become findable by intent, not only keyword. Build the ranking function so the catalog recommends, not only lists.
>
> Phase 3: Deep Understanding and Feedback – Add detailed asset examination (modeled after IRIS) and close the feedback loop by feeding usage and outcomes back into ranking. The catalog gets smarter with every engagement.
>
> Phase 4: Agent-native Consumption – Make the catalog machine-readable from ingestion to consumption. AI coding agents query, evaluate, and scaffold on validated assets programmatically through MCP servers or agent skills.
>
> Conclusion
>
> Having reusable assets across an organization changes the economics of generative AI delivery. But assets alone don’t compound. They need a system that makes them discoverable, trustworthy, and measurable. A Reuse Layer provides that system: a governed catalog that ingests assets from wherever they’re built, enriches them with trust metadata, surfaces the right one by intent, and tracks whether reuse is actually driving outcomes.
>
> With this approach, we can manage assets across our catalog, measure and maintain a high reuse rate, and trace the revenue influenced by each reusable asset back to the engagements that used it. Our AI-native discovery and recommendation system matches customer opportunities to the right asset with high accuracy, scored by comparing recommendations against actual assets selected by engineers. Each engagement builds on the last instead of repeating it.
>
> To get started, explore the open source building blocks in our related post: Accelerating generative AI delivery with reusable assets.
>
> Starting from a shared, security-reviewed foundation that both people and agents can build on lets each engagement build on the last instead of repeating it.
>
> For expert assistance, reach out to the AWS Generative AI Innovation Center.
>
> About the authors
>
> Sabine Khan
>
> Sabine is a global tech lead for Generative AI Reusable Assets and Asset Governance in the AWS Frontier AI Engineering &amp; Services. She supports AWS customers in scaling their generative AI strategies by delivering production-ready AI systems and driving agentic AI projects from concept to deployment. With over 20 years of experience in technology innovation, machine learning, and computer vision, she bridges advanced research with enterprise-grade production systems. Before AWS, she led cross-functional engineering organizations and large-scale digital transformation initiatives across Houston’s energy sector. Sabine holds a Master’s in Geoscience and an MBA in Information Technology.
>
> Harshit Kumar Gupta
>
> Harshit Gupta is a Machine Learning Engineer at Amazon with more than 11 years of experience in machine learning, natural language processing, and generative AI. His work focuses on agentic and responsible AI systems, and on turning advanced research into production solutions. Harshit designed and led the development of the Reusable Asset Discovery System. The system helps AWS practitioners and customers find proven solutions and apply recent research to real-world problems at scale. Before AWS, Harshit built predictive analytics and machine learning solutions at CognitiveScale, Intel Security (McAfee), and Cadence Design Systems. Harshit is a Senior Member of IEEE and holds a Master of Technology from the Indian Institute of Technology (IIT) Delhi.
>
> Sanchita Basak
>
> Sanchita is a Data Scientist with AWS Frontier AI Engineering and Services. She works on physical AI and agentic systems and helps turn advanced AI into real-world impact. She has spent several years building machine learning systems for natural language processing, predictive analytics, and forecasting. Her focus is translating AI research into production systems that solve real business problems, helping enterprises adopt ML solutions that drive operational efficiency and strategic outcomes. Her peer-reviewed research has appeared in international journals and conferences and has won best paper awards. Sanchita holds Master’s degrees from Vanderbilt University and the Indian Institute of Technology (IIT) Kharagpur.

## 来源说明

当前保存的是 RSS 或来源节选，不代表原文全文。请以原始来源为准。

> 本页只呈现已保存的来源证据，不包含基于缺失正文的扩展推断。
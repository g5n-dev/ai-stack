---
title: "How Hewlett Packard Enterprise (HPE) built multicloud financial management with AWS Quick"
date: 2026-12-24T09:28:41+08:00
draft: false
entry_kind: "auto"
tags: ["大语言模型", "生成式 AI", "AWS Quick", "Customer Solutions", "博客与播客", "来源快报"]
categories: []
source: "blogs_podcasts"
content_mode: "source_brief"
publication_tier: "C"
source_capture_mode: "excerpt"
source_snapshot_sha256: "sha256:d0bb1c215eab25cbb56c0b703c3fcba9f77b8a22efd2a250811f9f8e90575d16"
source_payload_sha256: "sha256:3eb2ead8fef8ab8f13530fe719246b3a1bb8a487af9e020bf331e99628c16d13"
observation_id: obs_653960bd3bfae658c0f533ff115ae482bbcc53b8dd03452d23dcdda5c5f7345e
event_id: evt_1950db73b3b14b4a1307860e4db0d1618b640c37b34db23714c6c0ee9c622c50
revision_id: rev_bcca94ad57d61d1f7fa0c1d96086f6b31f48b23d454a1750124149bd05b4b069
source_published_at: 2026-12-23T23:54:25Z
first_seen_at: 2026-12-24T01:27:11.866828Z
timestamp_confidence: feed
lineage_relation: original
extractor_version: "source-contract-v1"
discovery_method: "rss_excerpt"
source_completeness: "partial"
source_is_truncated: false
source_support: 1.0
source_title_chars_original: 89
description: "当前保存的是 RSS 或来源节选，不代表原文全文。请以原始来源为准。"
external_url: https://aws.amazon.com/blogs/machine-learning/how-hewlett-packard-enterprise-hpe-built-multicloud-financial-management-with-aws-quick
parent_observation_id: null
last_seen_at: 2026-12-24T01:27:11.866828Z
---

## 基本信息

- **来源**: blogs_podcasts
- **原始来源**: [https://aws.amazon.com/blogs/machine-learning/how-hewlett-packard-enterprise-hpe-built-multicloud-financial-management-with-aws-quick](https://aws.amazon.com/blogs/machine-learning/how-hewlett-packard-enterprise-hpe-built-multicloud-financial-management-with-aws-quick)
- **发布域名**: aws.amazon.com

## 来源摘要/节选

> This is a guest post by Siddharth Thacker and Swatishree Sahu, with contributions from Renu Bhupati, Harika Palla and Jacob Guy of the Hewlett Packard Enterprise (HPE) Hybrid Cloud CTO Office, Cloud Strategy and Planning team.
>
> At HPE, we made multicloud financial management self-service by building an AI-powered semantic layer on AWS Quick. With it, anyone at HPE can ask natural language questions across AWS and other cloud service providers (CSPs) and get fast, trustworthy answers right away. To see why this matters, consider a routine request: “How much did we spend moving data between these two regions last month?” As our footprint grew across business units, answering that became complex, because billing data lived across CSPs with different schemas. Earlier, an executive or engineer would file a ticket in our queue and wait for our FinOps team to get the answer. Today, they can ask AWS Quick directly for the vast majority of these questions and get an answer in the same conversation, saving time and making quicker decisions.
>
> The platform today: Scale and complexity
>
> Before diving deep, it’s worth understanding the scale of the platform, which the Cloud Strategy and Planning team, under HPE CTO leadership, has built and run for the past six years.
>
> Today, the platform manages 700+ Quick datasets, split across two access modes: ~60% on SPICE (Super-fast, Parallel, In-memory Calculation Engine) for fast in-memory performance and ~40% on direct query for real-time access to the latest data. These datasets are powered by 80+ registered data sources, including Amazon Redshift connections, Amazon Athena connections, and billing exports from other CSPs. We maintain multiple Redshift-backed materialized views (MVs) that serve as the primary analytics layer. We also maintain multiple Athena-backed views that provide direct access to raw AWS CUR (Cost and Usage Report) data through AWS Data Exports. This is helpful when engineers need per-resource and usage granularity. The platform covers AWS extensively, with 40+ dedicated views. On top of these, 10+ Quick Topics provide the semantic layer for natural language interaction across the entire dataset. As our cloud footprint grew, so did the complexity of handling the cost and usage data. The original solution served a single payer account with data from AWS alone. Today, we manage 1.5K+ accounts across multiple CSPs, each with its own billing and usage.
>
> Given the size and complexity of our data today, including tagging, billing schemas, and delivery schedules, the existing Quick dashboards were powerful but still required users to navigate multiple tabs, interpret filter combinations, and know which dashboard held the answer they needed. We needed a way to make cost data self-service through natural language, without sacrificing accuracy or security boundaries between business units.
>
> Solution overview
>
> The breadth of analytics and AI services from AWS, especially Quick, gave us a natural foundation for financial management across CSPs. The solution builds on the architecture described in our previous post, which covers how we centralized cost and usage data from AWS alone for a single payer account in Amazon Redshift and Quick. It adds three new layers:
>
> Materialized views for performance and isolation.
>
> Topic-based semantic mapping for natural language understanding.
>
> AWS Quick as the conversational interface.
>
> Architecture flow
>
> The following diagram shows a high-level overview of the platform.
>
> Figure 1: High-level overview of the multicloud cost intelligence platform
>
> The following diagram shows the AWS ETL pipeline that feeds the platform.
>
> Figure 2: AWS ETL pipeline loading Cost and Usage Report data into Amazon Redshift
>
> Step 1: Data consolidation in Amazon Redshift
>
> Each CSP delivers its Cost and Usage Report to its own storage. For example, AWS delivers its CUR to Amazon S3, and CSP1 and CSP2 each land their billing exports in their own storage.
>
> Each CSP has its own extract, transform, and load (ETL) pipeline that curates and normalizes the usage data and loads it into the Amazon Redshift cluster. For providers that cannot ingest directly into Amazon Redshift, the pipeline uses Amazon S3 as intermediary storage before loading into Redshift.
>
> In Amazon Redshift, the curated data lands in a dedicated CUR table per provider (one each for AWS, CSP1, and CSP2).
>
> Step 2: Building the materialized view layer
>
> The original architecture loaded data directly from Amazon Redshift tables into Quick. At our scale (several TBs per day) with multiple ETL pipelines running at the same time, this created two problems. First, dashboards went down while ETL pipelines updated the underlying tables, so users couldn’t reliably access cost data during those windows. Second, each CSP’s data lived in separate tables, so there was no unified view for multicloud analysis in a single dashboard.
>
> We solved both problems with Amazon Redshift materialized views (MVs). We created two categories of views: cost views, which aggregate cost data across data sources and normalize it into a common schema, and purchase option views, which consolidate Savings Plans, Reserved Instances, and other committed use discounts from all CSPs.
>
> Each materialized view is scoped to a specific business unit, providing both performance isolation and access control. When ETL pipelines refresh the underlying tables, the MVs continue serving the previous version, which minimizes dashboard downtime. The Redshift-backed views handle the bulk of analytics queries, while the Athena-backed views provide escape-hatch access to raw CUR line items when deep investigation is needed.
>
> Step 3: Creating the semantic layer with AWS Quick topics
>
> A key part of the solution was teaching Quick to understand natural language questions about cost data that span different billing schemas. We built 10+ Topics and approached this in three steps.
>
> Step 3.1: Multicloud field normalization
>
> Each dataset uses different terminology for the same concepts. HPE’s Cloud Strategy team mapped approximately 50 fields across all billing sources, including the China region variant, which uses a separate schema. For example, what AWS labels as line_item_unblended_cost may have a completely different column name in another CSP’s billing export. The same applies to fields such as region, service name, data transfer categories, and many others. In some cases, normalized fields must be derived by combining two or more source columns, particularly for networking costs where data transfer is categorized differently across providers.
>
> Concept
>
> AWS Field
>
> Other CSP Fields
>
> Normalized Name
>
> Service cost
>
> line_item_unblended_cost
>
> Varies by provider
>
> Cost, billing cost, usage cost
>
> Region
>
> product_region
>
> Varies by provider
>
> Region, location
>
> Service
>
> product_product_name
>
> Varies by provider
>
> Service, service name
>
> Data transfer
>
> line_item_usage_type
>
> Varies by provider
>
> Networking, data transfer
>
> Step 3.2: Topic creation with natural language synonyms
>
> For each materialized view dataset, we created a Quick Topic that maps technical field names to business-friendly terms. For example, internal column names such as norm_svc_name are mapped to synonyms such as “service” or “service type,” while norm_ntwk_cost is mapped to terms such as “networking cost” or “data transfer cost.” Users can ask questions like “What was our networking cost between region X and region Y?” and receive accurate results regardless of the underlying data structure.
>
> Each business unit (BU) has its own topic that includes all CSP cost datasets. Within a BU, each CSP has a separate dataset with its own semantic layer. Synonyms were mapped and added at the dataset level to create a consistent semantic layer across CSPs.
>
> Step 3.3: Scoping with Quick Spaces
>
> To maintain data and response isolation between our business units, we deployed each Topic in its own dedicated Quick Space, backed by that unit’s materialized view dataset. Because a Quick Space contains only that unit Topic, queries are scoped to that dataset when answering questions, and engineers in one business unit won’t cross-query another unit’s cost data through the conversational interface. It’s also a good strategy to configure Quick Spaces with only the Topic as a knowledge source. Including dashboards and analyses alongside Topics can reduce response accuracy.
>
> Additional steps taken
>
> Beyond creating the Topics, three practices were essential to making the semantic layer accurate and trusted.
>
> Verification and iterative refinement
>
> Before releasing the Topic to any business unit, we ran this verification cycle. Prepare a set of known questions with verified answers from the dashboards. Ask each question to Quick through the Topic. Compare the responses against the known values. Adjust topic-dataset field mappings or synonyms wherever mismatches occur. Repeat until accuracy consistently exceeds our target thresholds.
>
> Standardize resource tagging across cloud providers
>
> We standardized resource tagging across all cloud providers before exposing the data. The model can only answer tag-based questions such as cost by team, environment, or application when tags are applied uniformly in the source data. With consistent tagging in place, questions about tagged dimensions return more complete and trustworthy answers.
>
> Start with one business unit, then expand
>
> Rather than rolling out to everyone at once, we started with our most stable and extensive dataset. We verified accuracy, refined our Topics and synonyms until we were confident in the results, and only then expanded to the other business units. This gave us a proven pattern to repeat, and it built trust with each new team before they relied on the interface for their own cost decisions.
>
> Quick in action: Example queries
>
> Note: All values in the screenshots that follow are representative sample data, used for illustrative purposes and not indicative of actual costs.
>
> Once deployed, the conversational interface supports increasingly complex questions:
>
> “Show the networking costs across cloud providers for Mar 2026”
>
> → Returns a filtered, sorted table across all cloud providers and key insights.
>
> Figure 3: Networking costs across cloud providers for March 2026
>
> “How much did we spend on AWS compute in March 2026?”
>
> → Returns the exact dollar amount for the specified time range and provides a further cost breakdown by service type.
>
> Figure 4: AWS compute cost for March 2026 with a breakdown by service type
>
> “What was the compute cost on March 15th specifically?”
>
> → Filters to a single day with verified accuracy.
>
> Figure 5: Compute cost filtered to a single day, March 15
>
> “Show cost trend between Oregon and N. Virginia regions for the past 6 months”
>
> → Generates a visualization (not a pre-built dashboard visual) and provides additional insights.
>
> Figure 6: Six-month cost trend between the Oregon and N. Virginia Regions
>
> User personas and use cases
>
> The platform serves three distinct user profiles. Financial analysts use it for forecasting inputs, asking questions like “What was the last 5 days of cost for this cluster versus the long-running average?” Engineering managers use it for back-of-envelope decisions without filing tickets, asking questions like “What did networking cost between these two regions?” Individual engineers use it to compare cluster infrastructure costs across cloud providers, such as “Compare K8s cost in cluster X versus cluster Y.” The solution also supports product teams with regional expansion plans, helping HPE make informed multicloud deployment decisions. For example, “given a list of resources, estimate the cost across all cloud providers in a new geography.”
>
> Integrating AWS Cost Optimization Hub
>
> Beyond cost visibility, we extended the platform to include optimization recommendations. Using cross-account replication from AWS Cost Optimization Hub (available at the management account level), we pull rightsizing and purchasing recommendations into our Amazon Redshift tables. Those recommendations are then surfaced through the same Quick dashboards. This means an engineer can ask Quick about their highest-cost clusters, navigate to the optimization dashboard, see if a rightsizing action is recommended, and act swiftly.
>
> What’s next?
>
> Our solution is built on AWS Quick, the AI-powered suite from AWS for analytics, automation, and research. As Quick expands its native capabilities, we see an opportunity to adopt them to extend our cost intelligence layer, while continuing to build on the Quick foundation we already rely on. We have also built large language model (LLM) token-usage dashboards that provide unit-economics insights, and we’re exploring adding Quick on top to simplify querying and tracking changes in token costs.
>
> Conclusion
>
> In this post, we described how we extended the AWS cost analysis solution from our previous post into a multicloud, AI-powered cost intelligence platform. We layered additional capabilities on our existing foundation. First, Amazon Redshift materialized views for performance. Second, Quick Topics for semantic understanding and natural language interaction. Together, they delivered self-service cost analysis to hundreds of engineers across multiple BUs, without sacrificing accuracy or data isolation.
>
> If you want to build something similar, start small. Pick your most stable dataset, create a single Quick Topic over it, and validate the answers against known values before expanding to more teams. With AWS Quick, you can build interactive dashboards, ask questions about your data in natural language, and share insights across your organization, whether you’re building your first dashboard or scaling AI-driven analytics. Use the following resources to get started:
>
> AWS Quick overview
>
> Get ready with AWS Quick
>
> Complete guide to AWS Quick
>
> About the authors
>
> Siddharth Thacker
>
> Siddharth is a Senior Director, Cloud Strategy and Planning Team. Siddharth has master’s in finance with experience in industries like banking, investment management, cloud software and focuses on business analytics, margin improvement and strategic partnerships at HPE.
>
> Swatishree Sahu
>
> Swatishree is a Lead Software Engineer, Cloud Strategy and Planning Team. With a master’s in business Analytics, she specializes in cloud cost management, end-to-end data pipeline architecture, and business analytics.
>
> Renu Bhupati
>
> Renu is Senior Software Engineer, Cloud Strategy and Planning Team.
>
> Harika Palla
>
> Harika is a Senior Software Engineer, Cloud Strategy and Planning Team.
>
> Jacob Guy
>
> Jacob is a Software Engineer, Cloud Strategy, and Planning Team.
>
> Ritesh Chaman
>
> Ritesh is a Senior Technical Account Manager at Amazon Web Services. With 15 years of experience and a strong background in Data Analytics, Data Management, and Big Data systems, he is a trusted advisor to strategic enterprise customers. He helps customer leadership and engineering teams to plan, build, and run their workloads on AWS with a focus on operational excellence, resilience, and cost optimization.
>
> James Yang
>
> James is a Principal Solutions Architect at AWS, supporting AWS strategic account customers. He brings 30 years of experience developing mission-critical systems for Fortune 500 clients. James offers deep expertise in Hybrid Cloud, SaaS, Generative AI, and application modernization, enabling AWS customers to build secure and scalable solutions.

## 来源说明

当前保存的是 RSS 或来源节选，不代表原文全文。请以原始来源为准。

> 本页只呈现已保存的来源证据，不包含基于缺失正文的扩展推断。
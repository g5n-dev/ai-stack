---
title: "From keywords to intent: How Nice One built AI-powered Arabic product search on Amazon Bedrock"
date: 2026-12-23T15:15:01+08:00
draft: false
entry_kind: "auto"
tags: ["大语言模型", "生成式 AI", "机器学习", "Amazon Bedrock", "Customer Solutions", "Intermediate (200)", "博客与播客", "来源快报"]
categories: []
source: "blogs_podcasts"
content_mode: "interpreted_brief"
publication_tier: "C+"
source_capture_mode: "excerpt"
source_snapshot_sha256: "sha256:022910a3381bf4ef5701cd2a680403ce4bac690864d6ca8ec19371e12ac32086"
source_payload_sha256: "sha256:83852fd499a56fddafbc0d8c315a18447716a7c58b638665aa1f498a8b487347"
observation_id: obs_216f30a3fac952d30efe8d069ed547b3538136eaf697b6f3a4edf5a1ec4f53d0
event_id: evt_0d864b6fb423f06c950236591e7f36f74e056a05755a09ea520ce09276fe929e
revision_id: rev_4f78d1a9ad11d36aaff7707b5f28717da03bb2f6a58ac38c3fdf19dcfe85220d
source_published_at: 2026-12-22T23:03:22Z
first_seen_at: 2026-12-23T07:13:32.496130Z
timestamp_confidence: feed
lineage_relation: original
extractor_version: "source-contract-v1"
discovery_method: "rss_excerpt"
source_completeness: "partial"
source_is_truncated: false
source_support: 1.0
source_title_chars_original: 94
interpretation_sha256: "sha256:722914a4b2c58bd8a3a108bb57b678384b0e2bac67d79f77b103a7bf344bc7e2"
description: "Nice One 将传统关键词搜索升级为基于 Amazon Bedrock 与 OpenSearch Service 的语义搜索，通过查询改写、向量检索和结果重排，理解阿拉伯语口语、拼写错误及按功效描述的购物意图。"
external_url: https://aws.amazon.com/blogs/machine-learning/from-keywords-to-intent-how-nice-one-built-ai-powered-arabic-product-search-on-amazon-bedrock
parent_observation_id: null
last_seen_at: 2026-12-23T07:13:32.496130Z
---

## 基本信息

- **来源**: blogs_podcasts
- **原始来源**: [https://aws.amazon.com/blogs/machine-learning/from-keywords-to-intent-how-nice-one-built-ai-powered-arabic-product-search-on-amazon-bedrock](https://aws.amazon.com/blogs/machine-learning/from-keywords-to-intent-how-nice-one-built-ai-powered-arabic-product-search-on-amazon-bedrock)
- **发布域名**: aws.amazon.com

## 要点解读

### 这是什么
Nice One 将传统关键词搜索升级为基于 Amazon Bedrock 与 OpenSearch Service 的语义搜索，通过查询改写、向量检索和结果重排，理解阿拉伯语口语、拼写错误及按功效描述的购物意图。

### 用在哪里
该方案适合拥有大量商品、用户习惯用自然语言搜索的电商平台，尤其适用于阿拉伯语等方言和口语表达较丰富的市场，也可供计划采用托管式 AI 搜索服务的架构与运营团队参考。

### 可以推断的
- 推测：混合检索与语义重排的组合，可能比单纯依赖关键词匹配更适合处理别名、错拼和模糊需求。
- 推测：对于没有大型机器学习团队的平台，使用托管服务有助于缩短搜索改造周期并控制运维复杂度。

## 来源摘要/节选

> When a customer opens a beauty and personal care app, they type queries like “something for dry skin” or “a gift set for my sister.” They expect to find the right product in seconds. For Nice One, meeting this expectation at scale meant replacing keyword search with AI-powered semantic search on Amazon Bedrock.
>
> Nice One is a leading beauty and personal care ecommerce platform in Saudi Arabia. Born in the cloud on AWS in 2017 with no legacy infrastructure to carry forward, it became one of the early ecommerce companies to list on the Saudi Exchange (Tadawul). Today the platform offers more than 20,000 products and serves more than one million daily visitors across the Kingdom and the wider Middle East and North Africa (MENA) region. Nice One also runs an AI-first culture, building on Amazon SageMaker, Amazon Personalize, Amazon OpenSearch Service, and Amazon Bedrock.
>
> In this post, we walk through how Nice One moved from a traditional keyword search to AI-powered semantic search on Amazon Bedrock and Amazon OpenSearch Service. We also share the pragmatic engineering choices the team made, and the results it delivered for customers.
>
> Solution overview
>
> With a catalog of more than 20,000 products, traditional keyword search could not keep up. Nice One’s customers search in natural, everyday Arabic, and they rarely type exact product names. They search by benefit and by intent, describing what they want to achieve rather than naming a stock keeping unit (SKU).
>
> Arabic makes this especially demanding. Dialects, colloquial expressions, slang, and common misspellings all broke standard keyword matching, which would return irrelevant results or nothing at all. The business impact was direct: When customers cannot find what they are looking for, they leave. Poor search was costing sales.
>
> Nice One set out to change how search works on the platform. Instead of matching keywords, the goal was to understand what the customer means, even when they use colloquial Arabic, misspell a word, or describe a product by its benefit rather than its name.
>
> The team used Amazon Bedrock to build a semantic understanding layer that interprets the intent behind each query. That enriched understanding is then passed to Amazon OpenSearch Service, which runs hybrid retrieval, combining traditional keyword matching with vector-based semantic search. Results are ranked by relevance, live inventory availability, and ratings, so shoppers see relevant, in-stock products first.
>
> The design relies on fully managed services, with no machine learning infrastructure or AI model hosting to maintain, and it scales to over a million searches a day.
>
> Architecture
>
> The architecture is built almost entirely from managed services, so the small team did not need to build or host machine learning infrastructure. Figure 1 shows the components and how a search request flows between them.
>
> Figure 1: Nice One’s AI-powered product search architecture
>
> The request flows through the architecture as follows:
>
> A customer submits a search query from the frontend, delivered through Amazon CloudFront.
>
> The query passes through the search API, running on Amazon Elastic Container Service (ECS), to Amazon Bedrock. Anthropic Claude Haiku on Amazon Bedrock rewrites the query. It interprets the customer’s intent, handles Arabic nuances, and normalizes misspellings to produce an enriched query.
>
> The enriched query goes to Amazon OpenSearch Service, which performs hybrid retrieval, combining keyword matching with vector-based semantic search over embeddings generated by Amazon Titan Text Embeddings V2 on Amazon Bedrock.
>
> The results are then reordered by relevance using the Cohere Rerank model on Amazon Bedrock.
>
> Ranked results pass back through the API and the Valkey caching layer, running on Amazon ElastiCache, to the customer.
>
> For model availability by Region, refer to Supported models by AWS Region in Amazon Bedrock.
>
> Pragmatic AI: Investing where it matters
>
> A key lesson from this project was about pragmatism. After semantic search was working, the team validated that its current model met the search quality bar for Arabic queries, using its own golden dataset and human evaluation. With that confirmed, Nice One kept what was already working and focused its investment on what makes measurable progress. They improved product catalog content, tuned the ranking algorithms, and optimized the caching layer for speed. This kept the team focused on customer outcomes.
>
> Results
>
> As of October 2026, the impact of the new search experience:
>
> Customer engagement increased by 10 percent compared with the previous keyword search, meaning more customers are clicking on products, adding to cart, and buying.
>
> The platform now handles more than one million searches every day.
>
> Nice One went from concept to production in a matter of weeks.
>
> No additional operations staff were needed to run the new system.
>
> Customers can now search in their own words, including misspellings, slang, and benefit-based queries, and still find what they are looking for.
>
> The team continues to tune the experience.
>
> Conclusion
>
> Nice One is a small, focused team without a large machine learning engineering department. AWS managed services let the team skip the undifferentiated heavy lifting. Amazon Bedrock provided access to models from Anthropic, Amazon, and Cohere through a single API, for query rewriting, embeddings, and reranking, with no training pipelines to build or manage. Amazon OpenSearch Service provided scalable built-in hybrid search. The result was production in weeks rather than months, with the team free to focus on the customer experience rather than infrastructure. On Arabic-first platforms, semantic search means customers can search the way they speak, so they don’t need to think like a search engine.
>
> If you have a similar use case, or you want to achieve measurable outcomes for your business with AWS AI, contact us through Contact AWS. You can also reach out to your AWS account team.
>
> About the authors
>
> Leen AlAttas
>
> Leen AlAttas is a Technical Account Manager at AWS, supporting enterprise customers across the MENAT region. Leen is the Security Incident Response (SIR) Champion for Saudi Arabia and a member of the AWS Security Incident Response Technical Field Community, focused on helping customers strengthen their security and resilience posture.
>
> Muhammad Ayaz
>
> Muhammad Ayaz is the Director of AI &amp; Cloud Computing at Nice One. A 7x AWS Certified leader who leads cloud, data engineering, and AI initiatives. Muhammad spearheaded the modernization of core e-commerce systems and data platforms, and led the team behind Nice One’s AI-powered product search experience.
>
> Mohammed Alsouli
>
> Mohammed Alsouli is a Senior Solutions Architect at Amazon Web Services (AWS), based in Riyadh. With over 13 years of hands-on experience with AWS technologies, Mohammed brings deep expertise in cloud migration, modernization, resilience, and compliance for mission-critical workloads. Mohammed is also an active member of the Generative AI Technical Field Community at AWS.

## 来源说明

当前保存的是 RSS 或来源节选，不代表原文全文。请以原始来源为准。

> 「要点解读」由 AI Stack 依据上方已保存内容整理，不代表来源的完整表述；标注「推测：」的判断来自编辑，不是来源陈述。
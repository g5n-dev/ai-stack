---
title: "Build a self-correcting Text-to-SQL agent with semantic caching on Amazon Bedrock"
date: 2026-12-27T00:22:43+08:00
draft: false
entry_kind: "auto"
tags: ["大语言模型", "AI Agent", "Prompt 工程", "Advanced (300)", "Amazon Bedrock", "Technical How-to", "博客与播客", "来源快报"]
categories: []
source: "blogs_podcasts"
content_mode: "source_brief"
publication_tier: "C"
source_capture_mode: "excerpt"
source_snapshot_sha256: "sha256:61d5a37acede20cb14ea52db226573e92e5fd401e6309cf45d56bdd5b4cb72b4"
source_payload_sha256: "sha256:0fd5efa2134a7ff31de9df67b3545550a0cffef8f71c585878a6370550e4f209"
observation_id: obs_f104d5e32f2602b08381d72623853b32aa31729e0eb3f7ea888ecd2fad8d238f
event_id: evt_b3a5d0751cbecfa4e8356cbd6d0ae8efd7477c848d5494ffa5fb35b10bb99ed2
revision_id: rev_7059d27748868feb65a817bfb8624760a1176fab60bc5863e1e30de81f96aca3
source_published_at: 2026-12-22T22:45:37Z
first_seen_at: 2026-12-26T16:21:34.659912Z
timestamp_confidence: feed
lineage_relation: original
extractor_version: "source-contract-v1"
discovery_method: "rss_excerpt"
source_completeness: "partial"
source_is_truncated: true
source_truncation_reason: "crawler_feed_content_limit"
source_support: 1.0
source_title_chars_original: 81
description: "当前保存的是 RSS 或来源节选，不代表原文全文。请以原始来源为准。"
external_url: https://aws.amazon.com/blogs/machine-learning/build-a-self-correcting-text-to-sql-agent-with-semantic-caching-on-amazon-bedrock
parent_observation_id: null
last_seen_at: 2026-12-26T16:21:34.659912Z
---

## 基本信息

- **来源**: blogs_podcasts
- **原始来源**: [https://aws.amazon.com/blogs/machine-learning/build-a-self-correcting-text-to-sql-agent-with-semantic-caching-on-amazon-bedrock](https://aws.amazon.com/blogs/machine-learning/build-a-self-correcting-text-to-sql-agent-with-semantic-caching-on-amazon-bedrock)
- **发布域名**: aws.amazon.com

## 来源摘要/节选

> Text-to-SQL has a production gap. There is no shortage of blog posts explaining what a good natural-language-to-SQL system should do, validate queries before execution, recover from errors, cache repeated questions. But try to find a deployable reference implementation that actually does all of it, end to end, with infrastructure-as-code and a working repository. That search comes up short.
>
> This post fills the gap. You deploy a self-correcting Text-to-SQL agent built with the Strands Agents SDK and Amazon Bedrock, and host it on Amazon Bedrock AgentCore runtime, a capability of Amazon Bedrock AgentCore, with traces in AgentCore observability. A single AWS CloudFormation template provisions the supporting infrastructure, from the vector store to the semantic cache. Deployment usually takes under 30 minutes, and the complete source code is available in the sample repository on GitHub.
>
> Here is what the agent does once deployed:
>
> Answers natural-language questions about your database by generating, validating, and executing SQL, then returning results in plain English.
>
> Self-corrects on failure. When a generated query errors out, the agent classifies the failure (syntax, schema mismatch, invalid filter, timeout), feeds the error context back to the model, and retries, up to three times. It does not resend the same query. The model writes a new query from the failed SQL, the error type, and a targeted correction hint.
>
> Caches semantically similar questions with a two-stage design. An Amazon MemoryDB (Valkey) layer with server-side vector similarity search intercepts repeated and paraphrased questions before they reach the SQL-generation model. The cache serves a near-exact repeat directly in about 170 ms with the model bypassed entirely (about 85 times faster than the same question without the cache, measured on our eight-question benchmark described in Results and evaluation). For reworded questions, the cache finds the closest stored question, then asks a small, low-cost model to confirm that both questions need the same answer. On a labeled test set, this caught 77% of reworded questions and served no wrong answers. How often this fires in production depends on how often your users repeat or reword questions. MemoryDB runs as an always-on cluster, so the cache has a fixed monthly cost and is likely to save money only above a certain query volume.
>
> Supports multiple database engines. A pluggable connector pattern means the same agent code works against Amazon Redshift, Amazon Relational Database Service (Amazon RDS) for PostgreSQL and MySQL, and Snowflake. You choose the engine at deploy time through a CloudFormation parameter.
>
> Runs on AgentCore runtime. The same agent code runs as a managed AgentCore runtime agent inside your VPC, so it can reach the cache and your database privately. AgentCore observability records a trace for every question.
>
> In this post, we walk through the design decisions, the infrastructure deployment, the agent code, and the evaluation results, covering each AWS service in the architecture with enough detail that you can adapt it to your own data. We also share results from a small benchmark on a risk-analytics database: the agent answered all eight test questions correctly (with the self-correcting loop available on every query), and the cache answered repeated questions in about 170 ms instead of about 14 seconds.
>
> Architecture and design decisions
>
> Before diving into deployment steps, it helps to understand the three design decisions that shaped this architecture. Each one addresses a specific cost or reliability problem that surfaces in production Text-to-SQL systems but rarely shows up in prototypes.
>
> Figure 1: Architecture overview of the self-correcting Text-to-SQL agent with semantic caching on Amazon Bedrock
>
> Decision 1: Check the cache before calling the model
>
> One of the most impactful optimizations for production Text-to-SQL is not a better prompt or a more capable model. It is avoiding the model call when you have already answered a similar question. The cache does have a cost of its own: it runs on an always-on cluster, so it pays off once you have enough repeat traffic. The cost discussion later in this section and in Results and evaluation covers the break-even point.
>
> Consider the usage pattern at a financial services firm running risk analytics at scale. Analysts ask variations of the same questions daily: “What is our total exposure to APAC counterparties?” and “Show me APAC counterparty exposure” are semantically identical. Without caching, each variation triggers a full large language model (LLM) invocation, embedding the schema context, generating SQL, executing the query, and formatting the response. With caching, the second question should be recognized as the same intent and answered from the stored result in a fraction of the time. The hard part, as our evaluation shows, is recognizing that match reliably, which is why this cache uses two stages rather than a single similarity threshold.
>
> We chose Amazon MemoryDB for Valkey for this cache layer. MemoryDB exposes the vector search commands (FT.CREATE and FT.SEARCH), so we can embed the incoming question, run a server-side nearest-neighbor search against previously cached question-answer pairs, and return a hit, all within a single data store. Amazon MemoryDB combines sub-millisecond key-value performance with built-in vector search in a single engine, so the cache can store answers and run the similarity search in one service.
>
> Why two stages, not one threshold. The obvious design is a single cosine-similarity threshold: embed the question, find the nearest cached question, and serve it if similarity clears some cutoff. Our evaluation showed this does not work safely for analytical questions (full data in Results and evaluation). Genuine paraphrases embed at cosine ~0.75–0.93 with Amazon Titan Embeddings V2, while questions that share vocabulary but ask for the opposite thing (“inactive” vs “active” counterparties, “bottom 10” vs “top 10”, “matured in the last 90 days” vs “mature in the next 90 days”) embed as high as 0.92–0.95. No single threshold separates them: set it low enough to catch paraphrases and you also serve wrong answers. Set it high enough to be safe and you catch almost nothing.
>
> The fix is a two-stage lookup:
>
> Stage 1: recall. Embed the (normalized) question and retrieve the nearest cached question with a deliberately loose cosine threshold (0.70). This casts a wide net that includes real paraphrases and some near-miss distractors.
>
> Stage 2: precision. Ask a small, fast model (Claude Haiku) one yes/no question: would the same SQL answer satisfy both questions? Only a yes serves the cached answer. A near-exact match (cosine ≥ 0.97) skips this call and is served directly.
>
> On a labeled evaluation set this took the cache from a 0% safe hit rate (any single threshold) to 77% hit rate at 0% false positives. The Haiku verification is what raw embedding similarity cannot do: distinguish intent when one flipped word changes the answer.
>
> This aligns with the AWS Well-Architected Agentic AI Lens recommendation AGENTCOST02-BP03: cache intermediate and final results to reduce redundant LLM invocations. The cache sits in front of the entire agent pipeline, so a hit bypasses the LLM call, the knowledge base retrieval, and the database execution entirely.
>
> Cost impact: A cache miss runs the full pipeline: a knowledge base retrieval plus about five Claude Sonnet 4.6 calls, which used about 21,000 input and 1,700 output tokens per question in our benchmark. A near-exact cache hit skips both and costs only an embedding call and a MemoryDB vector search. A verified-paraphrase hit adds one short Claude Haiku yes/no call of a few hundred tokens on a low-cost model, still a small fraction of the SQL-generation call it avoids. For per-token rates, see Amazon Bedrock pricing. The savings scale with your cache hit rate, offset by the fixed cost of the always-on MemoryDB cluster (see the break-even discussion in Results and evaluation).
>
> Two caveats on cost. First, MemoryDB runs as an always-on cluster billed by the hour for each node, so the cache has a fixed cost regardless of how many questions it serves. It can pay for itself once your query volume is high enough that the model calls it avoids cost more than the cluster. Below that volume, the fixed cost is usually larger than the savings. The break-even reasoning is in the Results and evaluation section. Second, the per-query and workload figures in this post come from a specific benchmark. Run the included benchmark against your own data and schema for numbers that reflect your workload.
>
> Decision 2: Amazon S3 Vectors for table metadata retrieval
>
> The agent needs to know your database schema, table names, column types, descriptions, sample values, and business glossary terms, before it can write correct SQL. The standard approach is to retrieve this metadata through a knowledge base in Amazon Bedrock Knowledge Bases, backed by a vector store.
>
> For the backing vector store, we chose Amazon S3 Vectors, a capability of Amazon Simple Storage Service (Amazon S3). It stores vectors durably and charges for storage and queries, with no always-on compute to run. That fits this workload: the metadata corpus is small, changes rarely (maybe once a week when a new table ships or a column description changes), and the agent queries it only on cache misses. According to the Amazon S3 Vectors documentation, queries return in under a second when infrequent and in as little as 100 ms when frequent, which is small next to the 2–4 seconds the downstream model call takes.
>
> Amazon Bedrock Knowledge Bases supports several vector stores. To choose one for your own workload, see Prerequisites for using a vector store you created for a knowledge base.
>
> Where this sits in the total solution cost. The solution has two data stores. The metadata vector store (Amazon S3 Vectors) is billed by storage and queries. The semantic cache (Amazon MemoryDB) runs as an always-on cluster, so it has a fixed monthly cost set by the node type you choose. Together with per-query Amazon Bedrock charges, the cost looks like this:
>
> Layer
>
> Cost model
>
> Approximate cost
>
> Notes
>
> Metadata retrieval (Amazon S3 Vectors)
>
> Billed by storage and queries
>
> Low: the metadata corpus is small (MBs) and queried only on cache misses
>
> See Amazon S3 pricing
>
> Semantic cache (MemoryDB)
>
> Fixed, always-on
>
> Fixed monthly cost of the chosen node (for example, db.t4g.small)
>
> The one always-on component. It sets the break-even query volume
>
> SQL generation + verification (Amazon Bedrock)
>
> Per-query
>
> Highest on a cache miss. A small fraction of that on a cache hit
>
> See Amazon Bedrock pricing
>
> The practical consequence: the MemoryDB cluster sets the fixed part of the bill, so the cache pays off once enough questions repeat to cover that cost. If your query volume is low, choose a smaller MemoryDB node. For current rates, see Amazon Bedrock pricing, Amazon MemoryDB pricing, and Amazon S3 pricing. The break-even reasoning is in the Results and evaluation section.
>
> Decision 3: Pluggable database connectors
>
> Most Text-to-SQL posts hardcode a single database. In practice, enterprises run multiple engines. The risk analytics team queries Amazon Redshift for historical aggregations, Amazon RDS for PostgreSQL to store transactional data, and Snowflake for cross-cloud joins. Telling them to pick one engine defeats the purpose.
>
> We implemented a factory pattern: a ConnectorFactory class that takes the engine type as input and returns the appropriate connector, RedshiftConnector, RDSPostgresConnector, RDSMySQLConnector, or SnowflakeConnector. Each connector implements the same interface: connect(), execute(sql), get_schema(), and close(). The agent code does not reference a specific engine.
>
> At deploy time, you set the DatabaseEngine parameter in the CloudFormation template. The stack provisions the right IAM permissions, AWS Secrets Manager entries, and security group rules for your chosen engine. To switch engines later, update the parameter and redeploy.
>
> class ConnectorFactory:
>
> """Returns a database connector based on engine type."""
>
> _registry = {
>
> "redshift": RedshiftConnector,
>
> "rds-postgresql": RDSPostgresConnector,
>
> "rds-mysql": RDSMySQLConnector,
>
> "snowflake": SnowflakeConnector,
>
> }
>
> @classmethod
>
> def create(cls, engine: str, config: dict) -&gt; BaseConnector:
>
> connector_class = cls._registry.get(engine)
>
> if not connector_class:
>
> raise ValueError(f"Unsupported engine: {engine}")
>
> return connector_class(config)
>
> Deploying the infrastructure
>
> A single CloudFormation template provisions the infrastructure: an Amazon S3 Vectors index and a knowledge base in Amazon Bedrock Knowledge Bases for table metadata, the Amazon MemoryDB cluster for the semantic cache, IAM roles, an AWS Secrets Manager secret for database credentials, an Amazon Elastic Container Registry (Amazon ECR) repository for the agent image, and a security group for AgentCore runtime. You then build the agent’s container image, push it to Amazon ECR, and create the runtime with the included deployment script. The runtime runs in VPC mode in your private subnets, because the MemoryDB cluster and your database aren’t publicly reachable. Those subnets need a NAT gateway or VPC endpoints so the runtime can reach Amazon Bedrock, Amazon ECR, and the other AWS services it calls. The agent reads its database credentials from Secrets Manager at runtime, so no passwords are stored in code or configuration files. You need an AWS account with Amazon Bedrock model access in a Region where the models used in this post (Claude Sonnet 4.6, Claude Haiku 4.5, and Amazon Titan Embeddings V2), Amazon S3 Vectors, and AgentCore runtime are available. Check model support by AWS Region in Amazon Bedrock and Amazon S3 Vectors Regions before you deploy. The deployment guide and the AgentCore guide in the sample repository have the step-by-step instructions, parameters, and troubleshooting.
>
> Building the Strands agent
>
> The agent is defined in a single Python file. It uses the Strands Agents SDK to orchestrate five tools in sequence: cache_lookup, generate_sql, execute_sql, correct_sql, and cache_write.
>
> Agent definition
>
> The following code shows the complete agent setup. It imports the five tools, configures an Amazon Bedrock model, and creates the agent with a system prompt that injects dialect-specific SQL rules. This is the only file you need to modify to change the model, adjust tool behavior, or update the system prompt.
>
> from strands import Agent
>
> from strands.models.bedrock import BedrockModel
>
> from tools import cache_lookup, generate_sql, execute_sql, correct_sql, cache_write
>
> model = BedrockModel(
>
> model_id="us.anthropic.claude-sonnet-4-6",
>
> max_tokens=4096,
>
> )
>
> agent = Agent(
>
> model=model,
>
> tools=[cache_lookup, generate_sql, execute_sql, correct_sql, cache_write],
>
> system_prompt=SYSTEM_PROMPT,
>
> )
>
> System prompt engineering
>
> The system prompt sets the agent’s role, adds SQL dialect rules for the configured engine, and includes schema and business glossary context retrieved from the knowledge base. It also tells the agent to check the cache first, not to run DELETE, DROP, INSERT, UPDATE, or ALTER statements, and add a row limit unless the user asks otherwise. The full template is in src/prompts/system_prompt.txt.
>
> The {dialect_rules} block is populated at initialization based on the configured engine. For example, Amazon Redshift gets rules about DISTKEY/SORTKEY optimization and APPROXIMATE COUNT(DISTINCT ...) support. Snowflake gets rules about FLATTEN for semi-structured data and QUALIFY for window function filtering.
>
> The self-correcting loop
>
> This is the core differentiator. When execute_sql returns an error, the agent does not simply retry with the same query. It classifies the error into one of four categories and provides targeted correction context:
>
> @tool
>
> def correct_sql(error_message: str, failed_sql: str, attempt: int) -&gt; dict:
>
> """Classify the SQL error and generate a corrected query."""
>
> if attempt &gt; 3:
>
> return {"status": "max_retries", "message": "Failed after 3 correction attempts."}
>
> error_type = classify_error(error_message)
>
> correction_context = {
>
> "syntax": f"Fix the SQL syntax error: {error_message}",
>
> "schema": f"Column or table not found. Re-check the schema metadata. Error: {error_message}",
>
> "filter": f"Invalid filter value. Check valid values for this column. Error: {error_message}",
>
> "timeout": f"Query timed out. Simplify: remove subqueries, add tighter filters, or use approximate functions. Error: {error_message}",
>
> }
>
> return {
>
> "status": "retry",
>
> "error_type": error_type,
>
> "correction_hint": correction_context.get(error_type, error_message),
>
> "failed_sql": failed_sql,
>
> "attempt": attempt,
>
> }
>
> A small classifier matches common database error messages to one of the four categories (for example, “does not exist” maps to a schema error). See src/tools/correct_sql.py.
>
> On each retry, the agent receives the failed SQL, the classified error type, and a correction hint. The model uses this context to generate a corrected query rather than rephrasing the same mistake.
>
> Amazon Bedrock prompt caching
>
> The system prompt, which includes dialect rules, schema context, and tool definitions, is largely static across invocations. Amazon Bedrock prompt caching caches this prefix, so subsequent calls only send the variable portion (the user’s question and conversation history). Cached prefix tokens are billed at a lower rate than regular input tokens. See Amazon Bedrock pricing for current rates.
>
> Preparing the knowledge base
>
> The knowledge base stores your table metadata, the information the agent needs to write correct SQL. The quality of this metadata determines the quality of the generated queries. Garbage in, garbage out.
>
> Structuring metadata documents
>
> Each table gets its own metadata document. A good metadata document includes four sections:
>
> DDL — The CREATE TABLE statement, exactly as it runs on your engine.
>
> Column descriptions — One line per column explaining what it contains in business terms, beyond the data type alone.
>
> Sample values — Three to five representative values per column, especially for categorical columns and foreign keys.
>
> Business glossary — Domain-specific terms that analysts use, mapped to column names or filter values.
>
> For example, the metadata document for the counterparty_exposure table lists its CREATE TABLE statement, describes each column (region is one of AMER, EMEA, APAC, or LATAM, and risk_rating runs from AAA to D), gives sample values, and maps analyst terms to SQL (“total exposure” means SUM(notional_amount)). The repository includes a document for each table in the sample schema, in metadata/schemas/. To add your own tables, follow docs/adding_tables.md.
>
> Uploading and ingesting
>
> Upload the metadata documents to the knowledge base’s S3 data source and start an ingestion job, which embeds the documents into the Amazon S3 Vectors index. The scripts/sync_metadata.sh script does both steps.
>
> Verifying retrieval quality
>
> Before connecting the knowledge base to the agent, check that retrieval returns the right metadata for your expected questions. Call the Retrieve API for the knowledge base with a question such as “What tables contain counterparty exposure data?” and look at the top results. If the counterparty_exposure document isn’t near the top, improve the document’s structure or column descriptions.
>
> Implementing the semantic cache
>
> The semantic cache is the first layer the agent checks on every incoming question. It runs in two stages: a loose vector similarity search (stage 1, recall) followed by a low-cost LLM verification of the candidate (stage 2, precision), with a near-exact fast path that skips verification. A verified hit returns a stored answer without running the SQL-generation pipeline. A miss falls through to the knowledge base retrieval and SQL generation.
>
> Setting up the Valkey vector search index
>
> The cache stores each entry as a hash with the question, the SQL, the result, the final answer, and a 1,024-dimension embedding of the question. A vector index over the embedding field (FT.CREATE with the COSINE distance metric) makes these entries searchable. The agent creates the index on first use. See src/cache/semantic_cache.py.
>
> Cache lookup flow
>
> When a question arrives, the agent runs the two-stage lookup. Each step builds on the previous: normalizing the question improves similarity scores, the loose threshold helps make sure genuine paraphrases are not missed, and the Haiku verification gate helps prevent wrong cached answers from being served:
>
> Embed the (normalized) question using Amazon Titan Embeddings V2 (the same model used for knowledge base indexing). Light normalization, lowercasing and stripping a leading stem like “show me” or “what is”, lifts paraphrase similarity without changing meaning.
>
> Stage 1: retrieve the nearest cached question with a loose cosine threshold (0.70).
>
> Stage 2: decide. If the candidate’s similarity is ≥ 0.97, serve it immediately (near-exact fast path, no LLM call). Otherwise, ask Claude Haiku whether the two questions want the same answer. Serve only on a yes. Verification fails closed: an error is treated as a miss, so a cache fault does not serve a wrong answer.
>
> import numpy as np
>
> from strands import tool
>
> @tool
>
> def cache_lookup(question: str) -&gt; dict:
>
> """Two-stage cache check: loose vector recall, then LLM verification."""
>
> embedding = embed_question(question) # normalizes before embedding
>
> blob = np.array(embedding, dtype=np.float32).tobytes()
>
> results = cache.execute_command(
>
> "FT.SEARCH", "sql_cache_idx",
>
> f"*=&gt;[KNN 1 @question_embedding $vec AS score]",
>
> "PARAMS", "2", "vec", blob,
>
> "SORTBY", "score",
>
> "RETURN", "4", "question", "sql", "result", "score",
>
> "DIALECT", "2",
>
> )
>
> if results[0] == 0:
>
> return {"status": "miss"}
>
> hit = parse_search_result(results)
>
> similarity = 1 - float(hit["score"]) # Valkey returns distance
>
> if similarity &lt; RETRIEVE_THRESHOLD: # 0.70 - nothing close enough
>
> return {"status": "miss"}
>
> # Stage 2: near-exact fast path, else LLM verification gate.
>
> if similarity &gt;= EXACT_MATCH_THRESHOLD: # 0.97 - serve without an LLM call
>
> return {"status": "hit", "match_type": "exact", "similarity": similarity, **hit}
>
> if verify_match(question, hit["question"]): # Claude Haiku yes/no
>
> return {"status": "hit", "match_type": "verified", "similarity": similarity, **hit}
>
> return {"status": "miss"} # retrieved but not verified
>
> The verification call is deliberately small and strict. It names the trap words that embeddings miss:
>
> def verify_match(incoming: str, cached: str) -&gt; bool:
>
> """Ask Claude Haiku whether two questions want the same SQL answer."""
>
> prompt = (
>
> "You are a cache-match verifier for a Text-to-SQL system. Two questions "
>
> "match ONLY IF the exact same SQL query and answer would satisfy both. "
>
> "Watch for words that flip meaning: active vs inactive, top vs bottom, "
>
> "next vs last, collateralized vs uncollateralized, counts vs sums, and "
>
> f"different groupings.\nQuestion A: {incoming}\nQuestion B: {cached}\n"
>
> "Reply with exactly one word: YES or NO."
>
> )
>
> resp = bedrock.invoke_model(modelId=VERIFY_MODEL_ID, body=build_body(prompt))
>
> return read_text(resp).strip().upper().startswith("YES")
>
> Write-through pattern
>
> After a query runs successfully, the agent stores the question embedding, the SQL, the result, and the final answer. Each entry expires after a configurable time (CACHE_TTL_HOURS, 24 hours by default), so cached answers don’t outlive the data behind them. If some of your metrics change during the day, shorten the TTL or set one per query type. See src/tools/cache_lookup.py.
>
> Cache warming
>
> On day one, the cache is empty and every question is a miss. To get value right away, run scripts/warm_cache.py with the 50–100 most common questions from your query logs.
>
> The script generates SQL for each question, executes it, and writes the answer to the cache. Warming seeds the cache so the first real questions can match a stored entry instead of all missing on a cold start. The realized hit rate depends entirely on how repetitive and paraphrase-heavy your traffic is. Measure it against your own query logs rather than assuming a fixed rate.
>
> Running the agent on Amazon Bedrock AgentCore runtime
>
> AgentCore runtime hosts the agent as a managed, serverless endpoint and

## 来源说明

当前保存的是 RSS 或来源节选，不代表原文全文。请以原始来源为准。

> 本页只呈现已保存的来源证据，不包含基于缺失正文的扩展推断。
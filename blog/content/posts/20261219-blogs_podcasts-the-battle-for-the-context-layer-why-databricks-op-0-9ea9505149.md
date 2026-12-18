---
title: "The Battle for the Context Layer: Why Databricks Open-Sourced Unity Ontology"
date: 2026-12-19T02:07:16+08:00
draft: false
entry_kind: "auto"
tags: ["AI Agent", "博客与播客", "来源快报"]
categories: []
source: "blogs_podcasts"
content_mode: "interpreted_brief"
publication_tier: "C+"
source_capture_mode: "excerpt"
source_snapshot_sha256: "sha256:14bf7625f6b385b104c035f4c20dc574df0c722759b300ba76e78147a6df51e9"
source_payload_sha256: "sha256:ff9ae3b87dedecf2db82923fff4fcee349d7a8aeb3aeae1bbc41bdd4c530de78"
observation_id: obs_9ea9505149d7f4a81493f87c833ba6a78cafb90659ad88b8ecea5d82048f8aa4
event_id: evt_ee51dd32e8dc84ec23865191fc621f1ace3789d28a8a2a31e32069857b9e9c54
revision_id: rev_60a75fd04d579c2d45d9f6e46989a06a73efe7c48071b8582b6449d449e640eb
source_published_at: 2026-12-18T17:59:00Z
first_seen_at: 2026-12-18T18:06:06.714622Z
timestamp_confidence: feed
lineage_relation: original
extractor_version: "source-contract-v1"
discovery_method: "rss_excerpt"
source_completeness: "partial"
source_is_truncated: false
source_support: 1.0
source_title_chars_original: 76
interpretation_sha256: "sha256:fe80db27fec13c124a0d66d113b3c8140776d2d165518d84c3084e10a281e4e3"
description: "Databricks 开源了 Unity Ontology，将其定位为面向企业数据的开放、可治理上下文层，并计划与 Genie、Unity Catalog OSS、Ontology Manager、MCP 及相关 API 协同工作。它通过组织结构、知识引用关系等信息，帮助智能体理解企业业务语境。"
external_url: https://latent.space/p/databricks-unity-ontology
parent_observation_id: null
last_seen_at: 2026-12-18T18:06:06.714622Z
---

## 基本信息

- **来源**: blogs_podcasts
- **原始来源**: [https://latent.space/p/databricks-unity-ontology](https://latent.space/p/databricks-unity-ontology)
- **发布域名**: latent.space

## 要点解读

### 这是什么
Databricks 开源了 Unity Ontology，将其定位为面向企业数据的开放、可治理上下文层，并计划与 Genie、Unity Catalog OSS、Ontology Manager、MCP 及相关 API 协同工作。它通过组织结构、知识引用关系等信息，帮助智能体理解企业业务语境。

### 用在哪里
适用于企业搭建跨数据源、办公协作渠道与组织知识的智能体应用，例如让 Genie 汇总业务数据和 Slack 讨论、起草沟通内容，或让其他智能体通过 MCP 接入 Unity Ontology。数据治理、上下文管理和企业 AI 平台团队也可据此评估其集成方式。

### 可以推断的
- 推测：将上下文层纳入开放治理体系，可能降低企业接入多种智能体和扩展自有知识的门槛。
- 推测：在基础模型能力逐渐趋同的情况下，企业业务数据、组织关系和知识权威性可能成为智能体应用的重要差异点。

## 来源摘要/节选

> This week Databricks announced the open-sourcing of Unity Ontology, a context layer for data that was previously known as Genie Ontology. This follows on from last month’s release of a new version of Genie, the company’s “always-on, autonomous agent for enterprise work.”
>
> Databricks also announced $4 billion in strategic funding at a $236B valuation. For a company that initially began in the big data era of the 2010s, it has been growing remarkably well in the AI era — it’s surpassed an $8 billion revenue run-rate, an increase of more than 70% year-over-year.
>
> Crucially, Databricks says the latest funding will be used to advance Genie and Unity Ontology, an indication that Databricks is going all-in on enterprise agents. This is no longer just a data lakes company!
>
> Unity Ontology architecture; diagram by Databricks
>
> To understand how Genie and Unity Ontology work together, we spoke with Genie product lead, Ken Wong.
>
> Using Genie and Unity Ontology
>
> When Wong starts every work day, he does a “vibe check” with his agent. Because Genie is connected to Databricks’ product usage data and Slack, it will correlate business data with Slack conversations — across both internal channels and external discussions with customers.
>
> “Over the last…let’s call it three months, [Genie] has developed this understanding of how these conversations map to individuals and topics that I care about,” he explained. “And it'll actually draft up emails and Slacks for me to go ping different groups inside the organization about these different hot topics.”
>
> He joked that Genie is more articulate than him, but more importantly “has a much more complete view of the business than I do.”
>
> That wider view is courtesy of Unity Ontology.
>
> The Databricks “Data + AI Platform”; diagram via Databricks website
>
> Databricks describes Unity Ontology as “an open, governed context layer that every business can own.”
>
> On the open sourcing, Databricks stated that an initial implementation of Unity Ontology has been released “on a branch in Unity Catalog OSS,” the company’s existing governance platform. The two products together “bring data, AI, and enterprise context under one open governance model.”
>
> Also part of the overall package is Ontology Manager (the control plane), the Unity Ontology MCP, and various APIs. Databricks plans to support ontology import and export in formats including RDF, OWL, OKF and Apache Ossie.
>
> The context layer market
>
> Back in June, we had Databricks cofounders Matei Zaharia and Reynold Xin on the podcast to discuss how the company is moving beyond the lakehouse into a full data-and-AI operating system. That was shortly after Genie Ontology was launched, alongside Genie One, which expanded the original Genie beyond conversational analytics.
>
> Since that time, Databricks has become more focused on the context layer. After noting customer feedback on the initial releases in June, Databricks clearly saw an opportunity for its software to be a central hub for AI data and agents. Per CEO Ali Ghodsi’s tweet this week, that eventually led to the decision to open source the ontology.
>
> When announcing Unity Ontology, CTO Zaharia wrote that “context layers are increasingly the bottleneck for enterprise AI and are so important that we believe they will need to be open and easily extendable by every company.”
>
> The fact that Databricks is open-sourcing its context layer is a hint that this is already a competitive market. Snowflake, Palantir, Microsoft and NVIDIA offer the closest comparisons to Databricks’ Unity Ontology. Of these, only NVIDIA has also open-sourced its product.
>
> But as the table below shows, the context layer market is broader. Atlassian’s Teamwork Graph, for example, focuses on connecting work across apps.
>
> This market will continue to heat up as the AI era matures. That’s because as frontier AI models become more and more interchangeable, it’s not just the harness layer that businesses will want to swap out or customize. It’ll be the context layer, too. Especially since managing your business data will be a key differentiator in enterprise AI.
>
> The Unity Ontology approach to context layers
>
> Of all Databricks’ competitors, the one most associated with ontologies is Palantir. Fundamentally, Palantir aims to build a “digital twin” of how a business operates. Whereas Databricks’ Unity Ontology is more like a self-updating knowledge base, which both Genie and external agents can use.
>
> View post on X ↗
>
> How Unity Ontology gathers and manages contextual data has similarities to Google’s search engine. Like Google with its PageRank algorithm, Unity Ontology automatically learns organizational knowledge and ranks its authority. Rather unimaginatively, Databricks named its system OntoRank. Just like its namesake, OntoRank ranks pieces of information based in part on how much they’re referenced and used.
>
> There are differences. When ranking a piece of data, OntoRank takes into account its organizational context.
>
> “So we support, natively, concepts like an organizational hierarchy,” said Wong, “so that we know not only is this person authoritative because they're heavily referenced, [but that] any knowledge derived from their works is authoritative by virtue of their position in the organization.”
>
> Unity Catalog; via Databricks GitHub
>
> Team members can also manually curate certain types of knowledge — such as “domains” and “pages.”
>
> Why use Genie instead of another agent?
>
> Wong described Genie plus the context layer as “sort of giving me tentacles into the business that I otherwise wouldn't have.”
>
> But the agent part doesn’t have to be Genie. Any agent can connect to Unity Ontology via MCP. That’s part of the reason why Databricks changed the name from Genie Ontology to Unity Ontology, because it “now goes beyond Genie to power agents from any vendor.”
>
> Diagram via Databricks
>
> That said, Databricks would obviously prefer you to use Genie. According to Wong, other agents aren’t as good at reasoning about enterprise data.
>
> “The current agents that are out there just aren't very good at some of the tasks,” he said.
>
> In Wong’s view, the key to agents' reasoning on business data is “understanding the translation between what the user is saying and how that maps to [how] the data is packaged and represented inside the system.”
>
> There can also be issues with connecting to data systems inside an organization — authorization, permissions, and so on.
>
> Wong claimed that Genie, on the other hand, reasons about an organization’s data “by leveraging context and respecting all the governance and data policies that you have in place.”
>
> View post on X ↗
>
> So the battle for the context layer in the enterprise is about more than ontologies. It’s also about how agents can reason with that context.
>
> That makes open-sourcing its context layer even more strategically smart for Databricks. It may never win the agents battle inside a particular organization (especially competing against the likes of Anthropic and OpenAI). But if Unity Ontology is the context layer, then Databricks becomes the AI data hub for that organization.

## 来源说明

当前保存的是 RSS 或来源节选，不代表原文全文。请以原始来源为准。

> 「要点解读」由 AI Stack 依据上方已保存内容整理，不代表来源的完整表述；标注「推测：」的判断来自编辑，不是来源陈述。
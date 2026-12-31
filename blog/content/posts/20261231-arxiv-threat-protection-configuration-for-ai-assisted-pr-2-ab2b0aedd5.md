---
title: "Threat Protection Configuration for AI-Assisted Programming"
date: 2026-12-31T18:50:50+08:00
draft: false
entry_kind: "auto"
tags: ["AI 编程", "cs.HC", "ArXiv", "来源快报"]
categories: ["编程与工具"]
source: "arxiv"
content_mode: "source_brief"
publication_tier: "C"
source_capture_mode: "abstract"
source_snapshot_sha256: "sha256:f35fe7aa114e173fb32c3dc2e8fd1fecc702ccda47d1089376123f20f98c4fca"
source_payload_sha256: "sha256:6db8756caa53eacae15288173e28ef10c31604cb7680903c28b35cb3f64158d2"
observation_id: obs_ab2b0aedd5564bb5e90e1b627d68779ce0ef99888dfd45b8fc459bb8768a96f2
event_id: evt_04f8134928b08e9ac74dd5520c59218465980b7e24c80ec91c9c2f497520c46e
revision_id: rev_ef8318f0f3532ed75565ad4ad86e9445f049a8b7c0fb9072d5a34f140f748a86
source_published_at: 2026-12-30T18:58:26Z
first_seen_at: 2026-12-31T10:49:54.426039Z
timestamp_confidence: publisher
lineage_relation: original
extractor_version: "source-contract-v1"
discovery_method: "arxiv_api"
source_completeness: "abstract_only"
source_is_truncated: false
source_support: 1.0
source_title_chars_original: 59
description: "当前保存的是来源摘要，不代表论文全文。请以原始来源为准。"
external_url: http://arxiv.org/abs/2612.49152v1
scenarios: ["AI 编程"]
reading_hint: {"digest": "8163ab2008ed83b16f34ba6992aec64c08e5a1b8efc8efd07bebf89521ff57fd", "spans": [[525, 171]], "outline": {"method": [525, 171], "result": [1423, 169]}, "article": {"version": "source-article-v1", "spans": [[0, 199], [200, 178], [379, 145], [525, 171], [697, 259], [957, 222], [1180, 78], [1259, 163], [1423, 169]], "breaks": [2, 4, 6, 9], "relations": [[4, "method", 100, 12], [8, "method", 38, 7]], "perspective": {"key": "expert_consent", "rows": [4, 5], "digest": "5aad78697eab5052367f8704ede304df182a831c63265ec6a24ed6dc6aabff3f"}, "adapter": "105ea1038dd724636463545696d66e5c67001096ce485e90fd1467e1eeaefb18", "digest": "0552cad7eeee0f6c63a3889d6d99d34372b55bf4cf58f89c5fd7e8426f434fb2"}}
parent_observation_id: null
last_seen_at: 2026-12-31T10:49:54.426039Z
---

## 基本信息

- **来源**: arxiv
- **原始来源**: [http://arxiv.org/abs/2612.49152v1](http://arxiv.org/abs/2612.49152v1)
- **发布域名**: arxiv.org
- **分类**: cs.HC
- **作者**: Chao Zhang、Abe Davis

## 来源摘要/节选

> AI coding assistants reduce programming effort, but over-reliance on them can bypass the attention, understanding, and judgment that programmers would otherwise exercise when writing code themselves. A programmer prompting an AI may reasonably want to finish the task at hand with little effort, even when longer-term goals, such as learning and software quality, call for more. Other stakeholders, such as instructors, mentors, and team leads, often share these goals but have little direct control over how the AI is used. We investigate how stakeholders can articulate their concerns as threat models and use them to configure AI coding assistants with protections for those longer-term goals. Through a three-stage design process involving a survey, co-design sessions, and expert interviews, we developed Threat Protection Configurations (TPCs), a framework in which stakeholders define threat models and connect them with interventions and responses. Our design process identified two classes of threats: knowledge threats, which concern what programmers should retain or understand, and implementation threats, which concern software properties that demand human judgment. We operationalized these findings in a toolkit for authoring and testing TPCs. In a first-use study, 12 participants built threat models from their goals, prior problems, workflow boundaries, and ways programmers might circumvent protections. The results suggest that stakeholders can use TPCs to express context-dependent protections, while also revealing deployment challenges around circumvention and privacy.

## 来源说明

当前保存的是来源摘要，不代表论文全文。请以原始来源为准。

> 本页只呈现已保存的来源证据，不包含基于缺失正文的扩展推断。
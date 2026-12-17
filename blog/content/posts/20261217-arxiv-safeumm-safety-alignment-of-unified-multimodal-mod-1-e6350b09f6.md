---
title: "SafeUMM: Safety Alignment of Unified Multimodal Models with Learned Refinement and Utility-Aware Rewards"
date: 2026-12-17T08:57:56+08:00
draft: false
entry_kind: "auto"
tags: ["计算机视觉", "Prompt 工程", "cs.CV", "ArXiv", "来源快报"]
categories: []
source: "arxiv"
content_mode: "source_brief"
publication_tier: "C"
source_capture_mode: "abstract"
source_snapshot_sha256: "sha256:f4c6750c42a6feea46264277c1ad1cd94fca66eb618536cede9110d06ec8b8cb"
source_payload_sha256: "sha256:37c8d66a27c343133f97e0d846a4e67f5614ce2a919d3c0fba92bfc9eab172f8"
observation_id: obs_e6350b09f683f243db1e29a1a7c612802b4f7a4e91f5e022422d67a47a224a3b
event_id: evt_517e4349340ec494e6133742550ed61047f189d3d6dd1a7bd9c147ac637a8eec
revision_id: rev_ed7231bbb0154a0511cf2d3054622c6075fee2c37b294a75c2e00517587c8cb5
source_published_at: 2026-12-15T18:58:43Z
first_seen_at: 2026-12-17T00:56:24.034556Z
timestamp_confidence: publisher
lineage_relation: original
extractor_version: "source-contract-v1"
discovery_method: "arxiv_api"
source_completeness: "abstract_only"
source_is_truncated: false
source_support: 1.0
source_title_chars_original: 104
description: "当前保存的是来源摘要，不代表论文全文。请以原始来源为准。"
external_url: http://arxiv.org/abs/2612.25141v1
parent_observation_id: null
last_seen_at: 2026-12-17T00:56:24.034556Z
---

## 基本信息

- **来源**: arxiv
- **原始来源**: [http://arxiv.org/abs/2612.25141v1](http://arxiv.org/abs/2612.25141v1)
- **发布域名**: arxiv.org
- **分类**: cs.CV
- **作者**: Viet Nguyen、Chi Tran、Anh Nguyen 等

## 来源摘要/节选

> Unified multimodal models (UMMs) integrate multimodal understanding and image generation within a single model, but improving safety across both capabilities while preserving utility remains challenging. Our analysis shows that directly optimizing both tasks with GRPO and safety rewards improves understanding safety but does not improve image safety, whereas zero-shot prompt rewriting improves image safety but weakens generation quality on benign prompts. We propose SafeUMM, a safety alignment framework for UMMs that combines learned prompt refinement with utility-aware reward design. SafeUMM uses the model's understanding ability to rewrite harmful generation requests into safer alternatives before image synthesis, while leaving benign requests unchanged. To guide this process, we design rewards that balance safety with helpfulness, preservation of benign intent, and image faithfulness. These rewards discourage the model from achieving safety by discarding useful content. Understanding, refinement, and generation are jointly optimized with GRPO using separate advantages for each branch. Experiments on Janus-Pro and BAGEL show that SafeUMM improves safety in both understanding and generation while largely preserving their general capabilities.

## 来源说明

当前保存的是来源摘要，不代表论文全文。请以原始来源为准。

> 本页只呈现已保存的来源证据，不包含基于缺失正文的扩展推断。
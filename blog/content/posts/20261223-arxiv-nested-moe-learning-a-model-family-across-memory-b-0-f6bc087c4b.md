---
title: "Nested-MoE: Learning a Model Family Across Memory Budgets from One Pretrained MoE"
date: 2026-12-23T15:15:01+08:00
draft: false
entry_kind: "auto"
tags: ["Prompt 工程", "cs.LG", "ArXiv", "来源快报"]
categories: []
source: "arxiv"
content_mode: "interpreted_brief"
publication_tier: "C+"
source_capture_mode: "abstract"
source_snapshot_sha256: "sha256:6e103701ac9f73d068c331789c55f6f05c6b8c561ba6dac0f61bf7de682e5636"
source_payload_sha256: "sha256:805f92f28b7705799e6e92c0a30e6270a15861f055f412eee1eaba5234731189"
observation_id: obs_f6bc087c4b1646c838215cfe19d17972dbf937b52bdeff84f19975a7f58dee3d
event_id: evt_4a105a817809c15df17946e7907dbbcec1f663417201c8ee75c582bec89a1059
revision_id: rev_80bad892ee4541a3ed440677d848dcd420d4988d435face59ea94c98101833fa
source_published_at: 2026-12-22T18:59:11Z
first_seen_at: 2026-12-23T07:13:22.798953Z
timestamp_confidence: publisher
lineage_relation: original
extractor_version: "source-contract-v1"
discovery_method: "arxiv_api"
source_completeness: "abstract_only"
source_is_truncated: false
source_support: 1.0
source_title_chars_original: 81
interpretation_sha256: "sha256:c091fcffcaadf9bfd04552c3a5fba40837e2f05b3145b51e50e84c1692fe9621"
description: "Nested-MoE 是一个两阶段轻量框架，把一个预训练好的 MoE 模型改造为严格嵌套的一系列「完整专家子模型」，使其能适配不同显存预算，而不必为每个档位单独训练检查点。"
external_url: http://arxiv.org/abs/2612.37744v1
parent_observation_id: null
last_seen_at: 2026-12-23T07:13:22.798953Z
---

## 基本信息

- **来源**: arxiv
- **原始来源**: [http://arxiv.org/abs/2612.37744v1](http://arxiv.org/abs/2612.37744v1)
- **发布域名**: arxiv.org
- **分类**: cs.LG
- **作者**: Chongjun Tu、Wei Cheng、Peng Ye 等

## 要点解读

### 这是什么
Nested-MoE 是一个两阶段轻量框架，把一个预训练好的 MoE 模型改造为严格嵌套的一系列「完整专家子模型」，使其能适配不同显存预算，而不必为每个档位单独训练检查点。

### 用在哪里
适合需要在同一份多模态 MoE 权重上做分级部署、显存受限推理或模型压缩的团队，文中在 Qwen、GLM、DeepSeek 等七个骨干、九个基准上做了评测。

### 可以推断的
- 推测：嵌套结构若确实保持了专家完整性，推理时可直接按显存档位裁剪加载权重，省去为每档重新训练的开销。
- 推测：这类「一份权重、多种容量」的方案对端侧与多租户部署较有吸引力，但文中提到的收益主要来自特定骨干与基准，其他模型上的迁移性仍需验证。

## 来源摘要/节选

> Mixture-of-experts (MoE) models activate few experts per token yet keep all routed experts in memory, so one fixed checkpoint cannot serve diverse memory budgets. Training separate checkpoints per tier multiplies storage, whereas width-sliced supernets distort pretrained projections, one-shot pruners break reasoning closure, and conventional joint distillation can disrupt correct predictions at smaller budgets. We present Nested-MoE, a lightweight two-stage framework that adapts one pretrained MoE into a strictly nested family of intact-expert sub-models across memory budgets. First, recalibrated backward expert ordering removes intact experts across memory boundaries using signed cross-expert interactions, refreshed layer inputs, and ending-position retention to preserve reasoning closure. Second, verifier-protected joint distillation trains pairs of sub-models on the same offline teacher responses. When the smaller sub-model passes verification, we block the larger sub-model's direct weight gradients on their overlapping routed experts for that prompt. Across seven multimodal MoE backbones (Qwen, GLM, and DeepSeek) and nine benchmarks, Nested-MoE achieves higher average accuracy than static expert pruning baselines before recovery, exceeds width-sliced supernets by 10 to 36 points after recovery, and surpasses Sandwich KD on six models. For example, at half capacity, Qwen3.5-35B-A3B retains 97.1% of teacher accuracy with 45.9% less BF16 weight memory, and DeepSeek-V4.1-Flash retains 98.4% with 134.5 GiB (28.8%) less memory. Our code is publicly available at https://github.com/Transl9/Nested-MoE and our models at https://huggingface.co/collections/Transl/nested-moe.

## 来源说明

当前保存的是来源摘要，不代表论文全文。请以原始来源为准。

> 「要点解读」由 AI Stack 依据上方已保存内容整理，不代表来源的完整表述；标注「推测：」的判断来自编辑，不是来源陈述。
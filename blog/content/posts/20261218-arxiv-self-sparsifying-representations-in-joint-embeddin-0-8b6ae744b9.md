---
title: "Self-Sparsifying Representations in Joint-Embedding Predictive Architectures"
date: 2026-12-18T20:42:03+08:00
draft: false
entry_kind: "auto"
tags: ["计算机视觉", "cs.CV", "ArXiv", "来源快报"]
categories: []
source: "arxiv"
content_mode: "interpreted_brief"
publication_tier: "C+"
source_capture_mode: "abstract"
source_snapshot_sha256: "sha256:2af0be50c06ec79367ada8ef651cbf9df34f817981f12f3b0d65a92be1f7c290"
source_payload_sha256: "sha256:4e6d49c5e8ab5d62f25df57568fda9f447bfcbe032471ac11a8c76cc8f326695"
observation_id: obs_8b6ae744b966b638be4d162da23f974af0c9f4a471e128c4d961c515ab8d32ec
event_id: evt_771b50c74efc8f83c7a140d51cd4f4ac44b0277fbd60440b052f20890ebb2289
revision_id: rev_4e5a7f89385ead204b46f6bd988592d061b001ea610345890f831c5bd32fde06
source_published_at: 2026-12-17T18:59:58Z
first_seen_at: 2026-12-18T12:40:56.727789Z
timestamp_confidence: publisher
lineage_relation: original
extractor_version: "source-contract-v1"
discovery_method: "arxiv_api"
source_completeness: "abstract_only"
source_is_truncated: false
source_support: 1.0
source_title_chars_original: 76
interpretation_sha256: "sha256:55047782b12db186dd5fd723714af64d83cc5fab20cc5e37d31ba0311f25e080"
description: "论文提出自稀疏化的联合嵌入预测架构 S²-JEPA，通过根据损失曲率和编码密度动态调整稀疏化与优化强度，缓解极高稀疏表示下因梯度变小、特征形成受阻而导致的性能下降。该方法无需标签或参考训练运行。"
external_url: http://arxiv.org/abs/2612.29447v1
parent_observation_id: null
last_seen_at: 2026-12-18T12:40:56.727789Z
---

## 基本信息

- **来源**: arxiv
- **原始来源**: [http://arxiv.org/abs/2612.29447v1](http://arxiv.org/abs/2612.29447v1)
- **发布域名**: arxiv.org
- **分类**: cs.CV
- **作者**: Shravan Venkatraman、Abdelrahman Shaker、Rao Muhammad Anwer 等

## 要点解读

### 这是什么
论文提出自稀疏化的联合嵌入预测架构 S²-JEPA，通过根据损失曲率和编码密度动态调整稀疏化与优化强度，缓解极高稀疏表示下因梯度变小、特征形成受阻而导致的性能下降。该方法无需标签或参考训练运行。

### 用在哪里
它适用于联合嵌入预测架构中的稀疏表示学习，可用于图像分类、冻结编码器与稀疏投影器评估、迁移学习和近邻检索。对于关注存储占用与相似性检索效率的应用，也具有参考价值。

### 可以推断的
- 推测：在极高稀疏度下，固定稀疏程度可能使早期优化成为瓶颈，按训练状态自适应调整稀疏化更有利于形成有效特征。
- 推测：如果稀疏编码还能维持较好精度，那么表示存储与检索索引的缩减，可能为资源受限或大规模检索场景带来实际收益。

## 来源摘要/节选

> Rectified LpJEPA enables direct control over representation sparsity in joint-embedding predictive architectures (JEPA), yet its performance degrades as representations approach extreme sparsity. We show that much of this degradation is an optimization cost rather than a limit of the sparse code, as aggressive sparsity shrinks gradients and limits early formation of informative features. We therefore introduce S$^2$-JEPA, a self-sparsifying JEPA that paces sparsification from loss curvature and corrects optimization strength from code density, adapting both throughout learning without labels or reference runs. At $\sim 96\%$ sparsity, reference-free S$^2$-JEPA improves frozen encoder and sparse projector accuracy over fixed-sparse training by up to $14.4$ and $14.5$ points, and exceeds its dense counterpart on CIFAR-100 and STL-10, while retaining $97.2\%$ of its accuracy on ImageNet-100. On ImageNet-1K, it improves encoder accuracy by $10.0$ points over fixed-sparse training at the same $95\%$ sparsity, with gains consistent across ResNet and ViT backbones and four optimizers. Pretrained on CIFAR-100, S$^2$-JEPA improves mean transfer accuracy across five datasets by $8.7$ points over fixed-sparse training, matches dense transfer accuracy, and outperforms dense JEPA codes in nearest-neighbor retrieval while using $12\times$ less storage. On the full ImageNet-1K gallery, its codes enable $11.4\times$ faster exact search on CPU and $3.1\times$ faster on GPU, with a $10\times$ smaller index.

## 来源说明

当前保存的是来源摘要，不代表论文全文。请以原始来源为准。

> 「要点解读」由 AI Stack 依据上方已保存内容整理，不代表来源的完整表述；标注「推测：」的判断来自编辑，不是来源陈述。
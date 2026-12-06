---
title: "Self-Reinforcing Creativity in Diffusion Generative Models"
date: 2026-12-07T05:53:18+08:00
draft: false
entry_kind: "auto"
tags: ["生成式 AI", "计算机视觉", "cs.CV", "ArXiv", "来源快报"]
categories: []
source: "arxiv"
content_mode: "interpreted_brief"
publication_tier: "C+"
source_capture_mode: "abstract"
source_snapshot_sha256: "sha256:2dd460503425b76e2f50889f6cf346e902e0123ee3584502adca6bfb96b67550"
source_payload_sha256: "sha256:9ffaac74eb56006ae7109cae89fa2bd4c9f0ee1500f553118b14a87c4ce4b6df"
observation_id: obs_e765f39302a266a77984cb2ffa62fbdb1600070abe2c31ab80b5dfc6cab95033
event_id: evt_c42c789986593eb07662d0f16218b7d081e3e9ec6b389f9f6c3d750bc3b17ed8
revision_id: rev_9594a07c6720952e44f852841da4b6fd630a525aa9eb67cd6e0616d9ea75a235
source_published_at: 2026-12-03T18:58:47Z
first_seen_at: 2026-12-06T21:51:55.014296Z
timestamp_confidence: publisher
lineage_relation: original
extractor_version: "source-contract-v1"
discovery_method: "arxiv_api"
source_completeness: "abstract_only"
source_is_truncated: false
source_support: 1.0
source_title_chars_original: 58
interpretation_sha256: "sha256:29964b3809a4e87dc820a340bbbfb811d56f438bcf1eba7ffc5ef27a67e83d95"
description: "这项研究提出一种扩散模型微调方法：用模型自身计算的感知距离奖励新颖输出，同时用 KL 约束保持原有分布，从而在维持图像质量的同时扩大生成范围。该方法无需外部监督或奖励函数，也可接入现有的扩散模型强化学习后训练流程。"
external_url: http://arxiv.org/abs/2612.06302v1
parent_observation_id: null
last_seen_at: 2026-12-06T21:51:55.014296Z
---

## 基本信息

- **来源**: arxiv
- **原始来源**: [http://arxiv.org/abs/2612.06302v1](http://arxiv.org/abs/2612.06302v1)
- **发布域名**: arxiv.org
- **分类**: cs.CV
- **作者**: Maya Vishnevsky、Shelly Golan、Guy Ohayon 等

## 要点解读

### 这是什么
这项研究提出一种扩散模型微调方法：用模型自身计算的感知距离奖励新颖输出，同时用 KL 约束保持原有分布，从而在维持图像质量的同时扩大生成范围。该方法无需外部监督或奖励函数，也可接入现有的扩散模型强化学习后训练流程。

### 用在哪里
适用于希望增强图像生成新颖性、又尽量保留预训练模型质量和结构一致性的研究与开发场景。实验覆盖二维分布、无条件图像生成以及大规模文本到图像生成。

### 可以推断的
- 推测：该方法可能适合需要在固定模型上增加生成多样性、减少典型样本重复的研究任务。
- 推测：若现有后训练方法遵循 KL 正则化奖励目标，迁移该方法时可能不需要专门设计新的奖励机制。

## 来源摘要/节选

> Creativity is commonly understood as the production of content that is both novel and meaningful. While existing diffusion models can synthesize images that appear to generalize beyond the training data, their creative capacity remains limited. In this paper, we present a method for fine-tuning a diffusion model to generate highly creative image samples that extend beyond its initial output distribution. This is achieved by rewarding the model for generating images that are perceptually distant from its original outputs, using a distance function derived from the model itself. At the same time, we keep its distribution close to the pre-trained one through a KL penalty. Despite using no external supervision or reward functions, our model preserves the pre-trained model's image quality while producing highly novel samples. We further show that existing reinforcement-learning methods for diffusion-model post-training can fine-tune such models directly, as they optimize KL-regularized reward objectives of the same form. These off-the-shelf methods can therefore use the model's own novelty signal to amplify its creative capacity, making the process self-reinforcing. We demonstrate our method across settings ranging from a simple two-dimensional distribution and unconditional MNIST generation to a large-scale text-to-image model. Across these domains, the fine-tuned models produce outputs that depart from the typical generations of their pretrained counterparts while preserving coherent structure. The resulting models generate such outputs through standard sampling, eliminating the need for per-sample optimization or specialized inference-time steering.

## 来源说明

当前保存的是来源摘要，不代表论文全文。请以原始来源为准。

> 「要点解读」由 AI Stack 依据上方已保存内容整理，不代表来源的完整表述；标注「推测：」的判断来自编辑，不是来源陈述。
---
title: "Executable annotations of SAE features"
date: 2026-12-20T01:39:14+08:00
draft: false
entry_kind: "auto"
tags: ["大语言模型", "cs.LG", "ArXiv", "来源快报"]
categories: []
source: "arxiv"
content_mode: "interpreted_brief"
publication_tier: "C+"
source_capture_mode: "abstract"
source_snapshot_sha256: "sha256:c3843f9c96c9b837bf092867d8ed39e0ad58024b4a5a09d545be17c267d00dd2"
source_payload_sha256: "sha256:2c9e8e2b7bfde2ddc1333724b9661a6c0f313ebe778dc9a2eff593341ef0913f"
observation_id: obs_5f96d054621b6b91e8302ec76a32c48c0cdc3b2d4ab39d406e56c3dc7fa244d0
event_id: evt_36d871f7801481c3a78c2a6ceedd90378990d4cdb90c096169c6e9bbc9834459
revision_id: rev_629a4d5ab7b9fe42af02b44fb3efebc39dab235092b579a44cf44719fcc9fb49
source_published_at: 2026-12-17T18:56:59Z
first_seen_at: 2026-12-19T17:37:29.665421Z
timestamp_confidence: publisher
lineage_relation: original
extractor_version: "source-contract-v1"
discovery_method: "arxiv_api"
source_completeness: "abstract_only"
source_is_truncated: false
source_support: 1.0
source_title_chars_original: 38
interpretation_sha256: "sha256:f01af014d8a844fcd34072222ee2cee02fca1de7e58f1003033f6e9689bca243"
description: "这项工作把稀疏自编码器（SAE）特征的描述转化为可执行标注：用单调线性阈值函数学习 token 及其上下文中的触发条件，并在真实文本上直接检测。标注结果优于大语言模型生成的特征描述，在自然低频触发条件下优势更明显。"
external_url: http://arxiv.org/abs/2612.29416v1
parent_observation_id: null
last_seen_at: 2026-12-19T17:37:29.665421Z
---

## 基本信息

- **来源**: arxiv
- **原始来源**: [http://arxiv.org/abs/2612.29416v1](http://arxiv.org/abs/2612.29416v1)
- **发布域名**: arxiv.org
- **分类**: cs.LG
- **作者**: Aditya N. Singh

## 要点解读

### 这是什么
这项工作把稀疏自编码器（SAE）特征的描述转化为可执行标注：用单调线性阈值函数学习 token 及其上下文中的触发条件，并在真实文本上直接检测。标注结果优于大语言模型生成的特征描述，在自然低频触发条件下优势更明显。

### 用在哪里
可用于构建和评估 SAE 特征字典、区分平衡评测难以分辨的特征层次，以及分析模型内部的多语言概念、模板和叠加现象。该方法也适用于蛋白语言模型的序列表示，用于识别结构相关模式。

### 可以推断的
- 推测：对于需要同时兼顾描述准确性与实际触发频率的特征分析，可执行标注可能比单纯的平衡准确率评估更实用。
- 推测：将这种方法迁移到新的 SAE 字典或生物序列模型，可能有助于获得可验证、可部署的特征检测器。

## 来源摘要/节选

> Sparse autoencoder (SAE) features are used in practice through their descriptions. While features fire at a prevalence of $10^{-4}$, LLM descriptions are evaluated on balanced accuracy. Rescored at natural prevalence, descriptions collapse to 0.01-0.05 $F_1$ and describe concepts that are 40-200$\times$ more prevalent than the feature. In this work, we show that annotating a feature is equivalent to learning a Boolean function over the one-hot encoding of a token and its context. We annotate every feature of three GemmaScope dictionaries by learning this function using a monotone linear threshold function (LTF) over (offset, token) literals, and evaluate it directly as a per-token detector on held-out text. These annotations outscore LLM descriptions on the field's own benchmarks, and score $\sim$5-24$\times$ higher at natural prevalence. Scored at this scale, the dictionary resolves into strata that balanced evaluation cannot distinguish, and the LTF weights expose multilingual concepts, boilerplate templates, and superposition directly. Applied without modification to a protein language model, the same method recovers established structural motifs such as zinc-finger spacing, Kelch repeats, and P-loop motifs from sequence-only representations. 147k features across the three Gemma dictionaries are annotated and evaluated in 7 hours on one quad-GH200 node, with no LLM in the pipeline. Code and annotations available at: https://github.com/ansingh1214/feature-dissection.

## 来源说明

当前保存的是来源摘要，不代表论文全文。请以原始来源为准。

> 「要点解读」由 AI Stack 依据上方已保存内容整理，不代表来源的完整表述；标注「推测：」的判断来自编辑，不是来源陈述。
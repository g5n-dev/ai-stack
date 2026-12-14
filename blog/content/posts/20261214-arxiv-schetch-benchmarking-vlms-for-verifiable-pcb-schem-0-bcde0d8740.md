---
title: "SCHetch: Benchmarking VLMs for Verifiable PCB Schematic Reconstruction from Images"
date: 2026-12-14T13:05:11+08:00
draft: false
entry_kind: "auto"
tags: ["大语言模型", "计算机视觉", "cs.CV", "ArXiv", "来源快报"]
categories: []
source: "arxiv"
content_mode: "interpreted_brief"
publication_tier: "C+"
source_capture_mode: "abstract"
source_snapshot_sha256: "sha256:c9a44efddf708a923e14e23e3aab8c8b1b762d466a73ebff9aa09ef743e5621f"
source_payload_sha256: "sha256:6c9ba8def91c15288cd6e6f88819cfe0bde02d5f1e18e913f3641e90f8ec9dec"
observation_id: obs_bcde0d87404c52400f798d406c2d2fb06de2e883a9e1a830ba39a73d79383005
event_id: evt_8cd360fc918e59c051e57d31fd8e9afb361e1c27ecf2ecfd2e825f88e7d3ff3b
revision_id: rev_751db1828fabf9fe9e8c54764aa78ff6cd6cfd5f1f72c3f736909c4d6268ec68
source_published_at: 2026-12-11T18:59:57Z
first_seen_at: 2026-12-14T05:03:53.099756Z
timestamp_confidence: publisher
lineage_relation: original
extractor_version: "source-contract-v1"
discovery_method: "arxiv_api"
source_completeness: "abstract_only"
source_is_truncated: false
source_support: 1.0
source_title_chars_original: 82
interpretation_sha256: "sha256:91a97267bd093e36166816bfb05254ab3a6cb6780982e810dd61672a11edde8d"
description: "SCHetch 是一个用于评估视觉语言模型重建 PCB 原理图的基准，包含来自真实硬件设计的 2171 个样本。任务要求模型识别电路符号、网络标签和连线关系，并生成可生成 KiCad 原理图的结构化 Python 代码。"
external_url: http://arxiv.org/abs/2612.19037v1
parent_observation_id: null
last_seen_at: 2026-12-14T05:03:53.099756Z
---

## 基本信息

- **来源**: arxiv
- **原始来源**: [http://arxiv.org/abs/2612.19037v1](http://arxiv.org/abs/2612.19037v1)
- **发布域名**: arxiv.org
- **分类**: cs.CV
- **作者**: Qinpei Luo、Ruichun Ma、Xinyu Zhang 等

## 要点解读

### 这是什么
SCHetch 是一个用于评估视觉语言模型重建 PCB 原理图的基准，包含来自真实硬件设计的 2171 个样本。任务要求模型识别电路符号、网络标签和连线关系，并生成可生成 KiCad 原理图的结构化 Python 代码。

### 用在哪里
它适用于评估视觉语言模型在复杂工程图形理解、电路连接推理和可验证设计生成方面的能力。研究人员可借此比较模型在符号检索、电气规则、布局重叠及网络列表准确性上的表现。

### 可以推断的
- 推测：仅提升图像识别能力，未必足以完成端到端的工程图重建，还需要可靠的元素关系推理与结构化输出能力。
- 推测：将 PCB 原理图重建纳入可验证基准，有助于区分表面视觉相似与实际电路连接正确之间的差异。

## 来源摘要/节选

> Vision-language models (VLMs) have made promising progress in visual understanding, but it remains under-explored how well they can understand complex visual artifacts and construct practical engineering designs. We introduce SCHetch, a benchmark for verifiable printed circuit board (PCB) schematic reconstruction from images, which comprises 2171 samples from real hardware designs. Reconstructing PCB schematic artifacts from images requires several capabilities together. The model must first recognize the hundreds of visual elements in the reference image, including circuit symbols, net labels and wiring connections, then reason about the relationships between these elements, before generating the structured Python code that produces native KiCad schematic designs to complete an end-to-end engineering workflow. We evaluate 13 representative VLMs on SCHetch in terms of symbol retrieval, electrical rule compliance, layout overlap, and netlist accuracy. Our results show that even the strongest models struggle to reproduce circuit connectivity faithfully. The best model, GPT-6-Astra, achieves a mean netlist Jaccard of only 51.9% for retrieval-mode reconstruction. We find that the errors exist at several steps in the reconstruction pipeline. These findings highlight how complex engineering tasks require a composition of VLM capabilities and provide a challenging end-to-end test of capabilities.

## 来源说明

当前保存的是来源摘要，不代表论文全文。请以原始来源为准。

> 「要点解读」由 AI Stack 依据上方已保存内容整理，不代表来源的完整表述；标注「推测：」的判断来自编辑，不是来源陈述。
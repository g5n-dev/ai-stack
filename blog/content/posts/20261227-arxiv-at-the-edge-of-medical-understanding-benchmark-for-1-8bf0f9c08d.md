---
title: "At the Edge of Medical Understanding: Benchmark for Prediction and Insight Generation on Anomalous Cases"
date: 2026-12-27T15:12:35+08:00
draft: false
entry_kind: "auto"
tags: ["大语言模型", "cs.CL", "ArXiv", "来源快报"]
categories: []
source: "arxiv"
content_mode: "interpreted_brief"
publication_tier: "C+"
source_capture_mode: "abstract"
source_snapshot_sha256: "sha256:c09d4b0de043443d2d5cdfb50f4cd04a0f4a2055b6c4b8da5bfa855542737732"
source_payload_sha256: "sha256:c8fbd95cc70802c8dbd540d2b0247b9f4fdc70630025d0cfc40f139d10d322df"
observation_id: obs_8bf0f9c08d77083e6db4182eee832ff78f7d84ea04893c44df026737b92c74df
event_id: evt_d563618a338298a05e7ead2c72fb94bce019d4bf34eca65a176028980ab19406
revision_id: rev_c7bab64488716e654a9d90db99b9a5b697a43655718f7addb2ef43473fcd4b1a
source_published_at: 2026-12-24T18:54:27Z
first_seen_at: 2026-12-27T07:10:59.725866Z
timestamp_confidence: publisher
lineage_relation: original
extractor_version: "source-contract-v1"
discovery_method: "arxiv_api"
source_completeness: "abstract_only"
source_is_truncated: false
source_support: 1.0
source_title_chars_original: 104
interpretation_sha256: "sha256:ad6df0b940e36c53f1905cdc8aa905fb90a11da1e3b27caf567cb0f587bd18b0"
description: "这项工作构建了病例报告知识库 EdgeCase-EHR，将异常病例报告改写为带结局和作者洞见的电子病历，并开发 Case2EHR 以减少时间泄漏与错误归因。研究还评测了 15 个大语言模型在结局预测和单病例洞见生成上的表现。"
external_url: http://arxiv.org/abs/2612.41423v1
parent_observation_id: null
last_seen_at: 2026-12-27T07:10:59.725866Z
---

## 基本信息

- **来源**: arxiv
- **原始来源**: [http://arxiv.org/abs/2612.41423v1](http://arxiv.org/abs/2612.41423v1)
- **发布域名**: arxiv.org
- **分类**: cs.CL
- **作者**: Mika Littor、Aakanksha Naik、Eric Horvitz 等

## 要点解读

### 这是什么
这项工作构建了病例报告知识库 EdgeCase-EHR，将异常病例报告改写为带结局和作者洞见的电子病历，并开发 Case2EHR 以减少时间泄漏与错误归因。研究还评测了 15 个大语言模型在结局预测和单病例洞见生成上的表现。

### 用在哪里
适用于医疗 AI 的数据构建、模型微调和能力评测，尤其适合希望提升模型处理罕见或异常病例能力的研发人员与临床数据团队。

### 可以推断的
- 推测：异常病例报告经标准化后，可能成为常规电子病历之外的重要训练与评测数据。
- 推测：评估医疗模型的临床发现能力时，需要单独考察洞见生成，不能只依赖结局预测指标。

## 来源摘要/节选

> Every year, physicians publish thousands of case reports documenting clinical anomalies that extend current understandings of disease, diagnosis, and therapy. These community-curated signals about atypical patients could be used to improve AI systems' ability to detect unusual cases, anticipate severe outcomes, and generate insights. We build EdgeCase-EHR, a knowledge base of case reports reformulated into realistic single-hospitalization electronic health record notes linked to outcomes and authors' insights. Because retrospective reports mix visits and hindsight, we develop Case2EHR, a pipeline with verified corrections to limit temporal leakage and misattribution. We introduce insight generation, a single-case discovery task testing whether LLMs, given only one hospital record and no cues, identify what is unusual and state implications, hypotheses, and research questions. We evaluate 15 LLMs on admission-time outcome prediction and insight generation using post-cutoff reports. GPT-6.3 Astra reaches only 16.7-20.4% precision on sepsis and acute organ failure, and models miss most authors' insights, especially on mechanisms and research questions. Fine-tuning open LLMs improves prediction and beats zero-shot prompting on acute organ failure. We hope our work will help turn reported anomalies into a continually updated library for training and evaluating AI at the edge of medical understanding.

## 来源说明

当前保存的是来源摘要，不代表论文全文。请以原始来源为准。

> 「要点解读」由 AI Stack 依据上方已保存内容整理，不代表来源的完整表述；标注「推测：」的判断来自编辑，不是来源陈述。
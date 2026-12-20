---
title: "Curse of Corpus: Do Models Reason Beyond Counting and Composition?"
date: 2026-12-21T00:09:56+08:00
draft: false
entry_kind: "auto"
tags: ["AI", "cs.AI", "ArXiv", "来源快报"]
categories: []
source: "arxiv"
content_mode: "interpreted_brief"
publication_tier: "C+"
source_capture_mode: "abstract"
source_snapshot_sha256: "sha256:754024e9a56c96177d7fdbc373a9210a87e45e746e61bc1a54dfae70861aef3d"
source_payload_sha256: "sha256:f567f6c42acc5bb0f09befc1b94deb135393a2bce9cb1bdd35d7f590cac4a72d"
observation_id: obs_9dea53d968ec49ce511862cb6d72bdca7446960d497e415d5f69d91a0040caf8
event_id: evt_0be384b1bc74c5e9dc362e72099dd0738f706992301c2c489c3225336e035ef4
revision_id: rev_da8d338fd26b5eff776b21e54eaa851c703345d63ec85f0bb18e321c874a47fd
source_published_at: 2026-12-17T18:53:52Z
first_seen_at: 2026-12-20T16:08:09.896219Z
timestamp_confidence: publisher
lineage_relation: original
extractor_version: "source-contract-v1"
discovery_method: "arxiv_api"
source_completeness: "abstract_only"
source_is_truncated: false
source_support: 1.0
source_title_chars_original: 66
interpretation_sha256: "sha256:4da68461a45f8d9c59634192d19a2ee1913c1b1ff151272734e19aada38737f2"
description: "这篇论文指出，过程奖励模型的步骤级 AUROC 可能被“只看步骤位置、不读推理内容”等捷径显著抬高。作者提出 A[hazard] 指标，通过严格匹配语料库、位置和解答长度来评估首次错误。"
external_url: http://arxiv.org/abs/2612.29403v1
parent_observation_id: null
last_seen_at: 2026-12-20T16:08:09.896219Z
---

## 基本信息

- **来源**: arxiv
- **原始来源**: [http://arxiv.org/abs/2612.29403v1](http://arxiv.org/abs/2612.29403v1)
- **发布域名**: arxiv.org
- **分类**: cs.AI
- **作者**: Subrata Ashe、Thomas Rochman、Naren Nallapareddy 等

## 要点解读

### 这是什么
这篇论文指出，过程奖励模型的步骤级 AUROC 可能被“只看步骤位置、不读推理内容”等捷径显著抬高。作者提出 A[hazard] 指标，通过严格匹配语料库、位置和解答长度来评估首次错误。

### 用在哪里
适用于设计或比较过程奖励模型、验证器及步骤级评测指标的研究，也可用于检查数据标签方式和评测协议是否引入虚高结果。

### 可以推断的
- 推测：若采用“首次错误及其后步骤均判错”的标签，直接比较不同语料库汇总后的 AUROC，容易高估验证器的实际判别能力。
- 推测：评估奖励模型时，除步骤级指标外，还应结合最终答案正确率验证评分器能否真正选出更优解答。

## 来源摘要/节选

> Process reward models are often evaluated with step-level AUROC, computed per corpus or averaged over corpora. Under the absorbing-label convention, which marks the first incorrect step and every later step as incorrect, this number can reward a verifier that reads no reasoning but knows where a step sits in a solution. Pooled over several corpora, it also rewards knowing which corpus a step came from. Because AUROC is an average over pairs of steps, both shortcuts can be measured exactly. On our held-out set under absorbing labels, 93.84% of the pairs compare steps from different corpora, and a scorer that reads no text and knows only the corpus, fit on a separate split, reaches pooled AUROC 0.9228, against 0.9151 for a fine-tuned 31B verifier. Imposing absorbing labels on otherwise identical data raises the AUROC of a position-only score by as much as 0.3124. We propose A[hazard], a family of first-error metrics whose headline form keeps each solution only up to its first error and compares that error only with correct steps from the same corpus, at the same position, in solutions of the same length. Any scorer built from corpus, position and length then scores exactly 0.5, while two trained verifiers keep 0.7723 and 0.7304. In a pre-specified best-of-8 test, graded only by final answers, 19 pairs of scorers differ clearly in how often they pick a correct solution. The headline agrees with the test on 18 of these pairs, and pooled AUROC on at most 13. AUROC averaged over corpora agrees on all 19 with native labels but on as few as 11 with absorbing labels, while the headline is the same under either labeling.

## 来源说明

当前保存的是来源摘要，不代表论文全文。请以原始来源为准。

> 「要点解读」由 AI Stack 依据上方已保存内容整理，不代表来源的完整表述；标注「推测：」的判断来自编辑，不是来源陈述。
---
title: "Looped Weight-Space Programming: LLM-Written Transformers for Long Algorithmic Reasoning"
date: 2026-12-27T00:22:43+08:00
draft: false
entry_kind: "auto"
tags: ["大语言模型", "cs.LG", "ArXiv", "来源快报"]
categories: []
source: "arxiv"
content_mode: "interpreted_brief"
publication_tier: "C+"
source_capture_mode: "abstract"
source_snapshot_sha256: "sha256:2542076ad598157278cd6f5831cbc993f150fac16f0acec56eb0c56d47c662be"
source_payload_sha256: "sha256:18a7dd62db7ce67a75b0414e0133150ccef105296892e65b2f99949012e3f225"
observation_id: obs_5a99d3129298df7e422976d5469fbe3f9a0d5aa6a2d83a7b404baa52c4f42b7e
event_id: evt_50a898b47d285e2fa50e917ecd2ac00467f3346194797a49a10e118bf1e45d11
revision_id: rev_5d557b63e1b972efed3323ce17c2be1342d0c951c512e871d3811daaee9341b8
source_published_at: 2026-12-24T18:56:31Z
first_seen_at: 2026-12-26T16:21:26.689323Z
timestamp_confidence: publisher
lineage_relation: original
extractor_version: "source-contract-v1"
discovery_method: "arxiv_api"
source_completeness: "abstract_only"
source_is_truncated: false
source_support: 1.0
source_title_chars_original: 88
interpretation_sha256: "sha256:09537f53e8906b526d0bf9afcc26f87ba8aee7a8dade888600243a61fefbc0b4"
description: "该研究提出“循环权重空间编程”：让大语言模型把算法的一步写入 Transformer 权重，再由循环结构按输入需求反复执行。实验中，写入式模型能解决多种算法任务，而常规梯度训练即使扩大规模仍可能失败。"
external_url: http://arxiv.org/abs/2612.41432v1
parent_observation_id: null
last_seen_at: 2026-12-26T16:21:26.689323Z
---

## 基本信息

- **来源**: arxiv
- **原始来源**: [http://arxiv.org/abs/2612.41432v1](http://arxiv.org/abs/2612.41432v1)
- **发布域名**: arxiv.org
- **分类**: cs.LG
- **作者**: Abdelrahman Elsayed、Ahmed Heakl、Abdelrahman Shaker 等

## 要点解读

### 这是什么
该研究提出“循环权重空间编程”：让大语言模型把算法的一步写入 Transformer 权重，再由循环结构按输入需求反复执行。实验中，写入式模型能解决多种算法任务，而常规梯度训练即使扩大规模仍可能失败。

### 用在哪里
它适合研究长程算法推理，也可作为已知解，用来测试优化方法与可解释性方法。

### 可以推断的
- 推测：写入式权重可能为衡量模型能否表达可复用算法步骤提供一种实验方案。
- 推测：公开的代码与权重有助于复现实验并开展后续比较。

## 来源摘要/节选

> Large language models (LLMs) can explain an algorithm far better than they can execute it themselves in text. Instead, we ask the LLM to write a single step of the algorithm into the weights of a block, and a looped transformer repeats the block as many times as the input needs. We call this looped weight-space programming. On Maze-Hard, a written transformer with 20K weights solves 100% of the test mazes, yet gradient descent on the same architecture solves 0%. Even with a 16x wider variant, trained with more computation than the strongest trained baselines, it still solves 0%. Because the loop repeats a single deterministic step, the written weights generalize far beyond the sizes they were checked on, up to a 100,000 x 100,000 maze. The same recipe carries to eight more benchmarks, where the written transformers reach 100% for only 1 to 37 US dollars in tokens each. We hope this work will encourage the use of written transformers as known solutions for testing optimization and interpretability methods. Code and weights are available at https://github.com/mbzuai-oryx/LoopedWSP.

## 来源说明

当前保存的是来源摘要，不代表论文全文。请以原始来源为准。

> 「要点解读」由 AI Stack 依据上方已保存内容整理，不代表来源的完整表述；标注「推测：」的判断来自编辑，不是来源陈述。
---
title: "RL Can Be Unscrambled: LLM Checkpoints Show What Was Really Rewarded"
date: 2026-12-30T02:00:12+08:00
draft: false
entry_kind: "auto"
tags: ["大语言模型", "强化学习", "模型微调", "cs.LG", "ArXiv", "来源快报"]
categories: ["模型与学习"]
source: "arxiv"
content_mode: "interpreted_brief"
publication_tier: "C+"
source_capture_mode: "abstract"
source_snapshot_sha256: "sha256:05cce77cfa9ca95fbf0a918cbe6794971e59fa0eb96dfb45db3e2aa2d612f1a7"
source_payload_sha256: "sha256:94792c7583e3b46ff40fb3c0521f3095c348a16f7f53f55459ec886bcccf5884"
observation_id: obs_2617d7ae389dbcd34449a47f419ee2397a608753cf8284496aa45c6d1beb803c
event_id: evt_70420f4e606b0f817d6725908b795e31e59176520bc1fc97d55ad782e94f17a3
revision_id: rev_030ad03187e6a4707d7e1f23b83b0a630db655e777e5015f2c7936e0b2fb11ed
source_published_at: 2026-12-28T18:56:44Z
first_seen_at: 2026-12-29T17:58:39.030522Z
timestamp_confidence: publisher
lineage_relation: original
extractor_version: "source-contract-v1"
discovery_method: "arxiv_api"
source_completeness: "abstract_only"
source_is_truncated: false
source_support: 1.0
source_title_chars_original: 68
interpretation_sha256: "sha256:a44cd29b9f0799fc639cd227a91e45e3a08098bbae9754a3bbf0b6ddd705a4df"
description: "这项研究提出，从强化学习过程中保存的模型权重中还原“哪些回答获得了奖励”，并用权重变化反查奖励是否与训练日志一致。实验显示，权重记录有时能识别被伪造的日志，但单独使用权重并不能证明日志内容。"
external_url: http://arxiv.org/abs/2612.45376v1
parent_observation_id: null
last_seen_at: 2026-12-29T17:58:39.030522Z
---

## 基本信息

- **来源**: arxiv
- **原始来源**: [http://arxiv.org/abs/2612.45376v1](http://arxiv.org/abs/2612.45376v1)
- **发布域名**: arxiv.org
- **分类**: cs.LG
- **作者**: Ely Sheikh

## 要点解读

### 这是什么
这项研究提出，从强化学习过程中保存的模型权重中还原“哪些回答获得了奖励”，并用权重变化反查奖励是否与训练日志一致。实验显示，权重记录有时能识别被伪造的日志，但单独使用权重并不能证明日志内容。

### 用在哪里
适用于核验强化学习日志、排查隐藏奖励规则、审查模型训练过程是否与记录相符。相关方法也涉及 LoRA、不同优化器、PPO 以及在线运行中的行为分析。

### 可以推断的
- 推测：在日志不完整或可能被篡改时，模型权重可能成为独立的审计线索，但不能单独作为最终证据。
- 推测：定期保存并分析训练检查点，可能有助于发现强化学习中的奖励错配或隐藏行为。

## 来源摘要/节选

> Developers say what their language models were rewarded for, and outsiders have to take it on trust; even the log can be lost, incomplete or wrong. Copies saved during reinforcement learning hold a second record, and it can be unscrambled. Between two copies, training mixes thousands of responses into one weight change. Each trained response pushes its words up if it scored above average and down if below, so we can separate them again and see what was really rewarded.
> The clearest case: we trained four 30B models on one log claiming twelve penalties and really applied all of them, none, or half. The log cannot tell them apart; the weights got every claim right, 48 of 48. The check held on 8B math full fine-tuning across AdamW, Hybrid Muon, averaged checkpoints and PPO, and broke when Pure Muon updated the output matrix directly. In public runs, weights gave away all 479 hidden steps and, read blind, named the rewarded response in 94% of pairs (against chance on an imitation model). In a sealed test on an unopened 120B run, weights exposed 194 of 200 falsified logs when told where to look, a text judge tuned afterwards exposed 192, and a 25 kB one-bit digest keeping weights private still exposed 193. Without a hint the 120B search failed, yet on twelve online runs a separate language model reading weight residuals separated hidden behavioral rules from clean runs and stated three of six in plain English with no clean false alarms. With LoRA, missing steps do not show, yet rewards do, from a midpoint copy or one pass over the log. Weights can contradict a log, not prove it.

## 来源说明

当前保存的是来源摘要，不代表论文全文。请以原始来源为准。

> 「要点解读」由 AI Stack 依据上方已保存内容整理，不代表来源的完整表述；标注「推测：」的判断来自编辑，不是来源陈述。
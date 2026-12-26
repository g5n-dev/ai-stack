---
title: "Auditing LLM-as-a-Judge Biases in Decision Models"
date: 2026-12-27T04:53:27+08:00
draft: false
entry_kind: "auto"
tags: ["大语言模型", "cs.CL", "ArXiv", "来源快报"]
categories: []
source: "arxiv"
content_mode: "source_brief"
publication_tier: "C"
source_capture_mode: "abstract"
source_snapshot_sha256: "sha256:78496cefebef6eba9c4a3264f2c54746725a52605943dfe4385405b62c1d0da7"
source_payload_sha256: "sha256:d12d532175667e465310e766f422c2798c48b9f44bbaf619b6d43a401702f037"
observation_id: obs_76e5f3d68080ab50562f5a1973174a3b7d670736a72572b91f2e2b578c20eee6
event_id: evt_0734f401e70071c7b1a05880a2df01b980b397f72557bdded4f7e795bfe61190
revision_id: rev_e02fde16b0381065dc1a676dbddfa6f1a34c088384fa650ec9abae2cabcfbf24
source_published_at: 2026-12-24T18:55:20Z
first_seen_at: 2026-12-26T20:51:58.173439Z
timestamp_confidence: publisher
lineage_relation: original
extractor_version: "source-contract-v1"
discovery_method: "arxiv_api"
source_completeness: "abstract_only"
source_is_truncated: false
source_support: 1.0
source_title_chars_original: 49
description: "当前保存的是来源摘要，不代表论文全文。请以原始来源为准。"
external_url: http://arxiv.org/abs/2612.41429v1
parent_observation_id: null
last_seen_at: 2026-12-26T20:51:58.173439Z
---

## 基本信息

- **来源**: arxiv
- **原始来源**: [http://arxiv.org/abs/2612.41429v1](http://arxiv.org/abs/2612.41429v1)
- **发布域名**: arxiv.org
- **分类**: cs.CL
- **作者**: Wanqiong Deng、Zixiang Xu、Yue Zhao

## 来源摘要/节选

> Recent decision models, or System One models, are LLMs trained to judge, which return each option's probability directly. Systems act when a probability crosses a threshold, so a cue that moves it changes the outcome. Generative LLM judges favor an answer for its position, a majority, an authority, or self-authorship; decision models are trained from such LLMs, their backbones. Do they carry these biases, and how does training change them? We audit 20 decision models for seven biases, comparing 19 open-weight models with their backbones. For six, we read an option's probability before and after one detail changes; for backbone preference, models judge blind pairs from their backbone and an unrelated model. Tests, requests, and judgments are available as DECIBEL. Overall, decision models favor the first open-ended answer, follow authority statements, and prefer their backbone's answers; on financial questions, an authority backing the wrong option lowers accuracy from 79% to 53%. Training shrinks every cue's effect, with open-ended answer order and authority keeping the largest share; the more a backbone prefers its own answers, the more its models do. Models from one backbone vary widely, so each needs its own audit, especially for answer order and authority, before its probabilities drive decisions.

## 来源说明

当前保存的是来源摘要，不代表论文全文。请以原始来源为准。

> 本页只呈现已保存的来源证据，不包含基于缺失正文的扩展推断。
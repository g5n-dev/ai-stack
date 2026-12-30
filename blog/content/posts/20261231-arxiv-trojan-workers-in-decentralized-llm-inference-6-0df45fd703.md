---
title: "Trojan Workers in Decentralized LLM Inference"
date: 2026-12-31T04:16:32+08:00
draft: false
entry_kind: "auto"
tags: ["大语言模型", "模型推理", "cs.LG", "ArXiv", "来源快报"]
categories: ["模型与学习"]
source: "arxiv"
content_mode: "source_brief"
publication_tier: "C"
source_capture_mode: "abstract"
source_snapshot_sha256: "sha256:01656e0ab39cf099bc07494e7327a6e659dd18cbdfe9fbb5823a2df07f18169f"
source_payload_sha256: "sha256:f1f6e14d83bfd18b30b0d4586e424ece1658f1d08ad7388137b15861a72ae0b9"
observation_id: obs_0df45fd703cd655dade7a9f9e5073478c26541b4d1722d9e3fb2330b80ece6a7
event_id: evt_e60af8d8c7db6c90b6c248bcda95e8458d12ce48a9f935ab21b3984aaa5b0a08
revision_id: rev_326b477cefd6f24a286734560c576e444ad15834e15da58e88c928f041d33f9d
source_published_at: 2026-12-29T18:47:22Z
first_seen_at: 2026-12-30T11:59:07.758493Z
timestamp_confidence: publisher
lineage_relation: original
extractor_version: "source-contract-v1"
discovery_method: "arxiv_api"
source_completeness: "abstract_only"
source_is_truncated: false
source_support: 1.0
source_title_chars_original: 45
description: "当前保存的是来源摘要，不代表论文全文。请以原始来源为准。"
external_url: http://arxiv.org/abs/2612.47153v1
reading_hint: {"digest": "705ee2f6939237f77c27142acdfbf9a7c5a99d716f001b62dbf93b7896ff0e8b", "spans": [[0, 186]]}
parent_observation_id: null
last_seen_at: 2026-12-30T11:59:07.758493Z
---

## 基本信息

- **来源**: arxiv
- **原始来源**: [http://arxiv.org/abs/2612.47153v1](http://arxiv.org/abs/2612.47153v1)
- **发布域名**: arxiv.org
- **分类**: cs.LG
- **作者**: Niccolò Ronchetti

## 来源摘要/节选

> Decentralized AI worms such as Akvan shard an open-weight large language model (LLM) across compromised edge and IoT devices to generate exploits without a central server or kill switch. Because the weights are public, a defender can join the swarm with a honeypot (Trojan) worker hosting one interior layer to quietly sabotage generated code. Prior work assumes peer-to-peer activation monitors easily catch fake workers. We test whether a Trojan worker can evade those monitors and still achieve defensive disruption. We run an exact local simulation of layer-sharded inference on two open-weight models (Ministral-3-8B and Qwen3-4B) and evaluate generated Python programs in an isolated unit-test sandbox. Our stealthy Trojan worker estimates the next token from its single layer's hidden state alone, then nudges activations strictly along directions typical of normal runs and within normal magnitude bounds. Our single-layer Trojan strategy succeeds at both evading statistical anomaly monitors and altering generated code. Aligning edits with normal activation directions drops per-token detection AUROC from near-perfect on random or norm-matched noise down to near-chance, avoiding rollback alarms so most tokens still flow through the Trojan worker. These stealthy edits alter generated Python programs on roughly half to over two-thirds of affected tasks and break working solutions, though aggregate pass@1 stays flat on compact 4B-8B models because breaking working programs is offset by flipping failing outputs into passing. Overall, single-layer monitor evasion with active output perturbation is achievable in layer-sharded swarms, leaving net functional sabotage to be tested on larger models or with coordinated multi-layer workers.

## 来源说明

当前保存的是来源摘要，不代表论文全文。请以原始来源为准。

> 本页只呈现已保存的来源证据，不包含基于缺失正文的扩展推断。
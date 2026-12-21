---
title: "SOLO: Self-Supervised On-Policy RL from Offline Agent Interactions"
date: 2026-12-22T06:39:24+08:00
draft: false
entry_kind: "auto"
tags: ["大语言模型", "AI Agent", "cs.LG", "ArXiv", "来源快报"]
categories: []
source: "arxiv"
content_mode: "source_brief"
publication_tier: "C"
source_capture_mode: "abstract"
source_snapshot_sha256: "sha256:f7f658add4249c241783dcb7677c5c069c3cfd19d175d645468acec7d5e583e0"
source_payload_sha256: "sha256:00106057972db27d8f3cb8ac65ef7d438e33a6e30fb26d6e226179502a3772d6"
observation_id: obs_2e0a8904ddc31aeb212ab48ce23f1326ea01219553ec5f427581e615460dbff4
event_id: evt_da5efb9b32492c29faa59411cd8d18753e77cefe9e993ae68570d7d4e9f2ef96
revision_id: rev_dcf6e183e76724fa22e3122ab3344fd5f4df08106dc93bbd87197b9b4a547957
source_published_at: 2026-12-18T18:47:47Z
first_seen_at: 2026-12-21T22:37:58.718786Z
timestamp_confidence: publisher
lineage_relation: original
extractor_version: "source-contract-v1"
discovery_method: "arxiv_api"
source_completeness: "abstract_only"
source_is_truncated: false
source_support: 1.0
source_title_chars_original: 66
description: "当前保存的是来源摘要，不代表论文全文。请以原始来源为准。"
external_url: http://arxiv.org/abs/2612.31328v1
parent_observation_id: null
last_seen_at: 2026-12-21T22:37:58.718786Z
---

## 基本信息

- **来源**: arxiv
- **原始来源**: [http://arxiv.org/abs/2612.31328v1](http://arxiv.org/abs/2612.31328v1)
- **发布域名**: arxiv.org
- **分类**: cs.LG
- **作者**: Ethan Mendes、Syrine Belakaria、Alan Ritter 等

## 来源摘要/节选

> Online reinforcement learning (RL) has driven progress in large language model (LLM) agents, but building and running RL environments that faithfully simulate real-world workflows has become a bottleneck. We propose SOLO, a framework for on-policy RL from recorded interactions (i.e., offline trajectories) without building or simulating such environments. Our key idea is to turn offline trajectories into self-supervised tasks that train agents to reason about how actions play out in the environment. Specifically, we replace random actions or observations with plausible alternatives and reward the policy for identifying them in a single response. Across agent benchmarks, SOLO outperforms behavior cloning and world modeling baselines and provides an effective initialization for online RL. More importantly, SOLO achieves large gains on tasks harder than those seen in training and transfers to a new task in the same environment, where behavior cloning collapses, suggesting that learning to reason about environment dynamics helps agents generalize beyond their training data. Finally, being on-policy, SOLO avoids the forgetting of behavior cloning when learning new domains sequentially.

## 来源说明

当前保存的是来源摘要，不代表论文全文。请以原始来源为准。

> 本页只呈现已保存的来源证据，不包含基于缺失正文的扩展推断。
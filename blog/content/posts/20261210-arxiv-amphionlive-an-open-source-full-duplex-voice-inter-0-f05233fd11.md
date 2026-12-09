---
title: "AmphionLive: An Open-Source Full-Duplex Voice Interaction Agent"
date: 2026-12-10T00:38:55+08:00
draft: false
entry_kind: "auto"
tags: ["大语言模型", "AI Agent", "cs.CL", "ArXiv", "来源快报"]
categories: []
source: "arxiv"
content_mode: "interpreted_brief"
publication_tier: "C+"
source_capture_mode: "abstract"
source_snapshot_sha256: "sha256:ce576c6a0b2ab6486d6527513914862058089445736a8121da3b20ec576c7c81"
source_payload_sha256: "sha256:7035b7f06c961f91962083482e403627fb0526b69e980d55c9ba5960420996fb"
observation_id: obs_f05233fd116c8057c3ceb2446f73614da009a2e29134462e54665501db3b4bd8
event_id: evt_a75b06daa62bedba4b75a8ef57c2367f968a4ab988c9fa1bf58650e5fedb2f04
revision_id: rev_291068eaf7a437a6fb11c8ede634571f883707bc6fab59d1dfe20229f9b6d131
source_published_at: 2026-12-08T18:56:50Z
first_seen_at: 2026-12-09T16:37:46.745891Z
timestamp_confidence: publisher
lineage_relation: original
extractor_version: "source-contract-v1"
discovery_method: "arxiv_api"
source_completeness: "abstract_only"
source_is_truncated: false
source_support: 1.0
source_title_chars_original: 63
interpretation_sha256: "sha256:d05b5c12ff100ca6e6973c418b9e80155154bde89557d59fecb883847417babe"
description: "AmphionLive 是一个开源的全双工语音交互代理项目，公开了训练数据、模型和实时交互框架。它支持语音与文字并行处理，并能在对话中听取进度、接受打断或调整任务方向。"
external_url: http://arxiv.org/abs/2612.13684v1
parent_observation_id: null
last_seen_at: 2026-12-09T16:37:46.745891Z
---

## 基本信息

- **来源**: arxiv
- **原始来源**: [http://arxiv.org/abs/2612.13684v1](http://arxiv.org/abs/2612.13684v1)
- **发布域名**: arxiv.org
- **分类**: cs.CL
- **作者**: Jiaqi Li、Yutong Bian、Yanglin Zhang 等

## 要点解读

### 这是什么
AmphionLive 是一个开源的全双工语音交互代理项目，公开了训练数据、模型和实时交互框架。它支持语音与文字并行处理，并能在对话中听取进度、接受打断或调整任务方向。

### 用在哪里
适合开发实时语音助手、需要调用工具的语音应用，以及希望将语音交互接入开发工具的团队。AmphionLive-1.0 提供多个模型规模，并可接入 DeepSeek Harness、Pi、Claude Code 和 Codex CLI。

### 可以推断的
- 推测：全双工交互与可打断机制，可能更贴近自然的人机对话体验。
- 推测：同时开放数据、模型和代理框架，可能便于开发者复现实验并快速验证应用。

## 来源摘要/节选

> We introduce AmphionLive, an open-source full-duplex voice interaction agent, releasing the data, models, and a live agent harness. Following the interaction model paradigm, AmphionLive pairs a fast, always-on spoken frontend with an asynchronous backend LLM agent, handling direct conversation and tool calls while letting users hear progress, interrupt, or steer ongoing tasks. Our data and models handle interleaved speech and typed or pasted text, including code, exact identifiers, and mid-call corrections. EmiliaDuplex provides 55.8k generated hours of multilingual two-channel dialogue. To our knowledge, it is the first public corpus for interaction models with asynchronous delegation. Our AmphionLive-1.0 suite (1.7B, 4B, and 9B) adapts public text LLMs via lightweight single-node LoRA training into a Thinker-Talker frontend that makes turn-taking and barge-in decisions every 80 ms, letting speaking, tool calling, and listening run concurrently in real time. Across Full-Duplex-Bench v1.0, v1.5, and v3, $τ$-Voice, VoiceBench, and OpenAudioBench, AmphionLive-1.0-9B delivers low latency with natural turn-taking and leads evaluated open full-duplex models on tool use. We open-source the dataset, models, and the AmphionLive agent harness, which integrates directly into DeepSeek Harness, Pi, Claude Code, and Codex CLI. The release is at https://github.com/AmphionTeam/AmphionLive and the live demo page is at https://amphionlive.github.io

## 来源说明

当前保存的是来源摘要，不代表论文全文。请以原始来源为准。

> 「要点解读」由 AI Stack 依据上方已保存内容整理，不代表来源的完整表述；标注「推测：」的判断来自编辑，不是来源陈述。
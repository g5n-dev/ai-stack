---
title: "Grounded Policy Learning for Computer Use Agents"
date: 2026-12-03T19:33:38+08:00
draft: false
entry_kind: "auto"
tags: ["AI Agent", "cs.AI", "ArXiv", "来源快报"]
categories: []
source: "arxiv"
content_mode: "source_brief"
publication_tier: "C"
source_capture_mode: "abstract"
source_snapshot_sha256: "sha256:89031f81a8722d899a281a1603a5a17a5a26793d17326a20700d7f0eb094ddd9"
source_payload_sha256: "sha256:e526b1a605d9ac17e2193d1b3c8ab8f7ecd13795bf0d993a128b8e4a16c5b0b8"
observation_id: obs_24d738a481607819e1d97bcb9ad0c6a90b135dd4137ea9c0cd487855b7051c2c
event_id: evt_e686f08c61484a7c83b48adabd6ebec6b5831e1d6f5b80cdaffb90720cb5d212
revision_id: rev_290d2c0e3409ef7c79969e48941eafec7ec668147fb2ca499c5f9dadc03ad514
source_published_at: 2026-12-02T18:59:45Z
first_seen_at: 2026-12-03T11:32:18.986058Z
timestamp_confidence: publisher
lineage_relation: original
extractor_version: "source-contract-v1"
discovery_method: "arxiv_api"
source_completeness: "abstract_only"
source_is_truncated: false
source_support: 1.0
source_title_chars_original: 48
description: "当前保存的是来源摘要，不代表论文全文。请以原始来源为准。"
external_url: http://arxiv.org/abs/2612.04357v1
parent_observation_id: null
last_seen_at: 2026-12-03T11:32:18.986058Z
---

## 基本信息

- **来源**: arxiv
- **原始来源**: [http://arxiv.org/abs/2612.04357v1](http://arxiv.org/abs/2612.04357v1)
- **发布域名**: arxiv.org
- **分类**: cs.AI
- **作者**: Hyunseo Yang、Byungwoo Jeon、Jinheon Baek 等

## 来源摘要/节选

> Multi-modal large language models have given rise to computer use agents (CUAs) that perceive screenshots and operate real desktop applications over long horizons. However, these agents frequently take actions that are plausible for the task at hand but not grounded in the given screen. We attribute this behavior to imitation learning on human demonstrations, in which nearly every action has its intended effect. The agent can therefore predict the next action from the instruction and its previous actions without reading the current screen. To address this, we introduce Grounded Policy Learning (GPL), a simple, yet effective reinforcement learning framework that rewards a CUA for actions that match the current screen rather than for actions that are merely plausible for the given task. Specifically, to prevent the agent from earning this reward without reading the screen, GPL first constructs counterfactual state pairs and then trains the agent using the pairs. Each pair keeps the instruction and previous actions the same and contrasts a screenshot and the screen description that the agent writes before acting with a realistic variant. The variant replaces either one sentence of the description with a sentence that describes the previous or next screen, or one interface element in the screenshot with a similar element from another screenshot. We also introduce a new benchmark called CUASense, whose screen sensitivity index measures how much the actions of a CUA change when only the current screenshot is edited. With only 1K AgentNet demonstrations, GPL improves the OSWorld-Verified success rate from 37.6% to 48.0% on Qwen3.5-9B and from 63.6% to 68.3% on UI-Venus-2-9B, while increasing screen sensitivity index from 54.7 to 63.0 on Qwen3.5-9B.

## 来源说明

当前保存的是来源摘要，不代表论文全文。请以原始来源为准。

> 本页只呈现已保存的来源证据，不包含基于缺失正文的扩展推断。
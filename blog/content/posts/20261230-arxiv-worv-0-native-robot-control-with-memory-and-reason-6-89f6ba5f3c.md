---
title: "WoRV-0: Native Robot Control with Memory and Reasoning from Simulated Demonstrations"
date: 2026-12-30T14:11:17+08:00
draft: false
entry_kind: "auto"
tags: ["视觉语言模型", "大语言模型", "cs.RO", "ArXiv", "来源快报"]
categories: ["模型与学习"]
source: "arxiv"
content_mode: "source_brief"
publication_tier: "C"
source_capture_mode: "abstract"
source_snapshot_sha256: "sha256:207694e486505fa4c284982a388c809a80c463a93a6971a7f9a42cf7b6de8bc0"
source_payload_sha256: "sha256:9869e4fb099a4a598d25f89d2234148fec5dd52de689b213e16f51b645e5c5ad"
observation_id: obs_89f6ba5f3ca6c9f97bfca70f43b1af49ac8d7f505f6e6b9a29183b0c04fa61f2
event_id: evt_dd306cfd9d2563f3575c8fc92dae7106e4f5503f2ad531c516c96b7edf84baf5
revision_id: rev_1b29d1b2466b0fad3c8ef9d78ee48d6a2b934cea7e6bc32ca0642d01cb2ec076
source_published_at: 2026-12-29T18:51:40Z
first_seen_at: 2026-12-30T06:09:42.494795Z
timestamp_confidence: publisher
lineage_relation: original
extractor_version: "source-contract-v1"
discovery_method: "arxiv_api"
source_completeness: "abstract_only"
source_is_truncated: false
source_support: 1.0
source_title_chars_original: 84
description: "当前保存的是来源摘要，不代表论文全文。请以原始来源为准。"
external_url: http://arxiv.org/abs/2612.47164v1
reading_hint: {"digest": "20ed4a255eca5fecd4d1e40df676d12bfec3a4fe06be6f3c07ef73a4a7280268", "spans": [[280, 88], [757, 244]], "outline": {"problem": [369, 235], "method": [280, 88], "result": [757, 244]}, "branches": [["20261226-arxiv-rua-r1-scaling-reinforcement-learning-across-heter-1-7ac2c18afd", "2f9e91a84231cd29fea8d884077d8f710e798ecddf82367dc93d5b4fbc5c3749", "机器人仿真"], ["20261116-arxiv-training-reasoning-models-in-simulation-to-nativel-2-084301ebd6", "7e1c345d3c9f5b9980d94f5f532de1115faecf72c6f16151044bce00bbdd804b", "机器人仿真"], ["20260926-arxiv-rapid-robot-agentic-programming-from-demonstration-0-17bc28fb53", "7aaf232c5bc73622b8b9632385ab59b3476b430179840c7b50edfe11129563e9", "机器人仿真"], ["20260630-arxiv_ai-vlk-learning-humanoid-loco-manipulation-from-synth-0", "8e6a1ba82b52be8ba2117d3874847447f3bff0d4ca1377d234fcbbec2e67e3a4", "机器人仿真"], ["20260624-arxiv_ai-insight-self-guided-skill-acquisition-via-steerabl-0", "f8b7bf91ae09f01aba2e54d5da29ad955524750f573aaf83828be03850884573", "机器人仿真"], ["20260225-arxiv_ai-squint-fast-visual-reinforcement-learning-for-sim--1", "838c180b4edc53b30f0494c7fcce7b255c1ca7525ba0e762cbd32b895ede13c1", "机器人仿真"], ["20260218-arxiv_ai-dex4d-task-agnostic-point-track-policy-for-sim-to--2", "9eee493e11cd3908f5095d5a5ee0a448e598ff0461474d4dc07f199a1e0a9422", "机器人仿真"], ["20260205-arxiv_ai-cross-a-continual-robotic-simulation-suite-for-sca-6", "d0afa06cb69bebc06713aec37006ac577c42a76fdba40d0da74fc9c9e3bb90d5", "机器人仿真"]], "article": {"version": "source-article-v1", "spans": [[0, 142], [143, 136], [280, 88], [369, 235], [605, 151], [757, 244], [1002, 123]], "breaks": [2, 5, 7], "relations": [[1, "setup", 124, 11], [2, "setup", 38, 10], [5, "result", 112, 13], [6, "method", 7, 4]], "adapter": "105ea1038dd724636463545696d66e5c67001096ce485e90fd1467e1eeaefb18", "digest": "e5d4a524c6344420bc0ec758dc84a355b82d9e02f8a2660481687d1b87dffb69"}}
parent_observation_id: null
last_seen_at: 2026-12-30T06:09:42.494795Z
---

## 基本信息

- **来源**: arxiv
- **原始来源**: [http://arxiv.org/abs/2612.47164v1](http://arxiv.org/abs/2612.47164v1)
- **发布域名**: arxiv.org
- **分类**: cs.RO
- **作者**: Suhwan Choi、Jaeyoon Jung、Seonghu Jeon 等

## 来源摘要/节选

> Frontier vision-language models (VLMs) can control robots through their native text interface even on tasks that require memory and reasoning. On RoboMME, zero-shot success reaches 92.1% for GPT-6 Astra but only 2.6-18.5% for the three open-weight robot control VLMs we evaluate. We introduce WoRV-0, a compact 9B VLM trained in simulation to remember, reason and act. It remembers evidence that is no longer visible, infers rules from the outcomes of its actions and controls the robot through Adaptive Keypose, a text-based action representation that specifies how to move and when to request feedback. Our data engine provides supervision for all three abilities by recording what an expert observes, remembers and decides throughout each demonstration. After just 401 H200 GPU-hours of supervised robot training on 26K simulated demonstrations, a single checkpoint achieves 93.1% success on RoboMME, scores 33.8 on the Mind2Act World Clean validation split and reaches 71.5% success on LIBERO-PRO. WoRV-0 uses about 1/82 of the robot training GPU-hours and 1/84 of the model time per LIBERO-PRO episode reported for PEAR. Our model weights, code, and data are available at https://worv-ai.github.io/worv-0

## 来源说明

当前保存的是来源摘要，不代表论文全文。请以原始来源为准。

> 本页只呈现已保存的来源证据，不包含基于缺失正文的扩展推断。
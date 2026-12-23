---
title: "Demographic Bias in Text-to-Image Generation: A Cross-Model Assessment of Occupational Stereotypes and Mitigation Strategies"
date: 2026-12-23T22:54:39+08:00
draft: false
entry_kind: "auto"
tags: ["计算机视觉", "Prompt 工程", "cs.CV", "ArXiv", "来源快报"]
categories: []
source: "arxiv"
content_mode: "source_brief"
publication_tier: "C"
source_capture_mode: "abstract"
source_snapshot_sha256: "sha256:62243671afad01b2d91cfee66cbe38f2ca9dd1fa8cea908ecf97331411bb2124"
source_payload_sha256: "sha256:9374c1023b50567bd6080359d515576f753ed78d4324d10492b3b650c86463d4"
observation_id: obs_4ee7b66bece7054072697db1e9a6b93d8f2e7fbc721196871dff00e6f28be5d8
event_id: evt_2eaaaa6d4bb13d6a865ec927663b3e4245ae11b096a921faf838b25a0265c9fb
revision_id: rev_f1762e8c6ecca8f771ae562c8333cfbda3b69888af164e039173c69d65fca7fe
source_published_at: 2026-12-22T18:57:35Z
first_seen_at: 2026-12-23T14:53:03.337103Z
timestamp_confidence: publisher
lineage_relation: original
extractor_version: "source-contract-v1"
discovery_method: "arxiv_api"
source_completeness: "abstract_only"
source_is_truncated: false
source_support: 1.0
source_title_chars_original: 124
description: "当前保存的是来源摘要，不代表论文全文。请以原始来源为准。"
external_url: http://arxiv.org/abs/2612.37735v1
parent_observation_id: null
last_seen_at: 2026-12-23T14:53:03.337103Z
---

## 基本信息

- **来源**: arxiv
- **原始来源**: [http://arxiv.org/abs/2612.37735v1](http://arxiv.org/abs/2612.37735v1)
- **发布域名**: arxiv.org
- **分类**: cs.CV
- **作者**: Adnan Faisal、Shiti Chowdhury、Ajwad Abrar

## 来源摘要/节选

> Text-to-image (T2I) generative models are increasingly used in education, advertising, and digital communication, raising concerns about demographic representation. These models can reproduce occupational stereotypes and reinforce traditional social roles through imbalanced representations of gender, age, and race. Although previous studies have examined demographic bias and mitigation, integrated evaluations across model architectures, demographic classifiers, and prompting contexts remain limited. This study presents a unified framework for demographic bias assessment and mitigation using 84,000 images generated from 420 occupational prompts across four T2I models. Gender, age, and racial representation are assessed using DeepFace, FairFace, and zero-shot CLIP, supported by human validation. Prompt-based and embedding-based approaches are evaluated for gender debiasing. Baseline results reveal substantial male overrepresentation, with female representation ranging from 6.9% to 15.7% across all prompting conditions. Under neutral occupational prompts, prompt-based mitigation increases female representation from 5.3-17.5% to 41.5-50.8%, reducing Mean Absolute Deviation (MAD) from gender parity by 81-98% across the four models. Religion-conditioned prompts show lower female representation than neutral prompts, highlighting the influence of contextual framing. These findings demonstrate that improved overall gender balance does not necessarily eliminate occupation-specific disparities, emphasizing the importance of culturally sensitive demographic auditing and responsible T2I evaluation.

## 来源说明

当前保存的是来源摘要，不代表论文全文。请以原始来源为准。

> 本页只呈现已保存的来源证据，不包含基于缺失正文的扩展推断。
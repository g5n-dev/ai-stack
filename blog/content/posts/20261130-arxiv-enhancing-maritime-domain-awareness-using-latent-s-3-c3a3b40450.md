---
title: "Enhancing Maritime Domain Awareness using Latent Space Representations"
date: 2026-11-30T01:49:51+08:00
draft: false
entry_kind: "auto"
tags: ["计算机视觉", "cs.CV", "ArXiv", "来源快报"]
categories: []
source: "arxiv"
content_mode: "source_brief"
publication_tier: "C"
source_capture_mode: "abstract"
source_snapshot_sha256: "sha256:d1115b88fff490095dbd6695d0b5f75870e7dd3cf52c186e74bbd07e6c8ad4db"
source_payload_sha256: "sha256:af428ef59511809690982136aacf37408d8c9aef9c495f4083cca523d98704d0"
observation_id: obs_c3a3b404508cdbaf1b47d868adf04b94db7ca3753b60c8538251c465b4a76b3a
event_id: evt_10bafcf1ab2e7605edf82ff700ee4316f9541de0c000c8bbc17adb394e977038
revision_id: rev_94dd26a0ff216b5b75d33abc91d5b931222eee6a0292d25fb5c1b6dda346852e
source_published_at: 2026-11-25T18:51:36Z
first_seen_at: 2026-11-29T17:48:18.019407Z
timestamp_confidence: publisher
lineage_relation: original
extractor_version: "source-contract-v1"
discovery_method: "arxiv_api"
source_completeness: "abstract_only"
source_is_truncated: false
source_support: 1.0
source_title_chars_original: 70
description: "当前保存的是来源摘要，不代表论文全文。请以原始来源为准。"
external_url: http://arxiv.org/abs/2611.34899v1
parent_observation_id: null
last_seen_at: 2026-11-29T17:48:18.019407Z
---

## 基本信息

- **来源**: arxiv
- **原始来源**: [http://arxiv.org/abs/2611.34899v1](http://arxiv.org/abs/2611.34899v1)
- **发布域名**: arxiv.org
- **分类**: cs.CV
- **作者**: Rikard Vinge、Miguel A. Belenguer-Plomer、Isabelle Wittmann 等

## 来源摘要/节选

> This work presents a novel application of Earth Observation (EO) embeddings for Maritime Domain Awareness (MDA) from the perspective of the geospatial foundation model TerraMind. By operating directly on compressed latent-space representations rather than on the original Sentinel-1 imagery, this approach directly addresses the data gravity bottleneck that increasingly constrains operational EO processing, in line with the objectives of the Embed2Scale project. In particular, linear and non-linear probing of compressed embeddings, latent space representations of synthetic aperture radar (SAR) imagery, is used to detect, localise, and characterise vessels from Sentinel-1 GRD images. Vessel detection achieves a ROC-AUC of 0.95, while vessel localisation has a median error of around 300 m for vessels longer than 100 m, and vessel AIS type-code classification achieves 62% accuracy for the majority classes. The latter, however, is highly correlated with vessel length. These results reveal both the potential and current limitations of Geospatial Foundation Models (GeoFMs) when applied to fine-grained MDA understanding in real-world scenarios.
> Additionally, a new maritime remote sensing dataset is released, pairing about 2,000 Sentinel-1 images with temporally aligned AIS signals from commercial vessels. Through manual inspection, each candidate sample was verified for bounding-box quality and for consistency between the AIS-reported vessel length and the observed vessel extent, cross-checking vessel identity and location against publicly available vessel records and, where available, photographs. The dataset was made ready for use with the NeuCo-Bench neural compression benchmark framework, publicly available on HuggingFace through https://huggingface.co/datasets/embed2scale/S1-single-ship-downstream .

## 来源说明

当前保存的是来源摘要，不代表论文全文。请以原始来源为准。

> 本页只呈现已保存的来源证据，不包含基于缺失正文的扩展推断。
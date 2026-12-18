---
title: "Joint Discrete Diffusion"
date: 2026-12-19T05:59:04+08:00
draft: false
entry_kind: "auto"
tags: ["生成式 AI", "cs.LG", "ArXiv", "来源快报"]
categories: []
source: "arxiv"
content_mode: "source_brief"
publication_tier: "C"
source_capture_mode: "abstract"
source_snapshot_sha256: "sha256:8cf491ed5c62fc5efdc9c6f910ddf1ce09807bd760af366b54367c7ef16d1e5a"
source_payload_sha256: "sha256:0c6fb77e23b3175e281776558b56b5364b886d464ee1c8994d28411889488fd3"
observation_id: obs_f047182102d2b5ddf6fffdc0ac0ec447a0e46614dd02bbca537c5141e0951b6b
event_id: evt_73dd2e7a1e47b747babc5833061726cd6142f1d06c93bfb0b67c3e5bc60d41b6
revision_id: rev_aa558f89d766f44a91d1443e7da84f041236f83fe7d4d0e7fcf91b79663111bd
source_published_at: 2026-12-17T18:59:35Z
first_seen_at: 2026-12-18T21:57:24.553541Z
timestamp_confidence: publisher
lineage_relation: original
extractor_version: "source-contract-v1"
discovery_method: "arxiv_api"
source_completeness: "abstract_only"
source_is_truncated: false
source_support: 1.0
source_title_chars_original: 24
description: "当前保存的是来源摘要，不代表论文全文。请以原始来源为准。"
external_url: http://arxiv.org/abs/2612.29437v1
parent_observation_id: null
last_seen_at: 2026-12-18T21:57:24.553541Z
---

## 基本信息

- **来源**: arxiv
- **原始来源**: [http://arxiv.org/abs/2612.29437v1](http://arxiv.org/abs/2612.29437v1)
- **发布域名**: arxiv.org
- **分类**: cs.LG
- **作者**: Andreas Bjerregaard、Ole Winther

## 来源摘要/节选

> Discrete diffusion language models can generate many tokens in parallel, but typically sample each token independently within a step. Quality breaks down drastically at low step counts, motivating tractable models of the joint token distribution. We introduce joint discrete diffusion (JoDD), which adds a small linear-chain conditional random field (CRF) head to a frozen diffusion backbone to model the joint distribution over missing tokens with exact full-vocabulary normalization, marginalization, and sampling. Two ideas make this work in practice: a low-rank contextual parameterization of the pairwise transitions that adds little overhead, and a reveal-all objective that scores all missing tokens at once. Standard small-reveal ELBO training rarely reveals neighboring tokens together and therefore weakly supervises token dependence; reveal-all training removes this bottleneck and lets a single head work on any denoising budget. Across four frozen backbones (iLLaDA, Dream, MDLM, and Duo), a single $\sim$100k-parameter head outperforms native decoding in half the steps ($1.9\times$ throughput) and matched token entropy. From human text-arena evaluations on iLLaDA, reviewers strongly prefer JoDD over both a $1.7\times$ slower finetuned model and other joint approaches. Finally, a single cross-domain shared head extends these gains to math and code, matching finetuned accuracy roughly $1.2\times$ faster --- tasks where sampling multiple tokens per step is inherently difficult.

## 来源说明

当前保存的是来源摘要，不代表论文全文。请以原始来源为准。

> 本页只呈现已保存的来源证据，不包含基于缺失正文的扩展推断。
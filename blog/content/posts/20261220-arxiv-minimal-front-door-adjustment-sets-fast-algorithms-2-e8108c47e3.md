---
title: "Minimal Front-Door Adjustment Sets: Fast Algorithms for a Generalized Complete Criterion"
date: 2026-12-20T12:58:01+08:00
draft: false
entry_kind: "auto"
tags: ["AI", "cs.AI", "ArXiv", "来源快报"]
categories: []
source: "arxiv"
content_mode: "source_brief"
publication_tier: "C"
source_capture_mode: "abstract"
source_snapshot_sha256: "sha256:df2d82991521524e107c377c05dead6acee80f2d666419fc01884f72e27e7ff9"
source_payload_sha256: "sha256:dd639ccfce56f62b7c9ed2e9a612c4f3f280122fbd11cc72303117d0bac113e7"
observation_id: obs_e8108c47e3567d6692878f362b69795e8735ca0c2e79bed6f1089afaac8b6866
event_id: evt_779f0733651754427af1eb7769837939043aaf4d640136e5e697f631cfe58639
revision_id: rev_f204c87fbc0963a6210848c454c25cdb5484d81dde1bd8338e49247d7016de90
source_published_at: 2026-12-17T18:54:10Z
first_seen_at: 2026-12-20T04:56:36.664822Z
timestamp_confidence: publisher
lineage_relation: original
extractor_version: "source-contract-v1"
discovery_method: "arxiv_api"
source_completeness: "abstract_only"
source_is_truncated: false
source_support: 1.0
source_title_chars_original: 88
description: "当前保存的是来源摘要，不代表论文全文。请以原始来源为准。"
external_url: http://arxiv.org/abs/2612.29405v1
parent_observation_id: null
last_seen_at: 2026-12-20T04:56:36.664822Z
---

## 基本信息

- **来源**: arxiv
- **原始来源**: [http://arxiv.org/abs/2612.29405v1](http://arxiv.org/abs/2612.29405v1)
- **发布域名**: arxiv.org
- **分类**: cs.AI
- **作者**: Benito van der Zander、Esfandiar Mohammadi、Maciej Liśkiewicz

## 来源摘要/节选

> Front-door adjustment identifies causal effects from observational data even when the treatment and the outcome share unobserved confounders. Pearl's front-door criterion gives sufficient, but not necessary, graphical conditions for the validity of the front-door formula. Recently, Wu and Robeva proposed a generalized front-door criterion that admits strictly more front-door adjustment sets. We study its algorithmic aspects and reduce it to d-separation statements.
> This yields linear-time algorithms for testing a given set, for finding an adjustment set, and for finding a minimal adjustment set, all under constraints $\bI \subseteq \bZ \subseteq \bR$, an $O(n(n+m))$ algorithm for finding an adjustment set of minimum size, and algorithms enumerating all adjustment sets and all minimal adjustment sets with delay $O(n(n+m))$. In contrast to Pearl's criterion, the generalized criterion is therefore not only more widely applicable, but also algorithmically simpler.
> We extend the criterion and all algorithms to CPDAGs, with the same running times, and to MAGs and PAGs, after a preprocessing step that takes time $O(k(n+m))$ for $k$ children of the treatments.
> Combined with a recent complete criterion of Freni, Henckel and Weichwald, our results show that the minimal generalized front-door sets are exactly the minimal sets for which the front-door formula identifies the causal effect, in all these graph classes. Hence, our algorithms also find minimal and minimum identifying sets and list all minimal ones.
> Our techniques also improve the algorithms for finding a minimum d-separator or covariate adjustment set and for enumerating all minimal ones: our running time and delay time of $O(n(n+m))$ are never worse than the previously known bounds and better for sparse graphs.

## 来源说明

当前保存的是来源摘要，不代表论文全文。请以原始来源为准。

> 本页只呈现已保存的来源证据，不包含基于缺失正文的扩展推断。
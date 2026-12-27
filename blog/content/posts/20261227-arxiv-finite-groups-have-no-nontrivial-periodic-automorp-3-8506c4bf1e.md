---
title: "Finite Groups have no Nontrivial Periodic Automorphism Towers"
date: 2026-12-27T22:33:17+08:00
draft: false
entry_kind: "auto"
tags: ["AI Agent", "math.GR", "ArXiv", "来源快报"]
categories: []
source: "arxiv"
content_mode: "interpreted_brief"
publication_tier: "C+"
source_capture_mode: "abstract"
source_snapshot_sha256: "sha256:405464033b4be5435903f8a16e6f3066679ff7dca5d0c35c00e7903cc1ef6c9b"
source_payload_sha256: "sha256:c25d9980caf2ede2b20a80e7e516a20f482212317dd8f514c228778e93d45074"
observation_id: obs_8506c4bf1efce7123f29825aacedadfc4425447391babbfccd66635ce0c92b0a
event_id: evt_cbcd54965e26d75f2c4afd6304924526535ad58846f64a88d865b05746c0a994
revision_id: rev_c2023eec387784fbc5b08df75f3849e119468768c21a03cc2b9808f233f73cee
source_published_at: 2026-12-24T18:43:56Z
first_seen_at: 2026-12-27T14:31:50.975332Z
timestamp_confidence: publisher
lineage_relation: original
extractor_version: "source-contract-v1"
discovery_method: "arxiv_api"
source_completeness: "abstract_only"
source_is_truncated: false
source_support: 1.0
source_title_chars_original: 61
interpretation_sha256: "sha256:5cdee190670015fec406e24715e3ce36eb1049cf7aa9ce9ebf464e635698b4f2"
description: "本文研究有限群反复取自同构群后是否会周期性回到原群，结论是：若某一步与原群同构，那么第一次取自同构群时就已经同构。证明重点考察有限 \\(p\\)-群，并附有由 AI agents 完成的 Lean 形式化证明。"
external_url: http://arxiv.org/abs/2612.41408v1
parent_observation_id: null
last_seen_at: 2026-12-27T14:31:50.975332Z
---

## 基本信息

- **来源**: arxiv
- **原始来源**: [http://arxiv.org/abs/2612.41408v1](http://arxiv.org/abs/2612.41408v1)
- **发布域名**: arxiv.org
- **分类**: math.GR
- **作者**: Hazel Mak

## 要点解读

### 这是什么
本文研究有限群反复取自同构群后是否会周期性回到原群，结论是：若某一步与原群同构，那么第一次取自同构群时就已经同构。证明重点考察有限 \(p\)-群，并附有由 AI agents 完成的 Lean 形式化证明。

### 用在哪里
适用于研究有限群自同构塔、自同构群结构及形式化数学证明的读者，尤其可帮助理解相关周期性问题为何不能出现非平凡情形。

### 可以推断的
- 推测：关于有限 \(p\)-群的两个不等式，可能对其他自同构群问题也有独立用途。
- 推测：AI agents 与 Lean 形式化证明的结合，展示了自动证明在群论定理验证中的潜力。

## 来源摘要/节选

> We show that, up to isomorphism, the automorphism tower $\mathrm{Aut}^n(G)$ of a finite group $G$ cannot be periodic unless it is constant. This answers a question of Simon Thomas in the negative. In other words, if the $n$-fold iterated automorphism group $\mathrm{Aut}^n(G)$ is isomorphic to $G$ for some $n\ge 1$, then already $\mathrm{Aut}(G)\cong G$. The core of the proof is a pair of inequalities for finite $p$-groups that may be of separate interest. First, the elementary abelian rank never drops: $a(P)\le a(\mathrm{Aut}\,P)$ for every finite nonabelian $p$-group $P$. Second, when $\mathrm{Aut}\,P$ is a $p$-group and the rank does not grow, a natural measure of how far $P$ is from having a normal elementary abelian subgroup of largest order strictly decreases, unless it is already zero. In a periodic tower both quantities are constant, and what remains is a short analysis of $p$-groups with a normal elementary abelian subgroup of largest order. The argument was found by a system of AI agents, which also produced a complete formal proof of the theorem in Lean; an appendix describes how.

## 来源说明

当前保存的是来源摘要，不代表论文全文。请以原始来源为准。

> 「要点解读」由 AI Stack 依据上方已保存内容整理，不代表来源的完整表述；标注「推测：」的判断来自编辑，不是来源陈述。
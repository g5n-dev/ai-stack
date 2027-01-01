---
title: "Verifying the Verifiers: A Calibrated Audit of 15 Agent Benchmarks"
date: 2027-01-01T12:18:08+08:00
draft: false
entry_kind: "auto"
tags: ["智能体评测", "AI Agent", "cs.AI", "ArXiv", "来源快报"]
categories: ["智能体与检索"]
source: "arxiv"
content_mode: "source_brief"
publication_tier: "C"
source_capture_mode: "abstract"
source_snapshot_sha256: "sha256:74e16abf80120e9e03a9b803b670df326914236a1c6c56c5e1f305eadd266643"
source_payload_sha256: "sha256:a535b2c46673d75eba487b3d68ea0bcaa574eb7d1a0d2eb477b8980e23c7ad2c"
observation_id: obs_4ed413093d763cf31cf1683f1d986a3d7aa8002bc6d00d5210ff832e544c6ccc
event_id: evt_7ade0c6baa266b3ad404e7227ec0be274bc2b0b8af4aeee8b1850fa4be71fedc
revision_id: rev_5da193c2b8ec978cf505a017d5a100da45b49021c31f5fd884f5d31b66e9dc79
source_published_at: 2026-12-31T17:19:14Z
first_seen_at: 2027-01-01T04:17:03.253745Z
timestamp_confidence: publisher
lineage_relation: original
extractor_version: "source-contract-v1"
discovery_method: "arxiv_api"
source_completeness: "abstract_only"
source_is_truncated: false
source_support: 1.0
source_title_chars_original: 66
description: "当前保存的是来源摘要，不代表论文全文。请以原始来源为准。"
external_url: http://arxiv.org/abs/2612.50941v1
reading_hint: {"digest": "9e6e50d86d32887db1ce43d95e04698c3b358606b85ed99f2d420f8e547709d0", "spans": [[0, 104], [1319, 168]], "outline": {"problem": [105, 192], "method": [298, 184]}, "branches": [["20261109-arxiv-benchmarks-as-software-terminal-bench-and-the-case-5-554e91182f", "d77e473eadf760e127f37e0decb3386559a41fee72328446b0c3e7bde8caffc4", "结果验证"], ["20261002-arxiv-kalibench-a-fine-grained-benchmark-for-cybersecuri-0-ae01596b7c", "0c92cb28dcfa384399a965ef07bb0a6400c33ea085e1401c8ee07aa24dde61ba", "结果验证"], ["20260924-arxiv-swe-serve-benchmarking-agentic-engineering-for-pro-1-17e67473f8", "c681d3f40226eab0a41b2cc75351cdb3a051acf1856ad7f2e43c6d912115d548", "结果验证"], ["20260811-arxiv-consilience-for-verifier-free-test-time-scaling-1-9d6480d38b", "4e2203cba34fef9ed50411356639c3fed39f6e0808cebfb69212b0dad6945e8a", "结果验证"], ["20260513-arxiv_ai-alphagrpo-unlocking-self-reflective-multimodal-gen-0", "41724ba1be1e0af6c73ba7c51785aff65fcbca73ab9c4e05b161bf216f42bc0a", "结果验证"], ["20260317-arxiv_ai-horizonmath-measuring-ai-progress-toward-mathemati-1", "018278a9415fa5d1eab6d6e10ce2dcaedf4c0cf92006ef693fc6eb0398f1e92e", "结果验证"], ["20260313-arxiv_ai-incremental-neural-network-verification-via-learne-9", "70d8d2548880e037ce34dca2023e58396d6b393b1a7be5d76fb0cb79ffddef90", "结果验证"], ["20260227-arxiv_ai-mitigating-legibility-tax-with-decoupled-prover-ve-3", "7e92cf5d4341c7e3d86b12308819d2bf2ab8b612e10bc2dea03395d84cc2e645", "结果验证"]], "article": {"version": "source-article-v1", "spans": [[0, 104], [105, 192], [298, 184], [483, 168], [652, 109], [762, 64], [827, 85], [913, 135], [1049, 141], [1191, 127], [1319, 168]], "breaks": [3, 6, 9, 11], "relations": [[1, "method", 91, 4], [2, "method", 0, 10]], "perspective": {"key": "benchmark_choice", "rows": [0, 0], "digest": "a155abb1790bac1a70a0748577102a41007b53440cd2caad3da7593aa7680ada"}, "adapter": "105ea1038dd724636463545696d66e5c67001096ce485e90fd1467e1eeaefb18", "digest": "d8808e4abc077db51a595680d0ed1d65287c9b5a5a01becef225d2bcbb412b37"}}
parent_observation_id: null
last_seen_at: 2027-01-01T04:17:03.253745Z
---

## 基本信息

- **来源**: arxiv
- **原始来源**: [http://arxiv.org/abs/2612.50941v1](http://arxiv.org/abs/2612.50941v1)
- **发布域名**: arxiv.org
- **分类**: cs.AI
- **作者**: Dingjie Song、Yaoyao Qian、Lichao Sun 等

## 来源摘要/节选

> A score on an agent benchmark is only as good as the verifier that decides whether each task was solved. Recent audits find verifiers that fail correct work or pass incorrect work, but each audit uses its own instrument, so it is unclear how far a report can be trusted and how benchmarks compare. We present Verifier$^2$, an audit agent that reads a task's statement, tests, reference solution and agent runs and reports grading flaws, which a second model then upholds or rejects. We first measure how many flaws it finds among those that maintainers and reviewers have already documented, so that its reports on other benchmarks can be interpreted. It finds 70% of the known flaws in our test split, against 51% for the same model with a one-sentence prompt. We then audit 15 benchmarks that AI labs cite in model releases. Depending on the benchmark, between 17% and 96% of tasks have an upheld serious flaw. On eight leaderboards, flipping the outcomes that our model judge considers misgraded would move average scores by -5.0 to +9.7 points. On three of them, re-grading the same submissions with a changed verifier changes 0.7% to 4.4% of outcomes but does not confirm these shifts. Removing the flagged tasks, a common robustness check, reorders models no more than removing random tasks in our main analysis. In simulations, however, this check reaches 80% power only once flaws cost half of the models 9 to 16 points on average, and on three of the eight boards it never does.

## 来源说明

当前保存的是来源摘要，不代表论文全文。请以原始来源为准。

> 本页只呈现已保存的来源证据，不包含基于缺失正文的扩展推断。
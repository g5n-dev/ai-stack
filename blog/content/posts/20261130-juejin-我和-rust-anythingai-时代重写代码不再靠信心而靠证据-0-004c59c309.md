---
title: "我和 rust-anything：AI 时代，重写代码不再靠“信心“，而靠“证据“"
date: 2026-11-30T01:49:51+08:00
draft: false
entry_kind: "auto"
tags: ["掘金", "工程实践", "来源转写"]
categories: ["AI 工程"]
source: "juejin"
content_mode: "evidence_backed_rewrite"
publication_tier: "B"
source_capture_mode: "full_article"
source_snapshot_sha256: "sha256:fa5f65eba0d5f900e57c8772ac2dad83cb5f850aaff366f6c07c81f591652f1c"
source_payload_sha256: "sha256:85400957544b3774d0a4ec3a15aa711ae2201ea5d41f39bacb03405d4c1bfeda"
source_published_at: 2026-11-29T17:17:58Z
timestamp_confidence: feed
extractor_version: "source-contract-v2"
discovery_method: "article_html"
source_completeness: "complete"
parent_snapshot_sha256: "sha256:8f4f4ce87405418b555314b90fff028ad4a451beab954fa0590d2577e1ec7d8f"
source_is_truncated: false
source_support: 1.0
source_title_chars_original: 41
description: "核心结论 rust-anything 将 AI 辅助重写的重点放在验证，而非代码生成。它支持把应用中的函数、模块、CLI 或服务逐块迁移到 Rust，并围绕迁移单元建立测量、桥接、行为录制、差异比对、性能测试、门禁和回退流程。"
external_url: https://juejin.cn/post/7713510606993571875
observation_id: obs_004c59c3099a1b7eceba28f02c3d4b7542a10b55f8f9ba6650f70921200b4492
revision_id: rev_66c2ee9d1906bdb442afe84aab0b10e9b4dce36ead2941554dae7e3e2bd33c53
event_id: evt_be2655be5b45e5f174160726cd443951a18065f512f6e4efe75eaff8f5a067e8
lineage_relation: original
parent_observation_id: null
first_seen_at: 2026-11-30T00:10:30.294459Z
last_seen_at: 2026-11-30T00:00:00Z
---

## 转写说明

> 本文基于已校验的公开原文进行结构化转写与事实梳理，非原文转载。
> 转写保留可核验的技术事实，并将工程建议与来源观点明确分开。

- **原作者**: 吴佳浩Alben
- **原始来源**: [https://juejin.cn/post/7713510606993571875](https://juejin.cn/post/7713510606993571875)
- **原文发布时间**: Sun, 29 Nov 2026 17:17:58 GMT

## 核心结论

rust-anything 将 AI 辅助重写的重点放在验证，而非代码生成。它支持把应用中的函数、模块、CLI 或服务逐块迁移到 Rust，并围绕迁移单元建立测量、桥接、行为录制、差异比对、性能测试、门禁和回退流程。

项目的核心定位是：生成代码可以交给 AI 或开发者，工具负责提供证据，判断新实现是否与旧系统行为一致。因此，迁移单位从整个系统缩小到可独立验证的单元，允许新旧实现共存并逐步推进。

来源提到项目 2.0 的 Prettier 改写案例：速度约快 19 倍，17,224 次录制运行中有 15,861 次完全由 Rust 执行，输出与原版逐字节一致。这是项目方展示的案例数据，不代表所有迁移都有同等收益。

## 能力机制

- `profile`：采集性能与调用信息，为选择迁移目标提供依据。
- `bridge`：在新旧语言之间建立调用桥，使 Rust 实现能够替换原函数的位置。来源列出的底层传递库包括 napi-rs、PyO3 和 wasm-bindgen。
- `record`：记录被迁移单元在真实运行中的输入与输出，形成可用于后续比较的行为基线。
- `diff`：使用录制输入运行新实现，并逐条比较结果；来源要求每条录制用例保持一致，并报告差异位置。
- `bench`：比较迁移前后的性能，用于判断收益是否值得。
- `gate`：汇总前述证据并执行放行门禁，只有行为与性能检查通过才算完成。
- `report`：生成 `REPORT.md`，供变更评审使用。
- `disable`：停用 Rust 实现并回到原始版本。来源将其描述为字节级一致的回退机制。

项目没有把自己定位为自动代码转换器。其思路是把生成与验证分开：Rust 转换代码由开发者或 AI 完成，rust-anything 负责验证结果。

## 快速开始

安装并注册到支持的开发工具：

```bash
cargo install rust-anything
rust-anything setup
```

JavaScript 项目也可安装：

```bash
npm install -g rust-anything
```

用一条命令启动最简流程：

```bash
rust-anything go --agent claude -- python3 app.py
```

手动流程如下：

```bash
rust-anything profile . -- node bench.mjs
rust-anything bridge . src/fuzzy.ts
rust-anything record rust/fuzzy-rs
rust-anything build rust/fuzzy-rs
rust-anything diff rust/fuzzy-rs
rust-anything bench rust/fuzzy-rs
rust-anything gate rust/fuzzy-rs
rust-anything report rust/fuzzy-rs
rust-anything disable rust/fuzzy-rs
```

若项目包含多种语言，可在 `profile` 中显式指定语言。`--batch` 仅在 `profile` 推荐时使用，其参数格式为 `函数名:参数名`。

## 适用边界

该流程适合能够独立调用、录制并比较的迁移单元，尤其适用于需要保持旧行为、允许逐步替换且具备回退要求的场景。它并不要求一次迁移整个应用，但迁移粒度过小也需要谨慎：来源提醒，如果每个小函数都跨语言调用一次 Rust，性能可能比 JIT 更慢。

录制与差异比对只能覆盖已经采集到的行为，不能据此证明所有线上场景都被覆盖。因此，来源所强调的是通过真实运行记录建立规格，而不是用录制结果替代完整需求分析。

Rust 不会天然带来性能提升，是否值得迁移仍需由 `bench` 判断。回退机制也不意味着迁移可以省略评审；它解决的是上线后的恢复路径。来源提出的 Software Verification Runtime、Agent Runtime 类比以及工程师角色转变属于作者的设计观点，不是项目已实现功能的额外承诺。

## 核验清单

以下是基于来源流程整理的工程检查项：

1. 是否先用 `profile` 确认目标确实是慢点或高价值调用单元，而非凭直觉选择。
2. 是否明确迁移边界，并保留旧实现的回退路径。
3. 是否通过 `bridge` 完成新旧实现切换，避免一次性替换整个系统。
4. 是否在编写或生成 Rust 代码前建立可回放的真实行为记录。
5. 是否使用 `diff` 检查全部录制用例，并处理所有不一致项。
6. 是否使用 `bench` 验证性能收益，而非仅以“改用 Rust”作为依据。
7. 是否让 `gate` 成为最终放行条件，而不是依赖主观完成判断。
8. 是否用 `report` 保留行为、测试与性能证据，供代码评审核查。
9. 发布前是否再次确认 `disable` 路径可用，并验证能够恢复原始版本。

## 来源与核验

- [原始文章](https://juejin.cn/post/7713510606993571875)
- 页面事实以原始来源及其引用的官方资料为准；版本、星标和模型能力会随时间变化。
- AI Stack 不公开抓取到的全文快照，只发布独立转写与来源入口。

---
## 站内链接

- 分类： [AI 工程](/categories/ai-%E5%B7%A5%E7%A8%8B/)
- 标签： [掘金](/tags/%E6%8E%98%E9%87%91/) / [工程实践](/tags/%E5%B7%A5%E7%A8%8B%E5%AE%9E%E8%B7%B5/) / [来源转写](/tags/%E6%9D%A5%E6%BA%90%E8%BD%AC%E5%86%99/)

### 相关文章

- [6.结构化输出](/posts/20260718-juejin-6%E7%BB%93%E6%9E%84%E5%8C%96%E8%BE%93%E5%87%BA-0-80d50ad8af/)
- [GitHub Copilot for JetBrains 架构拆解：Provider / Endpoint / Skills / Sandbox / Polic](/posts/20260718-juejin-github-copilot-for-jetbrains-%E6%9E%B6%E6%9E%84%E6%8B%86%E8%A7%A3provider-endpoint-0-2a917f4cdc/)
- [从 Token 到 RAG：我这一周搭起的大模型基础认知地图](/posts/20260718-juejin-%E4%BB%8E-token-%E5%88%B0-rag%E6%88%91%E8%BF%99%E4%B8%80%E5%91%A8%E6%90%AD%E8%B5%B7%E7%9A%84%E5%A4%A7%E6%A8%A1%E5%9E%8B%E5%9F%BA%E7%A1%80%E8%AE%A4%E7%9F%A5%E5%9C%B0%E5%9B%BE-0-cd9514ced7/)
- [从零到一手撸 Agent 系列 — 第 1 篇：一个 Coding Agent 是什么？](/posts/20260718-juejin-%E4%BB%8E%E9%9B%B6%E5%88%B0%E4%B8%80%E6%89%8B%E6%92%B8-agent-%E7%B3%BB%E5%88%97-%E7%AC%AC-1-%E7%AF%87%E4%B8%80%E4%B8%AA-coding-agent-%E6%98%AF%E4%BB%80%E4%B9%88-0-b0628f7a64/)
- [从BFF到SSE：我在Vue项目里藏了个“AI翻译官”](/posts/20260719-juejin-%E4%BB%8Ebff%E5%88%B0sse%E6%88%91%E5%9C%A8vue%E9%A1%B9%E7%9B%AE%E9%87%8C%E8%97%8F%E4%BA%86%E4%B8%AAai%E7%BF%BB%E8%AF%91%E5%AE%98-0-9ec70466e8/)
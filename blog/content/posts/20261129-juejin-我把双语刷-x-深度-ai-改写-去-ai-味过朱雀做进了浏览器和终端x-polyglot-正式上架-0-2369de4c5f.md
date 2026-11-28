---
title: "我把「双语刷 X + 深度 AI 改写 + 去 AI 味过朱雀」做进了浏览器和终端：X Polyglot 正式上架 Chrome 商店"
date: 2026-11-29T02:57:07+08:00
draft: false
entry_kind: "auto"
tags: ["掘金", "工程实践", "来源转写"]
categories: ["AI 工程"]
source: "juejin"
content_mode: "evidence_backed_rewrite"
publication_tier: "B"
source_capture_mode: "full_article"
source_snapshot_sha256: "sha256:e7da05f70227dbbf30acd1b2a55b06fdd9e083c1c29355bf037e3335f63a04c1"
source_payload_sha256: "sha256:bcc7ad45b396dae72054437646a13630511ec38a0e3c2d2f3d01b5a464cc84d7"
source_published_at: 2026-11-28T14:15:50Z
timestamp_confidence: feed
extractor_version: "source-contract-v2"
discovery_method: "article_html"
source_completeness: "complete"
parent_snapshot_sha256: "sha256:2d1fd53559dde151ee6a47c185798ae8ff08e128b76c973bd952c8306fa45e55"
source_is_truncated: false
source_support: 1.0
source_title_chars_original: 67
description: "核心结论 X Polyglot 是一款面向 X（Twitter）的 Chrome 扩展，同时提供浏览器插件、远程 MCP 和 CLI 三种使用入口。它把双语阅读、基础翻译、AI 深度改写、去除 AI 腔调及 Markdown 处理整合到同一套账号与钱包体系中。"
external_url: https://juejin.cn/post/7712966444418023459
observation_id: obs_2369de4c5fb37d9e6acef860f1fab2059f8576c45e6ae208f98cc0b94d4e23e6
revision_id: rev_2baf65de9a42e612adca055e4fbb5433af70e9521635dd725b0d3172a7e4efae
event_id: evt_6a0c0676650682fa545ee2e78febf0c04cdb3056f5265212bd5881d520705406
lineage_relation: original
parent_observation_id: null
first_seen_at: 2026-11-28T18:55:46.538463Z
last_seen_at: 2026-11-28T18:57:07Z
---

## 转写说明

> 本文基于已校验的公开原文进行结构化转写与事实梳理，非原文转载。
> 转写保留可核验的技术事实，并将工程建议与来源观点明确分开。

- **原作者**: XiaoLei\_Liu
- **原始来源**: [https://juejin.cn/post/7712966444418023459](https://juejin.cn/post/7712966444418023459)
- **原文发布时间**: Sat, 28 Nov 2026 14:15:50 GMT

## 核心结论

X Polyglot 是一款面向 X（Twitter）的 Chrome 扩展，同时提供浏览器插件、远程 MCP 和 CLI 三种使用入口。它把双语阅读、基础翻译、AI 深度改写、去除 AI 腔调及 Markdown 处理整合到同一套账号与钱包体系中。

来源称，X 页面翻译、免费翻译和基础改写功能永久免费且无需登录；X 账号首次登录可获得 20 点体验额度。AI 改写、去 AI 味等能力面向更复杂的重写需求。

产品当前版本为 v0.2.2，已上架 Chrome 商店。来源中的折扣、优惠码及截止时间属于阶段性发布信息，不影响其功能核验。

## 能力机制

双语阅读针对 X 页面结构定制，覆盖 20 种核心语言。扩展会识别时间线帖子、评论区、X Articles 和文章卡片，只处理帖子正文，不翻译导航、按钮等界面元素。遇到中文或用户指定的目标语言时，会跳过已有内容，避免重复翻译。界面还提供 5 套双语高亮配色和 6 款悬浮球头像框。

发帖框与回复弹窗下方的工具栏提供“免费翻译”和“AI 改写”两种模式。前者生成基础译文并可回填；后者根据目标语种或 Auto 模式重写整段内容，支持智能匹配、自然口语、专业干货、犀利吐槽、故事叙事和友好互动六种风格。Auto 会结合当前回复的原推文语言与语境。

AI 改写附带三项辅助能力：超过 X 加权字数限制时可执行精简；回填前可查看改写前后 Diff；回填后可以撤销，并尽量保护 `@提及` 与链接。

“去 AI 味”模式用于调整句式和表达节奏，来源称其目标是保留核心观点、数字、专有名词、链接及 `@提及`，并降低腾讯朱雀 AI 检测的疑似度。它支持整篇处理，也可在长文中选中疑似段落进行局部改写。

X Articles 工作流支持整篇流式重写和划词精修。图片、代码块会被跳过，原生表格则可逐格改写。远程 MCP 可供 Claude Code、Cursor、Codex 调用；CLI 用于处理本地 Markdown 文档。

## 快速开始

1. 安装 Chrome 扩展，进入 X 页面。阅读双语内容时，可通过侧边悬浮球开启或关闭翻译。
2. 在发帖框或回复框输入内容，选择“免费翻译”可生成基础译文；选择“AI 改写”并指定风格、目标语言或 Auto，可获得重写结果。
3. 检查 Diff 后执行一键回填。若结果不符合预期，可使用撤销恢复原稿。
4. 处理疑似 AI 腔调时，将全文或选中段落放入编辑器，切换到“去 AI 味”，执行改写后确认并回填。
5. 终端中可运行以下来源已确认的命令：

```bash
npx x-polyglot-cli
```

该 CLI 用于对本地 `.md` 文档进行深度改写、去 AI 味或多语种转换，并保留代码块与排版。

6. 使用远程 MCP 时，在个人中心生成 API Key，再在 Claude Code、Cursor 或 Codex 中配置对应的 MCP 服务。密钥应通过环境变量或相应工具的密钥配置机制保存，不应写入正文或命令示例。

## 适用边界

该工具主要解决 X 场景下的阅读、发帖、回复、长文修改和本地文档重写，不属于通用网页翻译器。其翻译范围被限定在 X 的帖子、评论及文章内容，菜单和界面元素不参与翻译。

免费翻译侧重速度，AI 改写侧重整段重构与风格控制；两者并非同一能力。Auto 模式依赖当前推文及其语境，脱离原帖使用时，目标语言和表达方向可能需要人工指定。

来源将“过朱雀”描述为产品目标，并称改写可降低检测疑似度，但未提供检测协议、模型版本、稳定性数据或保证，因此不能据此认定所有改写结果都能通过朱雀检测，也不宜将其视为规避检测的确定性方案。

CLI 的“排版无损”主要指代码块和 Markdown 结构；表格、图片等更复杂内容的实际还原效果仍应逐项检查。来源未说明本地配置、账号数据或推理请求的完整存储与传输路径，不能进一步推断数据一定留在本机。原文中的促销、赠送点数和折扣信息具有时效性。

## 核验清单

- 核对 Chrome 商店中的扩展名称、发布方、当前版本及隐私说明是否与来源一致。
- 分别测试时间线帖子、评论区、X Articles 和文章卡片，确认仅正文发生翻译。
- 验证中文帖、英文帖及混排帖子是否按预期跳过或翻译。
- 对比免费翻译与 AI 改写结果，确认后者确实执行了整段重构。
- 检查六种风格、目标语言和 Auto 模式的实际输出是否符合预期。
- 验证 280 字精简是否保留关键信息，以及 Diff、撤销、`@提及` 和链接保护是否正常。
- 在 X Articles 中分别测试图片、代码块、普通段落和表格，确认跳过及写回行为。
- 使用短文和长文分别测试整篇去 AI 味与选中段落改写。
- 若使用朱雀检测，记录检测时间、输入版本和结果，避免把单次结果当作稳定保证。
- 使用 CLI 处理包含标题、列表、表格、代码块和链接的 Markdown 文件，并人工检查排版。
- 通过环境变量或工具的密钥管理功能配置 API Key，确认日志、命令历史和文档中没有明文密钥。

## 来源与核验

- [原始文章](https://juejin.cn/post/7712966444418023459)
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
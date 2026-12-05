---
title: "Kibana Enhance：一键检查并调整现有仪表板的样式"
date: 2026-12-05T07:56:28+08:00
draft: false
entry_kind: "auto"
tags: ["掘金", "工程实践", "来源转写"]
categories: ["AI 工程"]
source: "juejin"
content_mode: "evidence_backed_rewrite"
publication_tier: "B"
source_capture_mode: "full_article"
source_snapshot_sha256: "sha256:06eceb85de1467b3be948d5c27ec02279e84715fbfc2c2bb46f42eedfd94a5ef"
source_payload_sha256: "sha256:05bb0249009dd94457dce16e9e7d18bbcfa0413ce906c27dbf9c17ba383a486c"
source_published_at: 2026-12-04T22:55:22Z
timestamp_confidence: feed
extractor_version: "source-contract-v2"
discovery_method: "article_html"
source_completeness: "complete"
parent_snapshot_sha256: "sha256:70c1564553d0a412cfc1713806cc702ad4cadfc281b1b2f7ff5b54838a2080d0"
source_is_truncated: false
source_support: 1.0
source_title_chars_original: 30
description: "核心结论 Kibana Enhance 是一种面向已有仪表板的 AI 辅助整理功能。用户在编辑模式下启动 Enhance 后，智能体会读取各个面板实际执行的查询，判断仪表板当前衡量的内容，并据此调整标题、说明、图表样式、面板布局，必要时新增面板、控件，或移除重复及与主题无关的面板。"
external_url: https://juejin.cn/post/7715326207739150346
observation_id: obs_0f1e2a5a672cd92ff61f1fa127f8b69476acd79d6d7283be6ad0fed1c61ff6c4
revision_id: rev_188ee61f028837bbe2d40d3ec17ccb09bbd6607a04c7fdd148fd2b3bde590cec
event_id: evt_4e6fd22e5dc2c1fec90dd8402b2db4744961e394f4d5ce68718453748bf043b4
lineage_relation: original
parent_observation_id: null
first_seen_at: 2026-12-04T23:55:08.460110Z
last_seen_at: 2026-12-04T23:56:28Z
---

## 转写说明

> 本文基于已校验的公开原文进行结构化转写与事实梳理，非原文转载。
> 转写保留可核验的技术事实，并将工程建议与来源观点明确分开。

- **原作者**: Elasticsearch
- **原始来源**: [https://juejin.cn/post/7715326207739150346](https://juejin.cn/post/7715326207739150346)
- **原文发布时间**: Fri, 04 Dec 2026 22:55:22 GMT

## 核心结论

Kibana Enhance 是一种面向已有仪表板的 AI 辅助整理功能。用户在编辑模式下启动 Enhance 后，智能体会读取各个面板实际执行的查询，判断仪表板当前衡量的内容，并据此调整标题、说明、图表样式、面板布局，必要时新增面板、控件，或移除重复及与主题无关的面板。

用户可以选择两种调整范围：

- **Appearance and content**：同时调整外观和内容，可新增、修改、替换或删除面板。
- **Appearance only**：仅改善外观和可读性，保留现有可视化、查询及面板内容。

Enhance 的处理结果会实时显示，但只有用户检查并点击“保存”后才会写入仪表板。当前功能处于技术预览阶段，来源提到 Elasticsearch 9.6 和 Elastic Cloud Serverless 的预览可用范围，并说明未来 Elastic Stack 版本计划提供该能力。

## 能力机制

Enhance 沿用了 Elastic Agent Builder 根据提示词生成仪表板的工作流，但将流程扩展到已有仪表板。Kibana 启动新对话时，会附加当前仪表板状态，包括尚未保存的修改，并发送“优化此仪表板”的请求。

主智能体主要负责理解内容和组织结果：

- 读取面板查询，判断实际指标。
- 检查索引映射，寻找数据支持但尚未展示的趋势或分类。
- 识别重复面板和与仪表板主题无关的面板。
- 更新标题、说明、面板和分区。
- 指定布局顺序，使汇总指标、趋势图和分类明细依次排列。

图表样式由独立的图表配置生成器处理。Enhance 通过面板输入中的 `applyChartRules` 标志，启用统一的可读性规则。生成器会重新设置颜色、图例、坐标轴标题和数字格式，移除自定义样式，并依据查询实际衡量的内容重新命名图表。

在“仅外观”模式下，`preserveESQL` 用于保留现有 ES|QL 查询，使生成器跳过查询生成步骤。在“外观和内容”模式下，智能体可以修改查询，或在保留查询的同时添加新面板。图表配置生成器会验证返回结果；验证失败时可以重试，整个工具调用最多尝试三次。面板查询与样式配置可以并行处理。

## 快速开始

1. 在 Kibana 中以编辑模式打开仪表板。
2. 从仪表板标题旁的应用菜单选择 **Enhance**。
3. 聊天侧栏会自动打开，当前仪表板会作为上下文附加。
4. 选择调整范围：
   - **Appearance and content**
   - **Appearance only**
5. 如有特定约束，可在“补充具体要求”字段中说明，例如要求保留某个面板。若跳过该步骤，默认使用“外观和内容”。
6. 查看智能体实时生成的标题、说明、查询、图表及布局变化。
7. 可继续在聊天中提出修改要求，例如将延迟图改为折线图、添加地区维度图表或把 KPI 移到顶部。
8. 确认无误后点击 **Save** 保存；如结果不符合预期，可使用 **Undo** 逐步撤销，或通过 **Reset changes** 恢复到上次保存的版本。

使用前需要满足以下条件：

- 对目标仪表板拥有 **All** 权限。
- 可以访问已配置模型的 Elastic Agent Builder。
- 仪表板至少包含一个 ES|QL 面板。

## 适用边界

Enhance 面向已有 Kibana 仪表板的样式整理和内容重组，不等同于任意查询生成器。它依据现有面板查询、索引映射和已有数据提出修改，因此无法展示底层数据不支持的趋势或分类。

模式差异决定了可修改范围。“仅外观”模式不会新增面板或控件，并要求保留现有图表面板及查询；“外观和内容”模式可以修改 ES|QL 查询、替换可重建的面板，也可以添加时间趋势、字段细分图表和常用筛选控件。

由于智能体会根据仪表板和数据动态生成方案，即使对同一仪表板运行两次，结果也可能不同。Reset changes 还会丢弃运行 Enhance 前尚未保存的原有编辑，因此执行重置前应先保存自己的改动。

## 核验清单

- 确认仪表板处于编辑模式，并已从标题旁菜单启动 Enhance。
- 确认聊天侧栏已附加当前仪表板上下文。
- 明确选择“仅外观”或“外观和内容”，并填写需要保留的面板等约束。
- 检查每个面板的标题、说明和查询是否与实际指标一致。
- 检查 ES|QL 图表的颜色、图例、坐标轴标题、数字格式及标签。
- 检查面板是否按汇总指标、趋势图、分类明细的顺序布局在 48 列网格中。
- 核对新增或删除的面板、控件及重复项是否符合所选模式。
- 在“仅外观”模式下，确认所有图表面板及其查询均被保留。
- 在保存前检查未保存编辑，避免被 Reset changes 一并丢弃。
- 满意后手动点击 Save，并重新打开仪表板确认修改已经写入。

## 来源与核验

- [原始文章](https://juejin.cn/post/7715326207739150346)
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
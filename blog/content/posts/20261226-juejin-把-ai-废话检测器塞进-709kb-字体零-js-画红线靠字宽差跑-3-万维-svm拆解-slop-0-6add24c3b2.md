---
title: "把 AI 废话检测器塞进 709KB 字体？零 JS 画红线、靠字宽差跑 3 万维 SVM，拆解 Slop Sans"
date: 2026-12-26T17:55:46+08:00
draft: false
entry_kind: "auto"
tags: ["掘金", "工程实践", "来源转写"]
categories: ["AI 工程"]
source: "juejin"
content_mode: "evidence_backed_rewrite"
publication_tier: "B"
source_capture_mode: "full_article"
source_snapshot_sha256: "sha256:55ac1577c646c0307c9341ba0705c6e6c54fe77e7ea2331dc8582c883413c27d"
source_payload_sha256: "sha256:86515d51ea2e1aed8b25dff0c60797b19100c445f2434f7bdb54c40b7c52c54c"
source_published_at: 2026-12-26T09:40:37Z
timestamp_confidence: feed
extractor_version: "source-contract-v2"
discovery_method: "article_html"
source_completeness: "complete"
parent_snapshot_sha256: "sha256:32dbe7ca203cc18704b398785d6ea95c88a5869984026a56406ecdab109287ed"
source_is_truncated: false
source_support: 1.0
source_title_chars_original: 58
description: "核心结论 Slop Sans 把两类能力编译进约 709KB 的网页字体：一是基于 OpenType 的短语匹配状态机，用 为命中的英文套话绘制红色波浪线；二是基于 的 30,000 维线性 SVM，将特征权重转换为字形水平推进量，通过同一段文字在开关 时的渲染宽度差得到分类分数。"
external_url: https://juejin.cn/post/7723379621941919771
observation_id: obs_6add24c3b279b52408f9f2d5883b13b01255b50300f8da8a30637192c2a2ef65
revision_id: rev_2f49bda9fd79be0223102c1b259fb69f580c8a5e2fe63a29eaabe0ef33673052
event_id: evt_3c66e40c4391701e6cffec2046cd62f3ee623f9d00e943e695d95612d5175905
lineage_relation: original
parent_observation_id: null
first_seen_at: 2026-12-26T09:54:21.489178Z
last_seen_at: 2026-12-26T09:55:46Z
---

## 转写说明

> 本文基于已校验的公开原文进行结构化转写与事实梳理，非原文转载。
> 转写保留可核验的技术事实，并将工程建议与来源观点明确分开。

- **原作者**: 一颗洋葱
- **原始来源**: [https://juejin.cn/post/7723379621941919771](https://juejin.cn/post/7723379621941919771)
- **原文发布时间**: Sat, 26 Dec 2026 09:40:37 GMT

## 核心结论

Slop Sans 把两类能力编译进约 709KB 的网页字体：一是基于 OpenType `GSUB calt` 的短语匹配状态机，用 `COLR` 为命中的英文套话绘制红色波浪线；二是基于 `GPOS ss03` 的 30,000 维线性 SVM，将特征权重转换为字形水平推进量，通过同一段文字在开关 `ss03` 时的渲染宽度差得到分类分数。字体侧高亮不依赖 JavaScript。

来源给出的盲测结果以人类文章误报率不超过 1% 为约束：在 1,850 组公开人机对照段落上，检出率为 62.8%，其 90 亿参数教师模型为 61.0%；在 485 组 HAPE 保留集上，字体方案检出率为 91.3%，教师模型为 33.8%。这些数字反映特定数据集和误报约束下的表现，不等同于普遍适用于所有文本。

## 能力机制

短语检测利用 `GSUB` 对前文、当前字符和后文的上下文匹配能力。以短语前缀匹配为例，后续字符被放入前瞻区，只有完整边界成立时才切换到带下划线的彩色字形；继续输入使边界失效后，排版引擎会恢复普通字形。短语库由模板组合、人机语料中的高频表达，以及带拉普拉斯平滑的朴素贝叶斯词对模型共同生成。

彩色波浪线由 `COLR` 图层渲染。构建器依据每个字形的实际宽度安排波浪周期、振幅和基准高度，以减少窄字与宽字连接时的断茬，同时继承原字体的字距信息。

段落评分走的是另一条路径。构建流程先由 9B 教师模型生成软标签，并加入 16,140 组人类文本与改写文本对照样本；线性 SVM 从 48,000 个字符 n-gram 中筛出 30,000 个特征，再把权重量化为有符号整数。每项整数权重都注册成一次 `XAdvance` 调整。

关键匹配规则只消费一个字符，其余字符进入零消费前瞻区，因此排版游标逐字移动时，相邻且重叠的 n-gram 都能贡献权重。最终分数等于开启 `ss03` 与关闭 `ss03` 时的总渲染宽度之差。来源称 Python、HarfBuzz TTF 与 Chrome WOFF2 三端的打分一致性超过 99%。

## 快速开始

将字体文件放在页面可访问位置，并用 CSS 启用字体及上下文替换：

```css
@font-face {
  font-family: "Slop Sans";
  src: url("./SlopSans.woff2") format("woff2");
}

.editor-draft {
  font-family: "Slop Sans", sans-serif;
  font-feature-settings: "calt" 1;
}
```

`calt` 用于触发短语状态机。需要读取段落分数时，可分别以 `ss03` 开启和关闭的状态渲染同一文本，再比较两次测得的总宽度。整个过程不需要为高亮功能编写 JavaScript。

## 适用边界

当前词库和字符特征面向英文语料。中文若直接编译大规模字符组合，会显著扩大 `GSUB`、`GPOS` 查找表，因此更适合挑选少量高频短语或连接词形成子集。跨行自动折行也可能截断短语匹配及连字高亮。

该方案主要识别高频、固定或带统计特征的表达，适合作为写作过程中的辅助提示。来源明确将其定位为风格检查工具，不应据此判断作者身份、学术不端或文本来源。高亮由字体排版完成这一事实，也不能被扩大解释为所有外部系统中的数据处理都不存在外发；部署者仍需分别核查编辑器、网络环境和数据链路。

## 核验清单

1. 确认 `SlopSans.woff2` 能被目标编辑器或浏览器加载，且 `calt` 已开启。
2. 分别测试短语完整结束、继续追加字符以及行尾折行，观察彩色字形能否随上下文边界正确切换。
3. 检查 `COLR` 波浪线在不同宽度字母之间是否连续，并确认普通字形的字距未出现明显变化。
4. 对同一段文本分别测量 `ss03` 开启和关闭时的宽度，验证差值是否稳定；比较时应保持字体、文本和排版条件一致。
5. 若需要复现构建过程，可重点核对源码中的 `build.py` 与 `positioning.py`：前者涉及短语规则和彩色波浪线，后者涉及权重量化、上下文定位及宽度累加。
6. 独立评估时同时统计人类文本误报率和机器文本检出率，并固定不超过 1% 的人类误报约束，避免只比较召回率。

## 来源与核验

- [原始文章](https://juejin.cn/post/7723379621941919771)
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
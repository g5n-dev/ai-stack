---
title: "XXL-AI v1.8.0 发布｜AI应用开发平台（可观测、定时任务、长期记忆强化）"
date: 2026-11-30T08:12:19+08:00
draft: false
entry_kind: "auto"
tags: ["掘金", "工程实践", "来源转写"]
categories: ["AI 工程"]
source: "juejin"
content_mode: "evidence_backed_rewrite"
publication_tier: "B"
source_capture_mode: "full_article"
source_snapshot_sha256: "sha256:fde2e5847b0f61213852fd296ffcc10256590adb88ac957fe59da0802f89ba6a"
source_payload_sha256: "sha256:713ba8a98a54b14b7d579044b74d2835c439b6733a47198dc4bf32d1b6fe7e6a"
source_published_at: 2026-11-29T15:55:41Z
timestamp_confidence: feed
extractor_version: "source-contract-v2"
discovery_method: "article_html"
source_completeness: "complete"
parent_snapshot_sha256: "sha256:d002f0f7b09360b75ae63a701cf05e381431ee80e7dd505fa00eac88b88e85dc"
source_is_truncated: false
source_support: 1.0
source_title_chars_original: 42
description: "核心结论 XXL-AI v1.8.0 的重点不是单纯增加模型供应商，而是统一云版与本地版的 Agent 运行时结构，并补强可观测性、任务调度、项目记忆和扩展管理。"
external_url: https://juejin.cn/post/7713146616175165466
observation_id: obs_f606ef4ee7098d12d2483a8eb2d24da6248425d315999a225080ef08dfa4e794
revision_id: rev_09c104209c5e0a8011de3d05ff4fe447f485bab4dbe2684e7365f16a20b30042
event_id: evt_a3e1cf2cc774e46dba2f1c43393e10cc067e0890db571220fdd5854804bf1771
lineage_relation: original
parent_observation_id: null
first_seen_at: 2026-11-30T00:10:30.294519Z
last_seen_at: 2026-11-30T00:12:19Z
---

## 转写说明

> 本文基于已校验的公开原文进行结构化转写与事实梳理，非原文转载。
> 转写保留可核验的技术事实，并将工程建议与来源观点明确分开。

- **原作者**: 许雪里
- **原始来源**: [https://juejin.cn/post/7713146616175165466](https://juejin.cn/post/7713146616175165466)
- **原文发布时间**: Sun, 29 Nov 2026 15:55:41 GMT

## 核心结论

XXL-AI v1.8.0 的重点不是单纯增加模型供应商，而是统一云版与本地版的 Agent 运行时结构，并补强可观测性、任务调度、项目记忆和扩展管理。

云版定位为多用户 Web 服务端，面向 Agent 编排、发布、权限治理与团队协作；Desk 定位为跨平台桌面客户端，面向个人在本机项目目录中使用文件、终端和浏览器能力。两者共享 Harness 运行逻辑，但部署形态、数据支撑与使用边界不同。

Desk 数据保存在本地 SQLite，但这只说明配置和业务数据采用本地持久化，不能据此推断模型请求、工具调用或推理数据一定不出本机；实际数据流向仍取决于所配置的模型供应商及外部工具。

## 能力机制

Harness 负责收敛 Agent 的全部运行逻辑，包括模型请求、工具执行、MCP/SKILL 装配、上下文组装、会话轮次和运行时进程。内部按 Loop、Content、Session、Tool、Runtime、Model、Memory、Mcp、Skill 九个组件组织。Chat 与 Schedule 复用 Harness，配置 CRUD、消息落库、文件监听、WebView 控制及页面展示等模块不参与会话 Loop。

Desk 的观测面板新增会话信息页，集中展示会话设置、统计、Token 用量、上下文占用和会话摘要，并可同时查看会话消息与模型通信，用于定位 Agent 行为问题。

本地版增加项目记忆，可查看、编辑、删除，并按项目跨会话沉淀和主动注入。上下文结构与提示词生成逻辑得到精简。新建会话和定时任务触发时会检查模型是否停用。

云版新增本地 SKILL 压缩包上传与解析、全局 SKILL 共享引用，并开放文件、终端等内置工具的查看和编排。云端运行时采用工作区与用户二级隔离，临时目录也按规范管理。

## 快速开始

云版支持 Docker Compose 部署。取得源码并进入仓库根目录后，可按来源中的构建顺序执行：

```bash
cd xxl-ai-ui && npm install && npm run build && npm run sync:dist && cd ..
mvn clean package
cd ./docker/
docker compose up -d
```

停止服务使用：

```bash
docker compose down
```

部署可通过 `.env` 自定义配置，例如使用 `MYSQL_PATH` 设置 MySQL 数据持久化目录。云版运行依赖包括 MySQL、Redis 和 Milvus。

Desk 可安装 macOS、Windows 或 Linux 对应客户端。配置模型供应商后即可使用本机项目相关能力。macOS 安装提示文件损坏时，来源说明原因是安装包未签名；将应用拖入 `/Applications` 后可执行：

```bash
sudo xattr -rd com.apple.quarantine /Applications/XXL-AI-Desk.app
```

## 适用边界

云版适合需要多用户、多业务空间、供应商接入、Agent 发布、RBAC 权限及集群部署的场景。其前端为 Vue 3、Vite、Element Plus 和 TypeScript，服务端为 Spring Boot、MyBatis 与 XXL-SSO。

Desk 适合单用户本地工作台及直接操作本机项目与系统能力，持久化依赖仅为本地 SQLite。云版与 Desk 不应简单按“数据是否本地”划分：云版本身采用服务端数据库，Desk 也可能连接远程模型供应商或 MCP 服务。

工程上应将 Harness 视为 Agent Loop 的唯一归属层，新增运行能力应收口到九类组件，避免业务模块重新介入会话循环。启用项目记忆、SKILL、工具和 MCP 时，还需分别检查隔离边界及实际数据流向，不能从存储位置推断外部调用不会发生。

## 核验清单

- Harness 是否覆盖模型请求、工具执行、上下文、轮次及进程管理。
- 运行逻辑是否仅位于 Harness，业务模块是否保持数据支撑与渲染职责。
- Desk 观测面板能否查看会话统计、Token、上下文、摘要及模型通信。
- 项目记忆能否按项目查看、编辑、删除并跨会话注入。
- Schedule 是否处理关机或休眠导致的过期任务，策略包含忽略与立即执行。
- 云版是否完成 SKILL 上传解析、内置工具编排及运行时目录隔离。
- Desk 与云版是否在新建会话或任务触发时执行模型停用检测。
- macOS 安装问题是否按“未签名”原因处理，而非直接认定文件已损坏。
- 验证数据边界时，分别检查 SQLite、MySQL、Redis、Milvus、模型供应商及 MCP 的实际访问路径。

## 来源与核验

- [原始文章](https://juejin.cn/post/7713146616175165466)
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
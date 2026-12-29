---
title: "Redis + LangChain：给 AI Agent 做一个会过期、可共享的短期记忆"
date: 2026-12-29T09:53:50+08:00
draft: false
entry_kind: "auto"
tags: ["AI Agent", "掘金", "工程实践", "来源转写"]
categories: ["AI 工程"]
source: "juejin"
content_mode: "evidence_backed_rewrite"
publication_tier: "B"
source_capture_mode: "full_article"
source_snapshot_sha256: "sha256:844465d1f98e70b309c5a1afe655ab7dfac64c7411605c89ad1890a0f26a3143"
source_payload_sha256: "sha256:019676914855405bdec49850608a1148c8a000737844d0e8e710be47916fff18"
source_published_at: 2026-12-29T01:44:21Z
timestamp_confidence: feed
extractor_version: "source-contract-v2"
discovery_method: "article_html"
source_completeness: "complete"
parent_snapshot_sha256: "sha256:551ca8920914ee7ff082dcc9acd331fe3a6814d9fefc1f0cac17b1b39c5e7a28"
source_is_truncated: false
source_support: 1.0
source_title_chars_original: 44
description: "核心结论 来源方案用 Redis、LangChain 摘要中间件和 Redis TTL 组合实现 Agent 短期记忆，主要解决四类问题：跨请求延续会话、多实例共享状态、闲置数据自动清理，以及长对话的上下文压缩。"
external_url: https://juejin.cn/post/7724273091388309531
observation_id: obs_17a5d5e8bdf3703b6083083d81cb00c8406daedf3037676091d9e5dfdc8b135a
revision_id: rev_7e8785003f1742670f54d80378be2a5089ef69d91b732ff964620d1af0bbe19b
event_id: evt_8dd03d49795d30917639c13ecf243d8ac9d7747f89b0ce3956476369093029fb
lineage_relation: original
parent_observation_id: null
first_seen_at: 2026-12-29T01:51:53.068001Z
last_seen_at: 2026-12-29T01:53:50Z
---

## 转写说明

> 本文基于已校验的公开原文进行结构化转写与事实梳理，非原文转载。
> 转写保留可核验的技术事实，并将工程建议与来源观点明确分开。

- **原作者**: YIAN
- **原始来源**: [https://juejin.cn/post/7724273091388309531](https://juejin.cn/post/7724273091388309531)
- **原文发布时间**: Tue, 29 Dec 2026 01:44:21 GMT

## 核心结论

来源方案用 Redis、LangChain 摘要中间件和 Redis TTL 组合实现 Agent 短期记忆，主要解决四类问题：跨请求延续会话、多实例共享状态、闲置数据自动清理，以及长对话的上下文压缩。

该方案属于短期记忆层：Redis 保存当前会话的近期消息和摘要，不承担永久记忆；长期偏好、跨会话事实等仍需 PostgreSQL、向量库等单独承载。来源事实表明，模型 API 本身无状态，因此请求处理前必须主动加载历史消息。

工程上应将 Redis 定位为共享会话存储，而不是本地推理数据缓存，也不能仅凭消息写入 Redis 就推断全部推理数据不会离开服务环境。

## 能力机制

示例以 `sessionId` 区分会话，Key 格式为 `agent:short_memory:{sessionId}:messages`。每轮请求先通过 `GET` 读取历史，追加本轮用户消息后交给 Agent；Agent 执行期间由 `summarizationMiddleware` 处理过长历史，返回的消息状态再以 `SET ... EX ...` 写回。每次写入都会刷新 TTL，示例配置为 1800 秒，因此持续使用的会话会持续续期。

消息以 JSON String 保存，而不是 Redis List。写入前通过 `mapChatMessagesToStoredMessages` 转换为可序列化对象，读取后通过 `mapStoredMessagesToChatMessages` 恢复，避免自行处理角色、内容和工具调用等消息结构。

摘要中间件在示例中达到 8 条消息时触发，保留最近 4 条原文，将较早内容合并为摘要。摘要可减少传入模型的上下文规模，但属于有损压缩，仍可能遗漏细节。

存储层提供加载、保存、清空和查询 TTL 四类操作。来源还明确指出，当前实现是典型的“读—改—写”，同一会话并发请求可能互相覆盖；生产环境应按会话串行化，或采用乐观锁、带唯一令牌的分布式锁等机制。

## 快速开始

来源项目使用 Node.js、`ioredis`、LangChain、`ChatOpenAI` 和 Redis 7。启动示例 Redis 的确认命令为：

```bash
docker compose up -d
```

宿主机映射端口为 `6380`，运行示例前需要配置以下环境变量：

```text
REDIS_HOST
REDIS_PORT
REDIS_DB
MODEL_NAME
OPENAI_API_KEY
OPENAI_BASE_URL
MEMORY_TTL_SECONDS
MEMORY_KEY_PREFIX
MEMORY_SESSION_ID
```

其中 Redis 连接参数可使用来源示例中的 `localhost`、`6380` 和 `0`；模型地址与名称应按实际服务填写。密钥只配置 `OPENAI_API_KEY` 环境变量，不要写入代码或提交真实密钥。

来源允许把非密钥配置放入 `.env`，但工程建议同时校验端口、TTL 等数值类型，避免空字符串或非法值进入 Redis 客户端配置。

## 适用边界

该方案适用于需要在短时间内维持多轮对话、允许会话闲置后自动失效，并希望多个 Agent 实例共享同一会话状态的场景。它不适合直接承担跨会话长期记忆，也不适合需要按单条消息检索、超长历史回放或复杂流式消费的数据集；这些需求可再评估 Redis List、Stream 或持久化方案。

生产落地还需补齐以下边界：

- `sessionId` 必须由服务端生成或校验，并验证访问权限；Key 前缀只是命名空间，不是权限控制。
- 滑动过期不代表最大保留期限。业务若要求绝对期限，还需记录创建时间或绝对过期时间。
- 摘要可能损失数字、日期、否定条件和最新偏好，关键事实可单独保存，并对摘要结果做评测。
- Redis 读写失败时，应明确选择严格失败、无历史降级或从主存储恢复，不能静默吞掉异常。
- 对话内容可能包含敏感数据，应限制 Redis 网络暴露、配置认证和 ACL，并避免在日志中打印完整消息。
- 消息结构可增加版本字段，以便 LangChain 或业务字段变化后迁移旧数据。

## 核验清单

1. 验证不同 `sessionId` 使用不同 Redis Key，清空操作只删除目标会话。
2. 验证请求切换到另一 Agent 实例后，仍能通过相同 `sessionId` 读取历史。
3. 检查每次保存都携带 TTL，且实际剩余时间随写入重新计算。
4. 确认保存的是经过摘要中间件处理后的完整消息状态，而不是仅追加单条消息。
5. 在达到摘要触发阈值后，检查输出同时包含历史摘要和近期原文。
6. 对同一会话发起并发请求，检查是否存在消息覆盖；未解决前不要按生产并发模型使用。
7. 模拟 Redis 读取和写入失败，确认系统行为、日志、指标与告警符合预期。
8. 检查 `.env`、源码仓库及日志中没有真实密钥或完整敏感对话。
9. 验证摘要对姓名、日期、偏好、约束和任务进度的保留情况，并监控压缩前后的 Token 变化。
10. 若存在绝对保留期限、跨会话偏好或消息结构升级需求，分别验证时间约束、长期记忆提取及序列化迁移机制。

## 来源与核验

- [原始文章](https://juejin.cn/post/7724273091388309531)
- 页面事实以原始来源及其引用的官方资料为准；版本、星标和模型能力会随时间变化。
- AI Stack 不公开抓取到的全文快照，只发布独立转写与来源入口。

---
## 站内链接

- 分类： [AI 工程](/categories/ai-%E5%B7%A5%E7%A8%8B/)
- 标签： [AI Agent](/tags/ai-agent/) / [掘金](/tags/%E6%8E%98%E9%87%91/) / [工程实践](/tags/%E5%B7%A5%E7%A8%8B%E5%AE%9E%E8%B7%B5/) / [来源转写](/tags/%E6%9D%A5%E6%BA%90%E8%BD%AC%E5%86%99/)

### 相关文章

- [6.结构化输出](/posts/20260718-juejin-6%E7%BB%93%E6%9E%84%E5%8C%96%E8%BE%93%E5%87%BA-0-80d50ad8af/)
- [GitHub Copilot for JetBrains 架构拆解：Provider / Endpoint / Skills / Sandbox / Polic](/posts/20260718-juejin-github-copilot-for-jetbrains-%E6%9E%B6%E6%9E%84%E6%8B%86%E8%A7%A3provider-endpoint-0-2a917f4cdc/)
- [从 Token 到 RAG：我这一周搭起的大模型基础认知地图](/posts/20260718-juejin-%E4%BB%8E-token-%E5%88%B0-rag%E6%88%91%E8%BF%99%E4%B8%80%E5%91%A8%E6%90%AD%E8%B5%B7%E7%9A%84%E5%A4%A7%E6%A8%A1%E5%9E%8B%E5%9F%BA%E7%A1%80%E8%AE%A4%E7%9F%A5%E5%9C%B0%E5%9B%BE-0-cd9514ced7/)
- [从零到一手撸 Agent 系列 — 第 1 篇：一个 Coding Agent 是什么？](/posts/20260718-juejin-%E4%BB%8E%E9%9B%B6%E5%88%B0%E4%B8%80%E6%89%8B%E6%92%B8-agent-%E7%B3%BB%E5%88%97-%E7%AC%AC-1-%E7%AF%87%E4%B8%80%E4%B8%AA-coding-agent-%E6%98%AF%E4%BB%80%E4%B9%88-0-b0628f7a64/)
- [从BFF到SSE：我在Vue项目里藏了个“AI翻译官”](/posts/20260719-juejin-%E4%BB%8Ebff%E5%88%B0sse%E6%88%91%E5%9C%A8vue%E9%A1%B9%E7%9B%AE%E9%87%8C%E8%97%8F%E4%BA%86%E4%B8%AAai%E7%BF%BB%E8%AF%91%E5%AE%98-0-9ec70466e8/)
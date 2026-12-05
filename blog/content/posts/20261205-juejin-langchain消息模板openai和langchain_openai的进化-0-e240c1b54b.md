---
title: "LangChain消息模板：OpenAI和langchain_openai的进化"
date: 2026-12-05T15:43:43+08:00
draft: false
entry_kind: "auto"
tags: ["掘金", "工程实践", "来源转写"]
categories: ["AI 工程"]
source: "juejin"
content_mode: "evidence_backed_rewrite"
publication_tier: "B"
source_capture_mode: "full_article"
source_snapshot_sha256: "sha256:88e6514b1f1d9af3d60a254ea8864c511a9a9bad2aa8c92d1d48aedd4ecbb5f2"
source_payload_sha256: "sha256:d6510a8c623e1b5aaba29d7205af5bc464f4cdff1aa1a6d182673dc7de4e26b7"
source_published_at: 2026-12-05T07:29:54Z
timestamp_confidence: feed
extractor_version: "source-contract-v2"
discovery_method: "article_html"
source_completeness: "complete"
parent_snapshot_sha256: "sha256:2f8c37d754ddc03c5289b13fc6e77ef7689ef55e2b0a79f5c9502e7bc5abba86"
source_is_truncated: false
source_support: 1.0
source_title_chars_original: 40
description: "核心结论 LangChain 的消息模板用于把系统规则、历史对话和当前问题组装成带角色标识的消息列表。 输出的结果与聊天 API 的角色化输入相匹配； 则为长度不固定的历史消息预留运行时入口。 常见消息类型包括： 表示系统规则， 表示用户输入， 表示模型回复；涉及工具或函数调用时，还可使用 与 。"
external_url: https://juejin.cn/post/7715362181417271306
observation_id: obs_e240c1b54bed04d6d05332e6aaa45d159238db13309a74b6f2a123cc0badeaee
revision_id: rev_603afb52251ffd60024921f81205afa1d10de7892ea7a4f79f205182f50a8b66
event_id: evt_b9e4a69fdd0d5a1a7acb72f7a4e6d82bd5fc6d32c5db42881b663f0f90c760ea
lineage_relation: original
parent_observation_id: null
first_seen_at: 2026-12-05T07:42:09.120519Z
last_seen_at: 2026-12-05T07:43:43Z
---

## 转写说明

> 本文基于已校验的公开原文进行结构化转写与事实梳理，非原文转载。
> 转写保留可核验的技术事实，并将工程建议与来源观点明确分开。

- **原作者**: 掘黄金的打工人
- **原始来源**: [https://juejin.cn/post/7715362181417271306](https://juejin.cn/post/7715362181417271306)
- **原文发布时间**: Sat, 05 Dec 2026 07:29:54 GMT

## 核心结论

LangChain 的消息模板用于把系统规则、历史对话和当前问题组装成带角色标识的消息列表。`ChatPromptTemplate` 输出的结果与聊天 API 的角色化输入相匹配；`MessagesPlaceholder` 则为长度不固定的历史消息预留运行时入口。

常见消息类型包括：`SystemMessage` 表示系统规则，`HumanMessage` 表示用户输入，`AIMessage` 表示模型回复；涉及工具或函数调用时，还可使用 `ToolMessage` 与 `FunctionMessage`。

文章对比了两种调用方式：使用原生 OpenAI SDK 时，需要自行把 LangChain 的 `system / human / ai` 转换为 `system / user / assistant`；使用 `langchain_openai` 中的 `ChatOpenAI`，则可直接传入模板生成的消息对象，由其完成消息转换、请求与结果解析。工程上，若已采用 LangChain 消息体系，优先使用 `ChatOpenAI` 可减少角色映射及后续工具消息字段处理代码。

## 能力机制

`PromptTemplate` 渲染为字符串，而 `ChatPromptTemplate` 渲染为消息对象列表。模板可通过 `from_messages` 声明各部分，其中 `('system', ...)`、`('human', ...)` 和 `('ai', ...)` 会转换为对应的消息模板类型。

历史对话不能固定写在模板中，因此文章使用：

```python
MessagesPlaceholder(variable_name='history')
```

运行时通过 `format_messages` 同时传入历史消息与当前问题，输出顺序由模板决定，即系统消息、历史消息、当前问题。

占位符支持两个来源中明确给出的参数：

- `optional=True`：未提供历史消息时返回空列表；默认值为 `False`，缺少对应参数会报错。
- `n_messages=1`：仅保留最近指定数量的历史消息，可用于控制送入模型的上下文长度。

手动调用原生 OpenAI SDK 时，转换函数需要从消息对象中取出 `type`，再映射为 OpenAI API 所需的 `role`。这种方式适用于基础角色转换；若加入工具调用，还需要处理 `tool_calls` 等额外字段。

## 快速开始

下面的调用方式均来自来源示例，环境变量只保留名称，不包含任何密钥值：

```python
import os

from langchain_core.messages import AIMessage, HumanMessage
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_openai import ChatOpenAI

chat = ChatPromptTemplate.from_messages([
    ("system", "你是一个会怼人的助手"),
    MessagesPlaceholder(variable_name="history"),
    ("human", "{question}"),
])

history = [
    HumanMessage(content="我叫小明"),
    AIMessage(content="你好小明"),
]

messages = chat.format_messages(
    history=history,
    question="是啊，你怎么知道我在北地",
)

llm = ChatOpenAI(
    api_key=os.getenv("DEEPSEEK_API_KEY"),
    base_url=os.getenv("DEEPSEEK_BASE_URL"),
    model="deepseek-chat",
)

resp = llm.invoke(messages)
print(resp.content)
```

若需要逐段获取输出，来源给出了流式调用方式：

```python
for chunk in llm.stream(messages):
    print(chunk.content, end="")
```

`invoke` 在模型完成响应后返回结果；`stream` 返回可迭代对象，调用方通过循环逐个处理输出片段。

## 适用边界

来源示例主要覆盖系统提示、用户消息、模型历史消息以及普通文本响应，没有展示多模态内容、结构化输出、工具调用参数传递、消息持久化或重试策略。涉及工具消息时，文章只说明其用于承载工具或函数调用后的返回信息，并未给出完整实现。

`ChatOpenAI` 可以接收 `api_key`、`base_url` 和 `model` 参数。文章以 `deepseek-chat` 为例，并说明切换服务时可通过调整 `base_url` 与 `model` 实现；但来源没有证明其与所有厂商接口完全兼容，迁移后仍需验证请求格式和响应行为。

来源完整示例使用 `load_dotenv()` 加载环境变量，并由 `os.getenv` 读取配置。只能据此确认配置来源是本地环境文件或环境变量，不能推断请求内容、模型推理过程或响应数据一定不会离开本机，也不能据此作出隐私或合规结论。

## 核验清单

- 确认模板包含系统消息、历史占位符和当前问题占位符。
- 检查 `chat.input_variables`，确认运行时需要提供的变量名称。
- 确认 `history` 使用 `HumanMessage`、`AIMessage` 等消息对象，而不是未经转换的普通字典。
- 调用 `format_messages` 后，检查返回值确为消息对象列表。
- 核对列表顺序是否符合“系统消息 → 历史消息 → 当前问题”的模板定义。
- 若历史可选，显式设置 `optional=True`；若需截取最近消息，设置 `n_messages`。
- 使用原生 SDK 时，逐项核对 `system / human / ai` 到 `system / user / assistant` 的映射。
- 接入工具前，额外检查 `tool_calls`、工具消息角色及其他必要字段，不能只依赖基础转换函数。
- 使用 `ChatOpenAI` 时，确认进程能够读取 `DEEPSEEK_API_KEY` 与 `DEEPSEEK_BASE_URL`，并核对 `model` 配置。
- 分别验证 `invoke` 的完整响应和 `stream` 的分片输出是否符合业务预期。

## 来源与核验

- [原始文章](https://juejin.cn/post/7715362181417271306)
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
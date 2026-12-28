<div align="center">

<h1>AI Stack · AI 史塔克</h1>

<p><strong>追踪 AI 技术新词，比较热度，回到原文核实。</strong></p>
<p>从论文、开源项目和社区讨论中发现新趋势。把四个关键词放到同一条时间轴上，点开峰值就能查看当天的文章和来源。</p>
<p><em>Explore emerging AI topics and trace each signal to its sources.</em></p>

<a href="https://github.com/g5n-dev/ai-stack/actions/workflows/deploy.yml"><img alt="Build and Deploy" src="https://img.shields.io/github/actions/workflow/status/g5n-dev/ai-stack/deploy.yml?branch=main&label=Build%20%26%20Deploy&style=for-the-badge&logo=githubactions&logoColor=white" /></a>
<a href="https://github.com/g5n-dev/ai-stack/actions/workflows/monitoring.yml"><img alt="Freshness Monitor" src="https://img.shields.io/github/actions/workflow/status/g5n-dev/ai-stack/monitoring.yml?branch=main&label=Freshness%20Monitor&style=for-the-badge&logo=githubactions&logoColor=white" /></a>
<img alt="Hugo 0.153.4" src="https://img.shields.io/badge/Hugo-0.153.4-00B3A4?style=for-the-badge&logo=hugo&logoColor=white" />
<a href="https://ai-stack.site/"><img alt="AI Stack Site Status" src="https://img.shields.io/website?url=https%3A%2F%2Fai-stack.site%2F&label=Live%20Site&style=for-the-badge" /></a>

<p>
  <a href="https://ai-stack.site/"><strong>🚀 在线体验</strong></a>
  ·
  <a href="https://ai-stack.site/trends/"><strong>📈 关键词趋势</strong></a>
  ·
  <a href="https://ai-stack.site/tags/"><strong>技术词典</strong></a>
  ·
  <a href="https://ai-stack.site/scenarios/"><strong>🕸️ 探索图谱</strong></a>
  ·
  <a href="#-60-秒开始"><strong>⚡ 60 秒开始</strong></a>
  ·
  <a href="./docs/README.md"><strong>📚 使用文档</strong></a>
</p>

</div>

<a href="https://ai-stack.site/trends/">
  <img src="./docs/assets/readme/trends-overview.webp" alt="AI Stack 趋势洞察，三条关键词曲线与新出现、快速上升、热门和线索四个词榜" width="100%" />
</a>

<p align="center"><sub>2026-12-28 站内快照 · 3,482 篇可分析文章 · 曲线按去重事件统计，线上结果随收录更新</sub></p>

<p align="center">
  <a href="https://ai-stack.site/trends/?window=7d&amp;word=Anthropic&amp;word=OpenAI&amp;word=AI%20Agent&amp;word=Claude">试试四词对比</a> ·
  <a href="https://ai-stack.site/trends/?view=matrix#trend-stage-title">打开动态矩阵</a> ·
  <a href="https://ai-stack.site/trends/rag/">查看 RAG 词条</a> ·
  <a href="./docs/README.md#趋势洞察">了解计算方法</a>
</p>

## ⚡ 为什么是 AI Stack

| ⚙️ 一仓闭环 | 🧭 长期可追溯 |
| --- | --- |
| **采集 → 精炼 → 归档 → 发布** 全部在一个仓库完成，不依赖数据库、消息队列或常驻服务；最小系统也能独立运行。 | 先按 URL 去重，再用有限来源证据识别跨 URL 的转载、衍生与同事件观察；原始来源和谱系关系都可回查。 |
| <div align="center"><strong>📈 可解释趋势</strong></div> | <div align="center"><strong>🕸️ 活的知识图谱</strong></div> |
| 区分档案首见、再现与快速上升。按同一组渠道比较相邻两期的事件占比，逐条核对证据。 | 从趋势矩阵选中主题，沿关联进入标签社区和节点邻域。切换视图时保留时间窗口，直接核对当期证据。 |

> [!IMPORTANT]
> 公开仓库使用标准 GitHub-hosted runner 与 GitHub Pages 时，托管和调度的固定基础设施成本可以接近 **0**。模型 API 与可选自定义域名可能产生外部费用；只浏览线上站点或本地启动 UI 不需要模型密钥。

## 🔁 最小闭环，几乎零基础设施成本

AI Stack 把一个容易失控的情报工程压缩成可版本化的静态闭环：内容是 Markdown，关系是 Graph JSON v2，检索由 Pagefind 生成，发布目标是 GitHub Pages。

```mermaid
flowchart LR
  S["5 类生产数据源"] --> D["URL 去重 + 事件谱系"]
  D --> A["AI 筛选与结构化整理"]
  A --> O["Markdown + Graph JSON v2"]
  O --> H["Hugo + Pagefind"]
  H --> P["GitHub Pages"]
  P --> R["文章 · 趋势 · 标签 · 图谱"]
  R -. "每小时第 17 分钟刷新" .-> S
```

| 使用方式 | 需要什么 | 成本边界 |
| --- | --- | --- |
| 🌐 在线浏览 | 浏览器 | 无需账户、无需密钥 |
| 💻 本地启动 UI | Git + Hugo Extended | 不调用模型，不需要 Python |
| 🤖 完整数据刷新 | Python 3.11–3.13 + Anthropic Messages 兼容端点 | 主要可变成本为模型 API；可选域名、自建搜索或非标准运行环境也可能产生费用 |

成本说明参考 GitHub 官方的 [Actions 计费说明](https://docs.github.com/en/actions/concepts/billing-and-usage) 与 [Pages 使用限制](https://docs.github.com/en/pages/getting-started-with-github-pages/github-pages-limits)。

## 🎬 看见它在工作

<a href="https://ai-stack.site/trends/?view=matrix#trend-stage-title">
  <picture>
    <source media="(prefers-reduced-motion: reduce)" srcset="./docs/assets/readme/trends-overview.webp" />
    <img src="./docs/assets/readme/trends-matrix.webp" alt="粒子围绕主题旋转，细线连接有共同事件的主题，标签显示两期条数和走势" width="100%" />
  </picture>
</a>

<p align="center"><sub>趋势矩阵 · 5 秒循环 · 光点沿共同事件连线移动。点击图片进入可操作的矩阵。</sub></p>

<details>
<summary>观看图谱操作演示 · 从新趋势到关联文章</summary>

<a href="https://ai-stack.site/scenarios/">
  <picture>
    <source media="(prefers-reduced-motion: reduce)" srcset="./docs/assets/readme/graph-matrix.webp" />
    <img src="./docs/assets/readme/graph-demo.webp" alt="移入节点查看读数，对照新词榜与上升榜，切换到近 7 天，查看 OpenAI 的证据、技术分层和标签社区" width="100%" />
  </picture>
</a>

<p align="center"><sub>2026-12-28 构建实录 · 点击动图进入图谱。站点顶部可暂停全站动效。</sub></p>

</details>

## 🛰️ 从信息洪流到可追溯洞察

<img src="./docs/assets/readme/hero.webp" alt="AI Stack 将 AI 信息流组织为动态知识图谱" width="100%" />

<table>
  <tr>
    <td width="50%" valign="top"><a href="https://ai-stack.site/posts/"><img src="./docs/assets/readme/archive-feed.webp" alt="AI Stack 情报归档界面" width="100%" /></a><br /><sub><strong>01 · 长期归档</strong><br />按日期回看文章，按来源和技术主题继续检索。</sub></td>
    <td width="50%" valign="top"><img src="./docs/assets/readme/article-detail.webp" alt="AI Stack 文章目录与来源摘要界面" width="100%" /><br /><sub><strong>02 · 文章精炼</strong><br />点文章目录跳到正文小节，结合来源、收录时间和原文核对摘要。</sub></td>
  </tr>
</table>

### 03 · 从趋势进入图谱

打开[近 30 天新出现的主题](https://ai-stack.site/scenarios/?window=30d&signal=new)，点亮一个节点。矩阵下方会列出同一批事件中的版本、工具和其他相关词。点击词名，就能把它和中心主题放到[同一张趋势图](https://ai-stack.site/trends/?window=30d&word=GPT-6.3&word=OpenAI#kw-heading)上。手机上点「榜单」可搜索和筛选。

<table>
  <tr>
    <td width="50%" valign="top"><a href="https://ai-stack.site/scenarios/"><img src="./docs/assets/readme/graph-matrix.webp" alt="30 天趋势矩阵及主题排行" width="100%" /></a><br /><sub><strong>趋势矩阵</strong> · 排名、状态、曲线和发光节点与趋势页同步。</sub></td>
    <td width="50%" valign="top"><a href="https://ai-stack.site/scenarios/?mode=overview"><img src="./docs/assets/readme/graph-overview.webp" alt="技术分层中模型与应用的当期证据量" width="100%" /></a><br /><sub><strong>技术分层</strong> · 查看语言、框架、模型、应用和场景五个层次。</sub></td>
  </tr>
  <tr>
    <td width="50%" valign="top"><a href="https://ai-stack.site/scenarios/?mode=community&amp;topic=tag%3AOpenAI"><img src="./docs/assets/readme/graph-community.webp" alt="OpenAI 所属社区的标签与关系" width="100%" /></a><br /><sub><strong>标签社区</strong> · 展开主题所在的标签群，沿关系继续探索。</sub></td>
    <td width="50%" valign="top"><a href="https://ai-stack.site/scenarios/?mode=focus&amp;node=tag%3AOpenAI&amp;window=7d"><img src="./docs/assets/readme/graph-focus.webp" alt="OpenAI 节点邻域与近 7 天的证据" width="100%" /></a><br /><sub><strong>节点邻域</strong> · 在关联节点旁查看近 7 天的趋势与文章。</sub></td>
  </tr>
</table>

**两个数字怎么读**　节点上「0 → 3」表示上期 0 条、本期 3 条。矩阵下方「同现 / 本期」的「1 / 3」表示该词本期共 3 条，其中 1 条也提到了中心主题。每条只计一次，点「趋势与证据」可查原文。

<details>
<summary>为什么词榜里的词比矩阵里的主题多？</summary>

<p align="center"><img src="./docs/assets/readme/word-board.webp" alt="关键词榜按名称、类型、首见或再现、渠道、曲线与两期条数展示，首见线索单独列出" width="570" /></p>

词榜也收录标题里发现的专名。点「词榜」可看新出现、快速上升、热门、线索和全部候选词。样本少的词可以对比曲线和原文，达到条件的主题才进入矩阵。综合榜按热度排序，新出现和上升沿用对应词榜的名次。

技术分层、标签社区和节点邻域展示全期归档关系，叠加能匹配到的当期趋势。切换周期会更新排名、热度、曲线与证据。某个窗口没有上榜主题时，仍可查看当期收录量和候选词。

</details>

### 04 · 趋势洞察

1. 在[新词榜](https://ai-stack.site/trends/)选一个词，或直接[对比 RAG 与 MCP](https://ai-stack.site/trends/?window=30d&word=RAG&word=MCP)。可选 24 小时、7 天或 30 天，最多同时比较四个词。
2. 悬停或按 Tab 聚焦词名，单独突出一条曲线。点按峰值，或在图上按方向键再按回车，查看该时段的原文和来源。切到「事件数」核对峰值由几条记录构成。
3. 复制当前链接分享选词和窗口。接收者看到的是这些条件下的最新快照。

在主题矩阵上按左右方向键切换节点，按回车打开详情。内圈和辉光表示综合热度，金色外环标记中心主题。流光沿本期共同事件形成的虚线往返，方向和速度没有数值含义。窄屏默认显示列表，也可点「矩阵」查看精简视图，全部主题保留在排行里。

页头粒子波会跟随鼠标和触摸位置。移入矩阵时，光点在指针附近散开，节点和标签的点击位置保持稳定。导航、卡片、曲线和矩阵共用全站动效开关。系统启用「减少动态效果」时默认静止，浏览器会记住手动选择。暂停后仍可读图、筛选和查看证据。

- **相对热度**按每段内命中事件的占比计算。前后两期的所有选词共用一个峰值 100，斜纹表示该段没有收录。数据来自站内去重事件，无法推算 Google 搜索量。
- **档案首见**和**再现**均要求上期零命中、本期可比渠道至少 3 条。再现的词能在更早的档案中找到。只有一两条的新词单独列为线索。
- **快速上升**比较相邻等长窗口的同渠道占比。每期至少 12 个事件，覆盖至少一半日段。渠道两期各至少 3 个事件，按两期较小样本数加权，权重合计至少 12。升幅需超过 1 个百分点和 1.96 倍合并标准误。

### 05 · 技术词条与搜索

<table>
  <tr>
    <td width="50%" valign="top"><a href="https://ai-stack.site/tags/"><img src="./docs/assets/readme/topic-list.webp" alt="按技术方向筛选词条，也可搜索简介" width="100%" /></a><br /><sub><strong>标签索引</strong><br />按分类、词名和简介查找技术。原始标签和栏目仍有独立地址。</sub></td>
    <td width="50%" valign="top"><a href="https://ai-stack.site/trends/rag/"><img src="./docs/assets/readme/topic-detail.webp" alt="RAG 简介、关联文章与最近两期的每日记录" width="100%" /></a><br /><sub><strong>主题详情</strong><br />看术语解释、两期走势和关联技术，点篇数进入站内搜索。</sub></td>
  </tr>
</table>

Hugo 在构建时输出趋势简报、词条和文章链接。首页、趋势、主题与文章页提供 JSON-LD。站点地图排除搜索页、仅归档、已隔离和标为 `noindex` 的记录。词条页不计入 Pagefind 的文章数量。

### 06 · 用终端直接对比

在[首页](https://ai-stack.site/)底部的 `CMD://` 输入 `趋势 GPT-6.3，OpenAI`，回车打开两词对比。输入 `search RAG` 可搜索全站文章。在[归档页](https://ai-stack.site/posts/)用 `filter RAG` 筛选本页，单独输入 `filter` 恢复。

<p align="center"><img src="./docs/assets/readme/terminal-commands.webp" alt="终端命令说明和中文双词对比输入示例" width="700" /></p>

各页共用同一套标题、说明、数字和输入样式。终端的提示符、光标和命令在一条基线上，支持中文输入法和触屏选词。

输入 `help` 查看命令。用方向键选建议，按 `Tab` 补全，按 `Esc` 收起。建议关闭时，↑ 和 ↓ 可以翻阅历史并回到未提交的草稿。更多操作见[终端命令](./docs/README.md#终端命令)。

## ⚡ 60 秒开始

### 路径 A：只看站点、趋势与图谱

无需 Python、数据库、容器或模型密钥。仓库已包含 Markdown 内容、生成后的图谱数据与趋势快照。

```bash
git clone https://github.com/g5n-dev/ai-stack.git
cd ai-stack/blog
hugo server -D
```

打开 [http://localhost:1313](http://localhost:1313)，或直接访问 [ai-stack.site](https://ai-stack.site/)。要在本地使用全文搜索，请按[完整静态构建](./docs/README.md#完整静态构建)生成 Pagefind 索引并预览构建目录。

### 路径 B：运行完整情报流水线

需要 Python `3.11–3.13`、Hugo Extended 0.153.4，以及一个兼容 Anthropic Messages API 的模型端点。

```bash
git clone https://github.com/g5n-dev/ai-stack.git
cd ai-stack

# 创建虚拟环境、安装依赖，并从 .env.example 生成 .env
bash scripts/setup.sh

# 填入模型端点、模型名与密钥
nano .env

# 预检、采集、处理、构建并启动 Hugo
bash scripts/run_local.sh --serve
```

## 🧠 核心能力

| 能力 | 说明 |
| --- | --- |
| 多源采集 | 生产任务持续采集 GitHub Trending、Hacker News、arXiv、掘金与博客/播客 RSS；Reddit、X/Twitter 与 SearXNG 可在本地按需启用。 |
| 事件去重与溯源 | 先按规范 URL 去重，再以有限来源证据建立跨 URL 谱系；区分本站最早观测、疑似源头、转载、衍生、同事件与仅相关，不把相似自动宣称为原创。 |
| AI 内容管线 | 自动完成相关性筛选、摘要、翻译、评论、标签与场景分析，并保留原始来源链接。 |
| 模型兼容层 | 基于 Anthropic SDK 与 Messages 请求结构，模型和 `base_url` 可配置。 |
| GitHub 项目增强 | 为仓库内容补充 DeepWiki 上下文与结构化技术信息，形成适合长期阅读的项目档案。 |
| 分层知识图谱 | 默认打开趋势矩阵。进入技术分层、标签社区或节点邻域时才加载图引擎与相应子图，结构视图可搜索全量索引。 |
| 趋势洞察 | 按稳定 `event_id` 计算 `unique_events`，仅合并 allowlist 认可的 `same_event`，重复观察单列为 `redundant_observations`；支持筛选与双通道下钻。 |
| 自动发布与监测 | Actions 分离模型处理与写入权限，构建并验证精确 SHA 后发布 Pages；生产烟测通过才保留回执并通知搜索引擎。 |

## 🚦 自动化与可靠性

面向 `main` 的代码 PR 由 [Protected PR Gate](./.github/workflows/pr-gate.yml) 触发受信任的 [PR CI](./.github/workflows/ci.yml)。必需检查 `Unit Tests` 绑定 PR 的具体提交，包含趋势分片重建、JavaScript 测试、Hugo 与 Pagefind 构建和 Chromium 端到端检查。

合并后可在 [Build and Deploy](https://github.com/g5n-dev/ai-stack/actions/workflows/deploy.yml) 跟踪发布。核对[线上版本](https://ai-stack.site/ai_stack_release_v1.json)的 `exact_sha` 与构建使用的提交，再看 `production-verify` 的结果。[详细验证步骤](./docs/README.md#github-actions)

| 触发方式 | 执行内容 | 设计目的 |
| --- | --- | --- |
| Push 到 `main` | 验证并部署已提交快照，不执行抓取与模型处理 | 代码与样式更新快速上线 |
| 每小时第 `17` 分钟 | 抓取、谱系/质量/趋势/图谱重建、CAS 持久化与部署 | 自动探索、整理和刷新档案 |
| 手动触发 | 选择完整刷新或只发布；恢复仅接受有生产验证回执的精确 SHA | 故障恢复与运营控制 |
| 每小时第 `41` 分钟 | 只读比较 `main` 与生产 release marker，检查 3 小时分歧和 12 小时陈旧阈值 | 及时发现数据或部署停滞 |

生产 DAG 为 `refresh → validate → persist → build → deploy → production-verify → notify`：模型密钥只进入只读刷新阶段，写入阶段没有模型密钥，Pages 权限只进入部署阶段。每次生产烟测成功会保留 90 天 `verified-release-<sha>` 回执；搜索通知只在验证后发生。生产固定使用 Python `3.11`、Node.js `22`、Hugo Extended `0.153.4` 与 **固定的 `ubuntu-24.04` runner**（不使用浮动的 `ubuntu-latest`）；浏览器只用于 CI 测试与可选本地爬虫，不进入生产刷新路径，见 [runner 镜像固定策略](./docs/operations/runner-pinning.md)。

## ⚙️ 配置与部署

`scripts/setup.sh` 会从 [`.env.example`](./.env.example) 创建本地 `.env`。密钥只应放在本地环境或 GitHub Actions Secrets 中；不要把真实值粘贴到截图、日志、Issue、PR 或文档里，疑似泄露时应立即轮换。

| 变量 | 必需 | 用途 |
| --- | --- | --- |
| `ANTHROPIC_AUTH_TOKEN` | 是 | Anthropic Messages 兼容端点的认证令牌 |
| `ANTHROPIC_BASE_URL` | 是 | 模型 API 基础地址 |
| `ANTHROPIC_MODEL` | 建议 | 显式指定模型 |
| `SEARXNG_BASE_URL` | 否 | 可选的自建 SearXNG 搜索地址 |

<details>
<summary><strong>配置文件与项目结构</strong></summary>

- [`config/sources.yaml`](./config/sources.yaml)：来源、抓取数量、超时与搜索兜底。
- [`config/anthropic.yaml`](./config/anthropic.yaml)：模型参数、筛选、摘要、生成、标签与场景分析。
- [`config/stack_trends.yaml`](./config/stack_trends.yaml)：趋势窗口、评分输入、标签排除与静态分片预算。
- [`blog/data/topic_groups.yaml`](./blog/data/topic_groups.yaml) 统一技术分类、别名、标题与节选的匹配条件。渠道、栏目和学科代码保留在原始归档中。
- [`blog/data/topic_glossary.yaml`](./blog/data/topic_glossary.yaml) 提供曲线、文章、图谱和词条页共用的简介。带 `slug` 的词会生成 `/trends/<slug>/`，已发布的路径应保持稳定。
- [`config/lineage.yaml`](./config/lineage.yaml)：有限来源证据指纹、跨 URL 事件谱系与公开分片预算。
- [`config/publisher.yaml`](./config/publisher.yaml)：微信、X/Twitter、Telegram 发布器，默认关闭。
- [`runtime_profile.py`](./runtime_profile.py)：本地与 CI 的来源预算、并发与生成档位。

```text
ai-stack/
├── crawler/             # 数据源、搜索兜底与抓取编排
├── processor/           # 模型兼容层、内容处理、标签与图谱
├── publisher/           # 可选发布器
├── ai_stack/            # 事件谱系、领域模型、清单与流水线 CLI
├── blog/                # Hugo 内容、主题、静态资源与 Graph JSON
├── config/              # 来源、模型、发布与标签配置
├── scripts/             # 本地运行、校验、构建与运维脚本
├── tests/               # Python、JavaScript 与 Playwright 测试
├── docs/                # 架构、部署与操作文档
└── .github/workflows/   # PR CI、生产部署、监控与内容维护
```

</details>

生产地址为 [https://ai-stack.site/](https://ai-stack.site/)，趋势入口为 [https://ai-stack.site/trends/](https://ai-stack.site/trends/)，图谱入口为 [https://ai-stack.site/scenarios/](https://ai-stack.site/scenarios/)。域名、Secrets 与 Pages 设置见 [部署指南](./DEPLOYMENT.md)。

## 📚 文档

| 文档 | 内容 |
| --- | --- |
| [详细使用文档](./docs/README.md) | 安装、配置、日常命令与故障排查 |
| [部署指南](./DEPLOYMENT.md) | GitHub Pages、自定义域名、Secrets 与部署验证 |
| [分支架构](./docs/BRANCH_ARCHITECTURE.md) | 分支职责、同步机制与部署边界 |
| [历史文章质量报告](./docs/HISTORICAL_CONTENT_QUALITY.md) | 异常识别、透明归档、标签修复与验收统计 |
| [v1.0 发布清单](./docs/V1_RELEASE_CHECKLIST.md) | 数据、内容、图谱、趋势、搜索、安全与线上烟测 |
| [新鲜度排障手册](./docs/operations/freshness-runbook.md) | 12 小时检查、失败阶段判断与安全处置 |
| [Runner 镜像固定策略](./docs/operations/runner-pinning.md) | 固定 `ubuntu-24.04`、浏览器依赖边界与 OS 升级流程 |
| [INCIDENT-2026-10-05 复盘](./docs/operations/INCIDENT-2026-10-05.md) | 定时发布链静默中断 30 天的根因、修复与防复发契约 |
| [CI 信任模型](./docs/architecture/ci-trust-model.md) | 工作流权限、发布边界与安全假设 |
| [系统设计](./docs/系统设计文档.md) | 数据流、AI 处理、展示层与扩展设计 |

## 🤝 贡献

欢迎围绕新数据源、内容质量、图谱交互、性能与可靠性提交改进。请让一次改动保持单一职责，并先运行与改动范围对应的测试。

```bash
git checkout -b feature/your-change
python3 -m pip install pytest==9.0.3
python3 -m unittest tests.test_tag_graph_runtime tests.test_generate_content_guards
python3 -m pytest -q tests/test_graph_deploy_contract.py tests/test_site_header_contract.py
```

- 贡献约定与本地验证：[CONTRIBUTING.md](./CONTRIBUTING.md)
- Bug 与功能建议：[GitHub Issues](https://github.com/g5n-dev/ai-stack/issues)
- 方案讨论与经验分享：[GitHub Discussions](https://github.com/g5n-dev/ai-stack/discussions)
- PR 检查规则：[`.github/workflows/ci.yml`](./.github/workflows/ci.yml)

<div align="center">
<h3>把一次性信息流，变成会持续生长的技术档案。</h3>
<p><a href="https://ai-stack.site/"><strong>🚀 打开 AI Stack</strong></a> · <a href="https://github.com/g5n-dev/ai-stack"><strong>⭐ 点亮 Star</strong></a> · <a href="https://github.com/g5n-dev/ai-stack/fork"><strong>🍴 Fork 最小闭环</strong></a></p>
<strong>Built for traceable intelligence, not disposable feeds.</strong>
</div>

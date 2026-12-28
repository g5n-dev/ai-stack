# AI Stack 使用文档

AI Stack 是“AI 情报长期档案 + 动态场景知识图谱”。它把多源采集、跨 URL 事件溯源、内容整理、趋势挖掘、图谱探索、静态检索和 GitHub Pages 发布放进一个可版本化仓库。

## 导航

- [60 秒启动 UI](#60-秒启动-ui)
- [完整情报流水线](#完整情报流水线)
- [配置](#配置)
- [内容与历史质量](#内容与历史质量)
- [趋势洞察](#趋势洞察)
- [动态知识图谱](#动态知识图谱)
- [终端命令](#终端命令)
- [搜索与标签](#搜索与标签)
- [测试与构建](#测试与构建)
- [GitHub Actions](#github-actions)
- [故障排查](#故障排查)
- [安全与成本](#安全与成本)

## 60 秒启动 UI

该路径只读取仓库中已经提交的 Markdown 和静态数据，不调用模型，也不需要 Python、数据库或容器。

```bash
git clone https://github.com/g5n-dev/ai-stack.git
cd ai-stack/blog
hugo server -D
```

在 [localhost:1313](http://localhost:1313/) 打开首页。Hugo 可以直接展示已提交的趋势、技术词条、归档和图谱。全文搜索另需 Pagefind 索引，见[完整静态构建](#完整静态构建)。

| 想做什么 | 在线示例 |
| --- | --- |
| 寻找首次出现或重新出现的技术 | [新出现与快速上升](https://ai-stack.site/trends/) |
| 比较两个词，查看原文 | [RAG 与 MCP 最近 30 天](https://ai-stack.site/trends/?window=30d&word=RAG&word=MCP) |
| 找到共同出现的主题 | [动态矩阵](https://ai-stack.site/trends/?view=matrix#trend-stage-title) |
| 查找技术解释和关联文章 | [主题分类](https://ai-stack.site/tags/) · [RAG 词条](https://ai-stack.site/trends/rag/) · [检索 RAG](https://ai-stack.site/search/?tag=RAG) |
| 按日期回顾或浏览关系 | [归档](https://ai-stack.site/posts/) · [场景图谱](https://ai-stack.site/scenarios/) |

## 完整情报流水线

### 前置条件

- Python 3.11–3.13
- Hugo Extended 0.153.4
- Node.js 22（构建 CSS 和 Pagefind 时需要）
- 一个兼容 Anthropic Messages 请求结构的模型端点

### 安装

```bash
git clone https://github.com/g5n-dev/ai-stack.git
cd ai-stack
bash scripts/setup.sh
```

脚本会创建 `venv`、安装 `requirements.txt` 并从 `.env.example` 复制本地 `.env`。随后填写明显占位符对应的真实值：

```env
ANTHROPIC_AUTH_TOKEN=replace_with_your_token
ANTHROPIC_BASE_URL=https://llm.example.com/anthropic
ANTHROPIC_MODEL=replace_with_your_model_id
```

预检：

```bash
source venv/bin/activate
python3 scripts/preflight.py --require-hugo
```

运行采集、处理、质量清单、趋势构建、Hugo 构建与本地服务：

```bash
bash scripts/run_local.sh --serve
```

只生成并校验内容、不执行 Hugo build：

```bash
bash scripts/run_local.sh --skip-build
```

## 系统闭环

```mermaid
flowchart LR
  S["GitHub · HN · arXiv · 掘金 · RSS"] --> D["规范 URL 去重"]
  D --> C["抓取与来源契约"]
  C --> L["AI 筛选与结构化整理"]
  L --> E["跨 URL 事件谱系"]
  E --> M["Markdown + 质量 manifest"]
  M --> T["趋势分片"]
  M --> G["Graph JSON v2"]
  M --> H["Hugo + Pagefind"]
  T --> P["GitHub Pages"]
  G --> P
  H --> P
```

固定基础设施保持极简：仓库保存数据，Actions 负责短时计算，Pages 提供静态发布。模型/API 用量、可选域名或自建搜索可能产生外部成本。

## 配置

### 来源

[`config/sources.yaml`](../config/sources.yaml) 控制来源开关、预算、超时、并发和搜索兜底。生产任务当前覆盖：

- GitHub Trending
- Hacker News
- arXiv
- 掘金
- 博客/播客 RSS

Reddit、X/Twitter 与 SearXNG 可以在本地按配置启用。增加来源时必须同时实现规范 URL、超时、内容完整性、事件谱系和去重测试。

### 模型

[`config/anthropic.yaml`](../config/anthropic.yaml) 定义摘要、翻译、生成、标签、场景与模型调用参数。认证值只从环境变量读取：

- `ANTHROPIC_AUTH_TOKEN`
- `ANTHROPIC_BASE_URL`
- `ANTHROPIC_MODEL`

项目基于 Anthropic SDK 与 Messages 请求结构；模型 ID 和 `base_url` 可配置。不要把生产端点或认证值写回 YAML。

### 运行档位

[`runtime_profile.py`](../runtime_profile.py) 区分本地与 CI 的来源预算、并发和生成强度。生产 Actions 使用 `AI_STACK_RUNTIME_PROFILE=ci`，保证每小时任务在有界时间内完成。

### 趋势

[`config/stack_trends.yaml`](../config/stack_trends.yaml) 定义观察窗口、评分权重、排除标签和分片预算。配置变化必须重建趋势数据并验证哈希。

### 可选发布器

[`config/publisher.yaml`](../config/publisher.yaml) 中的社交发布器默认关闭。启用前应在独立环境验证权限、速率限制和脱敏日志。

## 内容与历史质量

每篇自动文章必须声明来源契约。系统区分：

- `source_brief`：来源证据有限但结构和边界明确的来源卡片。
- `evidence_backed_rewrite`：有来源快照支持的转写。
- `complete`：满足完整内容契约的页面。
- `archived`：来源无法恢复，只保留透明审计记录。
- `quarantined`：不满足公开发布条件，构建失败关闭。

生成质量清单：

```bash
python3 scripts/build_content_quality_manifest.py \
  --content-root blog/content \
  --output blog/data/content_quality.json \
  --fail-on-quarantine \
  --fail-on-structural-warning \
  --fail-on-unverified-provenance
```

检查历史修复已经达到固定点：

```bash
python3 scripts/repair_historical_content.py --check
```

核心原则：无法从来源证明的内容不以“完整原文”发布；无法恢复时明确记录失败类型、失败原因、尝试时间和原始链接。

详细说明见 [HISTORICAL_CONTENT_QUALITY.md](./HISTORICAL_CONTENT_QUALITY.md)。

### 事件谱系

[`config/lineage.yaml`](../config/lineage.yaml) 控制跨 URL 谱系。系统只对有界的原始来源证据做确定性指纹，不把生成文章正文当成原创性证据；界面使用本站最早观测、疑似源头、转载、衍生、同事件和仅相关等可证实措辞。

```bash
python3 scripts/build_lineage.py
python3 scripts/verify_lineage.py --verify-hashes
```

## 趋势洞察

### 读懂一条曲线

1. 在[关键词对比](https://ai-stack.site/trends/?window=7d&word=Anthropic&word=OpenAI&word=AI%20Agent&word=Claude)中选 24 小时、7 天或 30 天。曲线把上一等长周期和本期放在同一时间轴上。24 小时窗口按小时分段，其他窗口按连续 24 小时分段，时间用北京时间显示。
2. 最多比较四个词。已收录的技术主题和标题专名沿用词榜的事件集合，自定义词按标题匹配。悬停词名或按 Tab 聚焦可突出曲线。用鼠标、触屏或方向键读取各段数值，点按图表或按回车展开该段证据，点「返回整期」退出单段查看。
3. 「热度」先算每段命中事件占全部去重事件的比例，再以两期所有选词的最高占比为 100。增删对比词会改变刻度。斜纹表示没有收录，曲线只连接有数据的相邻点。「事件数」显示实际命中数量。

例如，某天 10 个事件中有 2 个提到一个词，次日 50 个中有 5 个提到它。数量从 2 增至 5，占比从 20% 降至 10%。如果这两天的 20% 是所有选词的最高值，对应热度就是 100 和 50。样本很少时，先看事件数和原文。

### 判断新趋势

本站按 `event_id` 统计，仅合并规则允许的 `same_event` 记录。`unique_events` 表示独立事件数，额外观察记在 `redundant_observations`。数据只反映本站收录，无法推算搜索引擎查询量。

| 标记 | 如何理解 |
| --- | --- |
| 档案首见 | 上期零命中，本期可比渠道至少 3 条，已有档案更早阶段也未发现该词。 |
| 再现 | 同样满足上期零命中和本期门槛，更早的档案中曾出现。 |
| 快速上升 | 比较两期共同渠道中的事件占比。每期至少 12 个事件，覆盖至少一半日段。渠道两期各至少 3 个事件，以较小样本数加权，权重合计至少 12。增幅同时超过 1 个百分点和 1.96 倍合并标准误才标记上升。 |
| 线索或样本不足 | 一两条新记录可先观察。覆盖或可比证据不足时不判定涨跌，主题列表也可能为空。 |

标题提取会保留 `MO-GEPA`、`RUA-R1` 等完整项目名。经过核对的型号写法使用同一主题，例如 `GPT6.3Astra` 与 `GPT-6.3 Astra`。`GPT-6.30` 和 `GPT-6.3.1` 不归到该版本。同一去重事件中的多次提及只算一次。线索优先展示本期首见词，依次按事件数、来源数、首见时间从近到远排列。

### 操作矩阵与动效

在[矩阵](https://ai-stack.site/trends/?view=matrix#trend-stage-title)中，内圈与辉光表示综合热度，圈径反映证据量，金色外环标记中心主题。虚线连接本期有共同事件的主题，流光方向没有因果含义。左右键切换主题，回车展开证据和图谱入口。手机默认使用列表，可主动切到矩阵。分享地址保留选词、窗口和筛选条件，数据随新版本更新。

页头的粒子波响应鼠标和触屏。矩阵将动态光点与数据绘制在两个图层上。指针可以拨开星尘，节点和文字的点击位置始终与数据层一致。离开可视区域后停止逐帧更新。导航、卡片、曲线、矩阵和图谱共用「暂停动效」开关。首次访问时遵循系统的「减少动态效果」。暂停后仍可查看曲线、打开主题和筛选文章。

首页的「最近归档」取最新文章时间。曲线的「趋势截止」与图谱的「数据截止」共用趋势快照的 `data_as_of`，统一按北京时间展示。文章进入归档后，需要等对应的趋势窗口重建，才可能出现在曲线和矩阵里。

### 全站文字与输入

正文、标题和控件使用同一套中英文字体。时间、编号与终端命令使用等宽字体，数据采用等宽数字。桌面主标题和小节标题分别为 30px 和 18px，窄屏为 27px 和 16px。文章正文保留 16px。图谱标签的文字测量与绘制共用字体设置，发光效果留给粒子和曲线。

文章页按正文的二级、三级标题生成目录，桌面显示在左栏，手机点标题下方的「文章目录」展开。归档和隔离条目不生成正文目录，目录文字也不进入全文索引。

在 `blog/static/css/style.css` 调整排版变量后，可用 `test_all_regular_modules_share_one_dom_typography_hierarchy` 检查各页面的实际字号、颜色、字距、字重和行高。浏览器测试也会检查横屏输入、原生光标和 404 页搜索。404 页保持 `noindex`，输入关键词按回车即可进入站内搜索。

### 重建趋势

在仓库根目录运行以下命令。提交时包含更新后的 `index.json`、窗口、主题和 `history` 历史分片，同时移除构建器淘汰的旧文件。

```bash
python3 scripts/build_stack_trends.py
python3 scripts/verify_stack_trends.py \
  --root blog/static/data/stack-trends \
  --verify-hashes
```

变更主题分类或共用简介时，运行 `bash scripts/rebuild_release_data.sh` 一并重建标签图谱和趋势，随后执行下方的完整静态构建。

## 动态知识图谱

[图谱](https://ai-stack.site/scenarios/)默认打开趋势矩阵。图谱与[趋势页](https://ai-stack.site/trends/)共用同一份趋势清单、窗口分片与矩阵渲染逻辑。点击顶部导航在两页之间切换，保留窗口、对比词和有效的主题筛选。窄屏可点「榜单」查看完整排行。

| 模式 | 数据策略 | 用户目标 |
| --- | --- | --- |
| [趋势矩阵](https://ai-stack.site/scenarios/?window=30d&signal=new) | 所选窗口及去重事件历史，免加载图引擎 | 区分档案首见与再现，查上升主题和当期共现 |
| [技术分层](https://ai-stack.site/scenarios/?mode=overview) | Graph JSON v2 核心图 | 按语言、框架、模型、应用、场景查看全期结构 |
| [标签社区](https://ai-stack.site/scenarios/?mode=community&topic=tag%3AOpenAI) | 社区摘要与按需热点分片 | 找到选中标签所在的社区 |
| [节点邻域](https://ai-stack.site/scenarios/?mode=focus&node=tag%3AOpenAI&window=7d) | 一跳强关系与同一份清单中的主题证据 | 沿关系查当前主题与原文 |

**如何核对读数**

- 每个窗口与上一等长周期比较。节点标签的「上期 → 本期」显示两期的去重事件总数。涨跌使用 `comparison.state` 的同渠道占比，切换来源或场景不会改变全站基数。
- 「综合」按热度排序。「新出现」合并档案首见与再现，首见优先。「上升」对应趋势页的「快速上升」，按可比占比增幅排序。两页使用同一份榜单序号。搜索只筛选可见主题，未成为图谱节点的词保留原名次。
- 打开矩阵下方的「词榜」可查候选词及其类型、两期条数、来源数与曲线。词榜还包含仅从标题提取的专名，样本不足的首见线索单列。搜索到尚未上榜的候选词也能打开证据。
- 「同现 / 本期」用所选时间窗口计算。2026 年 12 月 28 日的 30 天快照中，GPT-6.3 有 3 条独立事件，1 条也提到 OpenAI。因此 OpenAI 下方显示「GPT-6.3  1 / 3」。[点击对比](https://ai-stack.site/trends/?window=30d&word=GPT-6.3&word=OpenAI#kw-heading)后两条曲线分别计算各自的全部事件。网站更新后读数会随窗口变化。
- 矩阵的虚线表示两个主题在所选窗口有共同事件。其他三个视图的节点、连线与已标注文章数取自全期图谱。只有能对应上榜主题的节点才显示当期排名和去重条数。
- 节点详情以 `basis.as_of` 为截止时间，先筛选所选窗口内的证据，再显示前 6 条。换窗、加载失败或本期未上榜时清掉旧证据。跳转到趋势页可继续核对来源与对比词。
- 结构视图的搜索索引覆盖全量节点，主线程只接收当前子图。社区和邻域均限制节点、边、粒子与 Canvas 像素数量。暂停动效或启用系统减少动态效果后，图谱仍可操作。

验证已提交的数据与交互逻辑

```bash
python3 scripts/verify_graph.py --assets-only --public-dir blog/static
node --test tests/js/graph-runtime.test.js tests/js/test_graph_workbench.mjs \
  tests/js/test_graph_intelligence.mjs tests/js/test_trends.mjs
```

完整静态构建后，用 Chromium 核对三个窗口的排行、曲线、两层画布、跨页筛选、空状态与节点证据

```bash
python3 scripts/verify_graph.py --public-dir blog/public
AI_STACK_PUBLIC_DIR="$PWD/blog/public" python3 -m pytest tests/e2e/test_static_site.py -k test_graph_
```

涉及图谱数据生成器时，运行 `python3 -m processor.tag_graph` 重建，再验证索引、分片哈希和确定性输出。

## 终端命令

首页、情报归档、时间归档、文章详情、场景详情和关于页共用 `CMD://` 输入框。支持中文输入法、原生光标、选择文本和横向滚动。输入法正在选字时，回车只确认候选字。

| 输入 | 结果 |
| --- | --- |
| `趋势 GPT-6.3，OpenAI` 或 `trends RAG,MCP` | 打开同一时间轴，最多四个词。中英文逗号都可以，词内保留空格。 |
| `scenarios Claude` 或 `图谱 搜索 Claude` | 打开图谱并筛选对应主题或候选词。 |
| `search RAG` 或 `搜索 RAG` | 在全站 Pagefind 索引里查找相关文章。 |
| `filter RAG` 或 `筛选 RAG` | 在归档当前页进一步筛选，单独输入 `filter` 清除本页关键词。原有 `/posts/?q=RAG` 链接仍有效。 |
| `ls 5`、`open 2` | 查看本页前五条可见记录，或打开第 2 条。 |
| `help`、`clear` | 查看帮助或清空输出。 |

↑ 或 ↓ 选择建议，`Tab` 或行尾的 → 补全。选中建议后回车先填入命令，再按回车执行。`Esc` 收起建议或输出。收起建议后用 ↑ 或 ↓ 浏览历史，可以回到尚未发送的草稿。

## 搜索与标签

Pagefind 在 Hugo 构建后生成浏览器端索引和受控结果 catalog：

```bash
cd blog
hugo --minify --cleanDestinationDir
cd ..
npm run build:search
```

搜索支持大小写归一化、来源筛选、标签筛选、键盘结果列表与安全 URL。结果正文来自经过长度和字段验证的 catalog，不直接信任外部 HTML。

[`config/tag_aliases.yaml`](../config/tag_aliases.yaml) 规范原始标签别名。[`topic_groups.yaml`](../blog/data/topic_groups.yaml) 区分技术主题、来源和栏目。[`topic_glossary.yaml`](../blog/data/topic_glossary.yaml) 提供简介和稳定的 `slug`。已有词条须沿用原路径，避免分享链接失效。

Hugo 构建 `/trends/<slug>/` 词条、可直接读取的趋势简报、规范链接和 JSON-LD。搜索页、仅归档、隔离和 `noindex` 记录排除在站点地图外。Pagefind 只统计可检索的文章。词条中的事件数与搜索结果中的文章篇数可能不同。

## 测试与构建

### 快速回归

```bash
npm test
```

### Python 全量回归

```bash
python3 -m pytest -q
```

### 完整静态构建

安装 Python 依赖与 Node.js 22 后，从仓库根目录运行。完成后通过 [localhost:8080](http://localhost:8080/) 验证搜索、词条和图表。

```bash
npm ci --ignore-scripts
npm run build:css
cd blog
hugo --minify --cleanDestinationDir
cd ..
npm run build:search
python3 -m http.server 8080 --bind 127.0.0.1 --directory blog/public
```

要复现 CI 的浏览器检查，在已完成上述构建的仓库根目录另开终端运行。

```bash
python3 -m playwright install chromium
node --test tests/js/*.mjs tests/js/graph-runtime.test.js
AI_STACK_PUBLIC_DIR="$PWD/blog/public" python3 -m pytest -q tests/e2e/test_static_site.py
python3 scripts/verify_graph.py --public-dir blog/public
```

### 发布清单

正式合并或部署前使用 [V1_RELEASE_CHECKLIST.md](./V1_RELEASE_CHECKLIST.md)，不要只以单个测试通过作为发布依据。

## GitHub Actions

| 工作流 | 触发 | 职责 |
| --- | --- | --- |
| `pr-gate.yml` | 仓库所有者触发、面向 `main` 的非草稿代码 PR | 使用主分支的受信任流程校验 PR 提交，将结论写入 `Unit Tests` |
| `ci.yml` | 受保护流程或手动指定 `target_sha` | 验证内容和分片可重复生成，运行 Python、JavaScript 和 Chromium 检查 |
| `deploy.yml` | main push、每小时第 17 分钟、手动 | `refresh → validate → persist → build → deploy → production-verify → notify`；写权与模型密钥隔离 |
| `monitoring.yml` | 每小时第 41 分钟、手动 | 只读检查 `main`/生产 SHA 3 小时收敛与 release 12 小时新鲜度 |
| `production-recovery.yml` | 手动 | 仅重建有 90 天生产验证回执的精确历史 SHA |
| `delete-post.yml` | 手动 | 内容删除 dry run、派生资产重建与部署 |

1. PR 的 `Unit Tests` 必须对应当前提交。若期间主分支发生变化，先同步主分支并重新验证。
2. 合并后打开 [Build and Deploy](https://github.com/g5n-dev/ai-stack/actions/workflows/deploy.yml)，确认 `deploy` 和 `production-verify` 都成功。主分支推送使用已提交内容，定时任务才执行完整采集。
3. 比对[生产标记](https://ai-stack.site/ai_stack_release_v1.json)的 `exact_sha`、`release_id` 与构建记录。若持久化阶段产生数据提交，使用构建实际检出的 SHA。再实测四词对比、矩阵、词条和搜索。站点地图见 [sitemap.xml](https://ai-stack.site/sitemap.xml)。

如果 `Protected PR Gate` 显示 `startup_failure` 且没有创建任何作业，先查看运行页的 Annotations。当前仓库只允许 `g5n-dev` 触发 `.github/workflows/pr-gate.yml` 的 `pull_request_target` 事件。若是公开仓库的事件限制，请按[部署指南中的 PR 检查配置](../DEPLOYMENT.md#pr-检查配置)核对触发者和路径。

## 故障排查

### Hugo 能启动，但样式或 JS 旧

- 确认本地改动位于 Hugo 实际读取的 `blog/static`、主题 assets 或 layouts。
- 运行 `npm run build:css`。
- 删除旧的 `blog/public` 后使用 `--cleanDestinationDir` 重建。
- 线上问题要确认 PR 已合并且 Pages deployment 对应最新提交。

### 图谱停在加载状态

- 访问 `/data/tag-graph/index.json` 确认 HTTP 200。
- 执行 `scripts/verify_graph.py` 检查每个分片 path、bytes 与 sha256。
- 检查 Worker 脚本和固定版本 Cytoscape 依赖是否返回 200。

### 趋势筛选不生效

- 查看 URL 查询参数是否为支持的窗口、信号、来源和场景。
- 运行 `tests/js/test_trends.mjs` 验证过滤与 URL 同步。
- 重建趋势资产，避免模板和旧 schema 分片混用。

### 文章内容不完整

- 检查 front matter 中的 `content_mode`、来源快照与截断说明。
- 运行质量 manifest 和对应来源契约测试。
- 不用模型推测填补缺失原文；优先恢复来源或转为透明归档。

### 定时任务成功但没有新增文章

规范 URL 去重与跨 URL 事件谱系可能使本轮没有新候选，这是正常结果。查看 Actions Summary 的来源候选、重复、抓取错误和质量闸门统计。

## 安全与成本

- 静态 UI 和线上浏览不需要模型密钥。
- 完整刷新会产生模型/API 可变成本；GitHub-hosted Actions 与 Pages 的实际额度以账户和官方规则为准。
- `.env`、cookie、token、私有 endpoint 和完整请求头不得提交。
- 动态外部内容必须经过字段、长度、URL 和 DOM 输出验证。
- 生产生成失败时保持失败关闭，不用强制推送覆盖并发改动。

贡献流程见 [../CONTRIBUTING.md](../CONTRIBUTING.md)。

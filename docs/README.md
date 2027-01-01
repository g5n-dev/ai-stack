# AI Stack 使用文档

从[模型榜单](https://ai-stack.site/models/)查公开评测、规格和价格，从[热词矩阵](https://ai-stack.site/search/)找文章，再到[趋势](https://ai-stack.site/trends/)和[图谱](https://ai-stack.site/scenarios/)核对事件。只浏览站点可以直接打开这些链接，或在本地运行 Hugo。

## 导航

- [60 秒启动 UI](#60-秒启动-ui)
- [完整情报流水线](#完整情报流水线)
- [本地小模型与历史整理](#本地小模型与历史整理)
- [配置](#配置)
- [内容与历史质量](#内容与历史质量)
- [搜索与热词](#搜索与热词)
- [模型榜单](#模型榜单) · [能力雷达与开放程度](#能力雷达与开放程度) · [周榜和年度走势](#周榜和年度走势) · [规格与费用](#规格与费用) · [分享筛选条件](#分享筛选条件) · [评测同步](#评测同步)
- [趋势洞察](#趋势洞察)
- [动态知识图谱](#动态知识图谱)
- [终端命令](#终端命令)
- [搜索与标签](#搜索与标签)
- [测试与构建](#测试与构建) · [完整静态构建](#完整静态构建) · [更新页面截图](#更新页面截图)
- [GitHub Actions](#github-actions)
- [故障排查](#故障排查)
- [安全与成本](#安全与成本)

## 60 秒启动 UI

该路径只读取仓库中已经提交的 Markdown 和静态数据，不调用模型，也不需要 Python、数据库或容器。

```bash
git clone --filter=blob:none https://github.com/g5n-dev/ai-stack.git
cd ai-stack
hugo server --source blog -D
```

在 [localhost:1313](http://localhost:1313/) 打开首页。Hugo Extended 0.153.4 可以直接展示已提交的榜单、技术词条、归档、趋势和图谱。年度曲线、全文搜索和按具体型号匹配文章依赖构建时生成的索引，见[完整静态构建](#完整静态构建)。

| 想做什么 | 在线示例 |
| --- | --- |
| 比较模型在同一任务中的表现 | [公开评测](https://ai-stack.site/models/) · [视频编辑](https://ai-stack.site/models/?board=video-edit) · [中文识别](https://ai-stack.site/models/?board=asr-zh) |
| 核对型号和费用 | [模型库](https://ai-stack.site/models/?board=catalog) · [API 价格](https://ai-stack.site/models/?board=prices) |
| 从热门模型回到文章 | [近 7 天模型热度](https://ai-stack.site/models/?board=heat&days=7) · [AI Agent 与大语言模型](https://ai-stack.site/search/?hot=AI%20Agent&hot=大语言模型) |
| 寻找首次出现或重新出现的技术 | [新出现与快速上升](https://ai-stack.site/trends/) |
| 比较两个词，查看原文 | [RAG 与 MCP 最近 30 天](https://ai-stack.site/trends/?window=30d&word=RAG&word=MCP) |
| 找到共同出现的主题 | [AI Agent 与机器人操作](https://ai-stack.site/scenarios/?topic=tag%3AAI%20Agent&peer=tag%3A机器人操作) |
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
git clone --filter=blob:none https://github.com/g5n-dev/ai-stack.git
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

在仓库根目录执行以下命令，会采集文章并写入工作树，重建谱系、质量清单、趋势和图谱，再运行 Hugo。本地采集不刷新模型榜的外部数据。需要时另行[同步评测](#评测同步)。

```bash
bash scripts/run_local.sh --serve
```

只生成和校验内容时可以跳过 Hugo 构建。

```bash
bash scripts/run_local.sh --skip-build
```

## 数据从哪里来

![定时采集和快照部署两条发布路径](./assets/readme/pipeline.svg)

定时任务与选择刷新数据的手动运行先采集。普通 `main` 推送和关闭刷新选项的手动运行从仓库快照开始。两条路径都检查内容、谱系、趋势与图谱，按已核实的提交构建 Hugo、Pagefind 和 GitHub Pages 产物。浏览器只读取静态文件。[查看完整系统设计](./系统设计文档.md)

### 历史文章与本轮采集

[刷新校验](../scripts/refresh_transition_guard.py)在采集交接和写入仓库前分别与检出的基准提交比对。已有 Markdown 的文字、文件头和换行都必须保持一致。两次交接只复制新增文件。新文章第一次发布时写入溯源字段，后续观察时间、来源修订和事件关系在 `data/lineage` 中更新。趋势和图谱随每批数据重新生成。

正式构建使用 [Hugo 输入脚本](../scripts/render_posts.py)。若发现更早的来源，脚本在临时副本中为页面更新事件标识、规范链接和 `noindex`，让页面、站点地图和 Pagefind 使用同一份结果。构建结束即清理副本。运行普通 `hugo server` 适合快速预览，核对生产收录状态请按[完整静态构建](#完整静态构建)操作。

## 本地小模型与历史整理

只浏览站点可以跳过这一节。处理新文章时，可在采集进程里加载量化版 [gte-multilingual-base](https://huggingface.co/onnx-community/gte-multilingual-base/tree/2edbf5e672aab465f9ed4c154a8b61791c082c69)。它把标题、研究问题和来源候选句转为向量，在 CPU 上按相关性选句。首次准备模型时约下载 357 MB，校验版本、两个文件的长度和 SHA-256。不要将模型放入 `blog/static`、Git 或 Pages 产物。

```bash
source venv/bin/activate
python3 -m pip install --only-binary=:all: -r requirements-reading.txt
export AI_STACK_READING_MODEL_DIR="$HOME/.cache/ai-stack/gte"
python3 scripts/prepare_reading_model.py "$AI_STACK_READING_MODEL_DIR"
```

- **新增文章**在上面的环境中运行 `bash scripts/run_local.sh --skip-build`。选句结果写进新文章的 `reading_hint`。新来源快报优先用连续的原文组成段落，记录句子位置、关系和分段。两种断段都可行时，由 Qwen 选择，模型不可用时沿用默认分段。篇首最多一句「编辑观点」，与原文分开。原有的全文证据转写仍使用已配置的 Messages 接口，调用可能产生费用。
- **全文转写复核**会检查新增的 RFC 编号是否见于原文。材料涉及协议扩展时，转写若断言报文总数，需在同一句里限定基础协议或标准编号，并能在原文中找到对应数量。未通过的稿件不发布。这项检查只覆盖特定表述，仍需逐篇复核事实。
- **历史文章**用下面的第一行重排公开材料、更新 `blog/data/reading_guides.json`。这一步无需远程生成密钥，不改旧文章、不重新采集。第二行只核对现有选句，可以在未安装可选依赖的离线环境中单独运行。
- **PR 测试**校验固定版本和文件摘要，在 CPU 上运行多语言检索、中英文各一份写作探针、分段选择和服务回收检查。整批共用一个临时服务，两份导读分别最多重试一次，分段只选一次。写作探针需要提交内的适配器和清单，缺少任何一项都会失败。测试失败时查看[模型评测与门槛](./READING_MODELS.md)。更换编码器时要重新评测、校准阈值并重建历史索引。
- **完整刷新**默认启用本轮 GTE 与 Qwen。通过校验的适配器可用时，第一篇有两种可行分段的新稿会启动写作服务。材料不足时保留原文和已有摘句。整批只选分段，不写入 Qwen 自拟文案。设置仓库变量 `AI_STACK_WRITER=off` 可关闭本地写作，沿用已有的来源解读路径。`AI_STACK_LOCAL_READING=off` 会跳过 GTE，缺少语义核验时也会跳过本地写作。下载、校验或推理失败时仍有原文与默认分段。运行结束清理临时权重。
- **本地试用**于 Linux x86-64 环境执行 `AI_STACK_WRITER=on bash scripts/run_local.sh --skip-build`。只想验证模型且不产生文章时，用 `python3 scripts/check_writer.py "$AI_STACK_READING_MODEL_DIR"`。如待验适配器保存在工作树外，加上 `--release "$work/release"`。参数训练和导出见[本地训练说明](./READING_MODELS.md#本地训练与参数发布)。

```bash
python3 scripts/build_reading_guides.py --model-dir "$AI_STACK_READING_MODEL_DIR"
python3 scripts/build_reading_guides.py --check
```

如果只改变了关联主题或旧文排序规则，可在第一行加 `--relink`。它会逐条核对已有选句和结构，复用模型版本、标题与公开文字均未变的区间，对新材料重新选句，再用模型重新计算所有历史关联。改动分句、角色识别或模型本身后，需要完整重算。

索引保存标题与公开段落的摘要值。主摘句最多两组，记录 Unicode 字符偏移和长度。第一句帮助定位主题，第二句还要包含可核对的量化观察。独立的结构字段记录问题、做法、结果和限制对应的句子，以及同一句中可比较的指标。只收到标题时不选句。没有完整句子时，页面保留来源入口。

### 文章里的图解与历史阅读

![以编程助手的记忆为线索查找旧文章](./assets/readme/tree-still.webp)

在文章底部看「相关文章」。树顶显示所读文章的标题，往下是同一技术问题下更早的文章。日期旁可以看到共同主题。「再读」逐枝展开，右上角按钮一次展开或收起全部分枝。可继续读两篇的分枝比一篇的更亮、更厚。点文章标题可直接打开详情，键盘用 Tab 选择，Enter 展开，Esc 收起当前分枝。

[匹配规则](../config/reading-connections.yaml)先要求双方都有公开文字和共同的技术依据，最多精排 40 个候选，保留 8 篇旧文。第二层按[邻近主题](../blog/data/reading_families.yaml)再选至多两篇并去重。来源相同或只提到同一个品牌，都不足以建立关联。没有足够证据的文章不画树。

[逐篇技术解读](../blog/data/reading_stories.yaml)保留原题，给出例子、原理、图解和适用条件。[概念示例](../blog/data/reading_explainers.yaml)用于有合格原句、主题明确的文章。数值图优先，刻度和单位可回到原句。给旧文补[分枝短标题](../blog/data/reading_titles.yaml)时核对原题和公开材料，保留目标文章实际的主题与不确定性。

[阅读提示](../blog/data/reading_lenses.yaml)按主题给出 97 种核对思路。优先匹配标题里的具体任务。标题只点出大方向（例如「用大模型做预测」）时，允许标记为 `evidence: true` 的规则再看第一句经过核验的来源文字。第二句可能提及对照方案，不能用来判断文章在讲什么。整理正文和自动解读也不参与这一步。

[编辑导读](../blog/data/reading_notes.yaml)逐篇撰写，按来源快照和页面文字双重匹配。写导读时先核对原句，再写一个具体问题、对哪类读者有用，以及比较成本或验证结论的方法。材料一变，旧导读自动让位给阅读提示。两者都不参与趋势和图谱的标签抽取。

[标题核对问题](../blog/data/reading_questions.yaml)只给缺正文的快报使用。按来源摘要值查找，再核对标题与外链。标题说「单卡每秒 107.9 个词元」，可以追问是否包含加载与输入处理时间。页面不会据此认定这张卡有这样的持续性能。

没有逐条问题的新标题，可按[标题用词和出处](../blog/data/headline_checks.yaml)选择核对办法。比如「订阅降价」要核对月租、超额部分和赠送额度，项目仓库要找演示版本和依赖。域名只用于提示去哪里核对，不能据此判断文章的结论。

只有调整分类、谱系或来源内容时，才需重建全部派生数据。请在有完整提交历史的工作树中执行，检查谱系元数据和生成文件的差异。

```bash
bash scripts/rebuild_release_data.sh
```

查看[历史质量报告](./HISTORICAL_CONTENT_QUALITY.md)了解本次整理的覆盖率。截取真实界面和复测加载速度的命令在[界面与性能验收](../design-qa.md)。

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

[`config/stack_trends.yaml`](../config/stack_trends.yaml) 记录排除标签、来源权重和经审核可合并的同事件关系。窗口、入榜门槛、分片预算和排序见 [stack_trends.py](../processor/stack_trends.py)。修改后重建趋势数据并验证哈希。

### 可选发布器

[`config/publisher.yaml`](../config/publisher.yaml) 中的社交发布器默认关闭。启用前应在独立环境验证权限、速率限制和脱敏日志。

## 内容与历史质量

打开文章时，先看蓝绿色的收录方式和导读，必要时展开「核对来源原句」或「对照整理正文」。文章并非都能给出收益判断，尤其要留意引用的范围。

| 页面状态 | 读者能看到什么 |
| --- | --- |
| `source_brief` | 论文摘要、来源节选或仅有元数据的卡片。只收到标题时会标注「待核实」。 |
| `interpreted_brief` | 可回查的来源文字和基于现有证据的要点解读。 |
| `evidence_backed_rewrite` | 有来源快照支持的转写。导读中的摘句标明来自整理正文。 |
| `complete` | 通过完整内容检查的页面。 |
| `archived` | 正文缺乏足够证据，仅保留归档记录和原始入口。 |
| `quarantined` | 存在发布阻断问题，先处理再重新构建。 |

例如，比较一个语音助手时，关注用户能否及时打断、任务有没有办妥。若原文只给首段声音的等待时间，整次通话要花多少钱仍待核实。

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

## 搜索与热词

[站内搜索](https://ai-stack.site/search/)可直接检索标题和正文。点输入框右侧的「更多筛选」可按来源、日期、实体、标签或场景缩小范围。收起后仍显示已选条件。

热词矩阵按近 30 天去重文档数选出最多 16 个技术主题、产品和版本。机构与品牌单列在常见组合下方，可以与矩阵里的词一起点选。选多个词时只看同时提到它们的文档，颜色和数字按实际命中篇数更新。仅有品牌可选时，矩阵仍可用。选择后复制浏览器地址即可分享组合。

关联文档优先展示带有具体主题和摘句的文章。标为「原文」的句子来自页面收录的来源材料，标为「转写」的句子来自本站的转写正文。只有标题时不生成要点。点标题或摘句即可打开文档。继续输入关键词可在选定的范围内全文检索。

热词组合用重复的 `hot` 参数分享，例如 [AI Agent × 大语言模型](https://ai-stack.site/search/?hot=AI%20Agent&hot=大语言模型)。热词浏览直接使用随页面发布的近 30 天数据，输入关键词执行全文检索时才需要 Pagefind。想查窗口外的文章，先清除热词，再用[标题和正文搜索](https://ai-stack.site/search/?q=DeepSeek)。

## 模型榜单

[模型榜单](https://ai-stack.site/models/)打开时先展示公开评测。38 项评测各自排名。点选指标，再点前三席或列表中的模型查看资料与文章。按名称匹配时保留版本号，只有同系列或同任务的背景材料时会单独注明。评测列表每页 25 项，可展开全部。按型号查找或按成本排序时保留原名次，前三席始终按评测成绩展示。

点「跨榜查型号」，或在榜单上方的搜索框输入 [opus5.6](https://ai-stack.site/models/?board=arena&q=opus5.6#rank-filter) 或 [Fable](https://ai-stack.site/models/?board=arena&q=Fable#rank-filter)。搜索忽略空格和大小写，按任务分组。即使当前榜没有记录，仍会显示其他评测的结果。总参数或激活量条件对分组结果同样生效，按成本排序只影响当前列表。

每组最多预览三条，优先保留完整型号，按原名次排列。例如输入 [DeepSeek-V3](https://ai-stack.site/models/?board=arena&q=DeepSeek-V3#rank-filter) 可以同时匹配 V3、V3.1、V3.2，详情优先打开 V3。点「查看全部」进入分榜。手动选定的版本和同名记录的编号会随链接保留。

点分组标题直达官方来源，点记录打开该任务并选中对应配置。链接保留查询词、规格与条目标识，支持复制、刷新和浏览器返回。保留原榜顺序的项目可能出现相同显示分数、不同名次。按单项指标重排的项目同分并列。不同任务的分数不能直接相加。站内热度、模型库和报价表分别检索。

LLM 与推理页面还提供 [Artificial Analysis 智能指数](https://artificialanalysis.ai/leaderboards/models)的官方入口。该指数有独立的任务和推理设置，未纳入下表。依据[网站使用条款](https://artificialanalysis.ai/terms-of-use)，同步脚本不抓取该站网页。

| 方向 | 来源和指标 | 怎么读 |
| --- | --- | --- |
| LLM 与推理 | [Arena](https://arena.ai/leaderboard/chat/text) 对话、中文对话，[斯坦福 HELM Lite](https://crfm.stanford.edu/helm/lite/latest/#/leaderboard) 平均胜率，[ARC-AGI-2](https://arcprize.org/leaderboard) 解题得分，[AllenAI RewardBench 2](https://huggingface.co/spaces/allenai/reward-bench) 奖励模型与生成式评审 | 区分用户偏好、模型间胜率与抽象推理得分。 |
| 语音 | [Open ASR](https://huggingface.co/spaces/hf-audio/open_asr_leaderboard) 中文字错率、英文短音频与长音频词错率，[Open TTS](https://huggingface.co/spaces/hf-audio/open_tts_leaderboard) 中文与英文合成错误率 | 均为越低越好。中文识别取多语言表的 Chinese 列重排。合成按语言分别筛选，关闭声音克隆，衡量能否听清原稿。 |
| 多模态 | [MMMU-Pro 和 MMMU 六科测试集](https://mmmu-benchmark.github.io/#leaderboard) 综合准确率，[Arena](https://arena.ai/leaderboard/chat/vision) 看图问答、文生图、图片编辑 | 图文推理去除人类、随机基线和明确标注工具辅助的提交。图片编辑比较同一张图上的修改效果。 |
| 视频 | Arena [文生视频](https://arena.ai/leaderboard/video/text-to-video)、[图生视频](https://arena.ai/leaderboard/video/image-to-video)、[视频编辑](https://arena.ai/leaderboard/video/video-edit) | 三种任务各自比较用户偏好。保留模型名中的输出规格，按条列出美元成本中位数。 |
| 视频质量 | [VBench 团队实测](https://huggingface.co/spaces/Vchitect/VBench_Leaderboard) 的 1.0、2.0、I2V 和 Long 四份表 | 分别查看主体与背景一致性、物理与常识、首帧还原和长视频表现。每套评测取各自总分。 |
| 编程与智能体 | [SWE-bench Verified](https://www.swebench.com/) 问题解决率，[Arena](https://arena.ai/leaderboard/agent) 网页开发、智能体任务，[ARC-AGI-3](https://arcprize.org/leaderboard) 交互得分 | 代码修复限定 mini-SWE-agent 且无警告，保留推理配置。交互推理取 Standard 列。 |
| 文本判别 | [C-MTEB](https://github.com/FlagOpen/FlagEmbedding/blob/master/research/C_MTEB/README.md#24-classification) 和 [Google BERT](https://github.com/google-research/bert) | 前者取中文分类九项均值，后者按 SST-2 情感分类准确率排序。 |
| 视觉识别 | TorchVision 的 [ImageNet-1K](https://docs.pytorch.org/vision/stable/models.html#table-of-all-available-classification-weights)、[COCO](https://docs.pytorch.org/vision/stable/models.html#table-of-all-available-object-detection-weights) 和 [Kinetics-400](https://docs.pytorch.org/vision/stable/models.html#table-of-all-available-video-classification-weights) | 图像分类和动作识别看 Top-1，检测框看 mAP。参数量和计算量是资源指标。 |
| 语音判别 | [HEAR](https://hearbenchmark.com/hear-leaderboard.html) 与 [SUPERB 表 2](https://arxiv.org/pdf/2105.01051v4#page=4) | 指令识别看 Speech Commands Full，说话人识别看 SID。语种、意图或情感分项按各自原表读取。 |
| Google | [Gemma 4](https://gemma.ai/models/gemma-4/model-card/)、[Gemma 3 指令模型](https://gemma.ai/models/gemma-3/)、[SigLIP 2](https://github.com/google-research/big_vision/blob/main/big_vision/configs/proj/image_text/README_siglip2.md) 和 [DeepMind FACTS 表 1](https://storage.googleapis.com/deepmind-media/FACTS/FACTS_benchmark_suite_paper.pdf#page=2) | 两份 Gemma 表各按 MMLU Pro 排序。SigLIP 2 看零样本分类与双向检索。FACTS 的四项分别评估依据材料作答、图文事实、已有知识与搜索。 |

[站内热度](https://ai-stack.site/models/?board=heat)与[搜索](https://ai-stack.site/search/)的模型热度使用相同的趋势快照。按标题和已核对的主题词匹配[系列名称](../blog/data/model_series.yaml)，同名产品计入系列，一篇文章对同一系列只计一次。单独出现 OpenAI 或 Anthropic 不计入 GPT 或 Claude。切换 7 天或 30 天可查看提及篇数、较前一个等长周期的增减和文章原文要点。

### 能力雷达与开放程度

在[中文对话榜](https://ai-stack.site/models/?board=arena-zh&q=Qwen&license=open&model=Qwen3.8-27B&radar=languages&peer=DeepSeek-V3.2#rank-access)点一个型号，选择「语言」，再选同榜对手。实线和虚线分别代表当前与对照型号。点轴端或用键盘聚焦可以读原始分，展开「原始分项」可查样本数和方向。「分项来源」链接到对应的原始资料。看视频还可以试试 [VBench 2.0](https://ai-stack.site/models/?board=vbench2) 的物理表现和常识。

- **同榜百分位**按每一轴实际有值的全部记录计算。设有 N 条成绩，按从差到好排列，占据第 i 至 j 位的并列项取 `100 × ((i + j) / 2 − 1) / (N − 1)`，第一位从 1 计。错误率和成本越低越好。筛选型号、规格、名次变化或开放程度不会改变分母。图形面积不参与排名。
- **缺测**保留为空。数值零是有效分数。某轴只有一个样本时只显示原值。当前型号在同一组有至少三项可比值才画图，对照缺项处断开。点「对比成本」可把该榜实际公布的 P50 加入图中。恰好有两项可比成绩且存在同榜成本时，默认显示「表现与成本」，可随时移除成本轴。语音识别按各测试集列出错误率，视觉模型注明资源轴。各轴的含义、单位和方向见[分项配置](../blog/data/model_radar.yaml)。
- **筛选矩阵**在评测页按任务与开放程度排列，在[模型库](https://ai-stack.site/models/?board=catalog&band=32&license=open)按总参数区间与开放程度排列。数字表示满足其他筛选条件的记录数。点击所需单元格即可切换组合。切换任务、视角和矩阵选项时，边框沿按钮移动。全站暂停动效或系统选用减少动态效果时直接切换。

| 标记 | 判断依据 |
| --- | --- |
| 开源许可 | 来源明确标注 Apache 2.0、MIT 等许可。描述对象限于标注的权重或模型，不据此推断训练代码、语料或完整流程也已公开。 |
| 开放权重 | 核验到模型权重，或原榜明确标为开放。可能受自定义协议、研究用途、申请或条款确认的限制。点击标签核对具体版本。 |
| 闭源或未开放权重 | 评测榜采用原表的 Proprietary 标注。模型库的「未开放权重」只代表平台将该路由标为未开放，两者分别列明来源。 |
| 待核实 | 缺少可用证据、只有代码仓库或同名不同版本，均保留待核实状态。 |

### 周榜和年度走势

从[网页开发榜](https://ai-stack.site/models/?board=webdev&period=week#rank-movement)试起。日期条的两端是实际发布日。以 12 月 29 日这期为例，周榜对比上周最后一份可用快照（12 月 23 日），最近两期对比前一天。切换视角，下面的名次仍来自 29 日的同一份原榜。

| 视角 | 页面如何比较 | 可以怎样操作 |
| --- | --- | --- |
| 周榜 | 一周从周一开始。找不到上个自然周的可比记录时，默认打开最近两期。手动选周榜会说明缺了哪一期。 | 上升和下降卡片显示幅度最大的一项，新上榜卡片显示其中名次最高的一项。点卡片查名单，点条目看前后分值。 |
| 最近两期 | 只比较同一任务、相同评测口径的两次发布。核验日期变了、价格更新了、同日修订了分数，都不会多算一期。 | 名次上升的卡片从下向上跃升，下降项从上方落下。前后都是第一名才举臂庆祝。冠军换人时亮出奖杯。 |
| 年度走势 | 每年至少需要两期可比记录，默认打开最近一个满足条件的年份。可切换同场竞速、分数爬坡和名次曲线。 | 点角色或右侧型号锁定。拖时间轴、左右滑动或按方向键逐期读数。Home 和 End 到首末期，Esc 回到筛选结果的末期。 |

**新上榜**表示本次对比的前一期没收录这条记录。它可能是新版本，也可能刚恢复参评。当多个配置同名且没有稳定标识时，不推断谁超过了谁。原榜有并列规则时保留并列。按价格、参数或升降筛选均不重新编号。

**本期黑马**只在前后两份完整榜单分别至少有十条记录时判断。上期未列、本期进入前三，或从十名外上升至少五名进入前十，都可以触发。按原榜顺序展示符合条件的第一项。点击[文生视频榜的小马](https://ai-stack.site/models/?board=video&period=week#rank-movement)可查看对应型号。年度回放沿用同一升幅规则。

[年榜](https://ai-stack.site/models/?board=arena&period=year&year=2026#rank-movement)默认每期展示 20 款，可以改为 10 或 50 款。系列较多时默认开启「每系一款」，每期各系列保留原榜名次最高的型号，无法识别系列的型号单列。想同时看一个系列的多个版本，关闭「每系一款」。图下的完整列表仍代表最新一期。

- **同场竞速**从最早一期播到最新一期。所有角色向右上方前进，只有关键人物在事件发生时放大。皇冠属于原榜当期第一。到达终点后，队形保持不变，星云继续流动。短暂停留后自动再播，后续轮次会展示其他事件。
- **选角色**可以追踪一个系列。试选 [GLM](https://ai-stack.site/models/?board=arena&period=year&year=2026&watch=GLM#rank-movement)，留意 8 月 19 日的接棒和其他对手。只想比较同一系列时，用「筛选」里的系列或[型号搜索](https://ai-stack.site/models/?board=arena&period=year&year=2026&track=GLM-5&unique=0#rank-movement)。追踪和筛选都保留原榜名次。
- **分数爬坡**按日期向右延伸。同一条倾斜网格上的点代表相同分值。**名次曲线**把第 1 名放在顶部。两种图都按真实日期间隔排布，缺测、同名歧义、移出所选范围或间隔超过 45 天时断线。移动过程用来串起画面，读数取自原始快照。
- **关键事件**支持分类、日期和关键词搜索。「筛选」里的「回放内容」可以只播追逐、登场、升级、功能、谢幕或报道。初登场表示本年首次观测到该型号，版本接力时分数也可能回落。反超要求两期都有双方成绩，分数优劣发生对调。SOTA 只看刷新过本任务年内最佳分数的型号，首期用来建立基准。
- **分享事件**时，在「关键事件」里点一条带出处的记录，再复制地址栏链接。切到上一条或下一条，地址会跟着选中的记录变化。点角色头像能重演。拖动时间轴、改筛选条件或继续播放会解除定位，普通年榜链接仍从头自动播放。
- **产品动态**保留原文链接和适用范围。比如[豆包视觉](https://ai-stack.site/models/?board=arena&period=year&year=2026&watch=Seed&chapter=feature&event=2026-06-23.vision#rank-movement)在 6 月 23 日公布，跟随 6 月 25 日的榜单展示。日期和分数仍属于各自记录。产品退场、服务交接、接口关闭分开处理，缺测不会触发停服。[查阅角色和事件依据](./model-avatars.md)。
- **打 call**按型号记在浏览器里，周榜详情与年度回放共享，站内热度的系列另计。禁用存储时仅当前页有效。**GitHub 应援**按系列持久记录。登录后在[相应系列的固定评论](https://github.com/g5n-dev/ai-stack/issues/684)点 ❤️，每个账号每个系列计一次，公开可撤回，无须发言。返回站点或点人数旁的刷新图标可重新读数。两种互动都不影响评测。

点「回放」重看入场或年榜。暂停全站动效或启用系统的减少动态效果选项，页面直接展示最后一期，可以手动选日期。关闭 JavaScript 后仍可查看[全部评测分数和来源](https://ai-stack.site/models/scores/)。

### 规格与费用

[模型库](https://ai-stack.site/models/?board=catalog)分别收录发布方在 Hugging Face 的公开仓库和 [OpenRouter 接口](https://openrouter.ai/api/v1/models)列出的模型及路由。相同型号的不同版本、量化方式或供应渠道均可能单独出现。输入型号、选择发布方或点击参数区间可缩小范围，例如 [Qwen 0.8B](https://ai-stack.site/models/?board=catalog&org=Qwen&size=0.8B) 和 [DeepSeek 激活 37B](https://ai-stack.site/models/?board=catalog&org=DeepSeek&active=37B)。区间含下限、不含上限。例如 7B 计入 7–14B。指定精确总量时，矩阵只统计这一规格的记录。可同时限定总量和激活量，点击型号可检索相关文章，点击来源可核对原始记录。

M、B、T 分别表示百万、十亿、万亿。模型名称中的规格是标称值。对[已核查的型号](../blog/data/model_sizes.json)优先采用发布方模型卡并链接到指定版本。主干、有效、预填充激活、解码激活等单独标明。只有激活量时不会反推总参数。评测表有独立的 Size 字段时使用榜单口径。

| 型号 | 模型卡给出的范围 | 怎样筛选 |
| --- | --- | --- |
| [Qwen3.5-35B-A3B](https://huggingface.co/Qwen/Qwen3.5-35B-A3B/blob/2508b2437e382c605eb0fc52b83f5545960f6b4a/README.md) | 总量 35B，每个 token 激活 3B | [同时指定总量和激活量](https://ai-stack.site/models/?board=catalog&org=Qwen&q=Qwen3.5&size=35B&active=3B) |
| [DeepSeek-R1](https://huggingface.co/deepseek-ai/DeepSeek-R1/blob/56d4cbbb4d29f4355bab4b9a39ccb717a14ad5ad/README.md) | 总量 671B，激活 37B | [查找激活量相同的版本](https://ai-stack.site/models/?board=catalog&org=DeepSeek&active=37B) |
| [DeepSeek-V4.1-Flash](https://huggingface.co/deepseek-ai/DeepSeek-V4.1-Flash/blob/314113f8a7dadb388215396ba5fbee2c610a04d6/README.md) | 主干 552B，预填充激活 8B，解码激活 16B | [用版本名检索](https://ai-stack.site/models/?board=catalog&org=DeepSeek&q=DeepSeek-V4.1-Flash)，分别保留两个阶段的值 |
| [Qwen3.8-Flash-Next](https://huggingface.co/Qwen/Qwen3.8-Flash-Next/blob/812d96e10a0dd82b69d749e68693698cf6c36daa/README.md) | 主干 125B，激活 6B，另列 N-gram 嵌入 51B 和 MTP 4B | [查具体型号](https://ai-stack.site/models/?board=catalog&org=Qwen&q=Qwen3.8-Flash-Next)，主干和组件不并入总量 |

型号中的数字有时表示训练时长、训练数据量或配套的基座。比如 [Data2Vec Audio 的 10m](https://huggingface.co/facebook/data2vec-audio-base-10m) 指十分钟语音，[FineMath 的 160B](https://huggingface.co/HuggingFaceTB/finemath-ablation-3plus-160B) 指训练词元数，该模型有 3.21B 参数。[为 Qwen 14B 训练的 AHN-DN](https://huggingface.co/ByteDance-Seed/AHN-DN-for-Qwen-2.5-Instruct-14B) 只含 51.1M 参数的组件。组件单列，按完整模型总量筛选时不会混入基座的规格。

公开评测和语言模型报价也可以按规格筛选。试试 [Qwen 35B 的原榜名次](https://ai-stack.site/models/?board=arena&q=Qwen&size=35B)、[激活 37B 的 DeepSeek](https://ai-stack.site/models/?board=arena&q=DeepSeek&active=37B) 或 [Qwen3.5 35B 报价](https://ai-stack.site/models/?board=prices&kind=text&q=Qwen3.5&size=35B)。限定型号后，前三席仍显示原榜。名称相近但版本不同的模型各自核对。模型卡有时比名称精确，例如 Qwen3-30B-A3B 的总参数为 30.5B，激活量为 3.3B。只有专家个数、训练数据规模或各模块尺寸时保留空值，避免把训练词元数计为总参数。

| 数值 | 口径和来源 |
| --- | --- |
| 成本中位数 | 取各 Arena 榜单的 P50，每次、每张或每条以美元显示，跟随原榜的两位小数和最低显示值 $0.01。计价样本少于 100、占比不到一半或缺测时留空。 |
| [厂商 API 价格](https://ai-stack.site/models/?board=prices) | 按每行列出的厂商公开美元价估算。语言模型按未缓存输入和计费输出，Qwen 区分输入档位和思考模式，DeepSeek 区分峰谷时段。视频按时长和可用分辨率，语音按时长或字符，图像按张数或图像 token 计算。 |
| [平台价](https://ai-stack.site/models/?board=catalog&source=channel) | OpenRouter 基础输入和输出价格换算为美元每百万 token。按次收费和动态路由单独标明，分档、附加费用与上下文上限请查看对应详情。 |

以上是公开来源的可核验子集。静态站点不请求付费接口。价目表不等于实际账单，缓存、工具、税费、折扣及附加模态可能改变费用。无数据时显示「—」，不向其他尺寸或版本借用报价。

厂商一栏直接链接到对应价目表。当前覆盖[阿里云国际版](https://www.alibabacloud.com/help/en/model-studio/model-pricing)、[DeepSeek](https://api-docs.deepseek.com/quick_start/pricing/)、[Z.ai](https://docs.z.ai/guides/overview/pricing)、[MiniMax](https://platform.minimax.io/docs/pricing/overview)、[OpenAI](https://developers.openai.com/api/docs/pricing)、[Anthropic](https://platform.claude.com/docs/en/about-claude/pricing)、[Google](https://aistudio.google.com/docs/pricing)、[Grok 语言模型](https://docs.grok.com/developers/models) 与 [Grok 视频](https://docs.grok.com/developers/models/grok-imagine-video-1.5)。[查看已核验的费率快照](../blog/data/model_prices.json)。

[Grok 5 Beta](https://ai-stack.site/models/?board=events&q=grok-5-beta) 在 2027-01-01 核验时限受邀企业测试，官网标注五折。每百万 token 的输入、缓存输入、输出费用分两档，输入低于 256,000 时分别为 1、0.10、3 美元，达到该数量时分别为 2、0.20、6 美元。长上下文价适用于整次请求。Grok 价目表的 k 按 1,000 换算，Qwen 分档按其各自说明换算。估算采用未缓存输入。

按上述价格，[Grok 5 Beta 输入 500,000、输出 2,000 token](https://ai-stack.site/models/?board=prices&kind=text&q=grok-5-beta&count=500000&output=2000) 时，输入费 1 美元、输出费 0.012 美元，合计 1.012 美元。若输入与计费输出之和超出 576,000，页面提示超限并停止估算。超过 272,000 个输入 token 时，比较范围仅包括已核验相应长输入费率的型号。筛选不到价格不代表模型不支持该长度。

例如按 [Qwen3.5-35B-A3B](https://ai-stack.site/models/?board=prices&kind=text&q=Qwen3.5&size=35B) 在 2026-12-30 的新加坡国际版报价，输入 10,000、输出 2,000，按美元计算为 `(10000 × 0.25 + 2000 × 2.00) / 1000000 = 0.0065`。换用分档计价的型号时先按输入量选价，推理 token 计入计费输出。若当前版本无报价，请核对厂商原表。

想给单次调用设上限，可打开[0.01 美元的预算示例](https://ai-stack.site/models/?board=prices&kind=text&count=10000&output=2000&budget=0.01#price-budget)。预算条按实际报价分档，横向间隔相等的两档可能相差几厘，也可能相差几美元。柱高对应同价的报价数。拖动时同步筛选，松开后地址栏里的 `budget` 记录美元金额。调整用量后，系统按原金额重新比较。

### 分享筛选条件

复制地址栏即可重现筛选条件。以下链接使用当前快照，更新后名次和费用可能变化。要重现历史数据，请一并记录[发布标记](https://ai-stack.site/ai_stack_release_v1.json)中的 `exact_sha` 和 `release_id`。

| 页面 | 参数 | 例子 |
| --- | --- | --- |
| 公开评测 | `board` 选择[任务](../blog/data/model_tasks.yaml)，`q` 查找型号。可按 `size` 或 `active` 筛选。支持成本的榜单可选 `sort=price`。 | [以成本排列文生视频](https://ai-stack.site/models/?board=video&sort=price) |
| 矩阵 | `license` 可取 `open`、`weights`、`closed`、`unknown`。模型库 `band` 可用区间下限（B）、`small` 或 `unknown`，精确规格优先。 | [32B 至 70B 的开源许可记录](https://ai-stack.site/models/?board=catalog&band=32&license=open) |
| 雷达 | `model` 和 `peer` 选择同榜的两个配置，`radar=languages` 打开语言分组，`p50=1` 在有同榜成本资料时添加成本轴，`p50=0` 关闭成本轴。 | [九语种对照](https://ai-stack.site/models/?board=arena-zh&q=Qwen&license=open&model=Qwen3.8-27B&radar=languages&peer=DeepSeek-V3.2#rank-access) |
| 周榜与年度图 | `period=week`、`recent`、`year` 对应三个时段。`move` 可选 `up`、`down`、`new`、`same`。年榜可用 `year` 选年份，`chart` 可选 `race`、`score`、`rank`。 | [上升项](https://ai-stack.site/models/?board=arena&period=week&move=up#rank-filters) · [名次曲线](https://ai-stack.site/models/?board=arena&period=year&chart=rank#rank-movement) |
| 年榜筛选 | `track` 搜型号，可用逗号分隔。用 `series` 选系列、`tier` 选版本，`top` 选 10、20 或 50。`sota=1` 看刷新过年内纪录的型号，`unique=1` 每系取一款，`unique=0` 看多个版本。 | [GLM 各版本](https://ai-stack.site/models/?board=arena&period=year&year=2026&track=GLM-5&unique=0#rank-movement) · [每系一款](https://ai-stack.site/models/?board=arena&period=year&year=2026&chart=score&unique=1#rank-movement) |
| 同场追踪 | `watch` 追踪系列并保留对手，`chapter` 可选 `duel`、`arrival`、`power`、`feature`、`sunset`、`report`。选中公告时 URL 还会保存 `event`。同一天同类事件有多条时，保留完整链接里的型号。 | [追踪 GLM](https://ai-stack.site/models/?board=arena&period=year&year=2026&watch=GLM#rank-movement) · [千问实时语音](https://ai-stack.site/models/?board=arena&period=year&year=2026&watch=Qwen&chapter=feature&event=2026-09-21.voice#rank-movement) |
| 模型库 | `org` 选系列，`source=publisher` 只看发布方，`source=channel` 只看平台。可同时指定 `size` 与 `active`。 | [Qwen 的 0.8B 权重仓库](https://ai-stack.site/models/?board=catalog&source=publisher&org=Qwen&size=0.8B) |
| 费用 | `kind` 选计费方式，`count` 和 `output` 的单位见输入框。语言模型支持参数筛选，视频的 `resolution` 表示输出分辨率。 | [10 秒 720p 视频](https://ai-stack.site/models/?board=prices&kind=video&resolution=720p&count=10) · [十万输入、三千输出](https://ai-stack.site/models/?board=prices&kind=text&q=DeepSeek&count=100000&output=3000) |
| 站内热度 | `board=heat` 默认近 30 天，`days=7` 切换到近一周。 | [近一周的站内提及](https://ai-stack.site/models/?board=heat&days=7) |

### 评测同步

[Build and Deploy](../.github/workflows/deploy.yml) 的每小时第 17 分钟计划刷新和勾选 `refresh_data` 的手动刷新在只读校验任务中运行 [同步脚本](../scripts/model_benchmarks.py)。同一来源能共用的响应只读取一次。Open TTS 按两种语言各读取一次界面返回的公开成绩，不生成语音。普通推送、PR 和静态构建使用仓库中的[成绩快照](../blog/data/model_benchmarks.json)，浏览器不向评测站发起后台请求。

[官方分项采集](../scripts/model_dimensions.py)按表头、评测版本和最低完整条数校验。SUPERB 和 FACTS 的指定论文只在 SHA-256 与已核验版本相同时使用，联网刷新需要 `pdftotext`（Debian 和 Ubuntu 的 `poppler-utils`）。[权重核验](../scripts/model_access.py)检查发布方仓库的权重文件、许可、访问条件和提交版本。不能凭相同的系列名把模型卡移给别的尺寸或配置。

[Arena 分项采集](../scripts/arena_dimensions.py)用项目锁定版本的 PyArrow 读取官方数据集。最多并发三个请求，单轮预算 75 秒。比对整表的有序名称和成绩后，才关联该版本的分项。视频允许原榜截止日的后一天发布，前提是全表逐行相符。重名无法消歧、缺少类别或样本不足时不补值。来源更新失败时只复用仍然匹配日期和整张榜单的分项。

在已安装项目依赖的仓库根目录，先**离线校验**快照。下面的命令不更新文件。

```bash
python3 scripts/model_benchmarks.py --check
python3 -m scripts.model_prices --check
python3 -m scripts.model_catalog --check
python3 -m crawler.model_events --check
```

仅在需要**联网更新**时运行以下命令。三个脚本分别写入自己的快照，输出可在 Git 中逐项检查。

```bash
python3 scripts/model_benchmarks.py --refresh
python3 -m scripts.model_prices --refresh
python3 -m scripts.model_catalog --refresh
git diff --stat -- blog/data/model_benchmarks.json blog/data/model_prices.json blog/static/data/model-catalog.json
```

`checked` 表示本站最近一次成功核验的日期，评测的 `as_of` 记录原榜日期，`retained` 为真表示本轮沿用早先的数据。若单项超时、表头变更、数据不全或版本倒退，会保留上次核验结果并标明沿用日期。没有合格的历史快照时停止发布。来源日期的含义由页面区分，包括榜单更新、文件更新和最新参评日期。指标说明和对外链接维护在[评测目录](../blog/data/model_tasks.yaml)中。

### Arena 成绩与成本的核验

Arena 展开列表只采纳公开结构化名单中名称、名次、模型链接一致的记录，并核对首屏分数和成本。Agent Arena 指数按 1,000 × (1 + 平均信号得分) 换算后核对首屏。来源脚本仅按 JSON 读取，构建不会执行外部代码。[价格采集](../scripts/model_prices.py)按厂商校验，[模型目录采集](../scripts/model_catalog.py)按来源校验。CI 将三份结果与当批文章、趋势和图谱一并持久化。普通代码发布不改快照。

若原榜页面未能通过核验，[采集脚本](../scripts/arena_export.py)会在同一轮刷新中对照 [Arena 官方数据集](https://huggingface.co/datasets/lmarena-ai/leaderboard-dataset)。只查询有缺口且指标一致的任务，最多并发 3 项，共用 40 秒预算。每页都要来自同一版本、同一分类、同一发布日期，名次连续且总数完整。Agent Arena 的数据集与网页指标不同，仍只采纳网页。

- **分数逐项吻合**时，页面列出「分数来源」，保留原榜的日期、型号链接和成本核验日。视频榜在 12 月 21 日截止，数据集在 22 日发布。两份名单完全一致，只算一次观测。
- **新一期成绩有变**时，须晚于已核验的版本，且能对上至少一半旧名单。仅展示数据集明确给出的型号、顺序与分数。隐藏成本筛选，不把旧价格或旧链接套给新型号。重名又没有型号标识时，跳过对应的升降判断。
- **来源滞后、同日冲突或分页不全**时，保留上次通过核验的结果。在 `validate` 日志中看 `Arena export` 的逐项结果。2026 年 12 月 30 日对照[固定版本](https://huggingface.co/datasets/lmarena-ai/leaderboard-dataset/tree/06b2517e9ca5d40fc07e5f32dff4d9dd450e6c61)，对话、中文、视觉、网页开发及三项视频榜共 1,326 条成绩逐项吻合。文生图和图像编辑的导出较早，沿用 12 月 29 日原榜。

### 事件采集与 GitHub 应援

[官方动态](https://ai-stack.site/models/?board=events)独立于评测和文章。可用 `q` 搜索型号或发布方，`vendor` 限定发布方，`date` 只选公告当天，`type` 限定为 `release`、`access`、`update`、`price` 或 `change`。构建时生成按内容散列命名的 JSON，模型页和搜索页校验相同的 SHA-256 摘要。站内搜索仅在没有文章专属筛选且输入至少两个字符时展示官方公告。检索词留在本机。

[新公告解析器](../crawler/model_events/announcements.py)读取 SpaceXSI 的 Grok 新闻、Google Gemma 发布记录、OpenAI、Google DeepMind 和 Mistral 的官方 RSS，以及 Deepgram、ElevenLabs、LTX 和 Black Forest Labs 的开发日志。仅识别有明确发布信号、日期、型号和允许来源的记录。开发日志指向接入通知时单独标注。未来日期、未发布计划、普通教程和来源跳转不入库。Grok 每次从允许路径发现最多 3 篇未收录公告，手动回填最多 12 篇。各来源故障独立处理。

1. 计划刷新或勾选 `refresh_data` 后，CI 在无模型密钥的步骤执行 `python3 -m crawler.model_events --prepare "$RUNNER_TEMP/events.json"`。只暂存此前未见的证据，每批最多 64 条，近期优先。
2. [Qwen 复核](../crawler/model_events/review.py)和文章整理复用一次临时服务及原有 240 秒预算。模型只选择发布或开放、测试预览、证据不足。两次采集都会核对完整导语及公开的前 260 个字符，检查型号、版本、发布动作和时间。下月开放、仅登记候补等预告即使写在导语末尾，也会暂缓收录。型号不符或预告明确时，跳过模型请求。禁用写作、超时或结论冲突时暂缓新增，保留旧记录。已有结构化日志仍能独立刷新。
3. 刷新产物只交接通过项的证据摘要。无密钥校验任务用 `--refresh --reviewed` 重新抓取白名单来源，重新解析后对比整条记录和 URL。证据发生变化时等待下次复核。普通构建、PR 和离线检查都不会刷新这些站点。

榜单成绩和产品公告有不同的来源与日期。[事件采集器](../crawler/model_events/)在定时或手动刷新数据时读取厂商更新日志、产品帮助页、仓库发布记录和停服表。每个来源有独立解析规则。新公告必须能确定日期、型号或产品、范围和原文依据。单一来源无法读取时保留已核验的历史。普通构建只校验仓库快照。

```bash
# 试读一家厂商的公告，不写文件
python3 -m crawler.model_events --refresh --source bigmodel --dry-run
# 刷新常规来源，核对新增证据
python3 -m crawler.model_events --refresh
git diff -- data/model-events/feed.json
python3 -m crawler.model_events --check
```

人工复核历史时可给刷新命令加 `--backfill`。常规刷新只读近期列表和少量新文章。构建时合并[人工核验的公告](../data/model-events/2026.json)与[采集记录](../data/model-events/feed.json)，按任务和型号匹配。本站文章单独保存在「报道」章节，手动选择后才展示。榜上未出现的型号、晚于最后一期的公告，以及不适用的产品线不会硬塞进时间轴。同一事件有人工校对版本时优先采用。反超、卫冕和年内纪录只由原榜成绩计算。

[语音合成事件](../crawler/model_events/speech.py)只进入中文、英文语音合成榜。IndexTTS 读发布说明中的日期和功能，避免把事后补打的标签当成首次发布。OmniVoice 读取正式版本的公开变更记录，忽略草稿和预发布版。多条更新对应同一期成绩时，后续轮次会换一条演示。验收可以单独运行 `python3 -m crawler.model_events --refresh --source indextts --source omnivoice --dry-run`。

事件链接把榜单、年份和筛选条件与 `event=日期.类别.型号` 一起保存。页面只从当前回放列表读取原文、日期和角色，忽略找不到的记录。已有的产品动态短链接仍可用。自动播放逐帧绘制时不改地址。

[应援登记表](../blog/data/model_cheers.json)指向 [GitHub #684](https://github.com/g5n-dev/ai-stack/issues/684)。构建前可运行 `python3 scripts/model_cheers.py`，将公开的 ❤️ 数量写入忽略提交的 `blog/data/model_cheer_counts.json`。脚本只读取数量和登记信息。读数暂不可用时，页面仍提供前往 GitHub 的链接。直接浏览榜单不会向 GitHub 发送请求。

已有的[监控任务](../.github/workflows/monitoring.yml)在主分支检查新系列。只接受[候选规则](../scripts/find_cheer_series.mjs)通过且尚无登记的系列，每次最多增加 3 个固定条目。站点没有留言入口。GitHub 本身的回复区仍遵循仓库权限，回复内容不会导入站点。发现误匹配时，先核对[系列映射](../blog/static/js/model-family.js)和已有登记。

### 模型收录申请

1. 申请人通过[提交模型](https://github.com/g5n-dev/ai-stack/issues/new?template=model.yml)开一条公开 Issue，保留标题前缀 `[模型收录]`，填写准确的 `组织/型号` 和发布方证明。一次提交一个版本。尚未提供公开 Hugging Face 仓库的型号，可用[功能建议](https://github.com/g5n-dev/ai-stack/issues/new?template=feature.yml)提出官方接口适配需求。
2. 每小时第 17 分钟的计划刷新或勾选 `refresh_data` 的手动发布会运行 `python3 -m scripts.model_catalog --refresh`。[收录程序](../scripts/model_submissions.py)匿名读取公开申请，对尚未进入发布方目录的型号访问固定的 Hugging Face 元数据接口，检查发布方、仓库标识、公开状态与版本。模型 ID 可以带官方模型卡前缀。其他表单链接仅供人工核对。普通推送、PR 和本地 `--check` 均不触发申请采集。
3. 仓库所有者对照官网、模型卡和申请人提供的证明，确认该组织实际发布了该型号。通过时，把 Actions 摘要里对应的 `/approve-model 组织/型号@仓库标识` 复制到该申请下，单独发一条评论。审批同时绑定 Issue、模型 ID 和 Hugging Face 仓库标识。同名仓库重建或更改型号需要重新确认。申请人填写的分数、价格、网页和评论正文不会进入站点。
4. 下次刷新再次校验，已核实的记录通过原有产物校验和发布流程进入[模型库](https://ai-stack.site/models/?board=catalog)。可追溯至申请、固定版本和采集日期。仓库创建日期不能代替模型发布日期。已在常规发布方目录里的 ID 只展示一次。收录与进入能力榜是两件事，只有官方评测方列出的成绩才能参评。
5. 申请人可关闭申请，所有者可单独评论 `/revoke-model` 撤销授权。下一次成功核验后停止跟踪该申请。原有公开目录的独立收录不受影响。来源暂时失败时标记沿用上次结果，新申请等下次重试。来源确认转私有、被禁用或迁移时撤下相应记录。

每轮最多读取 3 页、每页 100 项，最多处理 80 份申请，每份至多 100 条评论。超限、分页不完整或无法确认归属时不新增，检查 Actions 警告。采集器不会创建 Issue、外发评论、下载模型权重或执行申请人提供的代码。

### 评测与模型库快照

[模型库快照](../blog/static/data/model-catalog.json)中的发布方仓库和平台路由自动刷新。[模型卡参数](../blog/data/model_sizes.json)单独维护。补充型号时，请给出完整仓库名、固定版本和核验日期，分别核实总量、激活或组件的范围。模型卡更新后，重新跑以下检查，再按[完整静态构建](#完整静态构建)预览。

```bash
python3 -m pytest -q tests/test_model_benchmarks.py tests/test_model_prices.py tests/test_model_catalog.py tests/test_model_events.py tests/test_model_cheers.py
node --test tests/js/test_model_board.mjs tests/js/model-insights.mjs
```

### 榜单历史与静态构建

[界面验收和性能对照](../design-qa.md#模型榜单首屏复测)包含手机端的首屏、排序、换角色和离屏绘制测试。

构建 `/models/` 时，Hugo 按原有顺序把六份本地样式写进页面。可以先绘制标题与导航，再解析较大的成绩表。构建前需要执行 `npm run build:css`。名次、角色和外部文本均不进入样式。年榜资源仍按需加载，其他页面复用带版本号的公共样式。

2026 年 12 月 30 日的版本中，19 项任务有 15 项可比较最近两期，其中 10 项还可比较上周。其余任务继续显示本期分数。对话偏好和网页开发的年度曲线分别有 99 期、113 期。有些任务只有两次观测，横轴只覆盖这两次发布。

- [历史来源清单](./benchmarks/model-history-20261230.json)记录数据集版本、分类、原榜日期和文件校验值。[年度底表](../data/model-history/2026)包含 9 项 Arena 任务和 MMMU-Pro 共 537 期，合计 95,754 条名次记录。构建时按发布日期合并原榜和站内快照。同日优先使用站内已核验的榜单。
- [刷新脚本](../scripts/model_benchmarks.py)将上期记在 `previous`，当年和上年的周末记录收进 `past_weeks`。跨年周另保留 12 月的最后一次发布。评测版本不兼容或数据集数量变化时，重新积累可比记录。刷新失败沿用已有快照。
- [构建脚本](../scripts/build_model_links.mjs)在 `npm run build:search` 中生成每项任务的年度数据和相关文章预览。首屏带有默认型号的预览，其他型号和展开后的文章按需读取。进入年度图才加载绘图程序和当前任务的记录。分片的 SHA-256 必须与页面索引一致，读取失败时本期成绩仍可查看。
- 常规构建、PR 校验和部署都直接使用仓库中的年度底表。仅在复核历史导入时需要 DuckDB。按来源清单下载固定版本的文件，把 Arena 文件存成对应目录名加 `.parquet`，MMMU-Pro 文件存成提交号加 `.json`。

```bash
# 可选，在临时目录核对历史底表，不写入本站成绩快照
python3 -m venv /tmp/ai-stack-history
/tmp/ai-stack-history/bin/python -m pip install duckdb==1.4.3
/tmp/ai-stack-history/bin/python -m scripts.import_model_history /path/to/archives --output /tmp/ai-stack-history/2026
diff -qr data/model-history/2026 /tmp/ai-stack-history/2026
```

## 趋势洞察

每轮成功采集都会推进看板、关键词曲线和图谱的时间窗口。页面分别标出「最近采集」和最新事件。前者回答上次何时检查，后者回答最近收录的事件发生在什么时候。没有新事件也可能有旧事件移出窗口。只重新构建相同数据时，窗口保持不变。

### 读懂一条曲线

1. 在[关键词对比](https://ai-stack.site/trends/?window=30d&word=AI%20Agent&word=强化学习)中选 24 小时、7 天或 30 天。曲线把上一等长周期和本期放在同一时间轴上。24 小时窗口按小时分段，其他窗口按连续 24 小时分段，时间用北京时间显示。
2. 最多比较四个词。已收录的技术主题和标题专名沿用词榜的事件集合，自定义词按标题匹配。悬停词名或按 Tab 聚焦可突出曲线。用鼠标、触屏或方向键读取各段数值，点按图表或按回车展开该段证据，点「返回整期」退出单段查看。
3. 「热度」先算每段命中事件占全部去重事件的比例，再以两期所有选词的最高占比为 100。增删对比词会改变刻度。斜纹表示没有收录，曲线只连接有数据的相邻点。「事件数」显示实际命中数量。
4. 圆环标出各词的峰值。若同一时段有多个词同时达到相同的峰值，圆环按词分色。读数时游标也按这个方式标记重合点。流光沿连线移动，速度与亮度都不参与计算。选页首「暂停动效」后仍可查看各段读数和原文。

[打开三词对比](https://ai-stack.site/trends/?window=30d&word=Opus%205.6&word=计算机视觉&word=Claude) · [查看静态示例](./assets/readme/trends-flow-still.webp)

例如，某天 10 个事件中有 2 个提到一个词，次日 50 个中有 5 个提到它。数量从 2 增至 5，占比从 20% 降至 10%。如果这两天的 20% 是所有选词的最高值，对应热度就是 100 和 50。样本很少时，先看事件数和原文。

### 判断新趋势

本站按 `event_id` 统计，仅合并规则允许的 `same_event` 记录。`unique_events` 表示独立事件数，额外观察记在 `redundant_observations`。数据只反映本站收录，无法推算搜索引擎查询量。

词榜先把机构和品牌移到「品牌」，再选出「热门」的前 20 个词。「新出现」「快速上升」「线索」同样只列非品牌候选。图谱词榜的「全部」仍能对照完整名单。趋势列表默认先列技术主题，再列机构和品牌，编号保留原始综合热度排名。关联词和对比建议也优先展示具体技术。分组排序不改变事件数、评分和显式搜索的匹配范围。

| 标记 | 如何理解 |
| --- | --- |
| 档案首见 | 上期零命中，本期可比渠道至少 3 条，已有档案更早阶段也未发现该词。 |
| 再现 | 同样满足上期零命中和本期门槛，更早的档案中曾出现。 |
| 快速上升 | 比较两期共同渠道中的事件占比。每期至少 12 个事件，覆盖至少一半日段。渠道两期各至少 3 个事件，以较小样本数加权，权重合计至少 12。增幅同时超过 1 个百分点和 1.96 倍合并标准误才标记上升。 |
| 线索或样本不足 | 一两条新记录可先观察。覆盖或可比证据不足时不判定涨跌，主题列表也可能为空。 |

标题提取会保留 `MO-GEPA`、`RUA-R1` 等完整项目名。经过核对的型号写法使用同一主题，例如 `GPT6.3Astra` 与 `GPT-6.3 Astra`。`GPT-6.30` 和 `GPT-6.3.1` 不归到该版本。同一去重事件中的多次提及只算一次。线索优先展示本期首见词，依次按事件数、来源数、首见时间从近到远排列。

### 操作矩阵与动效

[趋势矩阵](https://ai-stack.site/trends/?view=matrix#trend-stage-title)默认优先呈现技术主题，保留完整热度榜的编号。可搜索、对比或在列表中打开具体机构。图中内圈与辉光表示综合热度，圈径反映证据量，金色外环标记中心主题。虚线连接本期有共同事件的主题，流光方向没有因果含义。左右键切换主题，回车展开证据和图谱入口。手机默认使用列表，可主动切到矩阵。分享地址保留选词、窗口和筛选条件，数据随新版本更新。

首页与趋势页的太阳沿弧线变速飞行，四颗行星一边自转一边绕日公转。每圈改变视角，约每两到三圈掠过一次镜头。越过右边界后会从左侧延续轨迹。其余页面的粒子波也可响应鼠标和触屏。数据和动效各占一层画布。多束粒子沿光环和连线移动，粒子的方向和亮度没有额外的统计含义。指针可以拨开星尘，节点和文字的点击位置始终与数据层一致。离开可视区域后停止逐帧更新。全站动效只在导航栏切换，横幅和矩阵不再放置重复开关。首次访问时遵循系统的「减少动态效果」。暂停后仍可查看曲线、打开主题和筛选文章。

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

[技术关联](https://ai-stack.site/scenarios/)按时间窗口展示同一件事里一起出现的领域、方法、场景、架构和工具。左侧选中心，中间选邻居，右侧核对两者共有的文章。

![技术关联与可追溯的共同事件](./assets/readme/graph-matrix.webp)

### 顺着证据读

1. 选 24 小时、7 天或 30 天。每个窗口都与上一等长周期对照。短窗口样本不足时切换到更长时间，不用全期数据补齐。
2. 打开 [AI Agent 与机器人操作](https://ai-stack.site/scenarios/?window=30d&topic=tag%3AAI%20Agent&peer=tag%3A机器人操作)。在本次快照中，机器人操作的 5 条事件都提到了 AI Agent。外圈「同现 5 · 共 5 条」以机器人操作为分母，详情的 8% 来自 5 ÷ 61，以中心主题为分母。
3. 点连线，或在「共同事件」中换成「强化学习」。对照本期、上期的交集和只有标题的条数。证据先求完整交集，再按时间从新到旧每页展示 5 条。共现不等于采用、依赖或因果，判断做法要回到原文。
4. 点节点切换中心。键盘左右方向键选择节点，`Enter` 或空格切换中心，`Shift + Enter` 查看该边。手机点「榜单」选择中心。分享地址会保留 `window`、`topic` 和 `peer`，浏览器返回可恢复选择。

「导读」显示文章页的编辑开场。没有逐篇导读时，新文章可显示「阅读提示」或从已发布解读中取一句完整的「要点解读」。标题线索只接受标为「待核实」的问题。同一组事件里重复的提示只显示一次。所有条目都保留原题和出处，历史文件换版后，未能核对的中文开场会自动隐藏。

### 榜单与结构

| 视图 | 统计范围和用途 |
| --- | --- |
| 综合 | 当前窗口内，优先展示连接了更多不同技术概念的主题，再看关联总数和事件数。邻居优先展示多次出现的关系、方法与场景以及有摘要或正文可核对的材料。 |
| 新出现、上升 | 与关键词榜共用判定口径和榜单编号。词榜里有些专名只来自标题，可能还没有图节点。 |
| [品牌](https://ai-stack.site/scenarios/?scope=brands) | 机构与品牌按独立顺序显示，连向与它们同现的技术。来源渠道保留在证据和出处中。 |
| [技术分层](https://ai-stack.site/scenarios/?mode=overview) | 全期技术结构，可开关语言、框架、模型、应用、场景等图层。 |
| [标签社区](https://ai-stack.site/scenarios/?mode=community) | 根据文章中标签的共现关系聚合。一个社区的文章数按文章身份去重。 |
| [节点邻域](https://ai-stack.site/scenarios/?mode=focus&node=tag%3A强化学习&window=30d) | 以节点为中心探索全期关联，右栏另列所选窗口内的主题证据，最多 6 条。 |

打开技术关联时，页面先读趋势索引、时间窗口和事件历史。切到分层、社区或邻域后才加载结构图引擎与相关分片。没有 JavaScript 时仍能阅读构建时生成的主题清单并前往检索。

```bash
python3 scripts/verify_graph.py --assets-only --public-dir blog/static
node --test tests/js/graph-runtime.test.js tests/js/test_graph_workbench.mjs \
  tests/js/test_graph_intelligence.mjs tests/js/test_graph_relations.mjs tests/js/test_trends.mjs
```

完成[静态构建](#完整静态构建)后验证实际页面。

```bash
python3 scripts/verify_graph.py --public-dir blog/public
AI_STACK_PUBLIC_DIR="$PWD/blog/public" python3 -m pytest tests/e2e/test_static_site.py -k test_graph_
```

## 终端命令

首页、情报归档、时间归档、文章详情、场景详情和关于页共用 `CMD://` 输入框。支持中文输入法、原生光标、选择文本和横向滚动。输入法正在选字时，回车只确认候选字。

| 输入 | 结果 |
| --- | --- |
| `趋势 AI Agent，强化学习` 或 `trends RAG,MCP` | 打开同一时间轴，最多四个词。中英文逗号都可以，词内保留空格。 |
| `scenarios RAG` 或 `图谱 搜索 RAG` | 打开图谱并筛选对应主题或候选词。 |
| `search RAG` 或 `搜索 RAG` | 在全站 Pagefind 索引里查找相关文章。 |
| `filter RAG` 或 `筛选 RAG` | 在归档当前页进一步筛选，单独输入 `filter` 清除本页关键词。原有 `/posts/?q=RAG` 链接仍有效。 |
| `ls 5`、`open 2` | 查看本页前五条可见记录，或打开第 2 条。 |
| `help`、`clear` | 查看帮助或清空输出。 |

↑ 或 ↓ 选择建议，`Tab` 或行尾的 → 补全。选中建议后回车先填入命令，再按回车执行。`Esc` 收起建议或输出。收起建议后用 ↑ 或 ↓ 浏览历史，可以回到尚未发送的草稿。

## 搜索与标签

Pagefind 在 Hugo 构建后生成浏览器端索引和结果目录。首次使用请执行[完整静态构建](#完整静态构建)，之后从仓库根目录更新索引。

```bash
python3 scripts/render_posts.py hugo --minify --cleanDestinationDir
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
python3 -m pytest -q --ignore=tests/e2e
```

### 完整静态构建

在仓库根目录，用已安装 `requirements.txt` 的 Python 环境、Node.js 22 和 Hugo Extended 0.153.4 运行以下命令。完成后通过 [localhost:8080](http://localhost:8080/) 验证搜索、词条和图表。

```bash
npm ci --ignore-scripts
npm run build:css
python3 scripts/render_posts.py hugo --minify --cleanDestinationDir
npm run build:search
python3 -m http.server 8080 --bind 127.0.0.1 --directory blog/public
```

要复现 CI 的浏览器检查，在已完成上述构建的仓库根目录另开终端运行。

```bash
python3 -m pip install pytest==9.0.3
python3 -m playwright install chromium
node --test tests/js/*.mjs tests/js/graph-runtime.test.js
AI_STACK_PUBLIC_DIR="$PWD/blog/public" python3 -m pytest -q tests/e2e/test_static_site.py
python3 scripts/verify_graph.py --public-dir blog/public
```

### 更新页面截图

完成静态构建后，安装 Playwright Chromium、中文字体和支持 `libwebp_anim` 的 FFmpeg。在仓库根目录运行[截图脚本](../scripts/capture_docs.py)，直接录制本地构建的页面。模型榜保留动图与减少动态效果的静帧。

```bash
python3 scripts/capture_docs.py --only readme/home readme/search-matrix \
  readme/model-ranks readme/model-ranks-still readme/model-lookup \
  readme/model-sizes readme/model-prices readme/model-budget \
  readme/model-year readme/model-year-still readme/model-relay readme/model-hill \
  design-qa/model-cast design-qa/model-year-phone
python3 -m pytest -q tests/test_v1_release_contract.py
```

核对图片中的日期、过滤条件和数值，再更新[项目首页](../README.md)对应的例子。早期图谱和文章示例保留了各自的快照日期。其余图示见[界面验收记录](../design-qa.md#更新截图与动图)。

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
2. 合并后打开 [Build and Deploy](https://github.com/g5n-dev/ai-stack/actions/workflows/deploy.yml)，确认 `deploy` 和 `production-verify` 都成功。主分支推送沿用已提交内容。定时任务和启用 `refresh_data` 的手动任务执行完整采集。
3. 比对[生产标记](https://ai-stack.site/ai_stack_release_v1.json)的 `exact_sha`、`release_id` 与构建记录。若持久化阶段产生数据提交，使用构建实际检出的 SHA。再实测四词对比、矩阵、词条和搜索。站点地图见 [sitemap.xml](https://ai-stack.site/sitemap.xml)。
4. 对照该提交新增的文章、线上正文和 [RSS](https://ai-stack.site/index.xml) 的标题、链接、日期及摘要。按质量清单判断应进入搜索的文章。检查[趋势索引](https://ai-stack.site/data/stack-trends/index.json)和[图谱索引](https://ai-stack.site/data/tag-graph/index.json)是否与构建产物同版。并非每条元数据都能匹配一个图谱主题。
5. `notify` 在生产验证后按配置通知 Google Search Console、百度和 IndexNow。未配置时跳过。每个平台的提交条件、数量限制和所需配置见[部署说明](../DEPLOYMENT.md#3-github-actions-secrets-与-variables)。

如果 `Protected PR Gate` 显示 `startup_failure` 且没有创建任何作业，先查看运行页的 Annotations。当前仓库只允许 `g5n-dev` 触发 `.github/workflows/pr-gate.yml` 的 `pull_request_target` 事件。若是公开仓库的事件限制，请按[部署指南中的 PR 检查配置](../DEPLOYMENT.md#pr-检查配置)核对触发者和路径。

## 故障排查

### Hugo 能启动，但样式或 JS 旧

- 确认本地改动位于 Hugo 实际读取的 `blog/static`、主题 assets 或 layouts。
- 运行 `npm run build:css`。
- 删除旧的 `blog/public` 后使用 `--cleanDestinationDir` 重建。
- 线上问题要确认 PR 已合并且 Pages deployment 对应最新提交。

### 榜单日期没变或找不到报价

- 先看任务是否启用了 `refresh_data`。在 `validate` 作业中检查同步步骤，区分核验成功但原榜未更新和本次沿用历史快照。
- 对照任务、地区、具体型号、输入档位与时间。如果只看到仓库记录，模型可能没有对应的公开 API 报价。参数空缺也不代表模型规模为零。
- 若模型库正常但榜单看不到相关文章，先查看是否有对应版本的收录。再确认使用了完整静态构建，且 `pagefind/catalog.json` 存在并与该次构建的文章匹配。

### 图谱停在加载状态

- 技术关联先检查 `/data/stack-trends/index.json`，确认所选窗口和 `history` 的路径、长度、SHA-256 和截止时间一致。核对失败时，页面会移除旧证据。先排查部署是否混用了两版文件，再点重试。
- 分层、社区、邻域再检查 `/data/tag-graph/index.json`、Worker 脚本与固定版本的 Cytoscape。运行 `python3 scripts/verify_graph.py --public-dir blog/public` 检查生成物。
- 显示样本不足且索引完整时，切换到 7 天或 30 天。空窗口保留真实数据。

### 趋势筛选不生效

- 查看 URL 查询参数是否为支持的窗口、信号、来源和场景。
- 运行 `tests/js/test_trends.mjs` 验证过滤与 URL 同步。
- 重建趋势资产，避免模板和旧 schema 分片混用。

### 文章内容不完整

- 检查 front matter 中的 `content_mode`、来源快照与截断说明。
- 运行 `python3 scripts/build_reading_guides.py --check`，核对来源摘要值、题名和公开段落。节选被截断或只有标题时可能没有可选句子。
- 不用模型推测填补缺失原文；优先恢复来源或转为透明归档。

### 定时任务成功但没有新增文章

规范 URL 去重与跨 URL 事件谱系可能使本轮没有新候选。查看 Actions Summary 的来源候选、重复、抓取错误和质量闸门统计。

## 安全与成本

- 静态 UI 和线上浏览不需要模型密钥。
- 完整刷新会产生模型/API 可变成本；GitHub-hosted Actions 与 Pages 的实际额度以账户和官方规则为准。
- `.env`、cookie、token、私有 endpoint 和完整请求头不得提交。
- 动态外部内容必须经过字段、长度、URL 和 DOM 输出验证。
- 生产生成失败时保持失败关闭，不用强制推送覆盖并发改动。

贡献流程见 [../CONTRIBUTING.md](../CONTRIBUTING.md)。

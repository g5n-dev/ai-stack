<div align="center">

<h1>AI Stack · AI 史塔克</h1>

<p><strong>查模型、比评测，从技术热词读到原文。</strong></p>
<p>AI Stack 把公开榜单、厂商报价、论文、开源项目和社区讨论放在一个可检索的静态站点里。点开指标可以查方法，点开文章可以核对来源。</p>

<a href="https://github.com/g5n-dev/ai-stack/actions/workflows/deploy.yml"><img alt="构建与部署" src="https://img.shields.io/github/actions/workflow/status/g5n-dev/ai-stack/deploy.yml?branch=main&amp;label=Deploy&amp;style=flat-square" /></a>
<a href="https://github.com/g5n-dev/ai-stack/actions/workflows/monitoring.yml"><img alt="新鲜度监控" src="https://img.shields.io/github/actions/workflow/status/g5n-dev/ai-stack/monitoring.yml?branch=main&amp;label=Freshness&amp;style=flat-square" /></a>
<img alt="Hugo Extended 0.153.4" src="https://img.shields.io/badge/Hugo_Extended-0.153.4-00A89B?style=flat-square" />

<p><a href="https://ai-stack.site/"><strong>首页</strong></a> · <a href="https://ai-stack.site/models/"><strong>模型榜单</strong></a> · <a href="https://ai-stack.site/models/?board=catalog"><strong>模型库</strong></a> · <a href="https://ai-stack.site/models/?board=prices"><strong>API 价格</strong></a> · <a href="https://ai-stack.site/search/"><strong>站内搜索</strong></a> · <a href="https://ai-stack.site/trends/"><strong>趋势</strong></a> · <a href="https://ai-stack.site/scenarios/"><strong>图谱</strong></a> · <a href="https://ai-stack.site/index.xml"><strong>RSS</strong></a></p>

<p><a href="#-60-秒开始">本地启动</a> · <a href="./docs/README.md">使用文档</a> · <a href="#数据怎样来到页面">数据更新</a> · <a href="./DEPLOYMENT.md">部署与核验</a> · <a href="./CONTRIBUTING.md">贡献指南</a></p>
</div>

## 选模型，先选要完成的任务

要把中文会议录音转成文字，先看[中文识别的字错率](https://ai-stack.site/models/?board=asr-zh)。想知道哪种声音读得更清楚，换到[中文合成](https://ai-stack.site/models/?board=tts-zh)。两项都看错误率，测试方向刚好相反。

<a href="https://ai-stack.site/models/">
  <picture>
    <source media="(prefers-reduced-motion: reduce)" srcset="./docs/assets/readme/model-ranks-still.webp" />
    <img src="./docs/assets/readme/model-ranks.webp" width="100%" alt="对话偏好周榜。Gemini 4 Hydrogen 升四位，Mistral 5 Flash 降七位，Muse Glimmer 新上榜，卫冕冠军举起双臂。" />
  </picture>
</a>

<p align="center"><sub>图中榜单和模型库取自 2027 年 1 月 1 日的仓库快照。各项评测单独标出原榜日期，沿用旧数据时另列核验日期。<a href="./docs/assets/readme/model-ranks-still.webp">查看静帧</a></sub></p>

[模型榜单](https://ai-stack.site/models/)默认展示公开评测。**38 个任务独立排名**。点前三名或列表中的型号，查看分数方向、原榜、评测方法和站内文章。仅有同系列资料时，页面会标明它与所选型号的关系。

进入年榜才加载竞速动画、角色图集和历史成绩。[手机端实测](./design-qa.md#模型榜单首屏复测)记录了 19 项评测时的首屏表现和测试方法。

### 怎么比较两个模型的语言能力？

打开 [Qwen3.8-27B 和 DeepSeek-V3.2 的九语种雷达](https://ai-stack.site/models/?board=arena-zh&q=Qwen&license=open&model=Qwen3.8-27B&radar=languages&peer=DeepSeek-V3.2#rank-access)。选「语言」，点图上的中文、英语或日语，查看两款模型的原始对战分。切到「综合能力」能看指令、编程与长问题，切到「专业领域」能看各行业表现。可另选一个同榜型号，复制地址分享对照结果。

[![评测与开放程度矩阵选中中文对话和开源许可，右侧对照 Qwen 与 DeepSeek 的九语种成绩](./docs/assets/readme/model-radar.webp)](https://ai-stack.site/models/?board=arena-zh&q=Qwen&license=open&model=Qwen3.8-27B&radar=languages&peer=DeepSeek-V3.2#rank-access)

**越靠外，表示在这项指标上越靠前。** 每一轴取同榜有成绩的记录计算百分位。错误率、成本等指标按越低越好处理。缺测留空，点「原始分项」可核对数值、方向和样本量。[查看算法、来源和许可口径](./docs/README.md#能力雷达与开放程度)

### 谁在往上冲，谁守住了第一？

打开[对话偏好周榜](https://ai-stack.site/models/?board=arena&period=week#rank-movement)，点「回放」。12 月 24 日到 28 日，Gemini 4 Hydrogen 从第 16 名升到第 12 名，Mistral 5 Flash 从第 103 名落到第 110 名。新上榜的 Muse Glimmer 排在第 94 名。榜首仍是 GPT-6.3 Astra，两次举臂庆祝卫冕。

点一张卡片就能查同方向变化的完整名单。切到[网页开发周榜](https://ai-stack.site/models/?board=webdev&period=week#rank-movement)，再换成[最近两期](https://ai-stack.site/models/?board=webdev&period=recent#rank-movement)，能看到 12 月 29 日的成绩分别和 23 日、28 日比较。换了起点，升降幅度也可能变。

[文生视频周榜](https://ai-stack.site/models/?board=video&period=week#rank-movement)里，Dreamina Seedance 2.6 (720p) 在 12 月 16 日的榜上还没有记录，12 月 21 日直接排到第 2 名。点「本期黑马」查看分项。黑马按完整名单判断，筛选不会触发。

<a href="https://ai-stack.site/models/?board=video&amp;period=week#rank-movement">
  <picture>
    <source media="(prefers-reduced-motion: reduce)" srcset="./docs/assets/readme/model-breakout-still.webp" />
    <img src="./docs/assets/readme/model-breakout.webp" width="100%" alt="文生视频周榜，一匹发光的小马跃过轨迹，提示 Dreamina Seedance 2.6 新上榜即居第二。" />
  </picture>
</a>

### 谁接过了这一棒？

[打开 2026 年 Arena 对话偏好榜](https://ai-stack.site/models/?board=arena&period=year&year=2026#rank-movement)。2 月 17 日，GPT 以 1502 分超过 Gemini 的 1500 分，升到第三。两天后，Gemini 一分没涨，却拿回了第三。点一下角色，看看 GPT 这两天掉了多少分。

年榜会按时间播完 99 期。角色们一起从左下向右上冲，遇到反超、接力和新功能发布，主角才会放大。到了最新一期，队形定住，鲸鱼娘划水、千问展扇，星云继续流动。下一轮会挑出不同的事件。

<a href="https://ai-stack.site/models/?board=arena&amp;period=year&amp;year=2026#rank-movement">
  <picture>
    <source media="(prefers-reduced-motion: reduce)" srcset="./docs/assets/readme/model-year-still.webp" />
    <img src="./docs/assets/readme/model-year.webp" width="100%" alt="2026 年 Arena 年榜。同一片星云中，模型角色交替领跑、反超和接棒，右边显示日期、型号与成绩。" />
  </picture>
</a>

[追踪 GLM](https://ai-stack.site/models/?board=arena&period=year&year=2026&watch=GLM#rank-movement)。2 月 10 日，GLM-5 以 1470 分排在第 8 名。4 月 7 日接棒的 GLM-5.1 拿到 1467 分，排第 14。到了 8 月 19 日，GLM-5.3 Max 拿到 1484 分，排第 15。**分数涨了，名次为什么反而退了一位？** 看看同一时期其他模型跑到了哪里。这里的日期都指该型号在这份年榜里首次出现的日子。

| [只看 GLM-5 各版本](https://ai-stack.site/models/?board=arena&period=year&year=2026&track=GLM-5#rank-movement) | [每个系列只看当期第一款](https://ai-stack.site/models/?board=arena&period=year&year=2026&chart=score&unique=1#rank-movement) |
| --- | --- |
| ![8 月 19 日 GLM-5.3 Max 从 GLM-5.2 接棒的记录](./docs/assets/readme/model-relay.webp) | ![沿时间向右上方延展的分数爬坡视图，同一条斜网格上分数相同](./docs/assets/readme/model-hill.webp) |

同一天，两个团队也可能在做相似的事。翻到 12 月 14 日，对照 [DeepSeek 的电脑操作](https://ai-stack.site/models/?board=arena&period=year&year=2026&watch=DeepSeek&chapter=feature&event=2026-12-14.guide#rank-movement)和 [ChatGPT Skydive](https://ai-stack.site/models/?board=arena&period=year&year=2026&watch=GPT&chapter=feature&event=2026-12-14.guide#rank-movement)。还可以看 [Kimi 智能体协作](https://ai-stack.site/models/?board=arena&period=year&year=2026&watch=Kimi&chapter=feature&event=2026-02-09.swarm#rank-movement)、[豆包视觉](https://ai-stack.site/models/?board=arena&period=year&year=2026&watch=Seed&chapter=feature&event=2026-06-23.vision#rank-movement)和[千问实时语音](https://ai-stack.site/models/?board=arena&period=year&year=2026&watch=Qwen&chapter=feature&event=2026-09-21.voice#rank-movement)。点「关键事件」搜产品名或日期，可以核对原公告。卡片上的发布日和榜单的观测日分开显示。

**同日发布的两款型号，怎么把其中一款发给朋友？** 试试 9 月 22 日的 [MiMo V2.6 Flash](https://ai-stack.site/models/?board=arena&period=year&year=2026&watch=MiMo&chapter=arrival&event=2026-09-22.launch.mimo-v2.6-flash#rank-movement) 和 [MiMo V2.6 Pro](https://ai-stack.site/models/?board=arena&period=year&year=2026&watch=MiMo&chapter=arrival&event=2026-09-22.launch.mimo-v2.6-pro#rank-movement)。两条公告都在 9 月 25 日的榜单上回放。点「关键事件」选中一条，再复制地址栏链接，对方打开就能看到你选的那款。

**让同一句旁白赶上镜头。** 看 [IndexTTS 调节语速](https://ai-stack.site/models/?board=tts-zh&period=year&year=2026&watch=IndexTTS&chapter=feature&event=2026-08-10.tempo#rank-movement)时的节拍器，再看 [OmniVoice 收住尾音](https://ai-stack.site/models/?board=tts-zh&period=year&year=2026&watch=OmniVoice&chapter=feature&event=2026-07-06.fade#rank-movement)时的声波。想看数字怎么念，可以点开[金额读法演示](https://ai-stack.site/models/?board=tts-zh&period=year&year=2026&watch=OmniVoice&chapter=feature&event=2026-07-16.pronounce#rank-movement)。三条都可以在中文语音合成榜重演。

点「选角色」找到[鲸鱼娘](https://ai-stack.site/models/?board=arena&period=year&year=2026&watch=DeepSeek#rank-movement)。**打 call** 会触发她和附近角色的动作，按型号记在本机。想留下公开支持，可在 [GitHub 的系列条目](https://github.com/g5n-dev/ai-stack/issues/684)点 ❤️，每个账号在每个系列只计一次，可撤回，无需留言。

[角色图鉴与事件来源](./docs/model-avatars.md) · [静帧](./docs/assets/readme/model-year-still.webp) · [名次曲线](https://ai-stack.site/models/?board=arena&period=year&year=2026&chart=rank#rank-movement) · [历史记录来源](./docs/benchmarks/model-history-20261230.json) · [界面与性能实测](./design-qa.md#模型榜单)

### 模型刚发布，还没上榜，从哪里查？

打开[官方动态](https://ai-stack.site/models/?board=events)，或直接在[站内搜索](https://ai-stack.site/search/?q=grok-5-beta)输入型号。即使还没有相关文章或独立评测，也能看到原公告、发布日期和开放范围。可按发布方、日期、事件类型筛选，复制地址就能分享筛选结果。

例如，[Grok 5 Beta](https://ai-stack.site/models/?board=events&q=Grok+5+Beta&date=2026-12-31) 的[原公告](https://spacexsi.com/news/grok-5)标注 2026 年 12 月 31 日发布。[开发文档](https://docs.grok.com/developers/models/grok-5-beta)列出的 API 型号为 `grok-5-beta`，上下文为 576,000 tokens，测试期仅向部分企业团队开放。点击「估算费用」可核对[两档价格](https://ai-stack.site/models/?board=prices&kind=text&q=grok-5-beta)与[官方价目表](https://docs.grok.com/developers/models)。

[![Grok 5 Beta 官方公告、API 型号、访问条件与输入、缓存、输出两档费用](./docs/assets/readme/model-notices.png)](https://ai-stack.site/models/?board=events&q=Grok+5+Beta&date=2026-12-31)

每次数据刷新时，CI 读取官方公告和日志。采集器先核对完整导语里的型号、版本和开放时间，遇到预告或候补登记就暂缓收录。新接入的发布公告由本批写作共用的 Qwen3.5-0.8B 复核，随后重新抓取、比对证据。页面保留原文片段。官方自报成绩不会进入独立评测排名。发布速度取决于官网更新、任务排队和 CI 完成时间。[采集范围与复核方法](./docs/README.md#事件采集与-github-应援)

### 哪项评测适合手上的任务？

| 方向 | 打开对应评测 | 看什么 |
| --- | --- | --- |
| 语言与推理 | [对话](https://ai-stack.site/models/?board=arena) · [中文](https://ai-stack.site/models/?board=arena-zh) · [HELM Lite](https://ai-stack.site/models/?board=helm) · [ARC-AGI-2](https://ai-stack.site/models/?board=arc2) · [奖励模型](https://ai-stack.site/models/?board=reward) · [生成式评审](https://ai-stack.site/models/?board=judge) | Arena 反映用户偏好，HELM 看多任务平均胜率，ARC 看抽象推理得分。RewardBench 2 区分打分与生成评语两种评审方式。 |
| 语音 | Open ASR [中文](https://ai-stack.site/models/?board=asr-zh) / [英文](https://ai-stack.site/models/?board=asr-en) / [长音频](https://ai-stack.site/models/?board=asr-long) · Open TTS [中文](https://ai-stack.site/models/?board=tts-zh) / [英文](https://ai-stack.site/models/?board=tts-en) | 字错率、词错率和合成转写错误率越低越好。音色与自然度需要另行试听。 |
| 多模态 | [MMMU-Pro](https://ai-stack.site/models/?board=mmmu) · [MMMU 六科](https://ai-stack.site/models/?board=mmmu-test) · [看图问答](https://ai-stack.site/models/?board=vision) · [文生图](https://ai-stack.site/models/?board=image) · [图片编辑](https://ai-stack.site/models/?board=image-edit) | 图文推理看综合准确率，其余三项看用户对两份结果的偏好。 |
| 视频 | [文生视频](https://ai-stack.site/models/?board=video) · [图生视频](https://ai-stack.site/models/?board=i2v) · [视频编辑](https://ai-stack.site/models/?board=video-edit) | 按输入方式分榜。比较时还要看版本、分辨率和每条视频的成本。 |
| 视频质量 | [VBench](https://ai-stack.site/models/?board=vbench) · [VBench 2.0](https://ai-stack.site/models/?board=vbench2) · [首帧还原](https://ai-stack.site/models/?board=vbench-i2v) · [长视频](https://ai-stack.site/models/?board=vbench-long) | 在团队实测记录中查物理表现、主体一致性、画质和镜头运动等分项。 |
| 编程与智能体 | [SWE-bench Verified](https://ai-stack.site/models/?board=swe) · [网页开发](https://ai-stack.site/models/?board=webdev) · [Agent Arena](https://ai-stack.site/models/?board=agent) · [ARC-AGI-3](https://ai-stack.site/models/?board=arc3) | 依次看问题解决率、用户偏好、智能体综合指数和标准环境交互得分。 |
| 分类与识别 | [中文分类](https://ai-stack.site/models/?board=cmteb) · [英文情感](https://ai-stack.site/models/?board=bert) · [图像分类](https://ai-stack.site/models/?board=imagenet) · [目标检测](https://ai-stack.site/models/?board=detection) · [动作识别](https://ai-stack.site/models/?board=kinetics) · [语音指令](https://ai-stack.site/models/?board=hear) · [说话人识别](https://ai-stack.site/models/?board=superb) | 区分说了什么、谁在说话，也能查图片或视频里的对象与动作。 |
| Google 公开评测 | [Gemma 4](https://ai-stack.site/models/?board=gemma4) · [Gemma 3](https://ai-stack.site/models/?board=gemma3) · [SigLIP 2](https://ai-stack.site/models/?board=siglip) · [FACTS](https://ai-stack.site/models/?board=facts) | 查 Google 的模型卡、图文检索实验和 DeepMind 的事实准确性评测。厂商自测单列。 |

### 怎样查一个模型在不同任务的名次？

首页前三席显示 **Arena 对话偏好**。点「跨榜查型号」，输入 [opus5.6](https://ai-stack.site/models/?board=arena&q=opus5.6#rank-filter) 或 [Fable](https://ai-stack.site/models/?board=arena&q=fable#rank-filter)，就能同时查 38 项评测。当前榜没有匹配时，其他任务的结果仍然可见。点一条记录可以查原榜、该配置的分数和相关文章。

以 12 月 30 日的快照为例，[网页开发](https://ai-stack.site/models/?board=webdev&q=opus5.6#rank-filter)分别收录了 Opus 5.6 Max 和 High，[对话偏好](https://arena.ai/leaderboard/chat/text)收录了 Medium。[智能体任务](https://ai-stack.site/models/?board=agent&q=Fable#rank-filter)中，Fable 5.2 Max 位居第一。任务、推理配置和参评范围都会影响排名。

[![输入 opus5.6 后分任务查看不同配置的名次、分值、原榜与相关文章](./docs/assets/readme/model-lookup.webp)](https://ai-stack.site/models/?board=arena&q=opus5.6#rank-filter)

试试输入完整型号 [DeepSeek-V3](https://ai-stack.site/models/?board=arena&q=DeepSeek-V3#rank-filter)。即使带后缀的版本得分更高，页面也会优先选中原型号，并在其他任务的预览中为它保留位置。筛选尺寸或按成本排序时保留原名次，前三席也保持不变。

**分数和成本分别核验。** Arena 原榜暂时打不开时，若官方数据集通过核验，页面会标出「分数来源」。若新一期只有分数，页面会收起成本列和成本排序。[查看核验规则](./docs/README.md#arena-成绩与成本的核验)

另可在 [Artificial Analysis](https://artificialanalysis.ai/leaderboards/models) 查看智能指数。这项外部评测单独展示，未计入站内的 38 项。[查看官方来源和筛选条件](./docs/README.md#模型榜单)

<details>
<summary><strong>这份快照收录了多少数据？</strong></summary>

| 项目 | 2027-01-01 仓库快照 | 统计范围 |
| --- | ---: | --- |
| 评测成绩 | 2,686 | 38 项任务分开计数，同一模型可参加多项。 |
| 可画能力雷达 | 2,334 | 至少一组有三个可比较的实测分项。 |
| 另可对照表现与成本 | 52 | 两项成绩和一项 Arena 实测成本可比。其余 300 条保留已有读数。 |
| 厂商 API 费率 | 181 | 来自 8 家厂商。同一型号可能分地区、档位或时段计价。 |
| 官方动态 | 465 | 29 个发布方，按日期、事件类型与型号去重。 |
| 模型库 | 10,752 | 44 个发布方的 10,263 条 Hugging Face 仓库记录，另有 489 条 OpenRouter 路由。 |
| 有总参数规格 | 4,522 | 共 215 种规格，含型号标称值。 |
| 有激活参数规格 | 428 | 共 52 种规格，同一记录可同时有总量和激活量。 |

当前覆盖范围以各页的来源和核验日期为准。缺席某项评测或没有公开价格的型号，仍可在模型库中按版本查找。

</details>

### 35B 和 A3B 分别指什么

[Qwen3.5-35B-A3B](https://ai-stack.site/models/?board=catalog&org=Qwen&q=Qwen3.5&size=35B&active=3B) 有 **35B 总参数**，每个 token 激活 **3B**。筛选模型时先看清口径。M、B、T 分别表示百万、十亿、万亿。还要结合量化精度、上下文长度和运行框架判断显存需求。

| 想查什么 | 可直接打开的例子 |
| --- | --- |
| 同系列有哪些尺寸 | Qwen3.5 的 [0.8B](https://ai-stack.site/models/?board=catalog&org=Qwen&q=Qwen3.5&size=0.8B) · [2B](https://ai-stack.site/models/?board=catalog&org=Qwen&q=Qwen3.5&size=2B) · [4B](https://ai-stack.site/models/?board=catalog&org=Qwen&q=Qwen3.5&size=4B) · [9B](https://ai-stack.site/models/?board=catalog&org=Qwen&q=Qwen3.5&size=9B) · [27B](https://ai-stack.site/models/?board=catalog&org=Qwen&q=Qwen3.5&size=27B) · [35B-A3B](https://ai-stack.site/models/?board=catalog&org=Qwen&q=Qwen3.5&size=35B) · [122B-A10B](https://ai-stack.site/models/?board=catalog&org=Qwen&q=Qwen3.5&size=122B) · [397B-A17B](https://ai-stack.site/models/?board=catalog&org=Qwen&q=Qwen3.5&size=397B) |
| 激活量相同的型号 | [DeepSeek 激活 37B](https://ai-stack.site/models/?board=catalog&org=DeepSeek&active=37B) 可以查到总量 671B 的 DeepSeek-R1。再看[这些型号的对话排名](https://ai-stack.site/models/?board=arena&q=DeepSeek&active=37B)。 |
| 激活量随阶段变化 | [DeepSeek-V4.1-Flash](https://ai-stack.site/models/?board=catalog&org=DeepSeek&q=DeepSeek-V4.1-Flash) 分别标明主干 552B、预填充激活 8B 和解码激活 16B。 |

[模型库](https://ai-stack.site/models/?board=catalog)可以按发布方、版本、总参数区间和激活量筛选。优先采用[固定版本的模型卡](./blog/data/model_sizes.json)，其余可识别的规格取型号标称值。组件、主干、有效参数分开列出。只有局部数据时，总量归入「总量未标」。同一模型可能有多个仓库、量化版本或服务渠道，目录条数不能用作独立模型数。

**点矩阵中的一格，同时选尺寸和开放程度。** 例如[总量在 32B 到 70B 之间、权重采用开源许可的模型](https://ai-stack.site/models/?board=catalog&band=32&license=open)。点标签可核对模型卡或原榜。开放权重仍可能有使用或访问条件。开源许可仅指列明的许可，不代表训练数据和训练代码全部公开。看不到依据时标「待核实」。

### 如何申请收录自己的模型

在模型榜点[提交模型](https://github.com/g5n-dev/ai-stack/issues/new?template=model.yml)，填写一个公开的 Hugging Face 模型 ID 和发布方证明。每小时的数据刷新或手动刷新会由 CI 核对仓库。归属确认后，模型库展示该型号、任务类型、核验版本与申请记录。已有的发布方目录会自动去重。

申请表公开可见，请只填写公开资料。关闭申请可停止这条跟踪。评测名次、能力分项和价格各自从官方来源取数。没有公开模型卡的发布方可以[建议接入官方数据源](https://github.com/g5n-dev/ai-stack/issues/new?template=feature.yml)。[查看收录流程](./docs/README.md#模型收录申请)

### 算一次调用要多少钱

打开 [Qwen3.5 35B 报价](https://ai-stack.site/models/?board=prices&kind=text&q=Qwen3.5&size=35B)。按 2026-12-30 核对的[阿里云国际版新加坡价目表](https://www.alibabacloud.com/help/en/model-studio/model-pricing)，在输入不超过 256K 的档位，每百万未缓存输入 token 为 0.25 美元，每百万计费输出 token 为 2 美元。输入 10,000、输出 2,000，估算为 **0.0065 美元**。换到 [DeepSeek](https://ai-stack.site/models/?board=prices&kind=text&q=DeepSeek)，还需按[厂商说明](https://api-docs.deepseek.com/quick_start/pricing/)区分北京时间的峰时和谷时。

| [按参数量和开源许可选型号](https://ai-stack.site/models/?board=catalog&band=32&license=open) | [核对 Qwen 的报价与用量](https://ai-stack.site/models/?board=prices&kind=text&q=Qwen3.5&size=35B) |
| --- | --- |
| [![模型库的参数矩阵，选中总量在 32B 至 70B 之间且权重采用开源许可的型号](./docs/assets/readme/model-sizes.webp)](./docs/assets/readme/model-sizes.webp) | [![语言模型按输入和输出估算，列出厂商、地区、价格档位与核验日期](./docs/assets/readme/model-prices.webp)](./docs/assets/readme/model-prices.webp) |

- **厂商直售价**按行链接到价目表。[视频](https://ai-stack.site/models/?board=prices&kind=video)按输出时长和分辨率试算，[语音](https://ai-stack.site/models/?board=prices&kind=audio)按时长，[合成](https://ai-stack.site/models/?board=prices&kind=tts)按字符，图像按[张数](https://ai-stack.site/models/?board=prices&kind=picture)或[图像 token](https://ai-stack.site/models/?board=prices&kind=image)。
- **平台价**取 [OpenRouter 路由](https://ai-stack.site/models/?board=catalog&source=channel)的公开基础价。**Arena 成本中位数 P50** 来自原榜的任务样本。实际账单还受缓存、工具和附加输入等因素影响。
- **缺少报价**时保留空值。模型库、评测和报价各自收录能核对的条目，同系列不同尺寸不共用价格。[查看各项计费口径](./docs/README.md#规格与费用)

<details>
<summary><strong>一次请求最多花 1 美分，能选哪些型号？</strong></summary>

打开[输入一万、输出两千、预算 0.01 美元的报价表](https://ai-stack.site/models/?board=prices&kind=text&count=10000&output=2000&budget=0.01#price-budget)。柱子越高，落在这一价格的报价越多。拖动上限，同价的型号会一起进出名单。调整用量后，上限仍是 0.01 美元。

估算长文档费用时，可以直接试算 [Grok 5 Beta 输入 50 万、输出 2,000 token](https://ai-stack.site/models/?board=prices&kind=text&q=grok-5-beta&count=500000&output=2000)。系统按输入量选价，同时核对已公布的上下文限制。长输入仅展示有对应计费依据的型号。

[![按同一美元预算筛选语言模型，柱状图显示各档的报价条数](./docs/assets/readme/model-budget.webp)](./docs/assets/readme/model-budget.webp)

</details>

## 从一个热词找到文章

[站内搜索](https://ai-stack.site/search/)可以直接输入标题或正文，也可以先选热词。试试 [AI Agent × 大语言模型](https://ai-stack.site/search/?hot=AI%20Agent&hot=大语言模型)，只看近 30 天同时提到两者的文档。再输入关键词，或展开「更多筛选」限定来源、日期、实体、标签与场景。点标题或摘句即可阅读。

[![居中搜索框下的热词矩阵，右侧是带有原文或转写摘句的关联文档，品牌和模型热度单列。](./docs/assets/readme/search-matrix.webp)](https://ai-stack.site/search/)

矩阵优先展示技术、产品和版本，Anthropic、OpenAI 等机构与品牌单列，仍可直接搜索或参与组合。「原文」摘自收录的来源材料，「转写」摘自本站整理的正文。只有标题时保留线索。

| 读数 | 统计单位 |
| --- | --- |
| [站内模型热度](https://ai-stack.site/models/?board=heat) | 看近 [7 天](https://ai-stack.site/models/?board=heat&days=7) 或 30 天提到某系列的文章数，和上一等长周期比较。同一篇对同一系列计一次。只写厂商名不计入模型系列。 |
| [热词矩阵](https://ai-stack.site/search/) | 计算命中所选热词的文档交集。颜色随篇数变化。 |
| [Trending 趋势](https://ai-stack.site/trends/)与[技术关联](https://ai-stack.site/scenarios/) | 按去重事件计数。同一事件可能有多篇文章。公开评测排名独立于这些统计。 |

搜索 [Claude Shannon](https://ai-stack.site/search/?q=Claude%20Shannon) 可以找到信息论学者香农的文章。只出现这个人名时，[同名识别规则](./blog/data/model_namesakes.json)会将它从 Claude 的热度、技术关联和同系列推荐中排除。同一标题另有「Claude Opus」等明确提及时，仍计入相应系列。原文和标题保持不变。

在[首页](https://ai-stack.site/)和[趋势页](https://ai-stack.site/trends/)，四颗行星围绕前进的太阳旋转。每圈的视角和速度都会变化，约每两三圈会有一次近距离掠过。全站动效只在导航栏切换，首次访问遵循系统的「减少动态效果」。横幅和矩阵没有单独的全站开关。光轨和粒子只作装饰。

### 哪个词升温了

<a href="https://ai-stack.site/trends/?window=30d&amp;word=Opus%205.6&amp;word=计算机视觉&amp;word=Claude">
  <picture>
    <source media="(prefers-reduced-motion: reduce)" srcset="./docs/assets/readme/trends-flow-still.webp">
    <img src="./docs/assets/readme/trends-flow.webp" width="100%" alt="Opus 5.6、计算机视觉和 Claude 在连续两期内的相对热度。光点沿曲线移动，圆环标出每个词的峰值，斜纹时段断开。">
  </picture>
</a>

这张图截自 2026 年 12 月 30 日的[三词对比](https://ai-stack.site/trends/?window=30d&word=Opus%205.6&word=计算机视觉&word=Claude)。计算机视觉从 12 条升到 22 条，Claude 从 3 条升到 12 条。切到「事件数」可看每天命中几条。切回「热度」则按当天收录总量计算占比，再用两期所有选词的共同峰值换算成 0 到 100 的读数。

悬停词名可单独突出一条线。用方向键移动游标，按回车查看当时的文章。分色圆环表示多个词的读数重合，斜纹表示该段没有收录。流光只帮助辨认走势，速度没有统计含义。[查看静帧](./docs/assets/readme/trends-flow-still.webp) · [计算方法](./docs/README.md#读懂一条曲线)

## 从图谱回到论文

机器人换个环境，还会完成同一个动作吗？从图谱点开「机器人操作」，看哪些研究用了强化学习，再回到论文核对它们到底测了什么。

<a href="https://ai-stack.site/scenarios/?window=30d&amp;topic=tag%3AAI%20Agent&amp;peer=tag%3A机器人操作">
  <picture>
    <source media="(prefers-reduced-motion: reduce)" srcset="./docs/assets/readme/hero-still.webp" />
    <img src="./docs/assets/readme/hero.webp" width="100%" alt="多色信息流汇入 AI Agent 的琥珀色光环，沿连线找到机器人操作、强化学习和 AI 编程的共同事件。" />
  </picture>
</a>

<p align="center"><sub>图谱、趋势矩阵与阅读示例取自 2026-12-29 的仓库快照，近 30 天有 197 条去重事件。首页与关键词曲线取自 2026-12-30，近 30 天有 200 条。线上窗口会随采集移动。</sub></p>

左侧光流示意五类来源的汇集过程，右侧直接取自本次构建的技术图谱。流光的速度不表示信息量。[查看静帧](./docs/assets/readme/hero-still.webp)

### 顺着一条线，读懂两项技术的关系

在这份快照的 30 天窗口中，有 **63 条**事件提到 AI Agent，其中 **5 条**也涉及机器人操作。点开这条线对应的「共同事件」，能看到前一期有 **2 条**。同一篇论文即使被重复收录，也要先核对事件身份，才参与统计。

1. [看技术关联](https://ai-stack.site/scenarios/?window=30d&topic=tag%3AAI%20Agent&peer=tag%3A机器人操作)。外围的「同现 5 · 共 5 条」表示机器人操作的 5 条事件都提到 AI Agent。右侧的 8% 则以中心主题的 63 条为分母。
2. [换成强化学习](https://ai-stack.site/scenarios/?window=30d&topic=tag%3AAI%20Agent&peer=tag%3A强化学习)。两期分别有 4 条共同事件。点开 [RUA-R1](https://ai-stack.site/posts/20261226-arxiv-rua-r1-scaling-reinforcement-learning-across-heter-1-7ac2c18afd/)，看作者怎样比较七种模拟器。更新次数相同，等待时间可能差很多。
3. [把两个词放到同一条时间轴](https://ai-stack.site/trends/?window=30d&word=AI%20Agent&word=强化学习#kw-heading)。曲线按各词独立计数，方便找到波峰和当时收录的文章。共现只能说明材料里同时提及两者。

<a href="https://ai-stack.site/scenarios/?window=30d&amp;topic=tag%3AAI%20Agent&amp;peer=tag%3A机器人操作">
  <picture>
    <source media="(prefers-reduced-motion: reduce)" srcset="./docs/assets/readme/graph-matrix.webp" />
    <img src="./docs/assets/readme/graph-demo.webp" alt="技术关联图。AI Agent 连到机器人操作、强化学习和多智能体，右侧列出支撑所选关系的文章。" width="100%" />
  </picture>
</a>

| <div align="center"><strong>📈 可解释趋势</strong></div> | <div align="center"><strong>🕸️ 活的知识图谱</strong></div> |
| --- | --- |
| 24 小时、7 天、30 天三个窗口，最多同时对比四个词。档案首见、再现和同渠道占比上升各有判定条件。 | 综合视图看技术覆盖，机构和品牌有[单独入口](https://ai-stack.site/scenarios/?scope=brands)。掘金、Hacker News 等渠道保留在文章出处。 |
| [![关键词趋势与两期曲线](./docs/assets/readme/trends-overview.webp)](https://ai-stack.site/trends/) | [![图谱中的场景、方法与共同事件](./docs/assets/readme/graph-matrix.webp)](https://ai-stack.site/scenarios/) |

## 读一篇文章，先看它能帮你做什么决定

[专家站错了边，AI 裁判会跟着错吗？](https://ai-stack.site/posts/20261227-arxiv-auditing-llm-as-a-judge-biases-in-decision-models-1-76e5f3d680/) 在一组金融题上，给错误答案加上权威背书，判题准确率从 **79%** 降到 **53%**。交换答案顺序是另一场测试。往下展开「核对来源原句」，能看到两项测试各自说明了什么。

<a href="https://ai-stack.site/posts/20261227-arxiv-auditing-llm-as-a-judge-biases-in-decision-models-1-76e5f3d680/#实验读数">
  <picture>
    <source media="(prefers-reduced-motion: reduce)" srcset="./docs/assets/readme/article-detail.webp" />
    <img src="./docs/assets/readme/article-flow.webp" alt="模型裁判论文的编辑导读。青色光带标出原先的 79%，橙色标出错误选项获背书后的 53%。" />
  </picture>
</a>

两条光带共用 0 到 100% 的刻度。粒子沿光丝掠过，终点始终停在原文给出的数值上。只有一项成绩时，图上会写明测试集和指标。关掉动效仍能读数。

[看手机上的阅读过程](./docs/assets/readme/reading-progress.webp) · 页眉下的流光跟着正文推进。展开原始材料会延长阅读进度，展开文末的关联树不会让进度倒退。

- **有摘要或节选**时，按原始证据选句。解读、编辑建议和来源原句分开展示。比较费用时保留基准、单位和适用条件。
- **只有标题和元数据**时，给出待核实的问题和原始出处。例如，[95B 模型用掉的 23 GiB，指文件大小还是运行时峰值？](https://ai-stack.site/posts/20261223-hacker_news-show-hn-inferrax-rust-and-metal-41-llm-engine-runn-1-a56637d799/) 12 月 28 日整理的 66 条标题线索逐条写了核对思路，保留「待核实」标记。
- **12 月 28 日的历史整理**覆盖 3,758 个文件。3,482 篇可检索，其中 2,264 篇选出完整原句或整理正文中的完整句子，23 篇没有合适摘句，1,195 篇只有元数据。另有 276 篇透明归档。142 篇有逐篇撰写的编辑导读，覆盖当时 127 条带摘要或正文的事件。[查看分来源统计和验收办法](./docs/HISTORICAL_CONTENT_QUALITY.md)

### 让旧文章从文末长出来

[从《修代码时，先把旧工单锁进抽屉》的文末出发](https://ai-stack.site/posts/20261228-arxiv-memory-in-the-last-place-stored-records-for-coding-3-09f908e03e/#相关文章)，可以沿「智能体记忆」回到旧文章。哪些记录值得留？保存在哪里？记忆互相矛盾怎么办？点标题读文章，点「再读」展开下一层。

树顶显示当前篇名，沿着光丝交织的树干向下，收录日期越来越早。分枝的光带越厚，可继续展开的旧文越多。每一枝都有共同主题和来源。连线只表示主题相关。右上角可暂停流光，关闭 JavaScript 后仍能展开和阅读。

<a href="https://ai-stack.site/posts/20261228-arxiv-memory-in-the-last-place-stored-records-for-coding-3-09f908e03e/#相关文章">
  <picture>
    <source media="(prefers-reduced-motion: reduce)" srcset="./docs/assets/readme/tree-still.webp" />
    <img src="./docs/assets/readme/tree.webp" width="100%" alt="文章底部的关联树。树干由多股若隐若现的光丝交织，分向记忆成本、向量存储和跨会话等分枝，展开可读更早的文章。" />
  </picture>
</a>

<details>
<summary><strong>再看一篇图解 · 机器人在七种模拟器里学会了什么？</strong></summary>

同样练习抓杯子，换桌子、换机械臂、换物理引擎，考验的能力都不同。[RUA-R1 的图解](https://ai-stack.site/posts/20261226-arxiv-rua-r1-scaling-reinforcement-learning-across-heter-1-7ac2c18afd/)把场景数量和机器人形态分开数。不同单位独立展示，避免画成容易误读的同轴柱状图。

![RUA-R1 训练规模和对照实验的阅读建议](./docs/assets/readme/article-robot.webp)

</details>

## 图谱里还有什么

| [技术分层](https://ai-stack.site/scenarios/?mode=overview) | [标签社区](https://ai-stack.site/scenarios/?mode=community) |
| --- | --- |
| ![全期技术分层](./docs/assets/readme/graph-overview.webp) | ![全期技术标签社区](./docs/assets/readme/graph-community.webp) |
| [节点邻域](https://ai-stack.site/scenarios/?mode=focus&node=tag%3A强化学习&window=30d) | [机构与品牌](https://ai-stack.site/scenarios/?scope=brands) |
| ![强化学习的全期邻域和当期证据](./docs/assets/readme/graph-focus.webp) | ![品牌视图将机构与技术主题分开](./docs/assets/readme/graph-brands.webp) |

技术关联看选定时间窗口。分层、社区和邻域保留全期结构，节点详情另列当期证据。截图中的技术分层共有 **69 项分类，其中 30 项有文章**，层间与层内共 71 条关联。图上「上期 → 本期」按去重事件数比较，标着「全期关联」的数字按文章命中的标签计篇次。

用方向键选中外围节点，按 Shift + Enter 查看共同事件。星云与粒子同色，光丝沿节点和连接缓慢移动。可用页首的暂停键停下动效。

手机上收起榜单时，只画眼前的图。12 月 29 日用 Chromium 模拟 80 毫秒延迟、5 Mbps 下行，9 次冷加载中位数显示，首页从 1.13 秒缩短到 0.51 秒，技术关联从 1.15 秒缩短到 0.62 秒。星云、粒子和光丝都已开启。连续切换 10 轮后，旧图实例均已释放。[查看各页对照、限制与复测步骤](./design-qa.md#冷加载复测)。

### 一天里只有几篇文章，也能沿着时间找线索

下图记录的 [24 小时窗口](https://ai-stack.site/scenarios/?window=24h)有 5 条去重事件，每个主题都没凑够 3 条。图谱与趋势页改用事件时钟，点亮一个时段就能看到原题、出处和阅读问题。同一时段有多条事件时可以连续点按切换。

如果只有机构或品牌达到门槛，图谱的「综合」仍按时间展示当天的事件。点「品牌」查看上榜的机构或品牌，再点「综合」回到时间环。

明细还在路上时，时钟先显示两个时段已核对的收录数。等时间、链接和数量对上，再点亮对应时段。若本期确实为零或明细加载失败，仍能看到前后对比，也能直接切换到近 7 天。

<p align="center">
  <a href="https://ai-stack.site/scenarios/?mode=overview&amp;window=7d"><img src="./docs/assets/design-qa/graph-layers-phone.webp" alt="手机上查看技术分层，粒子和星云同色" width="38%" /></a>
  <a href="https://ai-stack.site/scenarios/?window=24h"><picture>
    <source media="(prefers-reduced-motion: reduce)" srcset="./docs/assets/design-qa/graph-day-phone.webp" />
    <img src="./docs/assets/readme/graph-day-loading.webp" alt="24 小时图谱核对数据时两束粒子掠过，随后显示事件时钟、原题与出处" width="38%" />
  </picture></a>
</p>

右图录自手机尺寸的静态页。为了看清粒子流光，录制时把数据请求多留了 1.6 秒。实际打开页面时，数据一到就会展示。30 天页等待时已能阅读带日期的技术动向。

<details>
<summary><strong>展开查看首页、趋势矩阵、词榜、归档、词典和终端</strong></summary>

[![AI Stack 首页](./docs/assets/readme/home.webp)](https://ai-stack.site/)

<a href="https://ai-stack.site/trends/?view=matrix&amp;window=30d&amp;word=AI%20Agent&amp;word=强化学习#trend-stage-title">
  <picture>
    <source media="(prefers-reduced-motion: reduce)" srcset="./docs/assets/readme/trends-matrix-still.webp" />
    <img src="./docs/assets/readme/trends-matrix.webp" width="100%" alt="趋势矩阵按综合热度展示读数，粒子沿节点周围的弧线移动。" />
  </picture>
</a>

| [词榜与候选线索](https://ai-stack.site/trends/) | [文章归档](https://ai-stack.site/posts/) |
| --- | --- |
| ![词榜中的名称、类型、来源和变化](./docs/assets/readme/word-board.webp) | ![归档里的来源、摘要和时间](./docs/assets/readme/archive-feed.webp) |
| [技术词典](https://ai-stack.site/tags/) | [强化学习词条](https://ai-stack.site/trends/reinforcement-learning/) |
| ![技术词典](./docs/assets/readme/topic-list.webp) | ![强化学习简介及相关文章](./docs/assets/readme/topic-detail.webp) |

在底部终端输入 `help` 查看命令，输入 `趋势 AI Agent,强化学习` 直接对比。完整命令见[使用文档](./docs/README.md#终端命令)。

![终端命令与对比输入](./docs/assets/readme/terminal-commands.webp)

</details>

## 数据怎样来到页面

![每小时定时或手动刷新时采集整理，普通 main 推送沿用仓库快照。两条路径经过校验、保存、构建和发布。](./docs/assets/readme/pipeline.svg)

[Build and Deploy](./.github/workflows/deploy.yml) 有两种入口。计划任务设在每小时第 17 分钟，实际开始时间取决于 GitHub 调度。勾选 `refresh_data` 也可以手动刷新。普通 `main` 推送和关闭刷新选项的手动任务使用仓库快照。

1. **采集文章。** 从 arXiv、GitHub Trending、Hacker News、掘金和博客播客收录材料，按证据范围整理新稿。已有文章连同文件头逐字节保留。后续观察写入溯源数据，[发布时单独计算当前规范链接](./docs/README.md#历史文章与本轮采集)。
2. **同步公开数据。** 刷新时，在无模型密钥的校验任务中分别读取[评测成绩](./scripts/model_benchmarks.py)、[厂商报价](./scripts/model_prices.py)、[模型目录](./scripts/model_catalog.py)和[厂商公告](./crawler/model_events/)。若某个来源超时、字段变化或数据不完整，页面标明「沿用」及上次核验日期。没有合格快照时停止发布。[离线校验与手动刷新](./docs/README.md#评测同步)
3. **构建与核对。** 校验内容、事件谱系、趋势和图谱。若有数据变化，先通过受保护的 CI 再合并数据提交。按实际发布的提交构建 Hugo 和 Pagefind。发布后可对照[版本标记](https://ai-stack.site/ai_stack_release_v1.json)、[文章归档](https://ai-stack.site/posts/)、[RSS](https://ai-stack.site/index.xml)、[图谱](https://ai-stack.site/scenarios/)和[站点地图](https://ai-stack.site/sitemap.xml)。
4. **可选的搜索引擎通知。** 线上验证通过后，按[部署配置](./DEPLOYMENT.md#3-github-actions-secrets-与-variables)向 Google Search Console 提交站点地图、向百度和 IndexNow 提交网址。未配置的服务会跳过。提交成功也无法保证收录。

### 趋势窗口怎样移动

每次成功刷新数据都会更新 [Trending 趋势看板](https://ai-stack.site/trends/)和图谱。24 小时、7 天和 30 天窗口以最近一次采集为终点。即使没有新文章，过期的事件也会移出窗口。「最近采集」和最新事件的时间分开显示。

同一网址反复出现时，保留最早有据可查的发现时间。比如上午抓到标题，下午补到摘要，快报会选用更完整的摘要，首次发现仍在上午。采集器按 UTC 日期记录最近一次看到它的那一天，日记录里的零点只表示日期。Git 提交时间只在缺少更早记录时用作参考。

再次抓到的条目没有发布日期时，保留原有首次归档或观测时间的出处。只有标题的线索，如果来源和内容校验值都没变，切换到归档页重建索引时也沿用原来的修订编号。

### 从原句整理成文

多语言 GTE 挑出中英文证据、关联旧文。对新收录的来源快报，[整理程序](./processor/reading_article.py)找出问题、做法、对照、结果和限制，按原文顺序把完整句子排成段落。能从正文中找到两处配套线索时，篇首另列一句「编辑观点」。数字图解只引用正文里看得见的读数。原题、出处和历史文章保留。

[Qwen3.5-0.8B 的本地训练](./docs/READING_MODELS.md#本地训练与参数发布)在第二阶段用 96 份练习训练、20 份验证，完成 3 轮共 132 次参数更新。CI 中的 Qwen 只做推理和复核。遇到两种合格的分段方式时，它可以选择其中一种。材料不足时保留来源和可核对的摘句。Qwen 自拟的导读和短文只用于离线评测和 CI 探针。原有全文转写仍使用独立的来源契约和 Messages 兼容端点。

[真实文章逐篇评分](./docs/READING_MODELS.md#真实材料逐篇评分)中，原文整理在开发集得 102/120，默认分段和模型分段同分。独立留出集 13 篇中有 10 篇成文，计入保留来源的 3 篇后得 84/130。自由写作试验得 0/120，事实错误整篇记零。仅保留来源、未成文的条目也计零，原因单列。

完整刷新遇到首个需要推理的请求才启动写作服务。整批共用一个进程，预算 4 分钟，结束、超时或遇到异常就释放进程和临时权重。没有可用适配器时，长材料仍可按规则分段，证据不足时保留来源。静态构建和浏览器均无需模型。[查看模型实测、写作检查和复测命令](./docs/READING_MODELS.md)

## ⚡ 60 秒开始

### 预览站点和模型榜

安装 Hugo Extended 0.153.4 即可预览。仓库包含 Markdown 文章、评测、报价、模型库、趋势和图谱快照。无需模型密钥。

```bash
git clone --filter=blob:none https://github.com/g5n-dev/ai-stack.git
cd ai-stack
hugo server --source blog -D
```

打开[本地首页](http://localhost:1313/)或[本地模型榜](http://localhost:1313/models/)。要看年度走势、按型号匹配站内文章和使用全文检索，请继续完成下面的静态构建。

### 生成搜索索引和关联文档

安装 Python `3.11–3.13`、Node.js 22 与 Hugo Extended 后，在仓库根目录运行。此过程读取已提交的数据，不调用付费模型。

```bash
python3 -m venv venv
source venv/bin/activate
python3 -m pip install -r requirements.txt
npm ci --ignore-scripts
npm run build:css
python3 scripts/render_posts.py hugo --minify --cleanDestinationDir
npm run build:search
python3 -m http.server 8080 --bind 127.0.0.1 --directory blog/public
```

打开[站内搜索](http://localhost:8080/search/)或[按激活量筛选的模型榜](http://localhost:8080/models/?board=arena&q=DeepSeek&active=37B)。[查看构建和浏览器测试步骤](./docs/README.md#完整静态构建)

### 采集新内容

在仓库根目录运行。需要 Python `3.11–3.13`、Hugo Extended 0.153.4 和一个兼容 Anthropic Messages API 的模型端点。采集会写入内容和派生数据。建议先在独立分支核对变更。

```bash
# 创建虚拟环境、安装依赖，并从 .env.example 生成 .env
bash scripts/setup.sh

# 填入模型端点、模型名与密钥
nano .env

# 预检、采集、处理、构建并启动 Hugo
bash scripts/run_local.sh --serve
```

用 `bash scripts/setup.sh` 初始化配置后，在本地 `.env` 填写 `ANTHROPIC_BASE_URL`、`ANTHROPIC_AUTH_TOKEN` 和 `ANTHROPIC_MODEL`。避免提交密钥。本地采集与公开评测同步是两组命令。参见[本地选句与历史整理](./docs/README.md#本地小模型与历史整理)、[模型数据同步](./docs/README.md#评测同步)和[截图复现](./design-qa.md#更新截图与动图)。

浏览和本地展示无需付费接口。完整刷新可能产生模型调用费用，Actions、Pages 和自定义域名的费用取决于账户方案、用量和域名服务商。

## 📚 文档

| 文档 | 内容 |
| --- | --- |
| [模型榜使用与维护](./docs/README.md#模型榜单) | 任务指标、模型尺寸、计费口径、数据来源与刷新 |
| [文章整理与评分](./docs/READING_MODELS.md) | 原句、分段、训练、真实材料逐篇评分和复测 |
| [详细使用文档](./docs/README.md) | 安装、配置、日常命令与故障排查 |
| [界面与性能验收](./design-qa.md) | 冷加载口径、移动端、键盘操作和截图复现 |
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

欢迎改进数据源、模型评测、文章质量、交互、性能与可靠性。完成上面的静态构建环境准备后，从最新的 `main` 新建分支。先运行对应测试，提交 PR 后再看完整 CI。新增评测请附原始榜单、指标方向和可核对的样例。

```bash
git switch -c feature/your-change
python3 -m pip install pytest==9.0.3
python3 -m pytest -q tests/test_model_benchmarks.py tests/test_model_prices.py tests/test_model_catalog.py tests/test_model_events.py tests/test_model_cheers.py
node --test tests/js/test_model_board.mjs
npm test
```

- [贡献约定与本地验证](./CONTRIBUTING.md)
- [Bug 与功能建议](https://github.com/g5n-dev/ai-stack/issues)
- [方案讨论与经验分享](https://github.com/g5n-dev/ai-stack/discussions)
- [PR 检查规则](./.github/workflows/ci.yml)

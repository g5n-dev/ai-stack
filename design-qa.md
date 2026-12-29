# AI Stack 界面与性能验收

[项目首页](./README.md) · [操作指南](./docs/README.md#动态知识图谱) · [数据口径](./docs/系统设计文档.md) · [历史文章审计](./docs/HISTORICAL_CONTENT_QUALITY.md)

本页截图使用 2026 年 12 月 29 日的仓库内容和完整的 Hugo、Pagefind 构建。趋势窗口截止北京时间 12 月 29 日 09:53。页头的最新内容时间和趋势截止时间分别来自文章与趋势快照。页面会根据实际时间判断新鲜度。

## 选一条连线，核对它背后的五篇文章

![1920 × 1080 宽屏下的技术关联与共同事件](docs/assets/design-qa/graph-wide.webp)

在[技术关联](https://ai-stack.site/scenarios/?window=30d&topic=tag%3AAI%20Agent&peer=tag%3A机器人操作)里选 30 天窗口。从图中心的 AI Agent 沿实线找到「机器人操作」。例如，RUA-R1 问的是训练跨越多个模拟器后，任务和等待时间会发生什么变化。右侧保留论文原题，点进去就能核对导读和原句。

| 页面读数 | 验收方法 |
| --- | --- |
| 197 条去重事件 | 以窗口内的独立事件为单位。27 个技术主题、3 个机构或品牌达到入榜条件，另有仅在词榜可见的线索。 |
| 同现 5 · 共 5 条 | 逐条求交集。机器人操作本期 5 条事件，全部同时出现 AI Agent。 |
| 本期 5 条、上期 2 条、占中心 8% | 上期取相邻等长窗口。百分比按 5 ÷ 63 四舍五入，分母是 AI Agent 的事件量。 |
| 5 条有摘要、节选或正文 | 点开文章后首句与图谱导读一致。只有标题的线索标明证据层级，遇到历史分片更换时隐藏不匹配的导读。 |

选「强化学习」可看到另一组文章。用浏览器返回，检查中心、所选连线和时间窗口是否恢复。搜索机构会转入[品牌视图](https://ai-stack.site/scenarios/?scope=brands)，点「综合」可返回技术主题。掘金、Hacker News 等来源用于识别证据出处。完整热度顺序仍可在趋势列表查阅。

## 手机与窄屏

| 390 × 844 技术关联 | 320 × 720 窄屏 | 390 × 844 全期邻域 |
| --- | --- | --- |
| ![关联图与事件数](docs/assets/design-qa/graph-phone.webp) | ![窄屏可见窗口、榜单入口与中心节点](docs/assets/design-qa/graph-narrow.webp) | ![强化学习邻域及对应窗口的趋势](docs/assets/design-qa/graph-focus-phone.webp) |

- 手机点「榜单」换中心。图下的共同事件选择器可替代点按细线。切到节点邻域后，全期结构和当前窗口的趋势分别标注。
- 桌面按方向键选择节点，`Shift + Enter` 查看共同事件，`Enter` 或空格切换中心。趋势矩阵关闭详情后将焦点还给触发控件。
- 数据图层的位置固定。光晕里有方向和速度不同的粒子束，连线上有流光。暂停动画、启用系统的减少动态效果或让画布离开可视区域后，持续绘制应停止。暂停状态仍可选点、切换关系和读数。

| 390 × 844 论文导读 | 390 × 844 仅标题 | 390 × 844 趋势 |
| --- | --- | --- |
| ![模型裁判文章的证据和复核建议](docs/assets/design-qa/article-phone.webp) | ![只有模型部署标题时应核对的运行条件](docs/assets/design-qa/headline-phone.webp) | ![AI Agent 和强化学习的双词对比](docs/assets/design-qa/trends-phone.webp) |

在[模型裁判的例子](https://ai-stack.site/posts/20261227-arxiv-auditing-llm-as-a-judge-biases-in-decision-models-1-76e5f3d680/)中，「79% 降到 53%」有特定题型和干扰条件。展开依据核对数字，再看建议怎样用自己的样本做一次盲测。换到只有标题的文章，应只看到待查问题和原始来源。

![同一句中验证了前后数值的来源原句](docs/assets/design-qa/article-proof.webp)

## 沿一篇文章回看旧文

从[《修代码时，先把旧工单锁进抽屉》](https://ai-stack.site/posts/20261228-arxiv-memory-in-the-last-place-stored-records-for-coding-3-09f908e03e/#相关文章)看树顶标题、收录时间和每一枝的「再读」篇数。当前页有八条主分枝，另有九个去重的旧文入口。向上、向下滚动，文字的位置和链接热区应当稳定。

| 桌面展开后的阅读路径 | 手机展开一枝 |
| --- | --- |
| ![光丝树干和有不同权重的分枝](docs/assets/design-qa/tree-open.webp) | ![手机上靠左的树干和可点击的文章](docs/assets/design-qa/tree-phone.webp) |

- 树干由多股光丝组成，断口位置、间距和亮度相互错开。分枝保留连续底光。下挂两篇的分枝比一篇更粗，点入后可从原题核实阅读路径。
- 悬停时粒子汇拢。点击「再读」或按 Enter 展开，Esc 收起并归还焦点。下半部光雾的形状和颜色缓慢变化，枝梢处的色值会影响标题的局部渐变。动效停下后，标题恢复原色，分枝仍保留粗细和数量。
- 画布只作装饰，进入文末附近才初始化。背景色场上限为 112 × 85 像素，离开视口后停止更新。测试核对实际画布像素和标题渐变，关闭脚本仍可用链接与原生折叠控件。

## 样本稀疏的 24 小时窗口

![1280 × 820 下 5 条事件按时间分布](docs/assets/design-qa/graph-day.webp)

这期 24 小时窗口收录 5 条事件，每个主题都少于 3 条。图谱与趋势页按实际时间绘制事件。点选时段，时间环、标题和原文链接同步切换。没有事件时保留空状态，历史文件校验失败时清空旧连线、曲线与事件并提供重试。脚本被拦截时仍可用「直接查看本期主题与出处」阅读构建时生成的清单。

| 393 像素宽的技术分层，近 7 天 | 393 像素宽的事件时间环，近 24 小时 |
| --- | --- |
| ![星云跟随各层的粒子颜色](docs/assets/design-qa/graph-layers-phone.webp) | ![从时间环选中一项事件](docs/assets/design-qa/graph-day-phone.webp) |

## 冷加载复测

Chromium 开启动效，在桌面 1440 × 900 和触屏 393 × 840、2 倍像素密度下打开页面。触屏模拟沿用同一台机器的 CPU。每次使用新上下文和空浏览器缓存。默认图谱从导航开始，等到历史文件已校验、共现关系已算出、画布已绘制、榜单有可选中的主题，再计到下一帧。只有文字或加载提示时继续等待。

技术分层等标签可点，24 小时等时间环或主题选择出现，首页等趋势曲线画出，趋势页等矩阵可见。文章等标题排版完成、主题链接可用。文末关联树在接近视口时才加载光效，原始链接首屏就有。各项用时都以首次内容绘制（FCP）为下限。各页的完成条件不同，倍数只在同一页面前后比较。

性能数据取自 12 月 28 日同一批文章。对照版本为 [858a97b2](https://github.com/g5n-dev/ai-stack/commit/858a97b2c76a375f72968e86fe001412bf1efe06)，新版为 [fafefb2d](https://github.com/g5n-dev/ai-stack/commit/fafefb2dbca54c617b60df5795257a158abe6b83)。两版都用同机 HTTP/1.1 服务和 gzip 压缩，交替访问，每版各预热一次，随后取 9 次冷加载的中位数。传输量统计截至该帧已完成的响应体，不含头部。布局偏移（CLS）和长任务阻塞时间额外观察 200 毫秒，只反映加载初期。[各轮测量值](docs/benchmarks/graph-20261228.json)保留了请求数、传输量、元素数和各项耗时。

除同机回环外，网络模拟设为 80 毫秒延迟、下行 5 Mbps、上行 1 Mbps。表中耗时的单位为毫秒，左边为对照版，右边为新版。旧版在这一天没有可点选的时间环，因此只记录新版的完成时间。

| 页面与条件 | 首次内容绘制 | 页面就绪 | 就绪提速 | 已完成请求 |
| --- | ---: | ---: | ---: | ---: |
| 30 天技术关联，桌面 | 656 → 456 | 1,441 → 720 | 2.00 倍 | 26 → 14 |
| 30 天技术关联，桌面同机回环 | 412 → 240 | 853 → 447 | 1.91 倍 | 26 → 14 |
| 30 天技术关联，手机 | 468 → 364 | 1,155 → 617 | 1.87 倍 | 26 → 14 |
| 7 天技术分层，手机 | 440 → 356 | 1,782 → 1,237 | 1.44 倍 | 33 → 23 |
| 24 小时事件时钟，手机 | 384 | 679 | — | 15 |
| 首页，手机 | 700 → 384 | 1,131 → 509 | 2.22 倍 | 18 → 15 |
| 趋势矩阵，手机 | 468 → 372 | 922 → 763 | 1.21 倍 | 18 → 15 |
| 跨会话记忆文章，手机 | 464 → 440 | 464 → 440 | 1.05 倍 | 13 → 13 |

桌面图谱的长任务阻塞时间从 495 毫秒降至 129 毫秒。榜单曲线从单点元素改为合并路径，桌面榜单的 SVG 子元素从 239 减至 81 个。手机上榜单默认收起，展开时才绘制，从 239 减至 0 个。首页和趋势页先为真实的主题简报保留高度，手机首屏布局偏移从 0.5266 和 0.4721 均降至 0。代价是趋势矩阵就绪时已完成的响应体从约 132 KB 增至 162 KB，先到的内容包含可读的技术摘要。

这些数据反映这份快照的冷加载表现。桌面限速组第一次运行有一次等待超时，整组作废后重跑。数字未计入 DNS、TLS、网络波动和真实手机的 CPU 限制，不能据此承诺线上稳定提速或整页达到 100 倍。

图谱只在进入技术分层、标签社区或节点邻域时才加载 Cytoscape 和结构数据。默认页合并、压缩并按内容指纹缓存脚本和样式，预取趋势索引、30 天窗口和事件历史。切换已核对过的窗口可复用内存中的索引。脚本与样式的缓存不随采集时间变化。没有把热缓存、单个函数的耗时或请求数缩减倍数当作整页加载的提速倍数。

### 直接打开技术分层时，绘图脚本能否更早到达？

从外部链接打开技术分层、标签社区或节点邻域时，先到达的小脚本可以告诉浏览器接下来需要哪两份绘图代码。默认页和 24 小时事件页跳过这一步。初始化、重试和错误提示仍由工作台负责。

在同一份 12 月 28 日静态输出上，换入 Hugo 正式打包的[新启动脚本](https://github.com/g5n-dev/ai-stack/commit/6e33cb05fb891a8ee47af24defd17b812276beb9)，与 [fe40a6ed](https://github.com/g5n-dev/ai-stack/commit/fe40a6edda2540053a5eda20be9da04443d77e8a) 交替加载。两批分别做 9 次和 18 次手机冷加载，合并后取中位数，网络限制同上。[两批逐次记录](./docs/benchmarks/preload-20261229.json)保留了波动。早先另一个同时抢读图数据的方案在试验中遇到一次超时，随后复测收益有限，未采用。

| 直达页面 | 首次内容绘制 | 页面就绪 | 新版更快的次数 | 含后台线程的请求数 |
| --- | ---: | ---: | ---: | ---: |
| 7 天技术分层 | 356 → 360 毫秒 | 1,250 → 1,168 毫秒 | 19 / 27 | 25 → 25 |
| 30 天技术关联 | 360 → 356 毫秒 | 608 → 623 毫秒 | 15 / 27 | 14 → 14 |

直接打开技术分层节省约 82 毫秒。默认页中位数多花约 15 毫秒，逐轮差异有正有负。两页布局偏移中位数仍为 0。前表使用页面的 Resource Timing 统计已完成请求，技术分层另有 2 次数据请求来自独立 Worker。这里由 Playwright 在绘制后的检查点统计所有已发起的请求。

## 反复切换后，旧图还在内存里吗？

在同一手机标签页中打开 24 小时事件、7 天技术分层和标签社区，回到 30 天技术关联，再从榜单选一个主题。重复 10 轮，每轮特意留住一个旧的分层按钮，模拟焦点或开发工具持有元素的情况。每次返回后触发两次垃圾回收，用弱引用检查旧引擎和 Cytoscape 实例。

| 12 月 28 日的同一份数据 | 第 1 轮 → 第 10 轮的 JS 堆 | 最后仍存活的旧图 | 回到技术关联后仍运行的 Worker |
| --- | ---: | ---: | ---: |
| [释放按钮关联前](https://github.com/g5n-dev/ai-stack/commit/fafefb2dbca54c617b60df5795257a158abe6b83) | 5.40 → 7.78 MiB | 2 | 0 |
| [释放按钮关联后](https://github.com/g5n-dev/ai-stack/commit/fe40a6edda2540053a5eda20be9da04443d77e8a) | 5.50 → 6.19 MiB | 0 | 0 |

退出结构图时卸下标签的点击监听，断开子元素、布局与引擎的引用。修复后每一轮都能释放原来的图。浏览器的回收时机存在差异，JS 堆也只涵盖页面内存的一部分。[逐轮数据](docs/benchmarks/switches-20261229.json)保留了监听数和存活数。这次复测有其他 CPU 任务同时运行，只看资源回收情况。

## 如何复现

按[完整静态构建](./docs/README.md#完整静态构建)准备 `blog/public`。在仓库根目录运行以下命令。基线目录请使用尚未占用的路径。两次测量期间尽量避免构建或模型推理与浏览器争用 CPU。

```bash
python3 -m playwright install chromium
git worktree add --detach ../ai-stack-before 858a97b2c76a375f72968e86fe001412bf1efe06
(cd ../ai-stack-before/blog && hugo --baseURL "https://ai-stack.site/" --minify --cleanDestinationDir)
python3 scripts/benchmark_graph.py ../ai-stack-before/blog/public blog/public --runs 9
python3 scripts/benchmark_graph.py ../ai-stack-before/blog/public blog/public --runs 9 --rtt 80
for route in graph layers home trends article; do
  python3 scripts/benchmark_graph.py ../ai-stack-before/blog/public blog/public \
    --route "$route" --mobile --runs 9 --rtt 80
done
python3 scripts/benchmark_graph.py blog/public --route day --mobile --runs 9 --rtt 80
python3 scripts/benchmark_graph.py blog/public --switches --runs 10
python3 scripts/verify_graph.py --public-dir blog/public
AI_STACK_PUBLIC_DIR="$PWD/blog/public" python3 -m pytest -q tests/e2e/test_static_site.py
```

### 更新截图与动图

使用仓库依赖中的 Playwright 与 Chromium、Noto Sans CJK SC 中文字体，以及支持 `libwebp`、`libwebp_anim` 的 FFmpeg。脚本只访问本地构建，拒绝外部资源。README 开场在当期图谱画布上叠加信息流示意，60 帧。文末阅读树演示真实的悬停、展开和收起，84 帧。两者都按每秒 15 帧编码。图谱、趋势矩阵和文章里的实验对比图各录制 30 帧，每秒 10 帧。静态页面图以减少动态效果模式拍摄。

```bash
python3 scripts/capture_docs.py
python3 -m pytest -q tests/test_v1_release_contract.py
```

只重拍一部分可加 `--only readme/graph-demo readme/graph-matrix`。脚本会检查页面状态、目标主题、图片动画和横向溢出。窗口滚动后若示例已没有对应的连线或空状态，先在新构建中找到可核对的真实例子，再同步更新 [截图脚本](./scripts/capture_docs.py)、本页与 [README](./README.md) 的示例和日期。

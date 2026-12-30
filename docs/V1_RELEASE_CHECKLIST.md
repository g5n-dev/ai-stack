# AI Stack v1.0 发布清单

本清单把 `v1.0 · 可持续情报闭环` 的完成条件转成可重复执行的发布闸门。它适用于功能 PR、内容管线变更和正式版本发布。

## 1. 变更边界

- [ ] PR 只包含本次目标相关文件，没有意外生成物或个人环境配置。
- [ ] 已说明是否影响内容格式、Graph JSON、趋势分片、搜索索引或 GitHub Actions 权限。
- [ ] 数据迁移具有固定点检查；失败时不会覆盖已验证的历史文章。
- [ ] 不引入数据库、消息队列或常驻服务，除非方案明确说明成本与退出路径。

## 2. 内容与历史证据

```bash
python3 scripts/build_content_quality_manifest.py \
  --content-root blog/content \
  --output /tmp/content_quality.json \
  --fail-on-quarantine \
  --fail-on-structural-warning \
  --fail-on-unverified-provenance
cmp --silent blog/data/content_quality.json /tmp/content_quality.json
python3 scripts/repair_historical_content.py --check
python3 scripts/build_reading_guides.py --check
```

- [ ] 活跃文章没有 quarantined 项或空章节。
- [ ] 来源链接、日期、标签、内容模式和转写说明完整。
- [ ] 抽查仅标题、摘要、解读和转写。摘要值失配时旧导读隐藏，只有标题时不给收益承诺，费用或性能数字可以回到原文核对。
- [ ] 完整刷新同批新稿只启动一次 Qwen，结束及异常时回收进程与临时权重。没有合格材料就不启动。轮次之间不复用模型缓存。
- [ ] 训练和导出只在本地进行。CI 验证参数摘要、双语样例与回收结果。离线校验、普通推送与浏览器不下载权重。
- [ ] 无法恢复的历史来源保留透明归档原因，不发布推测正文。
- [ ] 质量 manifest 的 `source_tree_sha256` 与当前文章树一致。

## 3. 事件谱系

```bash
python3 scripts/build_lineage.py
python3 scripts/verify_lineage.py --verify-hashes
```

- [ ] 跨 URL 关系只使用有界来源证据；使用“本站最早观测/疑似源头”等可证实措辞，不宣称绝对原创。
- [ ] 公共 lineage 分片的 path、bytes、sha256 与索引一致，且不包含来源正文或敏感值。
- [ ] 转载、衍生、同事件与仅相关关系可区分；异常批次触发失败关闭或保守降级。

## 4. 图谱数据与交互

```bash
python3 scripts/verify_graph.py --assets-only --public-dir blog/static
node --test tests/js/graph-runtime.test.js tests/js/test_graph_workbench.mjs tests/js/test_graph_intelligence.mjs tests/js/test_graph_relations.mjs
```

- [ ] 图谱默认显示技术关联，机构和品牌有独立入口。首次进入结构视图才加载 Cytoscape、Worker 和图谱分片。
- [ ] 对照 24 小时、7 天、30 天的同渠道状态、曲线与证据。综合按技术关联排序，热度榜保留原有顺序。新出现或上升筛选跨页返回仍保留排名与选词。
- [ ] 点击一条边或使用 `Shift + Enter`，核对两期共同事件、中心分母、邻居分母和标题线索数。切换中心与浏览器返回后检查 `topic` 和 `peer`。
- [ ] 通过[界面验收](../design-qa.md)复测真实首屏和小屏。记录加载口径、请求数与冷启动中位数。
- [ ] 技术分层使用核心图，明确区分全期结构和本期事件。节点证据符合当前窗口，切换到空窗口或加载失败时旧数据清空。
- [ ] community 与 focus 只请求当前可见子图；任一视图不超过 100 节点、500 边。
- [ ] focus 最多 80 条边，粒子只沿高亮路径且有明确上限。
- [ ] 1280×720 与 390×844 下控件不遮挡，触控目标不少于 44px。
- [ ] reduced-motion、页面隐藏、恢复和销毁不会留下重复动画循环。

## 5. 趋势数据与下钻

```bash
python3 scripts/build_stack_trends.py
python3 scripts/verify_stack_trends.py \
  --root blog/static/data/stack-trends \
  --verify-hashes
node --test tests/js/test_trends.mjs
```

- [ ] 24h、7d、30d 窗口均可加载，分片哈希与字节数匹配。
- [ ] 热度按稳定 `event_id` 的 `unique_events` 计数，只合并 allowlist 认可的 `same_event`，且 `redundant_observations = observations - unique_events`。
- [ ] 信号、来源、场景和主题筛选真实改变结果，URL 刷新后状态保持。
- [ ] 矩阵标明主题类型与读数，悬停或键盘聚焦能读到分数、证据与来源。
- [ ] 每个趋势均可下钻到证据文章与相关图谱，并保留返回上下文。

## 6. Hugo、搜索与静态资源

```bash
npm ci --ignore-scripts
npm run build:css
cd blog
hugo --minify --cleanDestinationDir
cd ..
cp blog/data/content_quality.json blog/public/data/content-quality.json
npm run build:search
```

- [ ] Hugo 构建成功，站点基址为 `https://ai-stack.site/`。
- [ ] Pagefind 生成 `pagefind.js`、`catalog.json` 与 catalog manifest。
- [ ] 首页、归档、搜索、标签、趋势、图谱、文章详情与 404 无资源错误。
- [ ] 共享顶部导航在所有页面保持一致。

## 7. 自动化与新鲜度

- [ ] [`.github/workflows/ci.yml`](../.github/workflows/ci.yml) 在 PR 上通过稳定测试矩阵。
- [ ] [`.github/workflows/deploy.yml`](../.github/workflows/deploy.yml) 的 push 路径不抓取，schedule 路径在每小时第 17 分钟刷新。
- [ ] [`.github/workflows/deploy.yml`](../.github/workflows/deploy.yml) 按 `refresh → validate → persist → build → deploy → production-verify → notify` 执行，模型密钥、Git 写权与 Pages 写权隔离。
- [ ] [`.github/workflows/monitoring.yml`](../.github/workflows/monitoring.yml) 每小时第 41 分钟只读检查生产 release。
- [ ] `main` 与线上 SHA 在 3 小时内收敛，生产 marker 未超过 12 小时陈旧阈值；失败步骤可定位。
- [ ] 数据生成提交使用 CAS/冲突失败关闭策略，不覆盖并发人工改动。
- [ ] `production-verify` 通过，并产生对应精确 SHA、保留 90 天的 `verified-release-<sha>` 回执。

故障处置以 [新鲜度排障手册](./operations/freshness-runbook.md) 为准。

## 8. 安全与成本边界

- [ ] 文档、Issue、PR、日志和截图中没有真实密钥、cookie、token、私有 endpoint 或完整认证请求头。
- [ ] `.env` 未被跟踪，示例只含明显占位符。
- [ ] Actions 权限未无故扩大；第三方 Action 固定到已审查的完整 commit SHA。
- [ ] 静态 UI 不需要模型密钥；完整刷新产生的模型/API 用量成本已说明。
- [ ] 自托管前端依赖没有退回运行时 CDN。

## 9. 线上烟测

部署成功后逐项验证：

- [ ] [首页](https://ai-stack.site/) 能看到最新文章时间和真实统计。
- [ ] [搜索](https://ai-stack.site/search/) 可按关键词、来源和标签查到文章。
- [ ] [趋势](https://ai-stack.site/trends/?window=30d) 可筛选、hover 查看解释并双通道下钻。
- [ ] [图谱](https://ai-stack.site/scenarios/) 可切换技术关联、技术分层、标签社区和节点邻域，可搜索并清除选择。共同事件中的导读与文章详情一致。
- [ ] 抽查文章详情：正文、标签、来源和返回路径完整。
- [ ] 关键 JS、CSS、Graph JSON 与趋势分片均为 HTTP 200，无控制台异常。

## 10. 发布收口

- [ ] PR 已关联并更新对应 Issue 的验收清单。
- [ ] PR CI 全绿后才合并到 `main`。
- [ ] Build and Deploy 成功，线上烟测与生产回执均对应本次精确 SHA。
- [ ] Issue 附上测试、运行与部署证据后关闭。
- [ ] 所有 v1.0 Issue 关闭后再关闭里程碑，不以“代码已写”代替“线上已验证”。

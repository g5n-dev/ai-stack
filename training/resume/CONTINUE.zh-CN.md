# AI Stack 下一任务提示词

请接手 [g5n-dev/ai-stack](https://github.com/g5n-dev/ai-stack) 的文章质量、图谱和采集发布。回答用中文。先读最新的 [main](https://github.com/g5n-dev/ai-stack/tree/main)、[模型说明](https://github.com/g5n-dev/ai-stack/blob/main/docs/READING_MODELS.md) 和 [交互验收记录](https://github.com/g5n-dev/ai-stack/blob/main/design-qa.md)，核对分支、正在运行的 CI 和 [线上版本](https://ai-stack.site/ai_stack_release_v1.json)。其他任务可能仍在提交。保留他们的工作，从最新主分支继续。

## 已经完成

- [#671](https://github.com/g5n-dev/ai-stack/pull/671) 已合入。图谱优先显示技术主题，品牌可以单独查看。24 小时没有上榜的技术主题时，按真实事件显示时间环。文章底部有独立的历史阅读树。
- [#674](https://github.com/g5n-dev/ai-stack/pull/674) 统一了折叠原文标题的字号，保留同一网址最早的观测时间。[#675](https://github.com/g5n-dev/ai-stack/pull/675) 保留同一发现时间的出处，标题线索的原始内容相同时沿用修订编号。相关代码在 [22719bb6](https://github.com/g5n-dev/ai-stack/commit/22719bb638b0b4c0a8c281655cea6713b33543bf)。
- GTE 按中英文证据定位相关原句和旧文。线上新稿保留原句、语种和顺序。只有两种分段都合格时，才请 Qwen3.5-0.8B 选一种。来源不够就保留节选或标题线索。编辑观点单独标注。请不要把现有稿件描述为模型自由创作。
- 本地两阶段训练分别完成 102 和 132 步。第二阶段有 96 份双语练习和 20 份独立验证练习。132 步的 [训练包和复现步骤](README.md) 在独立断点分支，切勿把这条分支合入 main。仓库使用 3,201,920 字节的 GGUF 适配器，SHA-256 为 `105ea1038dd724636463545696d66e5c67001096ce485e90fd1467e1eeaefb18`。

## 继续提高文章质量

1. 先检查 [分段逻辑](https://github.com/g5n-dev/ai-stack/blob/main/processor/reading_article.py)、[写作提示词](https://github.com/g5n-dev/ai-stack/blob/main/processor/writer_prompt.py) 和 [写作复核](https://github.com/g5n-dev/ai-stack/blob/main/processor/writing.py)。分段生产路径与自由写作实验分别评估。可以让教师提供中英文训练例，标注出处并隔离评测数据。新文章由程序和模型处理，不要手工代写或覆盖已生成稿件。
2. 示例先回答读者实际会遇到的问题，解释原理、适合谁、为什么值得用、要付出什么代价以及何时应放弃。数字、单位、比较方向和限制都要回到原句。只在有成本证据时讨论性价比。图解也要核查，尤其关注中文数量、实验环境和结论范围。
3. 以[逐篇记录](https://github.com/g5n-dev/ai-stack/blob/main/docs/benchmarks/qualification-20261230.json)为基线。分段方案开发集 102/120，与规则同分。独立留出集 84/130，扩展回归 240/720，其中 28 篇成文、44 篇保留来源。中文补样 29/40。自由改写 0/120，8 篇成稿都因事实问题清零。公开过的题目只用于回归，比较新方案要另留未见材料。
4. 本地训练和导出参数，核验训练配方、优化器和随机状态。用真实来源重放，按事实 4 分、解释 2 分、取舍 2 分、可读性 2 分逐篇计分。事实低于 3 分整篇记零。公布全部输入的得分、退回率和失败例子。不要只看训练损失和两道探针题。CI 只验证及推理，每次有需要时为本批次启动一个服务，批次结束后关闭服务、清理临时权重。

## 页面和发布

- 保留同色星云、粒子流光、阅读进度和文末的纵向分支。手机与桌面都要覆盖暂停、减少动态效果、键盘交互和无脚本阅读。图谱的共现关系要能找到共同事件。用只有品牌上榜、事件很少、没有事件三种真实窗口复测。
- 性能用相同文章与网络条件比较。[九次冷启动的原始结果](https://github.com/g5n-dev/ai-stack/blob/main/docs/benchmarks/release-20261230.json)中，首页就绪中位数约快 2.02 倍，默认图谱约快 1.85 倍，尚未达到 100 倍。
- 先检查现有采集和发布任务，避免同时触发同一批次。主分支推送默认沿用已有数据，定时采集或显式启用刷新才会抓取新稿。核对受保护检查对应的精确提交、发布清单、首页、文章列表、RSS、Pagefind、图谱、趋势和文末阅读树。对照采集前后的文件，分别统计新增文章、旧正文改动和来源元数据改动。保留原始证据不确定的旧文，避免无依据的批量重写。

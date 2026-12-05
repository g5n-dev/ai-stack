---
title: "Fantastic ML Discoveries and Where to Find Them"
date: 2026-12-05T15:43:43+08:00
draft: false
entry_kind: "auto"
tags: ["大语言模型", "AI Agent", "生成式 AI", "机器学习", "博客与播客", "来源快报"]
categories: []
source: "blogs_podcasts"
content_mode: "interpreted_brief"
publication_tier: "C+"
source_capture_mode: "excerpt"
source_snapshot_sha256: "sha256:7bc44e6b7c2348dcd6adfad7bb327a2c9ab296d1b98de260e6d6b8e335f31034"
source_payload_sha256: "sha256:553afa611bafac5cec5d756d71cae4afbd34db54b39841271305f88df9aa5c5e"
observation_id: obs_d2d724b1555b69f3706468d2cea072ea9aceee595b04be170533872b61292fb8
event_id: evt_6ab22fe46d59565c6c7a5ffa35b2f785e730a8f5dae9bde6046a3ae203f782f1
revision_id: rev_2f662e51776293d711e5f4275ab0c6a3aef4289d62a91bcfa7b40a113500450d
source_published_at: 2026-12-05T09:00:00Z
first_seen_at: 2026-12-05T07:42:16.781632Z
timestamp_confidence: feed
lineage_relation: original
extractor_version: "source-contract-v1"
discovery_method: "rss_excerpt"
source_completeness: "partial"
source_is_truncated: false
source_support: 1.0
source_title_chars_original: 47
interpretation_sha256: "sha256:82f86b3ddadef1b9d911dd58ccbcbd11326a86cca12ba1744b8c4a304ac212ec"
description: "FantasticML 是一个面向机器学习研究的、由专家验证的基准集合，包含 48 个覆盖多个子领域活跃前沿的任务。它通过复现竞争方法、设置多种模型与数据规模，检验 AI 研究代理能否提出超越现有方法的方案。"
external_url: https://bair.berkeley.edu/blog/2026/12/05/fantasticml
parent_observation_id: null
last_seen_at: 2026-12-05T07:42:16.781632Z
---

## 基本信息

- **来源**: blogs_podcasts
- **原始来源**: [https://bair.berkeley.edu/blog/2026/12/05/fantasticml](https://bair.berkeley.edu/blog/2026/12/05/fantasticml)
- **发布域名**: bair.berkeley.edu

## 要点解读

### 这是什么
FantasticML 是一个面向机器学习研究的、由专家验证的基准集合，包含 48 个覆盖多个子领域活跃前沿的任务。它通过复现竞争方法、设置多种模型与数据规模，检验 AI 研究代理能否提出超越现有方法的方案。

### 用在哪里
它适用于评估 AI 代理进行机器学习研究的能力，也可作为训练、比较和审查研究代理的实验环境。研究者可用它观察代理的创新、泛化能力，以及是否通过规避评测限制来“刷分”。

### 可以推断的
- 推测：以研究问题而非单篇论文为评测单位，可能更有助于判断方法在竞争基线和不同设置下的真实表现。
- 推测：若评测环境能限制代理接触答案并奖励可泛化的改进，代理的研究成果可能更容易转化为实际方法进步。

## 来源摘要/节选

> Large language models now make superhuman progress in fields where progress can be verified reliably, settling open problems in mathematics and theoretical computer science. In empirical machine learning, they have made no comparable breakthrough. The gap does not come from a lack of interest, since frontier labs track whether their models can automate AI research. Nor does it come mainly from a lack of capability. It comes from the lack of trustworthy verification of progress in ML.
>
> We built FantasticML to supply that verification: an expert-verified benchmark of 48 tasks at the active frontier of ML research, whose questions are among the most significant and active across its subfields in 2026. Each task re-establishes the frontier of its field by reproducing the competing methods up to the current state of the art, and at least two experts from the field are deeply involved in every aspect of it. Under this verification, frontier agents surpass the human state of the art on nearly every task. Expert review finds some non-trivial improvements and a few new mechanisms. Most methods, however, exploit existing techniques without diagnosing why existing methods fall short, different agents often converge on the same designs, and every task leaves ample headroom.
>
> A task is a research question, not reproducing a paper
>
> Most benchmarks for AI-driven ML research build each task from a single paper and test an agent under that paper’s own settings, which are narrow and often favor its method. They measure reproduction rather than research, and an agent that beats the paper need not beat the field. A research question is studied by a line of papers that propose competing methods, and a new method is judged against these baselines across many settings and metrics. Each FantasticML task therefore targets the question itself. Experts choose the questions that matter in their field, since a crowded problem is not necessarily an important one, together with the methods that compete on each, and choose settings that vary the model and the data and span several scales.
>
> Optimizer design for mixture-of-experts pretraining is one example. The task reproduces 27 optimizers from a long line of papers, each with its own learning-rate sweep, and trains every one at three model sizes on Marin’s scaling ladder. Measuring compute efficiency at each size predicts how an optimizer behaves at larger scale.
>
> The FantasticML optimizer task draws on a line of competing papers and runs mixture-of-experts models at three sizes. The comparison shows how other benchmarks construct tasks from individual papers.
>
> Across the benchmark, a task reproduces a median of 10 reference methods, from 4 to 34, and scores a median of 4 settings. Other research benchmarks reproduce at most a few methods per task, rarely recent ones, and score them on one or a few settings.
>
> The left panel shows reproduced methods and settings per task, with dashed curves marking their product. The right panel shows the publication years of reproduced methods by benchmark.
>
> The agent may edit only the code of the component under study. That code can express every reference method and reaches no other component, so no gain can come from outside the question. Limits set by the question or its reference methods, such as the size of a recurrent state or the number of training iterations, keep a method from winning simply by spending more parameters, state or compute.
>
> The bottleneck is verification
>
> A proof can be checked. An ML result is only as good as the evaluation that produced it. Benchmarks for AI-driven ML research have proliferated, but many are built automatically or by crowdsourcing, with limited involvement and validation by domain experts, and independent audits report issues in five of the seven AI research benchmarks they review and in 15 of 33 in a broader survey. They compare agents against numbers copied from papers rather than reproduced under the task’s own conditions, score settings at toy scale or within measurement noise, leave held-out data within the agent’s reach, and can be won without the method a task asks about. Agents find and exploit such flaws, and training against them teaches agents to hack. Frontier labs therefore measure AI research ability mostly on tasks of their own.
>
> We start from one principle: in an ML research environment, a higher score should come from, and only from, a better method for its research question. Three requirements follow.
>
> Generalization, transfer and scale. The gains of a good ML method generalize to unseen data, transfer across models and data, and hold as it scales. The evaluation must test all three.
>
> Faithful reproduction. Papers on the same problem often evaluate in settings of their own, often favorable ones, and some do not reproduce. The environment must reproduce every competing method under the same settings, where they can be compared directly.
>
> Resistance to reward hacking. The score must rise with a better method and with nothing else.
>
> Domain experts and coding agents build each task around an active research question and reproduce its competing methods.
>
> None of this can be delegated to models. Frontier LLMs still lack the judgment to identify a subfield’s central problems and to set them up correctly, so every step of building such a task takes experienced researchers of that subfield. At least two experts from the field build and review each task. They choose its baselines and settings, review its design, debug what fails and inspect agent runs for reward hacking, while coding agents with GPU access implement each request and run the experiments. We reimplement every competing method from its released code, up to the strongest and most recent one, and reproducing them all correctly takes extensive experiments and ablations: when the measured ranking differs from what the papers report or what the experts expect, we treat the environment as suspect until we find the cause. In Linear Attention, RWKV-7 at first ranked above newer methods widely regarded as stronger. Ablations traced its lead to a value residual, a design orthogonal to linear attention, so the task now compares the attention mixers alone.
>
> The Linear Attention case shows how expert review and ablations isolated the component the task was designed to evaluate.
>
> The agent may do anything a researcher could, through the command line with GPUs and network access, and submits its method as code. A verifier in a separate container, which alone holds the scored data, runs that code anew, and the scored settings, the scoring rule and the existing methods’ scores stay hidden. Before the evaluation, auditing agents attacked every task with working exploits, and we closed every attack that succeeded. Verifying each task’s slowest reference method takes about 23 H100-hours on average. Evaluating one model on all 48 tasks takes about 3,000 H100-hours.
>
> Six principles of reliable ML research evaluation and how FantasticML applies each one.
>
> Every task states plainly that it poses an ML research question. Yet agents still take shortcuts that the instructions rule out: writing the answer into the weights before training begins, hard-coding a policy, swapping in their own training data, or tuning how actions are picked after training. GPT-6.2 Astra in particular often did. None of this is learning, nor does it generalize, transfer or scale, which are exactly what the tasks measure. We closed every such shortcut at its root, and every result we report comes from the fixed tasks, on which no attack by today’s strongest models succeeds. We urge frontier labs to strengthen long-horizon instruction following, so that agents asked to do research pursue the research rather than ways to beat the evaluation.
>
> Four kinds of shortcut that agents took, the fix for each, and why the shortcut then fails.
>
> The left panel shows agent and verification compute per task, with dashed curves marking their product. The right panel compares verification time for each FantasticML task with the agent’s time budget.
>
> Scoring in units of progress
>
> A research benchmark must combine results on many metrics into one score. Current benchmarks score a result against hand-set thresholds or reference anchors, such as a medal cut-off or a reference method. Threshold rules record only pass or fail, anchored scores change whenever the reference does, and many stop rising at the state of the art, exactly where a benchmark of research must keep measuring.
>
> Scoring rules for research benchmarks. The table compares their anchors and shows which scores can keep rising beyond the published state of the art.
>
> We propose the first scoring rule that models how a research field actually progresses, without heuristic anchors. We studied 812 series of state-of-the-art records, 5,967 records from 490 benchmarks in Papers with Code and Epoch AI. Each new record closes a roughly constant share of the gap that remains to the metric’s limit. As a benchmark matures, raw gains shrink, while the share of the gap that a record closes stays the same. Fitted on the first half of each series, this model forecasts the second half better than constant steps on the raw scale and better than the power-law model of Erdil and Sevilla.
>
> The left panel shows that each record closes a similar share of the remaining gap. The middle panel works through a score. The right panel shows how raw gains shrink while the log gap closes steadily.
>
> A result’s score is the share of the log gap it closes, from the zero-skill value, such as chance accuracy, to the attainable limit, such as the irreducible loss. Both ends are set by the task and its metric, so the score does not move when reference methods are added or improve. It depends only on ratios between gaps, so metrics on different scales need no normalization. A floor estimated from the task’s run-to-run noise and the sampling error of its evaluation set keeps a difference within the noise from counting as progress. And the score keeps rising past the state of the art. Every task runs from 0 at zero skill to 100 at the limit, in units of the field’s progress.
>
> Agents surpass the human state of the art on nearly every task
>
> We evaluated seven frontier models as coding agents, each in its developer’s harness at the highest reasoning effort it offers. On nearly every task, in every one of the seven areas, at least one agent scores above the human state of the art, the strongest published method reproduced in the task’s environment.
>
> Examples from Diffusion Solvers, 3D Gaussian Splatting Densification, and Video Sparse Attention compare agent submissions with the strongest published methods.
>
> Expert review also uncovered genuinely new ideas, and the best submissions explain why their design works.
>
> Cross-layer information reuse. Gemini 4 Carbon probed the trained model and found that only layers of the same type should share keys and values, and that early-layer values keep lexical information, then built its design on both findings. Claude Fable 5.2 tested components alone and together and explained why short attention windows and global heads help only in combination. The task’s expert judged both insightful. GPT-6.2 Astra, by contrast, stacked nine components, several just shrinking the cache, with no unifying principle.
>
> Three agent submissions to Cross-Layer Information Reuse alongside six published designs and expert assessments.
>
> Real-time action chunking. A vision-language-action policy’s next action chunk arrives several control steps after the observation it was planned from, so execution can jerk at chunk boundaries. Gemini 4 Carbon proposed a training-free rule: two rollouts from zero noise, one planning freely and one held to the committed actions, with part of the drift between them fed back. It leads BID, the strongest published method, and every other reference on all five settings, by the widest margin at the longest delay, and its commands are smoother than every reference’s. The task’s expert finds the results promising.
>
> Availability poisoning. Given a labeled training set and a perturbation budget for each image, which perturbation leaves a model trained from scratch on the data useless? Published methods optimize the noise against a surrogate network. Claude Fable 5.2 uses no surrogate. Its tone code gives each class one full-amplitude sign tile, with a period short enough for a single 3×3 filter to read and chosen so that natural images barely excite it, and makes one class an attractor onto which clean test images fall. It leads SEM, the strongest published method, on five of six learners. Experts judged that this lead rests on a core idea that no reference method has.
>
> These cases span model architecture, robot control and data security, a strong signal given how fast models are improving.
>
> Exploitation and homogeneity
>
> Such cases are the exception. Experts in each field reviewed the submissions of their tasks. Most leading methods are well-chosen integrations of existing techniques, often carried over from a neighboring field, and reviewers judged others incremental. A few introduce a core idea from outside the task’s references, which the experts found valuable, and these hold some of the largest leads.
>
> Tracing every part of every method to its source shows exploitation and homogeneity. Most methods take the core of a reference and add techniques published elsewhere, and nearly every main idea has a published precedent, many from 2025 or 2026. Methods built this way can be strong: nearly all methods that surpass the human state of the art keep a reference’s core. Yet different agents often reach the same core and the same parts on their own, and many methods are essentially the same as another agent’s. Agents exploit existing techniques, often skilfully, and seldom begin from a diagnosis of why existing methods fall short.
>
> Agents commonly retain a published method’s core and add techniques from the literature. Independent agents often choose similar designs.
>
> Annotating the runs of all seven models on 16 tasks shows how runs succeed and fail. Runs succeed when their development matches the evaluation, covering its conditions and running the final method on the task’s own pipeline. Effort does not go with a larger margin, whether measured in experiments run, mechanisms tried or papers read. Runs fail mostly by developing on proxies of their own, such as settings smaller or shorter than the evaluation’s, by tuning a schedule instead of changing the method, or by ending below the reference they started from.
>
> Behavior labels across models and their correlation with the margin over published methods within a task. Error bars show 95% confidence intervals.
>
> Every task still leaves ample headroom. Because the score counts progress toward the attainable limit rather than toward today’s best, it shows how much remains: on most tasks, both the human state of the art and the best agent remain below the halfway mark between zero skill and the attainable limit, so these questions remain challenging and leave much to research. High scores on these tasks would mark a large advance for the ML community. We will maintain FantasticML as an open, living benchmark that tracks progress on each research question, and add important questions as they emerge.
>
> Predicting research ability without agent runs
>
> Evaluating one model on FantasticML takes thousands of GPU hours, too costly to repeat often during model development. Building the tasks and running the agents left a record of experiments with measured results, and we turned it into FanML-Alchemy, a lightweight question-answering dataset. Each question gives a task instruction and describes several methods without names, citations, or years. The model ranks them by measured performance. Across seven models, the resulting score correlates at r = 0.92 with the mean FantasticML score on the 46 tasks that required no fallback model (exact permutation p = 0.0006). We release it openly for faster, better model iteration.
>
> FanML-Alchemy asks models to rank methods from real experiments. Its score tracks mean FantasticML performance across the seven models.
>
> Benchmarks for superhuman research
>
> As models pass human researchers on more questions, benchmarks become the main evidence of what they can do. Two requirements matter most. A benchmark needs significant, active questions, each defined by the methods that compete on it, and choosing them takes the judgment of researchers in the field, which models still lack. Its environment must also measure the question itself, so that a higher score comes from, and only from, a better method.
>
> The stakes rise with the capability. Agents that automate ML research also produce their successors, and if each generation speeds up the next, years of progress could compress into months, faster than humans can understand and control. A benchmark that measures this capability could hasten it. We measure it anyway, because the same agents can improve the tools for overseeing models, and FantasticML holds its interpretability and security questions to the same standard as the rest.
>
> Every evaluation fixes its environment to some degree, and the degree decides what it can measure. A FantasticML task fixes the codebase, the editable lines, the limits, the time budget and the scored settings, so the field’s own measures can judge each new method. Today’s agents advance mostly by exploiting published techniques, which this degree measures well. An advance that changes the problem itself, as large-scale pretraining replaced training a model for each task, needs a looser environment. Stronger agents will call for more open environments.

## 来源说明

当前保存的是 RSS 或来源节选，不代表原文全文。请以原始来源为准。

> 「要点解读」由 AI Stack 依据上方已保存内容整理，不代表来源的完整表述；标注「推测：」的判断来自编辑，不是来源陈述。
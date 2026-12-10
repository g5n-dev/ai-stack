---
title: "Reasoning system guides LLMs to choose the best problem-solving strategy"
date: 2026-12-10T14:52:45+08:00
draft: false
entry_kind: "auto"
tags: ["大语言模型", "机器学习", "Research", "Computer science and technology", "Artificial intelligence", "Machine learning", "Algorithms", "Laboratory for Information and Decision Systems (LIDS)"]
categories: []
source: "blogs_podcasts"
content_mode: "source_brief"
publication_tier: "C"
source_capture_mode: "excerpt"
source_snapshot_sha256: "sha256:d7ffdca898910615631cc18f57ad39914a6df5589e73f02b648905a3a859954b"
source_payload_sha256: "sha256:74b0d1e01378a694ebe6ff3b3fb3526045ca164cf271885112729f6f657f20f2"
observation_id: obs_fc1290c87b37f21e449e8d15d266f40fc167e0f0cb740f4b7debd457de61e8c3
event_id: evt_449e4c6d4c5fe14d1cfc04b911258d4fc48d05c92308fb2a90196e523130e257
revision_id: rev_9cc8c87e65273a19f45ff8700fd28d9b062306c702f2b6debcee6bf57295d4a7
source_published_at: 2026-12-10T05:00:00Z
first_seen_at: 2026-12-10T06:51:35.961241Z
timestamp_confidence: feed
lineage_relation: original
extractor_version: "source-contract-v1"
discovery_method: "rss_excerpt"
source_completeness: "partial"
source_is_truncated: false
source_support: 1.0
source_title_chars_original: 72
description: "当前保存的是 RSS 或来源节选，不代表原文全文。请以原始来源为准。"
external_url: https://news.mit.edu/2026/reasoning-system-guides-llms-choose-best-problem-solving-strategy-1210
parent_observation_id: null
last_seen_at: 2026-12-10T06:51:35.961241Z
---

## 基本信息

- **来源**: blogs_podcasts
- **原始来源**: [https://news.mit.edu/2026/reasoning-system-guides-llms-choose-best-problem-solving-strategy-1210](https://news.mit.edu/2026/reasoning-system-guides-llms-choose-best-problem-solving-strategy-1210)
- **发布域名**: news.mit.edu

## 来源摘要/节选

> A new system enables large language models (LLMs) to more effectively solve complicated, real-world problems, by helping the model choose the right tool for the task at hand.
>
> For instance, while an LLM may use textual reasoning for some tasks, like generating document summaries, it could more effectively tackle others, like multistep robot planning tasks, using a specialized optimization solver.
>
> Developed by researchers at MIT, Harvard, and the MIT-IBM Computing Research Lab, this automatic reasoning system guides the LLM to select the right solving strategy, such as optimization, format the problem correctly for that method, and then, if necessary, use a solver to generate a solution.
>
> “Rather than trying to build one all-powerful LLM that remembers everything and can answer every question, we think a better way is to ask foundation models to use the right mathematical and engineering tools for each domain,” says senior author Chuchu Fan, an associate professor in the MIT Department of Aeronautics and Astronautics (AeroAstro) and a principal investigator in the MIT Laboratory for Information and Decision Systems (LIDS).
>
> The new system learns to adaptively select the best solving strategies based on problem descriptions, rather than relying on fixed templates that can constrain an LLM’s reasoning and hamper accuracy.
>
> When tested using realistic problems from dozens of domains, the system improved the average accuracy of LLMs by more than 34 percent. It also enabled LLMs to better solve unseen problems in unfamiliar domains.
>
> In the long run, this reasoning system would help LLMs utilize powerful engineering tools for intricate and elaborate problems, such as planning interdependent tasks for factory robots or coordinating deliveries across multiple locations.
>
> Fan is joined on the paper by lead author Yilun Hao, an AeroAstro graduate student; Ruixiao Yang, an AeroAstro graduate student; Hudson Hilal, an MIT undergraduate; Yongchao Chen PhD ’26 (jointly at MIT and Harvard); and Kaizhi Qian, Yada Zhu, and Yang Zhang of the MIT-IBM Computing Research Lab. The research will be presented at the Conference on Neural Information Processing Systems.
>
> Strategic solutions
>
> While LLMs have demonstrated exceptional natural language reasoning capabilities, some challenging problems may require specialized mathematical solvers or planning software to find better solutions.
>
> “These solution paradigms provide different computational capabilities. For LLMs to do this kind of reasoning, the challenge is to first choose an appropriate solving paradigm and then formulate the problem correctly within that solving paradigm,” Hao explains.
>
> This is especially hard for LLMs because the right computational approach may not be obvious from the problem description, and the problem description may not provide enough explicit information. For instance, the objectives and constraints in an optimization problem could be muddled by implicit language.
>
> In addition, there are many types of solution software, from planning frameworks to mathematical solvers, and some problems could be solved using multiple tools.
>
> To help LLMs tackle challenging problems using the best solution strategy, the MIT researchers developed a multistep reasoning system called AlgoPilot.
>
> The system’s first component, known as SteerLLM, reads the input problem and determines which of five solution paradigms to use, including natural language, code generation, and three types of engineering solvers. SteerLLM also decides whether additional guidance is needed to effectively formulate the problem, based on how complicated the formulation is.
>
> “Guidance is often needed for more complex problems, but for simpler problems that could be easily solved with textual reasoning or simpler code writing, guidance can drive up the computational costs or even disrupt the model’s reasoning process,” Hao explains.
>
> When guidance is needed, the second component, GuideLLM, generates step-by-step directions to formulate the problem using templates that include all the necessary information for that solution method.
>
> In a sense, GuideLLM provides a “recipe” for how to summarize and encode the decision variables, objectives, and constraints from the problem’s description so it can be solved using a mathematical formula or engineering tool.
>
> Then the third component, ExecuteLLM, takes the guidance and problem description, formulates it for the given solution method, and executes the solver to output the solution.
>
> To keep the computational costs of their system low, the researchers used small models for SteerLLM and GuideLLM, which they finetuned for their respective tasks.
>
> The biggest challenge came when finetuning GuideLLM. The researchers wanted the model to produce guidance that contained all useful information for problem formulation in each domain. This required them to carefully inspect training examples to eliminate useless information and filter for the most effective guidance.
>
> Capturing the essentials
>
> When tested on 13 benchmark datasets covering 66 unique problem domains, AlgoPilot improved the average accuracy of an LLM from about 38 percent to 72 percent. In addition, it outperformed a state-of-the-art LLM prompting method by nearly 12 percent.
>
> They also tested its ability to generalize by paraphrasing the problem descriptions and evaluating AlgoPilot using unseen domains and benchmark datasets. Their method still outperformed baselines by a significant margin.
>
> Importantly, AlgoPilot learns to select the best solution method despite how problems are originally categorized.
>
> In addition, the researchers found they could transfer the SteerLLM and GuideLLM modules to different LLMs for execution and see significant gains in performance.
>
> “That shows that AlgoPilot captures the underlying essentials of the problem-solving process. For real-world applications, this is useful because it could be easier to adapt the system to other types of tasks and models without another round of data collection or retraining from scratch,” Hao says.
>
> Next, the researchers plan to enable AlgoPilot to perform multi-round problem-solving and use multiple solution paradigms to tackle especially thorny problems. They are also applying these techniques to visual reasoning and planning problems.
>
> This research was supported, in part, by the MIT-IBM Watson AI Lab, now the MIT-IBM Computing Research Lab.

## 来源说明

当前保存的是 RSS 或来源节选，不代表原文全文。请以原始来源为准。

> 本页只呈现已保存的来源证据，不包含基于缺失正文的扩展推断。
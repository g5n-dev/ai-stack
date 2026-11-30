---
title: "A new model helps AI and humans team up effectively"
date: 2026-11-30T16:16:53+08:00
draft: false
entry_kind: "auto"
tags: ["AI Agent", "机器学习", "Prompt 工程", "Research", "Computer science and technology", "Artificial intelligence", "Machine learning", "Human-computer interaction"]
categories: []
source: "blogs_podcasts"
content_mode: "interpreted_brief"
publication_tier: "C+"
source_capture_mode: "excerpt"
source_snapshot_sha256: "sha256:e2922de395a6bad4c6c4bbcfcfbdaf8970a941e5aafa887f24f9ae7e846d354c"
source_payload_sha256: "sha256:f04510e0147709cfb21820bdec6cdbc55520bb6472cb2b788390a2e344e97cc4"
observation_id: obs_8d9145221ffc47cf2740586e6b54bee8102956f14dee86592b0a2bc54744d6bb
event_id: evt_186f11199ea93b84a5b861c38a68871581e0d94eeddf6338269fdae8e29cc70f
revision_id: rev_629e1993810b33daa7d8ff5911eb693f29e286a935f7786943acba14acb7c7bc
source_published_at: 2026-11-30T05:00:00Z
first_seen_at: 2026-11-30T08:15:45.704699Z
timestamp_confidence: feed
lineage_relation: original
extractor_version: "source-contract-v1"
discovery_method: "rss_excerpt"
source_completeness: "partial"
source_is_truncated: false
source_support: 1.0
source_title_chars_original: 51
interpretation_sha256: "sha256:d072479599ff37fcbcf09b13bce42e3d260a06b1dd991d524a18e67419aaa56b"
description: "这项研究提出一个建模框架，分析人类与 AI 协作时为何有时提升决策准确率、有时反而降低表现。它重点关注人类重复计算已有信息，以及对 AI 过度信任或信任不足这两类偏差。"
external_url: https://news.mit.edu/2026/new-model-helps-ai-and-humans-team-up-effectively-1130
parent_observation_id: null
last_seen_at: 2026-11-30T08:15:45.704699Z
---

## 基本信息

- **来源**: blogs_podcasts
- **原始来源**: [https://news.mit.edu/2026/new-model-helps-ai-and-humans-team-up-effectively-1130](https://news.mit.edu/2026/new-model-helps-ai-and-humans-team-up-effectively-1130)
- **发布域名**: news.mit.edu

## 要点解读

### 这是什么
这项研究提出一个建模框架，分析人类与 AI 协作时为何有时提升决策准确率、有时反而降低表现。它重点关注人类重复计算已有信息，以及对 AI 过度信任或信任不足这两类偏差。

### 用在哪里
该框架可用于放射科医生辅助诊断、房地产从业者评估房价等 AI 辅助决策场景。它也能帮助设计人机界面、调节信任水平，并针对协作者的知识缺口训练 AI 模型。

### 可以推断的
- 推测：在人机协作产品中，界面除了展示 AI 建议，也可能需要呈现模型的不确定性，帮助使用者判断建议是否提供了真正的新信息。
- 推测：AI 部署评估不应只看模型单独表现，还需要检查人类是否误把 AI 对自身判断的重复当成了额外证据。

## 来源摘要/节选

> Even the most capable AI assistant won’t improve the accuracy of a human decision-maker if the human doesn’t realize the AI is telling them something they already know. In fact, this misunderstanding can hurt the team’s performance.
>
> That’s a key finding from a new MIT study that explored how humans can effectively collaborate with AI assistants, like radiologists who consider AI recommendations when making diagnoses or real estate agents who use AI to evaluate housing prices.
>
> The researchers built a modeling framework that captures how a human’s behavioral biases and an AI model’s underlying mechanisms jointly determine the outcome of their collaboration.
>
> Their framework shows that human-AI teams can underperform if the human is unaware that the AI is reinforcing their beliefs — especially if those beliefs are incorrect. Performance can also be hindered if the human overreacts or underreacts to the AI’s information because they place the wrong level of trust in the model.
>
> Taking their model a step further, the researchers applied this framework to identify when certain interventions will improve performance, such as designing the right human-AI interfaces to calibrate trust.
>
> For instance, the framework could be used to pinpoint situations where a radiologist would be likely to assume their incorrect diagnosis is verified because the AI agrees with them. In this case, the interface could surface the model’s uncertainty to the radiologist and prompt them to seek other information sources.
>
> The framework can also guide the development of AI models that are trained to compensate for the knowledge gaps of their human collaborators.
>
> “We are interested in situations where humans and machines, together, can be better than either one alone, and that is inherently about effective collaboration. Our framework can be used to understand when your human-AI team is going to benefit from the assistance or when it is going to impair performance, but it can also be used to feed back into the way people design these systems,” says Dan Huttenlocher, dean of the MIT Schwarzman College of Computing, the Panasonic Professor of Electrical Engineering and Computer Science (EECS), and a co-author of this study.
>
> He is joined on the paper by lead author Dingwen Kong, an EECS graduate student in the Laboratory of Information and Decision Systems (LIDS) at MIT; Liang Lyu, an EECS graduate student in LIDS; Saurabh Amin, professor of civil and environmental engineering, co-director of the MIT Operations Research Center, and a principal investigator in LIDS; Amine Bennouna PhD ’24, a former MIT postdoc who is now an assistant professor at Northwestern University; and Asu Ozdaglar, deputy dean of academics for the MIT Schwarzman College of Computing, department head of EECS, and a principal investigator in LIDS. The research will be presented at the Conference on Neural Information Processing Systems.
>
> A clean framework
>
> Whether AI assistance helps human decision-makers in practice remains an open question.
>
> While exploring the scientific literature, the researchers found studies where AI assistance improves accuracy, others where it degrades performance, and many where it led to no improvements.
>
> “There was no clean modeling framework that allows us to accurately understand and map the conditions under which AI might hurt the collaboration, or when it could increase the accuracy of the team,” Amin explains.
>
> So, the researchers set out to develop one.
>
> In AI collaboration, the human and model each hold some information only they know. A human radiologist possesses expertise diagnosing fractures from X-rays based on training and clinical experience.
>
> On the other hand, the AI assistant has knowledge of edge cases or patients with rare characteristics the radiologist may have never encountered in practice.
>
> “To collaborate effectively, the human needs to combine these two information sources to make a final decision,” Kong says.
>
> The researchers zeroed in on two forms of human behavioral bias that interfere with that combination process.
>
> The first, correlation neglect, occurs when the human is unaware of how much overlap exists between the information the AI is providing and their own knowledge. This can cause the human to double-count this shared evidence.
>
> “If the AI is just repeating to you exactly what you are thinking, it will reinforce your belief without any true, new evidence. It is just an echo chamber, and you become more convinced it is telling you the right thing when it might not be,” says Bennouna.
>
> The second form of bias is the human’s tendency of over-trust or under-trust in the model because they are not fully aware of its true capabilities.
>
> Effective AI deployment
>
> The researchers developed a framework to capture the ways in which these two forms of bias, along with the underlying mechanisms of the model, determine how well the team performs.
>
> The framework shows that when correlation neglect is high and there is a lot of overlap between information the human and AI possess, the team will perform worse than either would on their own. Performance suffers more if the AI is more capable, since it provides stronger evidence to reinforce the human’s beliefs.
>
> Interestingly, the researchers found that some undertrust in the AI can counteract correlation neglect and improve the team’s performance.
>
> “We can calibrate the trust level in an optimal way to account for these misspecifications and make the system work more effectively,” Ozdaglar adds.
>
> For instance, in a situation where the framework identifies a high level of correlation neglect, one could warn the human collaborator about the AI to reduce their trust level. In situations with a low level of correlation neglect, one could encourage the human to use AI to increase their trust in the system.
>
> The framework could also inform the development of AI models specifically designed to boost team performance. It shows engineers when they should train a model using examples that differ from a human collaborator’s expertise in a particular application.
>
> The researchers applied their framework to a real-world case study, in which participants answered multiple choice questions about physics, math, and moral quandaries, with and without the help of AI.
>
> They found that the level of information overlap between the model and human varies widely, and that more capable models had less overlapping knowledge with humans. For instance, the participants tended to know less about physics equations than a powerful AI model did, but they had more knowledge about human morals.
>
> “Conceptually, they both have low overlap values, but for very different reasons,” Lyu says.
>
> While AI assistance improved the participants’ accuracy overall, the researchers found that study participants generally underutilized AI models in situations where they could improve team performance. Calibrating the humans’ level of trust boosted team performance by 2.6 percentage points, with higher gains when a model is more capable.
>
> Moving forward, the researchers want to continue expanding their framework and evaluate it in more domains, including AI-assisted diagnosis by radiologists.
>
> “This is a very first step in understanding how AI should be designed and deployed in a way that helps humans flourish and make better decisions,” says Ozdaglar. “We want AI to be a general-purpose technology, but there are some interventions that are needed based on the task at hand and the domain we are working in. Where you deploy matters and with AI, one size does not fit all.”

## 来源说明

当前保存的是 RSS 或来源节选，不代表原文全文。请以原始来源为准。

> 「要点解读」由 AI Stack 依据上方已保存内容整理，不代表来源的完整表述；标注「推测：」的判断来自编辑，不是来源陈述。
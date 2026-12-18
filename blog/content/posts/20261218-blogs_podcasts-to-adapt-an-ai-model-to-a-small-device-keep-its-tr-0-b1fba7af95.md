---
title: "To adapt an AI model to a small device, keep its training notes concise"
date: 2026-12-18T20:42:03+08:00
draft: false
entry_kind: "auto"
tags: ["大语言模型", "机器学习", "Prompt 工程", "Research", "Artificial intelligence", "Mobile devices", "Energy", "Computing"]
categories: []
source: "blogs_podcasts"
content_mode: "interpreted_brief"
publication_tier: "C+"
source_capture_mode: "excerpt"
source_snapshot_sha256: "sha256:effb312631fafb820f880ac0d0336ecfd266efb31f8eafa3db128147c0d49fc3"
source_payload_sha256: "sha256:900e4ec5b11923ee8ca9314c9c35cf0674e140abbf3d63eb210b95efa80c1677"
observation_id: obs_b1fba7af952dba661b6832dcef56552fe538b22b3ed455826bdc11f9ed0a8968
event_id: evt_f252dd95350d1e200783768b19d75b1de264dc36d9df22c0b6436e5629408a6a
revision_id: rev_a68a36bdc1759ef9e9dd55f433729f68e8a3f1ba6637afde0a3d0f4af0ec6f98
source_published_at: 2026-12-17T21:00:00Z
first_seen_at: 2026-12-18T12:41:04.520897Z
timestamp_confidence: feed
lineage_relation: original
extractor_version: "source-contract-v1"
discovery_method: "rss_excerpt"
source_completeness: "partial"
source_is_truncated: false
source_support: 1.0
source_title_chars_original: 71
interpretation_sha256: "sha256:83fe0bfef1a099d7cdf5a6d156f6a73f3c263ec00fdb931643cb633346700a3e"
description: "MIT CSAIL 与哈佛大学团队提出低内存激活秩子空间方法 LARS，通过压缩模型训练中的中间激活存储，减少参数高效微调（PEFT）的内存占用。其相较领先的 PEFT 方法，在 GPU 上使用约 77% 的内存，在 CPU 上约为 53%，但精度可能略低于 LoRA。"
external_url: https://news.mit.edu/2026/to-adapt-ai-model-to-small-device-keep-training-notes-concise-1217
parent_observation_id: null
last_seen_at: 2026-12-18T12:41:04.520897Z
---

## 基本信息

- **来源**: blogs_podcasts
- **原始来源**: [https://news.mit.edu/2026/to-adapt-ai-model-to-small-device-keep-training-notes-concise-1217](https://news.mit.edu/2026/to-adapt-ai-model-to-small-device-keep-training-notes-concise-1217)
- **发布域名**: news.mit.edu

## 要点解读

### 这是什么
MIT CSAIL 与哈佛大学团队提出低内存激活秩子空间方法 LARS，通过压缩模型训练中的中间激活存储，减少参数高效微调（PEFT）的内存占用。其相较领先的 PEFT 方法，在 GPU 上使用约 77% 的内存，在 CPU 上约为 53%，但精度可能略低于 LoRA。

### 用在哪里
该方法面向内存和算力有限的边缘设备，例如智能手表、树莓派 5、工厂设备与机器人，支持本地微调和长上下文处理，减少对云端计算的依赖。它还可与注意力优化、冻结部分网络层及量化方法结合，进一步降低内存与能耗。

### 可以推断的
- 推测：在长文本或持续数据流场景中，内存占用随上下文增长而增加，LARS 的节省优势可能更明显。
- 推测：对于同时关注响应速度、隐私和能耗的本地部署，LARS 可能比单纯减少可训练参数更符合实际需求。

## 来源摘要/节选

> Imagine trying to run artificial intelligence models directly on a device with very limited computing power, like a smartphone or health wearable. It needs to respond in real-time, so instead of training it in the cloud, you have to do that on-device, where it takes up many gigabytes (GBs). The likely result is an out-of-memory error.
>
> To make training more efficient, engineers have often used a technique called “parameter-efficient fine-tuning” (PEFT). It tweaks only a fraction of a model’s parameters — the values that capture patterns learned when taking in data — under the assumption that fewer updates mean less memory usage. But that’s not exactly the case, according to new research from a team at MIT’s Computer Science and Artificial Intelligence Laboratory (CSAIL) and Harvard University.
>
> The issue, the argue, is that the models write out all their mental notes during training. As a large language model (LLM) is learning from different data, it uses something called “intermediate activation storage” to essentially describe its extensive calculations in a hidden place. During these moments, memory usage peaks sharply, so CSAIL engineers developed the “Low-memory Activation Rank Subspace” (LARS) method, which pools those details into something more concise, instead of stashing every calculation. The approach uses only 77 percent of an LLMs’ memory footprint on GPUs, and about 53 percent on CPUs, compared to top PEFT techniques.
>
> “Imagine you’re attending a lecture,” says Irene Tenison, MIT electrical engineering and computer science (EECS) PhD student and CSAIL researcher. “And instead of summarizing what you’ve learned by transcribing it all, you recap it in a couple of sentences. That’s basically what LARS is doing to help us run AI on tiny devices. After all, models are fine-tuning their parameters more efficiently, but the hardware they rely on has memory limits, which we don’t upgrade as often.”
>
> Tenison adds that LARS could be helpful when you want an on-device LLM to analyze long contexts. For example, if you’re wearing a fitness watch, you may want it to analyze your heart rate over the span of a few minutes. On a tiny device, this is challenging because of memory limits, but CSAIL’s approach could make that kind of intelligence possible directly on your hardware.
>
> LARS might also be useful in tracking different units in a factory in real-time, one day. That way, AI models can oversee workflows without relying on the cloud to process all their data. Likewise, this more-efficient training approach could potentially help a robot process its surroundings locally.
>
> Memory (and energy) saved
>
> To better understand how much memory LARS saves, Tenison and her colleagues tried their method on Raspberry Pi 5, a small edge computing device with an 8 GB limit. They used LARS and top PEFT approach, “LoRA,” to adjust an LLM’s parameters (also called fine-tuning), where their approach saved 9 percent more memory at a 128,000 context length. Notably, savings increased with context length.
>
> When the team asked LLMs to answer more-detailed questions on chips with more memory available, the researchers noticed a subtle trade-off. LARS saved significantly more GBs than all baselines, but was slightly less accurate than LoRA. Fittingly, MIT CSAIL’s approach saved the most GBs and performed the most competitively on long-context prompts, where it had to summarize detailed information. Across all questions, LARS saved about 10 GB more than its leading baseline on high-performance NVIDIA GPUs, and on less-powerful AMD CPUs, it saved twice as much memory.
>
> But LARS’ memory efficiency also has a downstream effect on energy consumption, as Tenison and her coauthors later found out. They tasked an LLM with short, intermediate, and long prompts on a CPU and observed that their method used roughly 88 percent the amount of power and energy of comparable baselines. “The data we’ve collected so far shows LARS may be a more sustainable LLM fine-tuning approach,” says Tenison.
>
> Shrinking the memory footprint even further
>
> To maximize memory savings, MIT CSAIL’s method can be combined with approaches that address other parts of the training process, or the ways it completes prompts.
>
> For instance, tools that optimize attention mechanisms — basically, which parts of a prompt a model focuses on, or how the prompts are processed within the kernels — or freeze certain layers processing the data, or partly or fully quantize a model, are compatible with LARS. This is because other tools don’t address models’ intermediate, hidden calculations.
>
> “These approaches are actually complementary,” says Tenison. “We think that if you use them in tandem, you’ll save even more energy.”
>
> The project was introduced in a paper that was presented at the Asia-Pacific Chapter of the Association for Computational Linguistics in November. Tenison authored it with several MIT CSAIL colleagues: Stella Ahn ’25, SM ’26; visiting researcher and Harvard student Miriam Kim; Broad Institute of MIT and Harvard researcher Ebtisam Alshehri; and senior author Lalana Kagal, who is a principal research scientist at CSAIL.

## 来源说明

当前保存的是 RSS 或来源节选，不代表原文全文。请以原始来源为准。

> 「要点解读」由 AI Stack 依据上方已保存内容整理，不代表来源的完整表述；标注「推测：」的判断来自编辑，不是来源陈述。
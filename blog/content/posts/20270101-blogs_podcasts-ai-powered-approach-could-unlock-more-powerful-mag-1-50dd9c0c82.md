---
title: "AI-powered approach could unlock more powerful magnets for fusion energy"
date: 2027-01-01T02:44:32+08:00
draft: false
entry_kind: "auto"
tags: ["强化学习", "Fusion", "Superconductivity", "Magnets", "Computer modeling", "Materials science and engineering", "Energy", "博客与播客"]
categories: ["模型与学习", "科学与行业应用"]
source: "blogs_podcasts"
content_mode: "source_brief"
publication_tier: "C"
source_capture_mode: "excerpt"
source_snapshot_sha256: "sha256:faa567bcfafb93eb69a2b945d9de583e3e1d4bf870dcb88c822b27be3cd378aa"
source_payload_sha256: "sha256:e026d5f4c09516e267611fa528a993354e82e5d774557291c4585737f512d898"
observation_id: obs_50dd9c0c8210964bf6e2e70eca636fe2fbca53048f0ea5789e85931984198a6c
event_id: evt_5e77cff7de16540d04391e49bc402c4fe5ac6e990e4b0ad2ca7948d74faba2c2
revision_id: rev_aae40d57e1fec06fbd13cb3658626dc5d72664e5d6f989b0e911a89589ddc624
source_published_at: 2026-12-31T16:00:00Z
first_seen_at: 2026-12-31T18:43:33.171320Z
timestamp_confidence: feed
lineage_relation: original
extractor_version: "source-contract-v1"
discovery_method: "rss_excerpt"
source_completeness: "partial"
source_is_truncated: false
source_support: 1.0
source_title_chars_original: 72
description: "当前保存的是 RSS 或来源节选，不代表原文全文。请以原始来源为准。"
external_url: https://news.mit.edu/2026/ai-powered-approach-could-unlock-more-powerful-magnets-fusion-energy-1231
reading_hint: {"digest": "694f2e652f8b5e1a6168053773cfdaa0fe43f49dbad24333c143d51d924e6178", "spans": [[719, 200]], "article": {"version": "source-article-v1", "spans": [[0, 85], [86, 157], [244, 248], [497, 217], [719, 200], [920, 196], [1121, 219], [1345, 137], [1487, 201]], "breaks": [3, 4, 6, 7, 9], "relations": [[6, "comparison", 178, 11]], "adapter": "105ea1038dd724636463545696d66e5c67001096ce485e90fd1467e1eeaefb18", "digest": "4185028cf382c09de9c5af8d0fb26200d59509424681a6fe816d63764170a28c"}}
parent_observation_id: null
last_seen_at: 2026-12-31T18:43:33.171320Z
---

## 基本信息

- **来源**: blogs_podcasts
- **原始来源**: [https://news.mit.edu/2026/ai-powered-approach-could-unlock-more-powerful-magnets-fusion-energy-1231](https://news.mit.edu/2026/ai-powered-approach-could-unlock-more-powerful-magnets-fusion-energy-1231)
- **发布域名**: news.mit.edu

## 来源摘要/节选

> For decades, building fusion power plants required building stadium-sized structures. But the creation of better superconducting magnets, which confine the reactor’s plasma fuel, dramatically shrink the cost and size of fusion reactor designs. Although no one has built a complete fusion power plant yet, tests have shown the superconducting magnets meet the strength requirements for smaller reactors, raising hopes of delivering clean, abundant energy from fusion power plants in the 2030s.
>
> Increasing the amount of electric current that such magnets can carry could further reduce the size and cost of not only of fusion reactors, but also particle accelerators, advanced medical imaging machines, and more.
>
> Now MIT researchers have developed an artificial intelligence-powered approach that quickly simulates the results of thousands of experiments to improve the current density of superconducting magnets. The approach, which involves an AI technique called reinforcement learning, simulates the effects of different arrangements of tiny microstructural defects in the magnets, which influence current.
>
> Using an established technique for modeling superconductors, the researchers showed their approach increases the maximum current density of superconducting thin films by 15-fold compared to random defect configurations.
>
> The researchers say the approach could be used to accelerate the design of materials for a range of energy, medical, and quantum devices.
>
> “Designing for defects gives our materials better properties, but that requires exploring an enormous chemical space,” explains Mingda Li, an MIT associate professor of nuclear science and engineering. “In this paper, we propose a new approach that complements experiments. As long as you have a well-defined target like current density, you can use reinforcement learning to explore high-dimensional design spaces. It’s basically a very efficient way of doing inverse design for real-world materials.”
>
> The paper appears today in the journal Newton. Co-lead authors are Mouyang Cheng SM ’26, an MIT PhD candidate in materials science and engineering, and Qiwei Wan, a graduate student in materials science and engineering, along with Bowen Yu, an undergraduate researcher. Other authors on the paper are Li; Eunbi Rha SM ’26, a doctoral student in materials science and engineering; and Michael Landry, a research scientist in the Department of Nuclear Science and Engineering.
>
> AI for materials science
>
> Nearly every material around us contains tiny defects that are a normal result of manufacturing and use. In many materials, defects don’t change performance enough to notice. But in some products, like electronics, defects are used to give materials better performance.
>
> In the superconducting magnets that have been proposed to make smaller fusion reactors, certain defects can pin magnetic vortices in place, preventing their motion from dissipating energy and limiting the amount of current the materials can carry.
>
> “Defects have a really complex role in superconductivity,” Cheng says. “They can help by doing things like increasing critical current and critical temperature, or they can be detrimental. The key question is what kind of defect is being created? What is the density? And what do we need to do to get those improvements?”
>
> To determine what arrangements of defects improve current while maintaining superconductivity, researchers have run many experiments over several decades. Aside from being expensive and time-consuming, that approach does little to reveal the optimal design of defects.
>
> “Researchers are building high-throughput materials synthesis platforms, but the landscape of possible defects is astronomically large,” Li says. “Even if they increased their testing 100-fold, it would only cover a tiny fraction of the possible design space. Each experiment is like a drop in the ocean. It helps, but it may not ultimately solve the problem without guidance.”
>
> For their new study, the researchers wanted to develop an approach to engineering material defects that complements experiments. To do that, they focused on improving superconducting magnets’ critical current density, or the maximum current density the magnet can carry while remaining superconducting.
>
> “Current density is the most important thing for making better fusion reactors,” Cheng says. “With higher current density, you can generate a stronger magnetic field, which is how you confine the fusion plasma. If current density gets too high, it loses the superconducting property, but we don’t know when exactly that happens as it’s being irradiated.”
>
> For their new approach, the researchers started with a model for critical current density known as time-dependent Ginzburg-Landau simulations (named after the physicists who developed it). They combined those simulations with an AI model that uses reinforcement learning, in which an agent interacts with an environment and changes its strategy in response to feedback.
>
> “An example of reinforcement learning are the self-learning models that can play chess,” Cheng explains. “The models make moves and iteratively update their decisions to optimize the reward or goal. In this case, the reward is the current density. We defined the environment and its moves — in this case, placing defects in different positions and in different concentrations on superconducting thin film. The algorithm moves defects around and adds or removes defects until it converges at a very large critical current density.”
>
> Over a few hundred rounds of proposing and evaluating defect arrangements, the trained reinforcement learning model identified defect densities and spatial correlations that improved on the current density of a defect-free material by nearly 50 percent.
>
> The researchers also trained a machine learning model to predict the outcomes of those simulations, dramatically accelerating the training process.
>
> “What I like about AI is not only how accurate it can be but also how it goes beyond intuition or expectations,” Li says. “There is a theoretical maximum of critical current density [after which the magnet loses superconductivity] called the depairing limit. In practice, vortex motion often limits the critical current density to around 10 percent of that theoretical maximum. Somehow, the AI figured out you can maintain superconductivity at 60 percent of the theoretical maximum.”
>
> Better magnets
>
> The search for better, more durable superconducting materials has gained urgency as a spate of startups race toward building the world’s first energy-positive fusion power plants. Li’s lab has collaborated on research with one fusion startup, the MIT spinout Commonwealth Fusion Systems, in the past.
>
> Li believes the new approach can inform material designs and help reduce technical risks as fusion power plants are developed.
>
> “The materials in a nuclear fusion reactor are exposed to tenfold more radiation than in nuclear fission reactors,” Li says. “In some cases, there is no known existing material to meet those conditions over a long timeframe. Historically, there have been some hard lessons where people thought they solved materials problems in fusion for decades before experiments showed it was vulnerable. People need to take fusion materials research seriously. Computation can never replace experiments, but it can really help.”
>
> The researchers would like to run experiments on their newly designed materials to show how the approach can complement other researchers’ work. They also believe the approach could one day be used to incorporate defects into superconducting magnets as they’re produced to improve their performance.
>
> The work was supported, in part, by the U.S. Department of Energy, the National Science Foundation, and the MIT Energy Initiative’s Energy Systems Center.

## 来源说明

当前保存的是 RSS 或来源节选，不代表原文全文。请以原始来源为准。

> 本页只呈现已保存的来源证据，不包含基于缺失正文的扩展推断。
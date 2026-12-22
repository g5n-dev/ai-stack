---
title: "Hardening Neural Networks for Space"
date: 2026-12-22T19:35:08+08:00
draft: false
entry_kind: "auto"
tags: ["大语言模型", "深度学习", "博客与播客", "来源快报"]
categories: []
source: "blogs_podcasts"
content_mode: "source_brief"
publication_tier: "C"
source_capture_mode: "excerpt"
source_snapshot_sha256: "sha256:503bb9f41ab954eeaf9406a5ca2852abfacc249f986a91142b0b0bdd347f62d2"
source_payload_sha256: "sha256:69987b7475c842d20d5c27a1b8a42dfed6c75bb1b45b5b060a4277b3a8306425"
observation_id: obs_c8166988990c0a49eeb15ea083384e429110b2d59fad92a70a3ac1a4fe780c3d
event_id: evt_3d877934ea5fd192323e7d9c9c6ca6c8b11078219544948f11ee85bfa06b88c8
revision_id: rev_972c3ecc306c4490ec012506f446b42c5b5b7c21b330bc8843b291ee522273df
source_published_at: 2026-12-21T21:30:00Z
first_seen_at: 2026-12-22T11:33:30.494865Z
timestamp_confidence: feed
lineage_relation: original
extractor_version: "source-contract-v1"
discovery_method: "rss_excerpt"
source_completeness: "partial"
source_is_truncated: false
source_support: 1.0
source_title_chars_original: 35
description: "当前保存的是 RSS 或来源节选，不代表原文全文。请以原始来源为准。"
external_url: https://bair.berkeley.edu/blog/2026/12/22/hardening-intelligence
parent_observation_id: null
last_seen_at: 2026-12-22T11:33:30.494865Z
---

## 基本信息

- **来源**: blogs_podcasts
- **原始来源**: [https://bair.berkeley.edu/blog/2026/12/22/hardening-intelligence](https://bair.berkeley.edu/blog/2026/12/22/hardening-intelligence)
- **发布域名**: bair.berkeley.edu

## 来源摘要/节选

> With recent excitement on deploying new computing platforms to space, it is clear that future deep learning models will increasingly be run in extremely hostile environments—places where the hardware itself is hard to protect, like spacecraft, particle detectors, and reactors. A model’s weights, stored in memory, remain susceptible to degradation from a high-energy particle that can flip bits and silently change the model’s performance. We introduce Projection Healing, a runtime defense that detects this damage and repairs both the weights and activations at inference time, without keeping extra copies of the network. On commodity hardware, it gives roughly a 2× increase in survivability.
>
> This post is based on the paper A Radiation-Hardened, Fault-Aware Quantized Neural Network That Self-Heals.
>
> Where these failures show up. High-radiation settings such as particle accelerators at CERN (left), a nuclear reactor core (center), and the James Webb Space Telescope (right). Instruments and flight software in these settings are already radiation-hardened. A deployed model usually is not. Image generated with Gemini.
>
> Our problem: even a single particle can be catastrophic
>
> Typical model weights are stored on a GPU’s High Bandwidth Memory (HBM). The part that gives the HBM its “high bandwidth” comes from stacking multiple layers of DRAM dies to cram more lanes to connect the memory to the compute die. For reference, DRAM stacks on an H100 are 12 layers deep.
>
> Stacked High Bandwidth Memory. HBM reaches its bandwidth by stacking DRAM dies and connecting them with through-silicon vias. Source: Semiconductor Engineering.
>
> This is great news, until a high-energy particle strikes the silicon. Whether it’s from nuclear reactions or cosmic rays in space, these particles interact with our chips and can leave tracks of cascading charge that flips a stored bit as it dumps its kinetic energy into our equipment. Typically, modern memory includes error-correcting codes (ECC), but standard ECC is built for single-bit errors. In a stacked device, one particle can disturb cells both across a die and down through the stack. The result is an annoying cluster of corrupted cells—a multi-bit upset—which ECC struggles to correct. Left untreated, the model then runs on damaged weights, and when there is no label at inference time, performance fails silently.
>
> Our solution: Projection Healing
>
> To deal with this, we introduce Projection Healing. This gives the network a chance to detect any damage and correct it on the forward pass. The core idea rests on the manifold hypothesis: that real data, and after successful training a model’s latent representations, lie on a low-dimensional surface embedded in a higher-dimensional ambient space. The simple exploit is that random perturbations like bit flips do not live on that surface, so a small (or big!) corruption tends to push a latent vector off the manifold the network expects.
>
> Off the manifold. Clean data lives on a lower-dimensional surface. A bit flip pushes a representation into one of the many directions that are not on that surface.
>
> Designing an algorithm that is fault-tolerant to these bit flips then reduces to two questions: can we tell when a vector has left the manifold, and can we put it back?
>
> Detection
>
> First, detection isolates a syndrome, the part of the vector we will remove. Take a weight row or activation $\mathbf{t}\in\mathbb{R}^{1\times N}$ and a fixed rank-$k$ basis $B$ (we use the DCT-II basis, which can be recomputed at runtime). The first pass rebuilds $\mathbf{t}$ in that subspace and scores each coordinate by how far it moved, normalized by the peak amplitude of the row:
>
> \[\mathbf{t}_{\mathrm{rec&#125;&#125; = \mathbf{t}BB^{\mathsf{T&#125;&#125;, \qquad
>
> \mathbf{s} = \frac{(\mathbf{t}-\mathbf{t}_{\mathrm{rec&#125;&#125;)^{2&#125;&#125;{\max(|\mathbf{t}|)^{2}+\epsilon}.
>
> \tag{1}\]
>
> A vector that already lies in the subspace is unchanged by $BB^{\mathsf{T&#125;&#125;$, so the syndrome $\mathbf{s}$ in Equation (1) is zero and we leave it alone. A row is opened for repair only when that peak score is both large and concentrated in a few coordinates,
>
> \[f = \mathbf{1}\!\left(\max(\mathbf{s})&gt;\tau_{\mathrm{flag&#125;&#125;\;\wedge\;\max(\mathbf{s})&gt;2\,\mathrm{mean}(\mathbf{s})+\epsilon\right),
>
> \tag{2}\]
>
> and each coordinate then gets a blend weight from a steep logistic, gated by the row flag $f$:
>
> \[\alpha_i = \sigma\!\left(S(s_i-T)\right)\,f.
>
> \tag{3}\]
>
> If $f=0$, Equation (3) sets every $\alpha_i$ to zero. If the syndrome is large, $\alpha_i$ near one marks that coordinate as damaged.
>
> Detection. Project the vector and subtract, as in Equation (1). A difference of zero means the vector is left alone. A large difference is the syndrome, and Equation (3) marks those coordinates for repair.
>
> Correction
>
> The blend weights $\boldsymbol{\alpha}$ from Equation (3) tell us which coordinates to repair and which to keep. That matters because a particle strike, given a particular memory layout, corrupts some entries of a weight row or activation and not others. Masking the flagged coordinates removes the spike, but a “hole” is still not the same as a point on the manifold. We fill the hole by projecting only the surviving coordinates,
>
> \[\mathbf{t}_{\mathrm{clean&#125;&#125; = \mathbf{t}\odot(1-\boldsymbol{\alpha}), \qquad
>
> \mathbf{t}_{\mathrm{rec2&#125;&#125; = \mathbf{t}_{\mathrm{clean&#125;&#125;BB^{\mathsf{T&#125;&#125;.
>
> \tag{4}\]
>
> A single projection is not enough. The operator $BB^{\mathsf{T&#125;&#125;$ mixes coordinates, so applying it directly to the corrupted vector both sees the fault and keeps a piece of it, smearing the error across entries that were fine. Equation (4) avoids that by building the repair from $\mathbf{t}_{\mathrm{clean&#125;&#125;$. We then write the healed row as the healthy coordinates of the original plus the inpainted values only where the gate opened:
>
> \[\mathbf{t}'
>
> = \underbrace{\mathbf{t}\odot(1-\boldsymbol{\alpha})}_{\text{healthy coordinates&#125;&#125;
>
> + \underbrace{\mathbf{t}_{\mathrm{rec2&#125;&#125;\odot\boldsymbol{\alpha&#125;&#125;_{\text{repaired coordinates&#125;&#125;.
>
> \tag{5}\]
>
> Clean entries stay as they were. Damaged entries are replaced by values consistent with the subspace.
>
> Correction. Once damaged coordinates are flagged, only those entries are repaired, and the missing values are filled back in from the subspace.
>
> Getting the projection
>
> So far the outlined method requires us to know what projection matrix to use beforehand. In training we align the weights and activations to a computable projection basis (at inference time) of one’s choosing. We show in our work that the choice of basis isn’t important, but the choice of dimension matters more. This process of alignment in training is part of the growing paradigm of fault-aware training.
>
> What we found
>
> Putting this all together, Projection Healing gives roughly a 2× increase in survivability relative to an unprotected network on commodity hardware. The method does not replace ECC, shielding, or redundant hardware. It is a check inside the model, and it can sit alongside those defenses.
>
> There is still a lot to do. The scrub schedule, how often a repaired value is written back, and how the same idea behaves in larger models are all open. Our work highlights that fault tolerance does not have to stop at the memory controller; instead, it can be designed into the network weights themselves.
>
> Citation
>
> @article{ma2026radiationhardened,
>
> title={A Radiation-Hardened, Fault-Aware Quantized Neural Network That Self-Heals},
>
> author={Peter Xiangyuan Ma and Joshua S. Bloom},
>
> year={2026},
>
> eprint={2610.27621},
>
> archivePrefix={arXiv},
>
> primaryClass={cs.LG},
>
> url={https://arxiv.org/abs/2610.27621}
>
> }

## 来源说明

当前保存的是 RSS 或来源节选，不代表原文全文。请以原始来源为准。

> 本页只呈现已保存的来源证据，不包含基于缺失正文的扩展推断。
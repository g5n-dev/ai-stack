---
title: "Odyssey’s path to real-time world model inference on Amazon EC2 P6-B200"
date: 2026-12-09T10:37:28+08:00
draft: false
entry_kind: "auto"
tags: ["AI Agent", "生成式 AI", "机器学习", "深度学习", "Advanced (300)", "Amazon EC2", "Customer Solutions", "博客与播客"]
categories: []
source: "blogs_podcasts"
content_mode: "interpreted_brief"
publication_tier: "C+"
source_capture_mode: "excerpt"
source_snapshot_sha256: "sha256:685eddbd6bda301eb48622eb2995703d15abd217f006a2d0b24ad35f6ab7bc88"
source_payload_sha256: "sha256:d5e062a934fe95b9efbd2db0be812674c5cf071e269eaf16b976de4c036d2b0c"
observation_id: obs_aa09e4830182a400b8348229272ff17c82ce8d07abae4aaabf1e2ac350b1a3f7
event_id: evt_3d1d9cc61e17bd04b63ee8c55f88acc8694f188923e0ec4833463328745ec409
revision_id: rev_c392e11adeac0fa068290b2a6db1a2a61a15eea7f17d43968980a8caa0b3bd96
source_published_at: 2026-12-08T21:36:23Z
first_seen_at: 2026-12-09T02:36:10.138042Z
timestamp_confidence: feed
lineage_relation: original
extractor_version: "source-contract-v1"
discovery_method: "rss_excerpt"
source_completeness: "partial"
source_is_truncated: false
source_support: 1.0
source_title_chars_original: 71
interpretation_sha256: "sha256:ba3b3c6b70d0a7a6bba7ac8e355aa00338e3ae0c42cd2ab9f4f8d2efe6fbefa1"
description: "Odyssey 与 AWS 团队分享如何将世界模型从 NVIDIA H100 迁移到 Amazon EC2 P6-B200，并通过性能分析、算子融合、CUDA Graph 等手段提升实时推理速度。优化后，生成帧率由 10 FPS 提升至 13.3 FPS，随后借助优化后的 MXFP8 内核进一步弥补性能差距。"
external_url: https://aws.amazon.com/blogs/machine-learning/odysseys-path-to-real-time-world-model-inference-on-amazon-ec2-p6-b200
parent_observation_id: null
last_seen_at: 2026-12-09T02:36:10.138042Z
---

## 基本信息

- **来源**: blogs_podcasts
- **原始来源**: [https://aws.amazon.com/blogs/machine-learning/odysseys-path-to-real-time-world-model-inference-on-amazon-ec2-p6-b200](https://aws.amazon.com/blogs/machine-learning/odysseys-path-to-real-time-world-model-inference-on-amazon-ec2-p6-b200)
- **发布域名**: aws.amazon.com

## 要点解读

### 这是什么
Odyssey 与 AWS 团队分享如何将世界模型从 NVIDIA H100 迁移到 Amazon EC2 P6-B200，并通过性能分析、算子融合、CUDA Graph 等手段提升实时推理速度。优化后，生成帧率由 10 FPS 提升至 13.3 FPS，随后借助优化后的 MXFP8 内核进一步弥补性能差距。

### 用在哪里
适用于机器人控制、生成式 AI 游戏等要求低延迟持续生成画面的实时世界模型场景，也适合负责 GPU 迁移、推理服务性能调优与成本优化的工程团队。

### 可以推断的
- 推测：新一代 GPU 的标称算力提升不一定会等比例转化为实际吞吐，直接迁移后仍需针对内核启动、算子融合和数据精度进行优化。
- 推测：在实时生成服务中，降低 GPU 空闲时间与每帧计算开销，可能同时改善延迟体验和单位生成帧的推理成本。

## 来源摘要/节选

> This post was written with Fabian Güra and Jeff Hawke from Odyssey.
>
> Interactive applications such as robotics control and generative AI gaming demand real-time inference: In these scenarios, low latency is a product requirement, not only a performance target. Upgrading to the latest and fastest hardware looks like a clear win. However, a straight lift-and-shift often fails to deliver the expected performance gains, and closing that gap requires deliberate performance optimization. World models are one of the fastest-growing use cases facing this challenge. They are a new class of generative AI systems that simulate the evolution of a coherent world. They often do so by continuously generating a physically and temporally consistent visual experience conditioned on user or agent actions.
>
> Odyssey is an AI lab building foundation world models: causal, multimodal systems that learn to understand and simulate the world. Earlier in 2026, they released Odyssey-2 Max, a higher-fidelity iteration on their previous Odyssey-2 Pro model. NVIDIA H100 GPUs could serve Odyssey-2 Pro efficiently while meeting the real-time SLA. However, Odyssey-2 Max requires 6x more floating-point operations (FLOPs) per generation step and achieved only 6.3 frames per second (FPS) on the same hardware, well below the 16 FPS target. Shifting to NVIDIA B200 GPUs (available as Amazon Elastic Compute Cloud (Amazon EC2) P6-B200 instances) looked like a natural, fast path to the 16 FPS target. On paper, the NVIDIA B200 delivers 2.3x more half-precision dense compute than the NVIDIA H100.
>
> A straight lift-and-shift to P6-B200 instances achieved 10.0 FPS, 1.6x over the NVIDIA H100 baseline, well short of the 2.3x increase the specifications suggest is possible. This is a recurring pattern we’ve seen customers face: Migrating workloads onto newer GPUs often captures only a fraction of the available speedup.
>
> Compute is a major part of the serving cost for real-time generative models, so any unrealized performance directly raises the cost per generated frame. Optimizing throughput and latency is what makes real-time streaming both feasible and economical.
>
> Odyssey partnered with the AWS Forward Deployed Engineering (FDE) to accelerate their migration to NVIDIA Blackwell. We framed the engagement from the lift-and-shift NVIDIA B200 baseline (10 FPS) to Odyssey’s target SLA (16 FPS) as a two-phase project:
>
> Phase 1 would close the native-precision efficiency gap and verify that the hardware delivers a speedup commensurate with its theoretical capability.
>
> Phase 2, if the target SLA was not reached, would explore further optimizations involving either quality-performance trade-offs (quantization) or added complexity (model or sequence parallelism).
>
> In this post, we provide more details on our approach for Phase 1: profiling the baseline, identifying what was leaving performance on the table, and applying both GPU-agnostic fixes and Blackwell-specific optimizations. The result was going from a 1.6x improvement (10 FPS) over NVIDIA H100 (6.3 FPS) to a 2.1x improvement (13.3 FPS), close to the theoretical 2.3x increase as expected from the specs. Odyssey’s team later implemented Phase 2 approaches to bridge the remaining FPS gap, by shifting to optimized MXFP8 kernels with minimal quality impact.
>
> Identifying performance bottlenecks
>
> Before taking any action, we needed to understand where and how the performance was lost. To skip environment setup and focus on the optimization work, we launched our Amazon EC2 P6-B200 instance from an AWS Deep Learning AMIs (DLAMI) that provides a pre-configured CUDA toolkit installation with GPU-optimized frameworks. We then profiled the denoiser of Odyssey-2 Max diffusion model, compiled using Torch Compile in a PyTorch 2.9.1 (CUDA 12.9) environment using system-level profiling tools such as PyTorch’s profiler. The main insights from the profiling data were as follows:
>
> GPU idle for 18% of the time. B200 executes kernels so quickly that there are fewer opportunities to hide kernel-launch overhead behind the execution of preceding kernels. The faster the GPU and the smaller the workload, the worse this becomes. For reference, we also ported the 6x less compute-intensive Odyssey-2 Pro to NVIDIA B200, and profiles showed up to 70% idle time.
>
> Missed kernel-fusion opportunities. In-depth analysis of launched kernels revealed that Torch Compile missed several fusion opportunities for operations such as layer normalization.
>
> Potential kernel upgrades. Although the most resource-intensive operations (GEMMs, attention) were confirmed to dispatch to cuDNN Blackwell (SM100) kernels, recently released alternatives such as FlashAttention-4 (FA4) warranted evaluation on the model.
>
> Note: We observed that same-stream kernel slices in PyTorch Perfetto traces frequently overlapped by small amounts, causing Perfetto UI’s data-preprocessing pipeline to drop them during trace loading and heavily distorting any subsequent analysis. We suspect these overlaps are Kineto or CUPTI timestamp artifacts. To work around this, we wrote a custom script that uses a sweep-line algorithm to correctly handle overlapping slices when computing profiling statistics.
>
> Addressing performance bottlenecks
>
> Based on the profiling insights, we tackled each of the identified issues:
>
> Kernel-launch overhead. A common solution is to record all submitted kernels in a CUDA Graph. All recorded kernels are then submitted to the device at once on each graph to replay, paying the launch cost only once. We performed the necessary code adaptations to meet CUDA Graphs constraints (notably static shapes and memory buffer addresses) and enabled it through Torch Compile’s “reduce-overhead” mode. System profiles confirmed that idle time dropped to 0.4%.
>
> Kernel-fusion opportunities. We both streamlined the traced code path to enable more aggressive compiler optimizations and used fused kernels from external libraries. For example, we enabled fused AdaLN kernels from SGLang Diffusion on the model.
>
> Attention kernels. We microbenchmarked cuDNN and FA4 attention kernels and opted for the latter, which provided 3.8% higher throughput (see following section).
>
> Overall, these improvements delivered a 24.6% reduction in end-to-end latency while remaining in native half precision. In terms of frame rate, the model went from 10.0 to 13.3 FPS, a 2.1x improvement over NVIDIA H100 and close to the theoretical 2.3x increase expected from the specs. Phase 1 did not reach Odyssey’s initial 16 FPS target, but it established a clear path for Phase 2. Profiling data showed that GEMM kernels now account for 47% of total kernel time, making lower-precision matrix multiplications (for example, MXFP8, which provides 2x more compute throughput) a strong candidate to bridge the remaining FPS gap.
>
> Evaluating FlashAttention-4 on Blackwell
>
> While profiling showed that PyTorch dispatched to cuDNN SM_100 kernels by default, we wanted to explore whether the newly released FA4 kernel, designed specifically for the NVIDIA B200 and B300 GPU architectures, could deliver better performance.
>
> Figure 1: Measured compute throughput (TFLOPS) of FA4 and cuDNN attention backends as a function of sequence length (total tokens = 32k) under CUDA 12.9 and CUDA 13.0 environments
>
> Figure 1 compares the measured compute throughput in TFLOPS for the cuDNN and FA4 attention backends across sequence lengths and software environments. In the reference PyTorch 2.9.1 (CUDA 12.9) environment, FA4 was noticeably slower than cuDNN, achieving roughly 17% lower throughput on average across the tested sequence lengths. The root cause lies in the CUDA version: Upgrading to CUDA 13.0 (which also required moving to PyTorch 2.10.0) closed the gap, most likely because the updated compiler toolchain generates more efficient code for FA4’s tightly scheduled software pipeline on Blackwell. In the upgraded environment, FA4 was 3.8% faster than cuDNN on Odyssey-2 Max shapes, and we adopted it going forward. A key takeaway from this investigation is that on the latest hardware, the dependency version set matters: Significant performance gains can come with each upgrade.
>
> Reducing compilation time using regional compilation
>
> In the baseline setup, the full denoising loop is traced and compiled as a single graph using Torch Compile, resulting in a 466-second compilation time that penalizes both development iterations and cold starts. Our approach builds on the regional compilation techniques described in this HuggingFace and Meta post. We refactored the model implementation to allow adjusting the size of the compiled region and to assess the resulting compile-time compared to runtime trade-offs. In principle, a smaller compiled region should compile faster, but the increased overhead from more regions running in eager mode could hurt runtime. We tested three scenarios, from the largest to the smallest compiled region: full loop compilation (the reference), full model compilation, and DiT block compilation. Full model and DiT block compilation completed in 191 seconds (a 2.4x reduction) and 24 seconds (a 19.4x reduction) respectively. Most notably, all three scenarios yielded the same runtime. The runtime was constant in the Odyssey-2 Max case on NVIDIA B200, because the GPU is busy enough that launch overhead is fully overlapped with compute across all tested configurations. We therefore demonstrated that compilation time can be reduced by nearly 20x with no runtime penalty.
>
> Conclusion
>
> In this post, we explored why lifting and shifting model code to the latest hardware does not automatically deliver the expected performance gains. While the root causes of the performance gap depend on the model architecture and the maturity of its implementation, addressing them requires quantitative insights derived from thorough profiling.
>
> Working with the latest hardware is also a reminder of two things. First, these GPUs are fast enough that framework overhead can surface as a significant bottleneck. Second, keeping your dependencies up to date is one of the most effective ways to benefit from the rapidly improving architecture-aware high-performance kernels.
>
> Based on these insights, we helped Odyssey make a significant stride toward serving their Odyssey-2 Max model at real-time latency. By cutting overhead with CUDA Graphs, maximizing kernel-fusion opportunities, and adopting Blackwell-specific kernels, we increased Odyssey-2 Max inference throughput by 33% on NVIDIA B200, a 2.1x improvement over NVIDIA H100. Additionally, by reducing the size of the compiled region, we achieved 1/20th of the original compilation time. Since this work, Odyssey has released Odyssey 3, carrying forward learnings from the Odyssey 2 work described in this post.
>
> To get started with P6-B200 instances for your generative AI inference workloads, visit the Amazon EC2 P6 instances page. To launch your instances with a ready-to-use software stack, see AWS Deep Learning AMIs.
>
> About the authors
>
> Fabian Güra
>
> Fabian is a Distinguished Engineer at Odyssey. He and his teams research the scaling laws for physically accurate World Models, and how these scaled models generalize towards capabilities in real-time Physical AI applications.
>
> Jeff Hawke
>
> Jeff is co-founder and CTO of Odyssey, a frontier AI lab developing foundation world models. Prior to Odyssey, Jeff spent 15 years developing AI in autonomous driving, including pioneering visual policy learning as VP Technology at Wayve. He holds degrees in engineering and computer science from the University of Auckland, Georgia Tech, and completed his doctorate at the University of Oxford.
>
> Saubia Khan
>
> Saubia is a Senior Frontier AI Solutions Architect who recently moved to London from the sunny city of Dubai. Her focus is deep in all things new in the AI space, where she is passionate about making it easier for her customers to build and deploy their AI solutions on AWS.
>
> Pierre Lienhart
>
> Pierre is a Senior Machine Learning Engineer with the AWS Forward Deployed Engineering (FDE) in London. He partners with model providers and AI companies to unlock the full potential of their inference workloads across AWS Trainium and GPU platforms, helping them serve models faster and at lower cost in production.

## 来源说明

当前保存的是 RSS 或来源节选，不代表原文全文。请以原始来源为准。

> 「要点解读」由 AI Stack 依据上方已保存内容整理，不代表来源的完整表述；标注「推测：」的判断来自编辑，不是来源陈述。
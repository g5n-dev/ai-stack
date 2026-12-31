---
title: "Amazon SageMaker Optimized Generative AI inference recommendations are now available on your Amazon SageMaker HyperPod clusters"
date: 2026-12-31T10:41:46+08:00
draft: false
entry_kind: "auto"
tags: ["推理加速", "大语言模型", "生成式 AI", "Amazon SageMaker AI", "Amazon SageMaker HyperPod", "博客与播客", "来源快报"]
categories: ["模型与学习", "平台与应用"]
source: "blogs_podcasts"
content_mode: "source_brief"
publication_tier: "C"
source_capture_mode: "excerpt"
source_snapshot_sha256: "sha256:91375a60b67b30ba5f04253d33f7c892659eed10e179644c188f54e4af6a9592"
source_payload_sha256: "sha256:d7e2ce9f234b30a4a77d9b9d202f3de83d3646e6d99e8d72cdb200ca52167d07"
observation_id: obs_7383b16ce4cbe0b32e7ad2a5545b2ae00ba00246433943f4fef29e0ec357fe28
event_id: evt_01dd74c740ec546b1cc0479e52347f94cb1d557c4356be9b5de28c76cf0cf5f4
revision_id: rev_7ac460c15f8ca78d79d1c41783f72f5257df2cd96f1af1a155db9200370c4ce2
source_published_at: 2026-12-30T23:30:18Z
first_seen_at: 2026-12-31T02:40:25.673295Z
timestamp_confidence: feed
lineage_relation: original
extractor_version: "source-contract-v1"
discovery_method: "rss_excerpt"
source_completeness: "partial"
source_is_truncated: true
source_truncation_reason: "crawler_feed_content_limit"
source_support: 1.0
source_title_chars_original: 127
description: "当前保存的是 RSS 或来源节选，不代表原文全文。请以原始来源为准。"
external_url: https://aws.amazon.com/blogs/machine-learning/amazon-sagemaker-optimized-generative-ai-inference-recommendations-are-now-available-on-your-amazon-sagemaker-hyperpod-clusters
reading_hint: {"digest": "65bf0d825cbb11aed49d4f0d7d83aa646e386e55dd3801840c75ba2eb20db9e4", "spans": [[1986, 164]], "branches": [["20260917-blogs_podcasts-fault-tolerant-distributed-training-on-amazon-eks--0-323f63404b", "f7e0eeb2204ff5e0f8eacc5c626af113711f3c3b9c156f6cde5dffacf0cb5ec8", "分布式训练"], ["20260616-blogs_podcasts-parallelize-speculative-decoding-with-p-eagle-on-a-0", "3f1a9b8f5e74f2ea578bf9a1a97003cfb25d8320587c42aa032e324b8546b13e", "推理加速"]], "article": {"version": "source-article-v1", "spans": [[177, 145], [323, 290], [614, 207], [822, 59], [882, 193], [1076, 124], [1205, 229], [1435, 376], [1816, 169], [1986, 164]], "breaks": [2, 4, 6, 7, 8, 10], "relations": [[0, "method", 122, 4]], "perspective": {"key": "test_conditions", "rows": [1, 1], "digest": "9d56fbb5385a17dfcad05f1fb588059a7409d34a2f246b099c614a605729e065"}, "adapter": "105ea1038dd724636463545696d66e5c67001096ce485e90fd1467e1eeaefb18", "digest": "1c0bf40f8492254c03ccd27d80881f59cbb57ea326bd42a06ff6739dccc42944"}}
parent_observation_id: null
last_seen_at: 2026-12-31T02:40:25.673295Z
---

## 基本信息

- **来源**: blogs_podcasts
- **原始来源**: [https://aws.amazon.com/blogs/machine-learning/amazon-sagemaker-optimized-generative-ai-inference-recommendations-are-now-available-on-your-amazon-sagemaker-hyperpod-clusters](https://aws.amazon.com/blogs/machine-learning/amazon-sagemaker-optimized-generative-ai-inference-recommendations-are-now-available-on-your-amazon-sagemaker-hyperpod-clusters)
- **发布域名**: aws.amazon.com

## 来源摘要/节选

> You can now find the best way to serve a large language model (LLM) on your own HyperPod cluster, measured against your own traffic, with automated deployment and load testing. When you serve LLMs on an Amazon SageMaker HyperPod cluster, you pay for every instance whether or not your serving setup uses its full capacity. Throughput and response speed depend on five settings you choose per model: the serving container, the number of GPUs one model copy spans (tensor parallelism), whether to use speculative decoding, the number of model copies per instance, and the number of requests each copy takes at once. The best combination changes with the model, instance type, traffic shape and serving software version, so teams that tune by hand find it by trial and error: deploy, load test, change one setting, redeploy. Each round of that loop takes time, even for a small model. In our runs with Llama-3.2-3B-Instruct, a new ml.g7.12xlarge node took 12 minutes before it received its first test request, and load testing three configurations on it took another 58 minutes. A team that tunes by hand waits through rounds like these for every setting it changes, and load tests are also error-prone.
>
> Amazon SageMaker Optimized Generative AI inference recommendations runs this loop for you: you bring your model, describe your traffic and choose one goal (maximize throughput, minimize time to first token (TTFT), or lower cost). The recommendation job narrows the candidate containers, tensor parallelism degrees and batch sizes, applies the model optimization that matches your goal (EAGLE 3 speculative decoding for throughput, kernel tuning for latency), benchmarks every candidate with NVIDIA AIPerf, and returns a ranked list of deployment-ready recommendations with the measurements behind each one.
>
> Starting today, inference recommendations is available on HyperPod clusters orchestrated by Amazon Elastic Kubernetes Service (Amazon EKS), including model optimization. Previously, every benchmark ran on instances that Amazon SageMaker AI provisioned, and HyperPod teams had to turn recommendations into Kubernetes manifests by hand. Now a recommendation job tests each candidate on a node it temporarily adds to your HyperPod cluster, using a load generator inside your virtual private cloud (VPC), discards any measurement another workload disturbed, and saves the measured Kubernetes Deployment and Service (plus an InferenceEndpointConfig when the cluster runs the HyperPod inference operator as an Amazon EKS add-on) to Amazon Simple Storage Service (Amazon S3). Setup takes one AWS CloudFormation stack per cluster. This post explains how cluster jobs work and what they change on your cluster, shares results for Llama-3.2-3B-Instruct on ml.g7.12xlarge with both model optimizations, and then walks through setup, running a job, reading its output and deploying the recommendation.
>
> Solution overview: How a recommendation job runs on a cluster
>
> You create a recommendation job with the CreateAIRecommendationJob API. To run the job on your HyperPod cluster, you add ComputeSpec.ClusterConfig to the request. A recommendation job on a cluster has three parts: a one-time setup that lets SageMaker AI act on your cluster, a benchmark node that the job adds and removes for each run, and a load generator that runs in your account and VPC.
>
> One-time setup. You launch a CloudFormation stack once per cluster. The stack creates an AWS Identity and Access Management (IAM) execution role that SageMaker AI assumes for your jobs, a caller policy for the IAM roles that create jobs, and, for the first cluster in a VPC, a security group for the load generator. On the cluster, it creates the namespace you choose, grants the execution role write access in that namespace and read access to nodes, pods and priority classes across the cluster, and adds a PriorityClass with a value of 0 and a preemption policy of Never for the benchmark pods. If the cluster has no IAM OIDC provider, the stack creates one.
>
> Each job. When you create a job, it runs six steps:
>
> Checks the cluster. SageMaker AI assumes your execution role and confirms that it can reach the cluster and that the setup is in place. If a check fails, the job fails before it adds a node, and the failure reason names what is missing.
>
> Optimizes the model, when your goal calls for it. With OptimizeModel set to true, a throughput goal trains an EAGLE 3 speculative decoding draft model and a latency goal tunes kernels. SageMaker AI runs each one as an optimization job in your account. The optimization job runs as SageMaker AI training jobs in your account, not on your HyperPod cluster, counts against your account’s training job quota for its instance type, and writes its output to Amazon S3. Speculative decoding can run on a different instance type from the one that you benchmark on. The job adds the benchmark node only after the optimization jobs finish, so no node of your cluster waits on them. A cost goal runs neither. If an instance type doesn’t support an optimization job, the job leaves that technique out of its recommendations.
>
> Adds a benchmark node. The first job on an instance type adds an instance group for that type to your cluster, using the lifecycle configuration of an existing instance group. Later jobs reuse the group. Each job adds one node to it.
>
> Measures candidates. Each candidate configuration runs as a Kubernetes Deployment and Service in your namespace, one at a time. A candidate that uses an optimization copies the tuned kernels or the draft model from Amazon S3 along with the weights. A load generator sends your workload at increasing concurrency levels and records TTFT, inter-token latency, request latency, and request and token throughput.
>
> Cleans up. SageMaker AI deletes each candidate after measuring it and removes the benchmark node when the run ends. You don’t clean up anything between jobs.
>
> Returns recommendations. The ranked recommendations appear in DescribeAIRecommendationJob. For each one, SageMaker AI writes the measured Kubernetes Deployment and Service to //recommendations//deployment.yaml. As for any recommendation job, each recommendation also has a model package in SageMaker Model Registry.
>
> Figure 1: A recommendation job on a SageMaker HyperPod cluster. (1) SageMaker AI checks the cluster through the execution role. (2) With model optimization on, it runs kernel tuning or speculative decoding training as SageMaker AI training jobs in your account. (3) SageMaker AI adds one benchmark node. (4) It deploys each candidate in your namespace, and the load generator in your VPC sends your workload to it. (5) It deletes each candidate and removes the node. (6) It writes the ranked recommendations and measured manifests to Amazon S3.
>
> The load generator runs as a SageMaker AI training job on one ml.m5.4xlarge instance in your account, attached to the cluster’s VPC, so it reaches each candidate over your network with no proxy in the measured path. The job doesn’t benchmark on any of your existing nodes. The node it adds is the only capacity it uses on your cluster, and that node counts against your cluster quota for its instance type while the job runs.
>
> Get recommendations on your cluster or on SageMaker AI capacity
>
> A recommendation job benchmarks on one of two kinds of compute. You choose by whether you set ComputeSpec.ClusterConfig.
>
> Service-provisioned instances (default): Without ComputeSpec.ClusterConfig, SageMaker AI launches ml.* instances for the job, on-demand or from your ML Reservations. The job benchmarks on them and recommends a SageMaker AI endpoint configuration. It doesn’t use a HyperPod cluster.
>
> Your cluster: With ComputeSpec.ClusterConfig, the job adds a benchmark node to your HyperPod cluster, benchmarks on it, and recommends Kubernetes manifests for that cluster.
>
> In both modes, DescribeAIRecommendationJob returns the ranked recommendations. The job applies speculative decoding or kernel tuning when OptimizeModel is true.
>
> A cluster job still uses some SageMaker AI resources. The load generator and any optimization jobs run as SageMaker AI training jobs in your account, so they count against your training job quota. The benchmark itself runs only on the node added to your cluster.
>
> On service provisioned instances
>
> On your cluster (ComputeSpec.ClusterConfig)
>
> Where candidates run
>
> Instances SageMaker AI provisions for the job
>
> A benchmark node the job adds to your cluster
>
> Instance types per job
>
> Up to three, set in ComputeSpec.InstanceTypes
>
> One, set in ComputeSpec.ClusterConfig.ComputeAllowance
>
> Capacity
>
> On-demand, or your ML Reservations through CapacityReservationConfig
>
> Your cluster quota for the instance type
>
> Model optimization (speculative decoding training, kernel tuning)
>
> Supported with OptimizeModel
>
> Supported with OptimizeModel. Optimization jobs run as SageMaker AI training jobs in your account, not on your cluster
>
> What you deploy
>
> A SageMaker AI endpoint configuration
>
> The measured deployment.yaml, or an InferenceEndpointConfig for the HyperPod inference operator
>
> One-time setup
>
> An execution role
>
> A CloudFormation stack per cluster
>
> What you pay
>
> The provisioned instances, and any optimization jobs
>
> The benchmark node as a node of your cluster, the load generator as a training job, and any optimization jobs
>
> Benchmark on your cluster when you serve on HyperPod and want measurements from the instances, networking and Kubernetes settings you serve on. Benchmark on service provisioned instances when you serve on SageMaker AI endpoints, or when you want to compare up to three instance types in one job.
>
> What the job changes on your cluster, and what it doesn’t
>
> If your cluster serves production traffic, the first thing to know is what a benchmark run can touch. The job works on its own node and is built to leave your workloads alone:
>
> Placement. The benchmark node has a taint with the effect PreferNoSchedule, so the Kubernetes scheduler avoids placing your other pods on it. The taint doesn’t forbid it, so if one of your pods does land there, it stops when the node is removed.
>
> Priority. Candidates run at priority 0 with the preemption policy Never, so they never preempt your pods. Your higher-priority pods can preempt a candidate. When that happens, SageMaker AI leaves the disturbed measurement out of the ranking.
>
> Your other nodes. SageMaker AI doesn’t drain, cordon or evict anything on your other nodes, and adding the benchmark group doesn’t change your other instance groups. Deep health checks are off for the benchmark group only, because HyperPod doesn’t allow a custom taint on an instance group that runs deep health checks.
>
> Your serving namespace. SageMaker AI doesn’t deploy into it. You apply a recommendation yourself.
>
> On a cluster with HyperPod task governance, candidates go through your team’s Kueue LocalQueue like any other workload, so they count against your team’s quota. If your team lends quota to other teams, admitting a candidate can reclaim it and preempt their borrowed workloads. To avoid that, run jobs when your quota isn’t lent, or turn off lending for your team.
>
> How the job decides a measurement is valid
>
> A recommendation is only useful if its numbers hold in production, so the job checks each measurement before ranking it. On a shared cluster, another workload can take the quota or preempt a candidate. When SageMaker AI sees that a measurement was disturbed, it leaves it out of the ranking. Each recommendation has an ExpectedPerformance list: the metrics measured for that configuration, such as output token throughput, time to first token and request latency, each with its statistic and unit. When a check has something to report, the list also carries one of the entries in the following table. A recommendation without any of these entries passed every check on the benchmark node in full.
>
> Entry
>
> What it means
>
> MeasurementValidity = unvalidated
>
> SageMaker AI couldn’t run every check on the node.
>
> MeasurementDegraded = true
>
> The checks passed on less evidence than usual.
>
> MeasurementSweepIncomplete
>
> How much of the concurrency sweep produced a usable measurement.
>
> MeasurementRecoveredFrom
>
> The final status of a benchmark job that stopped after its measurement finished. The recommendation still uses that measurement.
>
> The header of each manifest repeats the rating in plain words, as the example in Reading the output shows.
>
> Performance
>
> We ran two recommendation jobs for Llama-3.2-3B-Instruct, a 3-billion-parameter model from Meta, on one HyperPod cluster: one with a throughput goal, which applies speculative decoding, and one with a TTFT goal, which applies kernel tuning. Both jobs set OptimizeModel to true and benchmarked on one ml.g7.12xlarge, which has two NVIDIA RTX PRO 4500 Blackwell GPUs with 32 GB of memory each, in a namespace without task governance.
>
> Both workloads were synthetic, streamed chat requests with 64 output tokens on average (standard deviation 10). The throughput job sent prompts of 100 input tokens on average, the length of the prompts in its dataset, with 3,000 requests at each concurrency level. The TTFT job sent prompts of 512 input tokens on average, with 100 requests at each level. Every level started with a 30-second warmup. The workload configurations named the TinyLlama-1.1B-Chat tokenizer, because the Llama 3.2 tokenizer on Hugging Face requires access approval. That tokenizer counted 17 percent more output tokens than the model server reported for the same responses, so the output throughput figures in this section are 17 percent higher than a count with the Llama 3.2 tokenizer.
>
> Speculative decoding for the throughput goal
>
> For the throughput goal, the job first ran a SageMaker AI optimization job that trained an EAGLE 3 draft model on a prompt dataset of 200 short synthetic conversations, whose answers were written from templates rather than by a model. It then measured three candidates at 64, 128 and 256 requests in flight: the SageMaker AI vLLM 0.35.0 container without speculative decoding, and the vLLM 0.35.0 and 0.34.0 containers with the draft model proposing 3 tokens at a time. Each candidate ran with tensor parallelism of 1, so one model copy used one GPU. Table 1 shows every level that each candidate measured.
>
> Candidate
>
> Concurrency
>
> Output throughput (tokens/s)
>
> TTFT p50 / p99 (ms)
>
> Inter-token latency p50 (ms)
>
> Request latency p50 (ms)
>
> vLLM 0.35.0, no speculative decoding (rank 1)
>
> 64
>
> 4,799.84
>
> 46.71 / 181.57
>
> 12.59
>
> 987.11
>
> 128
>
> 5,993.76
>
> 76.93 / 410.34
>
> 20.19
>
> 1,582.81
>
> 256 *
>
> 6,466.74
>
> 146.28 / 849.97
>
> 37.75
>
> 2,942.01
>
> vLLM 0.35.0 with the EAGLE 3 draft model (rank 2)
>
> 64
>
> 2,678.52
>
> 96.58 / 138.93
>
> 22.71
>
> 1,765.57
>
> 128
>
> 3,050.55
>
> 170.51 / 457.70
>
> 39.82
>
> 3,096.73
>
> 256 *
>
> 3,309.78
>
> 315.85 / 1,019.31
>
> 72.78
>
> 5,650.38
>
> vLLM 0.34.0 with the EAGLE 3 draft model (rank 3)
>
> 64
>
> 2,686.45
>
> 96.41 / 223.39
>
> 22.65
>
> 1,761.14
>
> 128
>
> 3,048.58
>
> 170.49 / 411.77
>
> 39.87
>
> 3,085.47
>
> 256 *
>
> 3,300.78
>
> 316.66 / 1,033.83
>
> 73.04
>
> 5,672.86
>
> Table 1: Measured levels for each candidate in the throughput job. An asterisk marks the level each recommendation was measured at. The load generator measured all values on the client side.
>
> The container without speculative decoding ranked first, at 6,466.74 output tokens per second with 256 requests in flight and a median TTFT of 146.28 milliseconds. With the draft model, the same container reached 3,309.78 tokens per second at 256 requests in flight, 51 percent of that baseline, with a median TTFT of 315.85 milliseconds. The job therefore marked speculative decoding NotApplied, ranked the two candidates with the draft model second and third, and reported the baseline it compared them with (see Step 6). The optimization job’s own evaluation shows why the draft model didn’t help: the model accepted 23 percent of the tokens the draft model proposed, so each decoding step produced 1.69 tokens on average instead of 1. That evaluation ran at 1 to 16 requests in flight and measured the draft model 2 to 16 percent faster at 2, 4 and 8 requests in flight and slower at 1 and 16. The recommendation job measured from 64 requests in flight upward.
>
> Figure 2: Output token throughput against p99 TTFT for every concurrency level of every candidate in the throughput job, measured by the load generator. Both axes start at 0. The circled point is the top recommendation.
>
> Kernel tuning for the TTFT goal
>
> For the TTFT goal, the job ran kernel tuning as a SageMaker AI optimization job on a separate ml.g7.12xlarge. The optimization job took 12 minutes and produced no tuned kernel configurations. The job’s OptimizationDetails gives the reason: the tuner found no kernels that it tunes for this model on this GPU, so the candidates served the default kernels of vLLM.
>
> The job then measured two candidates, the vLLM 0.35.0 and 0.34.0 containers, at 1, 8, 16 and 20 requests in flight (Table 2). It recommended vLLM 0.35.0 at 8 requests in flight, with a median TTFT of 30.06 milliseconds, a p99 TTFT of 39.10 milliseconds and 853.83 output tokens per second. At 1 request in flight, the same container measured a median TTFT of 33.19 milliseconds, and at 20 requests in flight, 36.95 milliseconds.
>
> Candidate
>
> Concurrency
>
> Output throughput (tokens/s)
>
> TTFT p50 / p99 (ms)
>
> Inter-token latency p50 (ms)
>
> Request latency p50 (ms)
>
> vLLM 0.35.0, default kernels (rank 1)
>
> 1
>
> 120.95
>
> 33.19 / 42.05
>
> 7.97
>
> 626.06
>
> 8 *
>
> 853.83
>
> 30.06 / 39.10
>
> 8.76
>
> 686.11
>
> 16
>
> 1,536.41
>
> 34.11 / 61.28
>
> 9.52
>
> 752.34
>
> 20
>
> 1,715.46
>
> 36.95 / 69.47
>
> 10.09
>
> 784.63
>
> vLLM 0.34.0, default kernels (rank 2)
>
> 1
>
> 121.00
>
> 33.39 / 42.06
>
> 8.02
>
> 628.06
>
> 8 *
>
> 846.45
>
> 30.42 / 34.03
>
> 8.78
>
> 686.14
>
> 16
>
> 1,522.40
>
> 34.40 / 59.94
>
> 9.59
>
> 753.52
>
> 20
>
> 1,774.25
>
> 37.54 / 67.02
>
> 10.05
>
> 784.64
>
> Table 2: Measured levels for each candidate in the TTFT job, both with the default vLLM kernels. An asterisk marks the level each recommendation was measured at. The load generator measured all values on the client side.
>
> Every level of every candidate in both jobs was rated valid, and no request failed. Each recommendation also reported MeasurementDegraded as true: every check on the benchmark node passed, but one, the start-up check starting_state_sane, passed only in a weaker form. The measurement still counted and was recommended. Treat a degraded measurement as indicative of what the configuration does, not as a confirmed number. The header of each manifest names the check, as Reading the output shows.
>
> In the throughput job, SageMaker AI measured the draft model on the cluster against the same container without it and ranked the faster configuration first. In the TTFT job, the tuner produced nothing to apply, and the job said so. In both jobs, the top recommendation is the configuration without the optimization, and OptimizationDetails says why. Both jobs used one model, one instance type and one synthetic workload, so the results show how a job applies and reports each optimization, not how much an optimization gains for your model.
>
> A second throughput run shows what a better dataset changes. It trained the draft model on 3,000 conversations from the Magpie-Llama-3.1-Pro-MT-300K-Filtered dataset, whose answers Llama 3.1 70B Instruct wrote, and measured 4 to 40 requests in flight. The model accepted 44 percent of the draft model’s proposed tokens, against 23 percent in the first run. On the cluster, the configuration with the draft model was 13 percent faster at 4 requests in flight (507.93 against 449.03 output tokens per second) and 5 percent faster at 16, but 2 percent slower at 32 and 4 percent slower at 40. The job compares an optimization with its baseline at the level with the highest throughput, 40 requests in flight in this run, so it again ranked the configuration without speculative decoding first. If your traffic runs at lower concurrency, compare the levels in the manifest headers, not only the top recommendation.
>
> Results depend on your model and your traffic. To measure them for your own, run a job with a workload configuration that matches your production traffic, as described in the next sections.
>
> Prerequisites and limits
>
> The cluster, your account and your model must meet the requirements in Set up a cluster in the Amazon SageMaker AI Developer Guide. Check these first:
>
> Cluster: a HyperPod cluster orchestrated by Amazon EKS, with status InService and NodeProvisioningMode set to Continuous, whose Amazon EKS cluster has a public API endpoint and an authentication mode of API or API_AND_CONFIG_MAP. At least one instance group has a lifecycle configuration, which the benchmark instance group reuses. A cluster created with Quick setup in the SageMaker AI console has these settings. If you create the cluster with AWS CloudFormation or the AWS CLI, set NodeProvisioningMode to Continuous when you create it.
>
> Cluster software: HyperPod needs an existing cluster to be patched with UpdateClusterSoftware before it can delete nodes. If your cluster needs that patch, run it first. Otherwise the job can’t remove the benchmark node, and the node keeps running and billing.
>
> Availability Zone: the benchmark node launches in the subnet whose ID sorts first in the cluster’s VpcConfig, and that subnet’s Availability Zone must offer the instance type you benchmark on. Check with aws ec2 describe-instance-type-offerings --location-type availability-zone-id. Subnet IDs don’t follow the order in which you create subnets, so put each of the cluster’s subnets in an Availability Zone that offers the instance type.
>
> Network: the cluster’s VPC allows outbound HTTPS (port 443) to Amazon S3 and the Hugging Face Hub, for example through a NAT gateway, because the load generator needs it. A VPC shared through AWS Resource Access Manager isn’t supported. If the VPC’s DHCP options set your own DNS servers, allow DNS traffic from the load generator’s security group to them.
>
> Quotas: at least 1 for cluster usage for the instance type you benchmark on, and at least 1 for ml.m5.4xlarge for training job usage for the load generator. With model optimization, you also need training job quota for the instance types the optimization jobs run on. Kernel tuning needs a training job quota of at least 2 for its instance type. With less, the job skips kernel tuning. Speculative decoding can train on a different instance type from the one you benchmark on, and tries other types if its first type isn’t available. In our run, both optimization jobs ran on ml.g7.12xlarge, the instance type we benchmarked on, with a training job quota of 2 for that type. To serve on the same instance type while a job runs, you need one more node of cluster quota.
>
> Model: model artifacts in Amazon S3 in Hugging Face format with safetensors weights, under one of the prefixes you give the stack. Each bucket must be in your account. For speculative decoding, the weights must be sharded, with a model.safetensors.index.json file.
>
> Regions: US East (N. Virginia), US East (Ohio), US West (Oregon), Asia Pacific (Singapore), Asia Pacific (Tokyo), Europe (Frankfurt) and Europe (Ireland).
>
> SDK and CLI: ComputeSpec.ClusterConfig needs the AWS SDK for Python (Boto3) and botocore 1.45.4 or later, or the AWS CLI v2 2.44.4 or later. Earlier versions reject ClusterConfig with a parameter validation error.
>
> A cluster job benchmarks one instance type, and you can’t combine ClusterConfig with InstanceTypes or CapacityReservationConfig. Your account can run one unfinished job for each cluster and instance type, and at most 4 unfinished cluster jobs. CreateAIRecommendationJob refuses another with a ResourceInUse error that names the job in the way. For the other limits, see Considerations.
>
> Walkthrough: Set up and run a recommendation job
>
> The following steps set up a cluster and run the throughput job for Llama-3.2-3B-Instruct from the Performance section. The outputs shown are from our run, with the account ID and resource IDs replaced.
>
> Step 1: Check the cluster
>
> Confirm the cluster and Amazon EKS settings:
>
> aws sagemaker describe-cluster --cluster-name REPLACE-WITH-YOUR-CLUSTER-NAME \
>
> --query "[ClusterStatus,NodeProvisioningMode,Orchestrator.Eks.ClusterArn]" --output text
>
> aws eks describe-cluster --name REPLACE-WITH-YOUR-EKS-CLUSTER-NAME \
>
> --query "cluster.[accessConfig.authenticationMode,resourcesVpcConfig.endpointPublicAccess]" \
>
> --output text
>
> Expected: InService, Continuous, an authentication mode of API or API_AND_CONFIG_MAP, and True for public

## 来源说明

当前保存的是 RSS 或来源节选，不代表原文全文。请以原始来源为准。

> 本页只呈现已保存的来源证据，不包含基于缺失正文的扩展推断。
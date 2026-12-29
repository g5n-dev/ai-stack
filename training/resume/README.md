# Qwen3.5-0.8B 本地续训

独立的训练交接分支，请勿合入 main 或部署到网站。此版本仅用于从已有进度继续本地训练。

- 代码 [dc3a1fa6](https://github.com/g5n-dev/ai-stack/commit/dc3a1fa6c1de2ee3a263895cd2b44e12f1aab7e6)，与训练完全相同的双语练习和提示词。
- 已完成第一阶段 102 步。第二阶段 96 份训练、20 份独立验证，从 25 / 132 步接着跑。每 44 步做一轮验证。另留真实文章测试集，最后一次评估前不要用于调参。
- 当前包 `writer-resume-025-of-132.tar.gz`。分发内容只含 LoRA、AdamW 状态、CPU 随机状态、文章与输入摘要、许可证和进度。基座由训练脚本按固定版本下载并验证。没有抓取快照、密钥和待审文稿。
- 只用本地 Linux x86-64、Python 3.11 和 CPU。GitHub Actions 只负责验证和推理。请先确认上一个任务已经停下，避免重复训练。

```bash
set -euo pipefail
work="$(mktemp -d)"
git fetch --no-tags origin refs/heads/codex/writer-resume-20261229
checkpoint=$(git rev-parse FETCH_HEAD)
git worktree add --detach "$work/source" dc3a1fa6c1de2ee3a263895cd2b44e12f1aab7e6
cd "$work/source"
git show "$checkpoint:training/resume/writer-resume-025-of-132.tar.gz" > "$work/writer-resume-025-of-132.tar.gz"
(cd "$work" && echo '23bde806e6a471bded5081568bb13b4e8a614447f276dc905a21806e04a53f76  writer-resume-025-of-132.tar.gz' | sha256sum -c - && tar -xzf writer-resume-025-of-132.tar.gz && sha256sum -c SHA256SUMS)
python3.11 -m venv "$work/venv"
"$work/venv/bin/python" -m pip install -r requirements-writer.txt
OMP_NUM_THREADS=4 OPENBLAS_NUM_THREADS=1 TOKENIZERS_PARALLELISM=false "$work/venv/bin/python" -u scripts/train_writer.py "$work/qwen35" "$work/practice" train --practice-from "$work/archive"
```

在仓库现有检出中执行以上命令。开始时检查日志中是否出现 `resuming after update 25 of 132`。如样本、基座或配方的指纹不匹配，停止并检查工作树，不要跳过校验。训练完成后在本地导出候选参数，先检查真实开发材料和中英文探针再选择版本。最后对照原文逐篇打分。仅验证损失下降不足以说明能用于上线。

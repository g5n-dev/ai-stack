# Qwen3.5-0.8B 本地训练交接

独立的训练交接分支，请勿合入 main 或部署到网站。本批已完成，保留参数和优化器状态便于本地对照。[下一任务提示词](CONTINUE.zh-CN.md)。

- 代码 [dc3a1fa6](https://github.com/g5n-dev/ai-stack/commit/dc3a1fa6c1de2ee3a263895cd2b44e12f1aab7e6)，与训练完全相同的双语练习和提示词。
- 已完成第一阶段 102 步。第二阶段 96 份训练、20 份独立验证，已完成 132 / 132 步和三轮验证，无需重复训练。真实文章留出集已评测，后续实验请准备新的独立留出材料。
- 当前包 `writer-resume-132-of-132.tar.gz`。分发内容只含 LoRA、AdamW 状态、CPU 随机状态、文章与输入摘要、许可证和进度。最终 PEFT 增量参数在 `practice/adapter`。原始基座不在包内。没有抓取快照、密钥和待审文稿。
- 只用本地 Linux x86-64、Python 3.11 和 CPU。GitHub Actions 只负责验证和推理。请先确认上一个任务已经停下，避免重复训练。

```bash
set -euo pipefail
work="$(mktemp -d)"
git fetch --no-tags origin refs/heads/codex/writer-resume-20261229
checkpoint=$(git rev-parse FETCH_HEAD)
git worktree add --detach "$work/source" dc3a1fa6c1de2ee3a263895cd2b44e12f1aab7e6
cd "$work/source"
git show "$checkpoint:training/resume/writer-resume-132-of-132.tar.gz" > "$work/writer-resume-132-of-132.tar.gz"
(cd "$work" && echo 'a4ab464aa213aff519f71086afc1a6a2061771868e6991e256c91b6b833f5ab7  writer-resume-132-of-132.tar.gz' | sha256sum -c - && tar -xzf writer-resume-132-of-132.tar.gz && sha256sum -c SHA256SUMS)
python3.11 -m venv "$work/venv"
"$work/venv/bin/python" -m pip install -r requirements-writer.txt
"$work/venv/bin/python" scripts/export_writer.py "$work/practice" "$work/candidate"
```

在仓库现有检出中执行以上命令。现在可直接检查 `practice/training.json`，导出脚本会核对输入和适配器。如需测试断点恢复，训练程序会从第 132 步恢复并重新执行最终验证，不额外更新参数。如样本、基座或配方的指纹不匹配，停止并检查工作树，不要跳过校验。先检查真实开发材料和中英文探针再选择版本。最后对照原文逐篇打分。仅验证损失下降不足以说明能用于上线。

| 轮次 | 训练损失 | 验证导读 | 验证短文 | 验证图解 |
| --- | ---: | ---: | ---: | ---: |
| 初始 | — | 2.99706 | 3.18333 | 2.51236 |
| 1 | 2.77932 | 2.72881 | 2.94180 | 2.30315 |
| 2 | 2.44639 | 2.69960 | 2.91722 | 2.28246 |
| 3 | 2.26281 | 2.68870 | 2.91538 | 2.30164 |

第 3 轮的导读验证损失最低。图解第 2 轮最低。第 3 轮适配器已用于原句分段选择。自由改写的事实核查未通过，详见[正式评测](https://github.com/g5n-dev/ai-stack/blob/main/docs/READING_MODELS.md)。

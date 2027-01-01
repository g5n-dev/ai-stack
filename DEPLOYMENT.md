# AI Stack 部署指南

AI Stack 使用 Hugo、Pagefind、GitHub Actions 与 GitHub Pages 发布 `https://ai-stack.site/`。生产系统不依赖数据库、消息队列或常驻服务；内容、质量清单、图谱和趋势快照都保存在仓库中。

## 1. 触发方式与发布主链

| 触发 | 是否刷新数据 | 主要用途 |
| --- | --- | --- |
| Push 到 `main` | 否 | 发布已经审查的代码、样式与静态快照 |
| 每小时第 17 分钟 | 是 | 采集、生成文章、重建质量清单/图谱/趋势并发布 |
| 手动触发 | 可选 | 故障恢复、验证配置或立即刷新 |

生产入口是 [`.github/workflows/deploy.yml`](./.github/workflows/deploy.yml)，工作流名称为 **Build and Deploy**。独立新鲜度监控位于 [`.github/workflows/monitoring.yml`](./.github/workflows/monitoring.yml)。

所有触发最终都经过同一条失败关闭的生产 DAG：

```text
refresh → validate → persist → build → deploy → production-verify → notify
```

这是两阶段权限隔离，而不是一个同时持有全部能力的大 job：`refresh` 可读取模型密钥但只有仓库读权；`validate` 复验跨 job handoff 并重建谱系、质量、趋势与图谱；`persist` 没有模型密钥，只能以 CAS 写入白名单数据；Pages 写权只存在于 `deploy`。搜索通知必须等待线上精确版本烟测通过。

## 2. 前置条件

- 公共 GitHub 仓库，默认分支为 `main`。
- GitHub Pages 的 Source 设为 **GitHub Actions**。
- 自定义域名已经解析到 GitHub Pages。
- 一个兼容 Anthropic Messages 请求结构的模型端点，仅在完整数据刷新时需要。

只发布现有静态站点不需要模型密钥。浏览站点或本地启动 Hugo 也不会调用模型。

![定时采集和已有快照的发布路径](./docs/assets/readme/pipeline.svg)

### PR 检查配置

GitHub 默认限制公开仓库的 `pull_request_target` 事件。[GitHub 官方指引](https://docs.github.com/en/actions/reference/security/securely-using-pull_request_target)说明了该事件的信任边界。本仓库需要主分支上的控制器来核对 PR 提交并写入受保护的检查结论。

在 **Settings → Actions → Policies** 中，`g5n-dev/ai-stack` 使用以下仓库级执行策略。该设置保存在 GitHub，克隆代码不会复制它。

| 范围 | 允许值 |
| --- | --- |
| 工作流文件 | 只包含 `.github/workflows/pr-gate.yml` |
| 触发者 | 仅仓库所有者 `g5n-dev` |
| 事件 | 仅 `pull_request_target` |
| 生效状态 | `active` |

`pr-gate.yml` 只检出受信任的主分支提交。它把 PR 编号和提交 SHA 传给控制器，实际 PR 代码由独立的只读 `ci.yml` 运行。保留 `main` 的 `Unit Tests` 必需检查与 GitHub Actions 身份绑定。自动数据发布使用独立的已验证提交流程。

如果 `Protected PR Gate` 在创建作业之前就失败，先检查运行摘要中的 Annotations 和策略范围。修正后由所有者更新 PR，再核对 `trusted-ci:<PR 提交 SHA>` 的测试和对应的 `Unit Tests`。单独手动运行 `ci.yml` 可以排查测试问题，但不会自动补上控制器的检查结论。更多配置说明见 [GitHub Actions 执行策略](https://docs.github.com/en/actions/how-tos/administer/control-workflow-execution)。

## 3. GitHub Actions Secrets 与 Variables

在仓库 **Settings → Secrets and variables → Actions** 中配置：

| 名称 | 必需 | 用途 |
| --- | --- | --- |
| `ANTHROPIC_AUTH_TOKEN` | 完整刷新必需 | 模型端点认证令牌 |
| `ANTHROPIC_BASE_URL` | 完整刷新必需 | Anthropic Messages 兼容基础地址 |
| `ANTHROPIC_MODEL` | 建议 | 显式指定模型 ID |
| `SEARXNG_BASE_URL` | 可选 | 自建搜索兜底地址 |
| `GOOGLE_SERVICE_ACCOUNT_JSON` | 可选 | Google 服务账号 JSON 或其 Base64 编码，供 Search Console 提交站点地图 |
| `BAIDU_PUSH_TOKEN` | 可选 | 百度搜索资源平台普通收录令牌 |
| `GOOGLE_INDEXING_API_KEY` | 可选 | 兼容旧版索引代理配置 |
| `GOOGLE_INDEXING_API_URL` | 可选 | Google 索引通知地址 |

完整刷新默认在 CPU 上运行多语言 GTE 和 Qwen3.5-0.8B。首次准备 GTE 约 357 MB，有合格新稿时再下载约 812 MB 的 Q8 权重和 25 MB 运行时。模型权重不跨轮次缓存。整批写作预算 240 秒，失败时保留通过来源检查的内容。可在 **Variables** 设置 `AI_STACK_WRITER=off` 关闭本地写作，或 `AI_STACK_LOCAL_READING=off` 一并关闭 GTE 与依赖它的本地写作。训练只在本地运行。详见[小模型配置](./docs/README.md#本地小模型与历史整理)。

仓库变量还可配置 `BING_INDEXNOW_OWNERSHIP_KEY`。它按 IndexNow 协议作为站点根目录下的专用公开 ownership key 发布，用于证明域名控制权；它不是保密令牌，必须单独生成，且不可复用模型、搜索、GitHub 或其他服务的敏感凭据。工作流只接受 8–128 位字母、数字或连字符。

完成线上核验后，通知任务按已配置的服务读取线上站点地图。各平台的公开验证值可分别填入 `blog/config.toml` 的 `[params.seo]`，请勿填写私钥和访问令牌。

- Google 普通文章通过 Search Console 提交站点地图。`GOOGLE_SEARCH_CONSOLE_SITE_URL` 支持网址前缀或 `sc-domain:ai-stack.site`。只有符合 Google Indexing API 内容要求的站点才应开启 `GOOGLE_INDEXING_ENABLED`。逐条提交默认关闭，开启后 `GOOGLE_INDEXING_MAX_URLS` 和 `GOOGLE_INDEXING_HOURS` 默认限制为 20 条和 2 小时。
- 百度使用 `BAIDU_SITE_URL` 指定已验证站点，默认取本站域名。`BAIDU_PUSH_MAX_URLS` 和 `BAIDU_PUSH_HOURS` 的默认值分别为 10 条和 2 小时。没有新网址时跳过推送。
- 通知成功只表明平台接收了请求。是否收录由各平台决定。

使用明显占位符准备配置：

```env
ANTHROPIC_AUTH_TOKEN=replace_with_your_token
ANTHROPIC_BASE_URL=https://llm.example.com/anthropic
ANTHROPIC_MODEL=replace_with_your_model_id
```

不要把真实值写入 `.env.example`、README、Issue、PR、截图或 Actions 日志。疑似泄漏时先轮换，再提交脱敏诊断信息。

## 4. GitHub Pages 与域名

1. 打开仓库 **Settings → Pages**。
2. 在 **Build and deployment** 中选择 **GitHub Actions**。
3. 在 **Custom domain** 中填写 `ai-stack.site`。
4. DNS 按 GitHub Pages 当前提示配置 A/AAAA 或 CNAME 记录。
5. DNS 生效后开启 **Enforce HTTPS**。

在仓库根目录构建生产页面时指定公开域名。

```bash
python3 scripts/render_posts.py hugo --baseURL "https://ai-stack.site/" --minify --cleanDestinationDir
```

不建议在文档中复制固定 IP；以 GitHub Pages 设置页和官方文档为准，避免地址变化后留下陈旧配置。

## 5. 首次发布

代码通过 PR 合并到 `main` 后会自动执行不调用模型的 push 发布路径：

1. 将当前文章与数据封装为受哈希和路径白名单保护的 handoff。
2. 在无模型密钥的 job 中重建并校验事件谱系、内容质量、趋势和图谱。
3. 以精确 base SHA 的 CAS writer 持久化已验证数据；没有变化时 SHA 保持不变。
4. 检出精确 persisted SHA，证明派生数据与 CSS 已达到固定点，再构建 Hugo 与 Pagefind。
5. 创建绑定精确 SHA 及派生资产摘要的 release marker，通过体积与公开树门禁后部署 Pages。
6. 对线上 marker、关键页面和资产执行烟测；成功后保留生产验证回执，再按配置通知搜索引擎。

push 路径不会执行采集和模型处理，因此代码/样式变更可以快速、确定性上线。

## 6. 定时完整刷新

计划任务设在 UTC 每小时第 17 分钟。GitHub 可能延迟或跳过调度。勾选 `refresh_data` 的手动运行走同一条流程。

1. 采集已启用来源，并在模型调用前做全历史规范 URL 去重。
2. 生成新文章并校验来源、结构和标签。采集与持久化交接分别比对原文件，发现旧文章被删除或改写时停止。
3. 仅对有限来源证据计算指纹，标记本站最早观测、疑似源头、转载、衍生与同事件；不对生成正文做“原创性”判断。
4. 依次重建谱系和 `content_quality.json`，离线校验导读和摘句，再生成趋势与 Graph JSON v2。
5. 趋势按稳定 `event_id` 统计 `unique_events`，只合并 allowlist 认可的 `same_event`；重复观察记录为 `redundant_observations`，避免转载放大。
6. 仅在白名单数据变化时提交 `[skip ci]`，CAS 冲突直接失败，不覆盖新的 `main`。
7. 构建精确 SHA 的 Hugo、Pagefind 与结果 catalog，部署并完成生产验证。

[已发布文章](./docs/README.md#历史文章与本轮采集)保留首次写入的溯源字段。最新观测与来源关系进入溯源数据。构建时通过临时副本更新规范链接与收录标记。机器人提交不会再次触发完整 push 部署。

## 7. 手动触发

在 GitHub 页面：

1. 打开 **Actions**。
2. 选择 **Build and Deploy**。
3. 点击 **Run workflow**。
4. `refresh_data=true` 执行完整刷新；设为 `false` 只发布已提交快照。

也可以使用 GitHub CLI：

```bash
gh workflow run deploy.yml \
  --repo g5n-dev/ai-stack \
  -f refresh_data=true
```

不要在命令行参数中传递密钥；模型配置只能来自 GitHub Actions Secrets 或本地 `.env`。

## 8. 本地发布前验证

只预览静态 UI：

```bash
git clone https://github.com/g5n-dev/ai-stack.git
cd ai-stack/blog
hugo server -D
```

在 Python 3.11–3.13 环境运行稳定发布闸门（以下命令均从仓库根目录开始）：

```bash
npm ci --ignore-scripts
npm test
python3 -m pytest -q --ignore=tests/e2e
npm run build:css
bash scripts/rebuild_release_data.sh
python3 scripts/render_posts.py hugo --minify --cleanDestinationDir
cp blog/data/content_quality.json blog/public/data/content-quality.json
npm run build:search
python3 -m playwright install chromium
AI_STACK_PUBLIC_DIR="$PWD/blog/public" python3 -m pytest -q tests/e2e/test_static_site.py
```

完整检查清单见 [docs/V1_RELEASE_CHECKLIST.md](./docs/V1_RELEASE_CHECKLIST.md)。

## 9. 线上验证

部署完成后至少检查：

```bash
curl --fail --silent --show-error --head https://ai-stack.site/
curl --fail --silent --show-error https://ai-stack.site/data/tag-graph/index.json
curl --fail --silent --show-error https://ai-stack.site/data/stack-trends/index.json
```

浏览器烟测：

- 首页与归档能看到文章和真实更新时间。
- 搜索可以按关键词、来源和标签返回结果。
- 趋势筛选会改变数据，可下钻文章和图谱。
- [图谱](https://ai-stack.site/scenarios/)默认显示技术关联。点击连线核对共同事件，确认品牌可以单独浏览，再与趋势页核对同一窗口的曲线和证据。
- 切换至技术分层、标签社区和节点邻域，确认搜索、详情与返回趋势可用，空窗口不残留上一期证据。
- 移动端没有菜单、侧栏或抽屉遮挡。

## 10. 新鲜度监控

**System Monitoring & Content Quality Tracking** 每小时第 41 分钟运行，使用只读权限：

- 读取 `main` 的精确 SHA 和提交时间，并检查线上 `ai_stack_release_v1.json`。
- 线上 SHA 与 `main` 不一致超过 3 小时即失败；生产 release 超过 12 小时未更新即失败。
- 通过 Actions Summary 区分调度、持久化、构建、部署和生产收敛问题；长期状态直接查看 Actions 历史与 README 徽章。

监控失败不应通过放宽阈值解决。先判断是计划任务未启动、采集/质量闸门失败、推送冲突、部署失败还是线上缓存/资源问题。

对这个静态博客，以上证据比单独维护一套“7 天 SLO 报表服务”更合适。若需要周度复盘，可从 Actions 历史汇总部署成功率、新鲜度达标率和恢复时间；它是可选运营视图，不是发布依赖，也不新增常驻基础设施。

按步骤处理见 [新鲜度排障手册](./docs/operations/freshness-runbook.md)。

## 11. 常见故障

### 页面仍是旧样式

1. 确认改动已合并到 `main`，不是只存在本地分支。
2. 查看最新 Build and Deploy 是否包含该提交。
3. 检查 Pages deployment job 是否成功。
4. 比较线上与本地 CSS/JS 哈希，必要时强制刷新浏览器缓存。
5. 检查 Hugo 模板使用 `relURL`，资源路径没有写死为本机或错误子路径。

### 图谱或趋势内容加载失败

1. 技术关联先查 `/data/stack-trends/index.json`，全期结构再查 `/data/tag-graph/index.json`。确认 HTTP 200 与 JSON 格式。
2. 执行 `scripts/verify_graph.py` 和 `scripts/verify_stack_trends.py`。
3. 检查分片 path、bytes 与 sha256 是否和索引一致。
4. 确认 Deploy 上传的是本次构建后的 `blog/public`。

### 定时任务没有新文章

“成功运行但没有新增”可能是正常去重结果。检查 Actions Summary 中的候选数、重复数、来源错误和质量闸门，而不是只看提交数量。

### 生成提交推送失败

生产任务故意在并发冲突时失败关闭，不会强制覆盖 `main`。先同步最新主分支，确认人工改动与生成资产边界，再重新触发完整刷新。

### Secrets 无效

日志只能确认变量是否存在，不能打印值。轮换认证令牌后重新运行手动完整刷新；不要在 Issue 中粘贴响应头或请求命令。

## 12. 生产回执与恢复

- 每次 `production-verify` 成功都会上传 `verified-release-<sha>`，保留 90 天；它证明该精确 SHA 曾通过生产烟测，不是泛化的社交渠道回执。
- **Production Recovery** 只接受 40 位 `main` 祖先 SHA，且必须能找到来自成功 `deploy.yml` 的未过期生产验证回执；随后重建、部署并再次烟测该精确版本。
- 常规代码/样式回退：优先通过新的 PR revert 对应提交，让主发布链生成新的可审计版本。
- 生成数据回滚：优先修复生成器并重建，不直接手改清单或分片。
- 内容安全事件：使用 **Delete Post** 工作流的 dry run 核对，再执行删除与派生数据重建。
- 密钥事件：先轮换与撤销，再处理仓库历史和日志暴露面。

生产操作以 Actions 运行记录、PR CI 与 [v1.0 发布清单](./docs/V1_RELEASE_CHECKLIST.md) 为最终证据。

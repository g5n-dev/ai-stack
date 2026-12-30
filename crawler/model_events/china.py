"""Dated Chinese releases. A catalogue listing is scoped to its platform and region."""

from __future__ import annotations

import re

from bs4 import BeautifulSoup

from .types import Feed, Observation, day, sections, text


def bigmodel(body: str):
    for heading, block in sections(body, r"^\*\*(20\d\d-\d\d-\d\d)\*\*$"):
        title = text(block.partition("\n")[0])
        date = heading[1]
        match = re.fullmatch(r"(GLM-[A-Za-z0-9.-]+) (.{1,24})上线", title)
        if match:
            model = match[1]
            api = match[2].strip() == "模型 API"
            note = (
                "智谱开放了这个版本的 API 接入。" if api else "智谱在国内开放平台发布了这个版本。"
            )
            if "1M 上下文" in block and "最大输出 128K" in block:
                note += "可读入 1M 上下文，单次最多输出 128K。"
            yield Observation(date, "access", model, note, block)
            if "原生视觉编程" in block and "视觉理解" in block:
                yield Observation(
                    date,
                    "vision",
                    model + " Vision",
                    "屏幕也是输入。智谱展示了用视觉理解辅助界面、游戏与 3D 开发的能力。",
                    next(line for line in block.splitlines() if "原生视觉编程" in line),
                    family="GLM",
                )
        elif title == "Managed Agents 运行中引导" and "追加要求" in block:
            yield Observation(
                date,
                "steer",
                "GLM Managed Agents",
                "任务跑到一半想改主意？开发者可以追加要求，符合条件的消息可在下次请求前进入当前轮。",
                block,
                family="GLM",
            )


def bailian(body: str):
    # Different deployment regions can have different dates. Only take
    # listings inside a dated Beijing section, never a snapshot ID suffix.
    region = re.search(r'<Tab title="华北2（北京）">(.+?)</Tab>', body, re.S)
    if not region:
        return
    for header, content in sections(region[1], r"^ *### (20\d\d-\d\d-\d\d) *$"):
        names = re.findall(r"^ *#### ([a-z0-9.-]+) *$", content, re.M)
        if not names:
            continue
        date = header[1]
        for name in names:
            if re.fullmatch(r"qwen\d+(?:\.\d+)?-(?:plus|max|flash)(?:-preview)?", name):
                yield Observation(
                    date,
                    "preview" if name.endswith("-preview") else "access",
                    name,
                    "阿里云百炼在北京地域列出这一版本。其他地域的上架时间可能不同。",
                    name + " " + text(content),
                )
            elif re.fullmatch(r"wan\d+\.\d+-(?:image(?:-pro)?|t2v|i2v|r2v|videoedit|video)", name):
                yield Observation(
                    date,
                    "access",
                    name,
                    "通义万相在百炼北京地域上线了这一创作模型。",
                    name + " " + text(content),
                )
            if (
                re.fullmatch(r"qwen\d+(?:\.\d+)?-omni-flash-realtime", name)
                and "实时音视频交互" in content
            ):
                yield Observation(
                    date,
                    "voice",
                    name,
                    "千问在百炼北京地域开放实时音视频交互。说话、看画面、听回答，可以连在一起。",
                    name + " " + text(content),
                    family="Qwen",
                )
            if re.fullmatch(r"wan\d+\.\d+-video", name) and "参考、编辑、复刻、驱动" in content:
                yield Observation(
                    date,
                    "motion",
                    name,
                    "万相把参考、编辑、复刻和动作驱动放进同一个视频模型。这里记录百炼北京地域的上架日期。",
                    name + " " + text(content),
                    family="Wan",
                )


def ernie(body: str):
    for card in BeautifulSoup(body, "lxml").select("a[href]"):
        heading = card.find(["h2", "h3"])
        if not heading:
            continue
        title = text(heading.get_text(" ", strip=True))
        label = text(card.get_text(" ", strip=True))
        product = re.fullmatch(
            r"(ERNIE \d+(?:\.\d+)*(?: Flash)?(?: Preview| Base)?)(?: officially released.*)?", title
        )
        stamp = re.search(r"Product updates ([A-Za-z]+ \d{1,2}, 20\d\d)$", label)
        if product and stamp:
            yield Observation(
                day(stamp[1]),
                "preview" if product[1].endswith("Preview") else "launch",
                product[1],
                "百度文心的产品更新页公布了这一版本。",
                label,
            )


def mimo(body: str):
    for h in BeautifulSoup(body, "lxml").find_all("h2"):
        title = text(h.get_text(" "))
        match = re.fullmatch(
            r"(20\d\d-\d\d-\d\d) (mimo-v[\w.-]+)( Series)? (Released?|Update)", title, re.I
        )
        if not match:
            continue
        if match[3]:
            # Do not treat the family name as one of its individual editions.
            names = []
            items = h.find_next_sibling()
            if items and items.name == "ul":
                for item in items.select("li"):
                    line = text(item.get_text(" "))
                    name = re.match(re.escape(match[2]) + r"-[a-z0-9-]+(?=[：:])", line, re.I)
                    if name:
                        names.append(name[0])
        else:
            names = [match[2]]
        update = match[4].casefold() == "update"
        for name in names:
            yield Observation(
                match[1],
                "boost" if update else "launch",
                name,
                "小米更新了这一版本，改动见 MiMo 模型日志。"
                if update
                else "小米 MiMo 发布这个版本，接入条件见模型日志。",
                title + " " + name,
            )


def _mi_time(cell: str):
    # The same table uses both "10:00, October 21,2026" and "2026.6.30 00:00".
    value = re.fullmatch(
        r"(?:\d\d:\d\d, )?([A-Za-z]+ \d{1,2}, ?20\d\d|20\d\d\.\d{1,2}\.\d{1,2})"
        r"(?: \d\d:\d\d)? \(UTC\+8\)",
        cell,
    )
    return day(re.sub(r", *", ", ", value[1])) if value else ""


def mimo_routes(body: str):
    for table in BeautifulSoup(body, "lxml").select("table"):
        headers = [text(h.get_text(" ")).lower() for h in table.find_all("th")]
        if headers[:4] != [
            "deprecated model",
            "deprecated time",
            "system replacement time",
            "system replacement model",
        ]:
            continue
        for row in table.select("tr"):
            values = [text(d.get_text(" ")) for d in row.find_all("td")]
            if len(values) < 4:
                continue
            old, until, start, new = values[:4]
            if not all(re.fullmatch(r"mimo-v[\w.-]+", n) for n in (old, new)) or old == new:
                continue
            switch, end = _mi_time(start), _mi_time(until)
            if not switch or not end or switch >= end:
                continue
            proof = " | ".join(values[:4])
            yield Observation(
                switch,
                "transfer",
                old,
                f"小米开始把旧型号请求自动转到 {new}。旧名称仍可用一段时间。",
                proof,
                to=new,
            )
            yield Observation(
                end,
                "shutdown",
                old,
                f"小米停止接受这一旧模型 ID，替代型号是 {new}。",
                proof,
            )


def longcat(body: str):
    for h in BeautifulSoup(body, "lxml").find_all("h3"):
        section = h.find_previous_sibling("h2")
        if not section:
            continue
        stamp = re.fullmatch(r"版本[:：] *(20\d\d-\d\d-\d\d)", text(section.get_text(" ")))
        if not stamp:
            continue
        title = text(h.get_text(" "))
        name = re.match(r"^(LongCat-[\w.-]+) (上线|发布|升级)(?:$| & )", title)
        if name:
            kind = (
                "preview"
                if "preview" in name[1].lower()
                else "boost"
                if name[2] == "升级"
                else "launch"
            )
            yield Observation(
                stamp[1], kind, name[1], "美团 LongCat 开放平台公布了该模型的更新。", title
            )
        elif title == "LongCat 部分模型服务下线":
            body_list = h.find_next_sibling()
            if not body_list or body_list.name != "ul":
                continue
            line = text(body_list.get_text(" "))
            retirement = re.search(
                r"自 (20\d\d)年(\d{1,2})月(\d{1,2})日 起，平台将停止以下 \d+ 个模型的调用服务", line
            )
            if not retirement:
                continue
            effective = "-".join(v.zfill(2) for v in retirement.groups())
            for model in body_list.stripped_strings:
                if re.fullmatch(r"LongCat-[\w.-]+", model):
                    yield Observation(
                        effective,
                        "sunset",
                        model,
                        "美团 LongCat 公告列出的停止调用日期。请按开放平台说明迁移。",
                        retirement[0] + " " + model,
                    )


def hunyuan(body: str):
    for line in body.splitlines():
        record = text(line)
        opening = re.match(
            r"^\s*\[(20\d\d-\d\d-\d\d)\].*?We open-source (Hy\d+(?:\.\d+)?(?: preview)?)"
            r" model weights on Hugging Face",
            record,
        )
        if opening and "huggingface.co/tencent/" in line:
            yield Observation(
                opening[1],
                "open",
                opening[2],
                "腾讯混元公开预览模型权重，可从官方仓库核对许可与部署要求。",
                record,
            )
        image = re.match(
            r"^- ([A-Z][a-z]+ \d{1,2}, 20\d\d): .{1,5}(HunyuanImage-[\w.-]+) - ", record
        )
        if image and "huggingface.co/tencent/" in line:
            yield Observation(
                day(image[1]), "open", image[2], "腾讯混元发布了新的生图模型权重。", record
            )


def kling(body: str):
    for article in BeautifulSoup(body, "lxml").select("article"):
        stamp = article.find("time")
        if not stamp or not day(stamp.get_text()):
            continue
        date = day(stamp.get_text())
        line = text(article.get_text(" "))
        if "Motion Control: Major Launch" in line and "Motion Capture" in line:
            yield Observation(
                date,
                "motion",
                "Kling Motion Control",
                "可灵发布动作控制更新。让生成的视频跟随参考动作，公告还提到了面部一致性。",
                line,
                family="Kling",
            )
        elif "Cinema-Grade Native 4K, Now on Kling AI" in line:
            yield Observation(
                date,
                "motion",
                "Kling Native 4K",
                "可灵宣布支持原生 4K 视频输出，具体开放范围见更新记录。",
                line,
                family="Kling",
            )
        elif "Kling AI Now Supports Dolby Vision" in line:
            yield Observation(
                date,
                "motion",
                "Kling Dolby Vision",
                "可灵宣布支持杜比视界，更新涉及色彩、对比度和细节呈现。",
                line,
                family="Kling",
            )
        else:
            version = re.search(
                r"(Kling(?: Image)? \d+\.\d+(?: Preview)?) (?:is Now Live|Is Here|"
                r"Model Now Fully Rolled Out|Model Series Upgrade)|Meet All-New (Kling \d+\.\d+)!",
                line,
            )
            if version:
                name = version[1] or version[2]
                kind = (
                    "preview" if "Preview" in name else "boost" if "Upgrade" in line else "launch"
                )
                yield Observation(
                    date, kind, name, "可灵公布该版本的创作能力，开放范围以更新日志为准。", line
                )


def step(body: str):
    for line in body.splitlines():
        part = text(line)
        match = re.search(r"(20\d\d) 年 (\d{1,2}) 月 (\d{1,2}) 日", part)
        if not match:
            continue
        stamp = "-".join(v.zfill(2) for v in match.groups())
        if (
            part.startswith("北京时间")
            and "Step Plan 新增支持 StepAudio 3 系列语音模型" in part
            and "实时语音对话" in part
        ):
            yield Observation(
                stamp,
                "voice",
                "Step Plan / StepAudio 3",
                "阶跃星辰把 StepAudio 3 系列接入 Step Plan，支持实时对话和语音合成。",
                part,
                family="Step",
            )
        match = re.match(r"(step-[\w.-]+) 已于", part)
        if match and "在 Step Plan 停止服务" in part:
            yield Observation(
                stamp,
                "retire",
                match[1],
                "阶跃星辰停止在 Step Plan 通道提供这一版本，公告只涉及该通道。",
                part,
            )


def minicpm(body: str):
    # A dated release has to identify the model *and* what shipped. Ignore
    # benchmarks, dates embedded in model names, community posts and plans.
    news = body.partition("### Community milestones")[0]
    for hit in re.finditer(r"^- \*\*(20\d\d-\d\d-\d\d)\*\* ([^\n]+)$", news, re.M):
        line = text(hit[2]).lstrip("· ")
        version = re.search(r"\bMiniCPM-([Vo]) \d+(?:\.\d+)?\b", line)
        if "open-source the MiniCPM-OCR suite" in line and "result verification" in line:
            yield Observation(
                hit[1],
                "vision",
                "MiniCPM-OCR",
                "扫描件里的字读完了，怎么知道有没有读错？这套工具把文档解析和结果核验交给两个模型。",
                line,
                family="MiniCPM",
            )
        elif version:
            model = version[0]
            if f"Released {model}, with mixed" in line and "visual token compression" in line:
                yield Observation(
                    hit[1],
                    "vision",
                    model,
                    "图片太大，手机吃不消？这个版本用混合压缩减少图像占用的词元，支持移动端部署。"
                    if "mobile deployment support" in line
                    else "这个版本引入了混合视觉词元压缩。",
                    line,
                    family="MiniCPM",
                )
            elif f"{model} released" in line and "open-source MoE" in line and "on-device" in line:
                yield Observation(
                    hit[1],
                    "vision",
                    model,
                    "识图也能用上端侧的混合专家模型。看看开发团队怎样在本机处理视觉输入。",
                    line,
                    family="MiniCPM",
                )
            elif f"We release {model} API" in line and "listen, watch and speak" in line:
                yield Observation(
                    hit[1],
                    "vision",
                    model + " API",
                    "边看画面边听你提问，还能开口回应。团队宣布开放这一多模态接口。",
                    line,
                    family="MiniCPM",
                )
            elif f"We open source {model}." in line and "model weights" in line:
                yield Observation(hit[1], "open", model, "开发团队公布了模型权重和部署资料。", line)
            elif line.startswith(f"Released API access for {model}."):
                yield Observation(hit[1], "access", model, "开发团队为这一型号开放了 API。", line)


def skyreels(body: str):
    features = re.search(r"SkyReels V3 natively supports [^\n]+", body)
    if not features or "video generation guided by audio" not in features[0]:
        return
    for hit in re.finditer(
        r"^\* ([A-Z][a-z]{2} \d{1,2}, 20\d\d): [^\n]*?We release the inference code "
        r"and model weights of \[SkyReels-V3\]",
        body,
        re.M,
    ):
        yield Observation(
            day(hit[1]),
            "motion",
            "SkyReels-V3",
            "先给一段声音，画面跟着走。团队发布支持音频引导视频生成的 V3 推理代码和权重。",
            hit[0] + " " + features[0],
            family="SkyReels",
        )


def docs(base: str, parse) -> Feed:
    return Feed(base + ".md", parse, base)


FEEDS = {
    "minicpm": Feed(
        "https://raw.githubusercontent.com/OpenBMB/MiniCPM-V/main/README.md",
        minicpm,
        "https://github.com/OpenBMB/MiniCPM-V",
    ),
    "bigmodel": docs("https://docs.bigmodel.cn/cn/update/new-releases", bigmodel),
    "bailian": docs("https://help.aliyun.com/zh/model-studio/newly-released-models", bailian),
    "ernie": Feed("https://ernie.baidu.com/research/", ernie),
    "mimo": Feed("https://mimo.mi.com/docs/en-US/updates/model", mimo),
    "mimo-routing": Feed("https://mimo.mi.com/docs/en-US/updates/deprecate", mimo_routes),
    "longcat": Feed("https://longcat.chat/platform/docs/zh/change-log", longcat),
    "kling": Feed("https://kling.ai/release-note/release-history", kling),
}
# Specific notices and model repositories have a fixed scope. Read them on
# a full history import, not on each scheduled refresh.
BACKFILL = {
    "skyreels-v3": Feed(
        "https://raw.githubusercontent.com/SkyworkAI/SkyReels-V3/main/README.md",
        skyreels,
        "https://github.com/SkyworkAI/SkyReels-V3",
    ),
    "step-plan-voice": docs(
        "https://platform.stepfun.com/docs/zh/announcements/step-plan-stepaudio-3", step
    ),
    "step-plan-5": docs(
        "https://platform.stepfun.com/docs/zh/announcements/step-5-preview-retirement", step
    ),
}
for repo in ("Hy3-preview", "HunyuanImage-3.0"):
    BACKFILL["tencent-" + repo.lower()] = Feed(
        f"https://raw.githubusercontent.com/Tencent-Hunyuan/{repo}/main/README.md",
        hunyuan,
        f"https://github.com/Tencent-Hunyuan/{repo}",
    )

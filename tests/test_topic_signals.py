from datetime import UTC, datetime, timedelta

from ai_stack.topic_groups import subject_tags, topic_categories
from processor.trend_comparison import compare_topic, comparison_basis


def test_subjects_exclude_metadata_before_limiting_and_keep_technical_distinctions():
    tags = [
        "博客与播客",
        "Hacker News",
        "cs.MA",
        "来源转写",
        "Advanced (300)",
        "Announcements",
        "Company",
        "AI",
        "工程实践",
        "Machine learning",
        "机器学习",
        "ReAct",
        "React",
        "C++",
        "C",
        "AI编程",
    ]
    assert subject_tags(tags) == ["机器学习", "ReAct", "React", "C++", "C", "AI 编程"]
    assert subject_tags(["arXiv", "cs.CL", "来源快报", "AI"]) == []
    assert topic_categories(["ArXiv", "RAG", "AI Agent", "大语言模型"]) == [
        "智能体与检索",
        "模型与学习",
    ]
    assert topic_categories(["Hacker News", "AI"]) == []


CUT = datetime(2026, 8, 30, tzinfo=UTC)
SPAN = timedelta(days=7)


def sample(current, previous):
    events = []
    for period, samples in enumerate([current, previous]):
        for source, (total, hits) in samples.items():
            for i in range(total):
                key = str(len(events))
                events.append(
                    {
                        "event_id": key,
                        "canonical_event_id": key,
                        "source": source,
                        "occurred_at": (
                            CUT - period * SPAN - timedelta(days=i % 7, hours=1)
                        ).isoformat(),
                        "topics": ["RAG"] if i < hits else [],
                    }
                )
    return events


def signal(current, previous):
    basis = comparison_basis(sample(current, previous), cutoff=CUT, duration=SPAN)
    return compare_topic("RAG", basis)


def test_source_mix_and_archive_volume_do_not_imply_growth():
    assert signal({"a": (400, 40)}, {"a": (100, 10)})["state"] == "steady"
    # Even though the gross count rose from 17 to 73, neither channel moved.
    adjusted = signal({"a": (90, 72), "b": (10, 1)}, {"a": (10, 8), "b": (90, 9)})
    assert adjusted["delta_pp"] == 0
    assert adjusted["state"] == "steady"
    assert adjusted["current_pct"] == adjusted["previous_pct"] == 45
    decline = signal({"a": (400, 50)}, {"a": (100, 35)})
    assert decline["delta_pp"] == -22.5
    assert decline["state"] == "cooling"


def test_no_comparison_without_an_observed_baseline_or_matching_channels():
    for prior in ({}, {"b": (40, 12)}, {"a": (4, 0)}):
        result = signal({"a": (50, 12)}, prior)
        assert result["state"] == "insufficient"
        assert result["delta_pp"] is None
    assert signal({"a": (100, 25)}, {"a": (100, 0)})["state"] == "new"
    assert signal({"a": (100, 2)}, {"a": (100, 0)})["state"] == "insufficient"
    assert signal({"a": (100, 3)}, {"a": (100, 0)})["state"] == "new"
    assert signal({"a": (100, 30)}, {"a": (100, 5)})["state"] == "rising"


def test_comparison_conserves_canonical_events_and_marks_gaps():
    events = sample({"a": (50, 20)}, {"a": (70, 2)})
    for row in events[:50]:
        row["occurred_at"] = (CUT - SPAN).isoformat()
    events += [
        {**events[0], "event_id": "copy"},
        {**events[0], "event_id": "future", "occurred_at": (CUT + SPAN).isoformat()},
    ]
    basis = comparison_basis(events, cutoff=CUT, duration=SPAN)
    assert basis["current"]["total"] == 50
    assert basis["current"]["active_days"] == 1
    assert basis["previous"]["total"] == 70
    assert compare_topic("RAG", basis)["state"] == "insufficient"


def test_only_headlines_and_source_quotes_can_promote_a_technical_subject():
    from ai_stack.topic_groups import post_subjects

    tags = ["AI Agent", "数据库", "Python", "Prompt 工程", "来源快报", "掘金"]
    meta = {"content_mode": "source_brief", "tags": tags, "title": "MCP 在编辑器的使用"}
    body = (
        "## 来源摘要/节选\n\n公开展示已截断至最多 800 个字符；请访问原始来源查看完整上下文。\n\n"
        "> 第一段\n>\n> 使用检索增强生成，结合多模态搜索。\n\n"
        "## 来源说明\n\n> 不要根据这里的 Python 或数据库分配主题。\n"
    )
    assert post_subjects(meta, body) == ["MCP", "RAG", "多模态"]
    assert post_subjects({**meta, "source_capture_mode": "metadata_only"}, body) == ["MCP"]
    assert post_subjects({**meta, "source": "github_trending", "tags": ["Python"]}, "") == [
        "MCP",
        "Python",
    ]
    assert post_subjects({**meta, "tags": ["cs.CV", "计算机视觉"]}, "") == ["MCP", "计算机视觉"]
    assert post_subjects(
        {**meta, "tags": ["来源转写"], "content_mode": "evidence_backed_rewrite"}, body
    ) == ["MCP"]


def test_term_discovery_distinguishes_first_returning_unobserved_and_isolated_mentions():
    from processor.keyword_trends import discover

    events = sample({"a": (42, 4)}, {"a": (38, 0)})
    for row in events[:4]:
        row["topics"] += ["Returning"]
    events[0]["topics"].append("Single")
    events.append(
        {
            "event_id": "older",
            "canonical_event_id": "older",
            "topics": ["Returning"],
            "occurred_at": (CUT - timedelta(days=190)).isoformat(),
            "source": "a",
        }
    )
    result = {item["name"]: item for item in discover(events, cutoff=CUT, duration=SPAN)}
    assert result["RAG"]["state"] == "emerging"
    assert result["Returning"]["state"] == "returning"
    assert result["Single"]["state"] == "watch"
    assert result["Returning"]["first"] == events[-1]["occurred_at"]
    assert all(
        item["state"] == "watch" for item in discover(events[:42], cutoff=CUT, duration=SPAN)
    )


def test_keyword_history_does_not_double_count_aliases_or_expand_registered_terms():
    from processor.keyword_trends import chart_rows, keyword_events, keywords

    assert keywords("Part 1: Llama.cpp and llama.cpp, Foundation Models") == [
        "llama.cpp",
        "Foundation Model",
    ]
    assert keywords("GPT‑5.6 for storage") == ["GPT-5.6"]
    rows = sample({"a": (3, 1)}, {})
    for i, row in enumerate(rows):
        row.update(title="RAG ranking with FlashGate", internal_url=f"/posts/{i}/")
    rows.append({**rows[0], "event_id": "alias", "title": "IgnoreThis"})
    rows.append(
        {
            **rows[0],
            "event_id": "future",
            "canonical_event_id": "future",
            "occurred_at": (CUT + SPAN).isoformat(),
            "title": "NotYet",
        }
    )
    events = keyword_events(rows, cutoff=CUT)
    assert len(events) == 3
    assert sum("RAG" in event["topics"] for event in events) == 1
    assert sum("FlashGate" in event["topics"] for event in events) == 3
    assert [row["url"] for row in chart_rows(events, CUT)] == [
        "/posts/2/",
        "/posts/1/",
        "/posts/0/",
    ]


def test_explanations_cover_curated_signals_without_guessing_unknown_names():
    from ai_stack.topic_groups import topic_intro

    assert "检索增强生成" in topic_intro("RAG")
    assert "编程智能体" in topic_intro("ACP")
    assert "量化" in topic_intro("llama.cpp")
    assert topic_intro("Unknown new model") == ""


def test_graph_tags_use_the_same_definition_as_the_directory(tmp_path):
    from ai_stack.topic_groups import topic_intro
    from processor.tag_graph import TagGraphBuilder

    builder = TagGraphBuilder(content_dir=str(tmp_path), enable_content_mining=False)
    builder._parse_article_tags(
        tmp_path / "demo.md", content="Demo", frontmatter={"title": "RAG", "tags": ["RAG"]}
    )
    assert builder.tags["RAG"]["description"] == topic_intro("RAG")


def test_personal_names_do_not_create_model_topics_or_graph_edges(tmp_path):
    from ai_stack.topic_groups import evidence_subjects, post_subjects
    from processor.keyword_trends import keywords
    from processor.tag_graph import TagGraphBuilder

    title = "Claude Shannon: Scientific Aspects of Juggling (1993) [pdf]"
    tags = ["Claude", "Hacker News", "来源快报"]
    meta = {"title": title, "tags": tags, "content_mode": "source_brief"}
    for name in [title, "Claude E. Shannon", "Claude Elwood Shannon", "关于CLAUDE‑SHANNON的资料"]:
        assert "Claude" not in keywords(name)
        assert evidence_subjects(tags, name, "") == []
        assert evidence_subjects(tags, "Lecture", name, preserve_reviewed=True) == []
    for mode in ["source_brief", "interpreted_brief", "evidence_backed_rewrite", ""]:
        assert post_subjects({**meta, "content_mode": mode}, "") == []
    assert post_subjects(meta, "## 来源摘要/节选\n\n> Using Claude for a summary.") == ["Claude"]
    assert post_subjects({**meta, "source_capture_mode": "metadata_only"}, "Claude") == []
    assert "Claude" in keywords("Claude reads Claude Shannon")
    assert "Claude" in evidence_subjects([], "Claude reads Claude E. Shannon", "")
    assert "Claude Code" in evidence_subjects([], "Claude Code on Claude Shannon", "")
    assert "Claude" in evidence_subjects([], "Claude ShannonX", "")
    assert "Qwen" in evidence_subjects([], "Qwen reads Claude Shannon", "")
    builder = TagGraphBuilder(str(tmp_path), enable_content_mining=False)
    builder._parse_article_tags(tmp_path / "lecture.md", content="", frontmatter=meta)
    assert not builder.article_tags
    assert meta["tags"][0] == "Claude" and meta["title"] == title


def test_native_taxonomies_drop_only_unconfirmed_auto_labels_in_private_render(tmp_path):
    import yaml

    from scripts.render_posts import rendering_input

    content = tmp_path / "content"
    (content / "posts").mkdir(parents=True)
    document = (
        '---\ntitle: "Claude Shannon"\ndate: 2027-01-01T12:18:08+08:00\nentry_kind: auto\n'
        "content_mode: source_brief\ntags:\n- Claude\n- Hacker News\ncategories: [平台与应用]\n"
        "---\n\n## 来源摘要/节选\n\n> Scientific Aspects of Juggling (1993)\n"
    )
    samples = {
        "auto": document,
        "manual": document.replace("entry_kind: auto", "entry_kind: manual"),
        "mixed": document + "> Described by Claude Sonnet.\n",
        "custom": document.replace("平台与应用", "资料"),
    }
    for name, text in samples.items():
        (content / f"posts/{name}.md").write_text(text)
    with rendering_input(content, tmp_path / "registry") as view:
        assert view != content
        for name, text in samples.items():
            rendered = (view / f"posts/{name}.md").read_text()
            assert (content / f"posts/{name}.md").read_text() == text
            if name in {"manual", "mixed"}:
                assert rendered == text
                continue
            header, body = rendered[4:].split("\n---\n")
            assert body == text.split("\n---\n")[1]
            assert "date: 2027-01-01T12:18:08+08:00" in header
            assert yaml.safe_load(header)["tags"] == ["Hacker News"]
            assert yaml.safe_load(header)["categories"] == ([] if name == "auto" else ["资料"])
    assert not view.exists()


def test_headlines_keep_models_and_vendors_distinct_from_newsletters_and_journals():
    from ai_stack.topic_groups import evidence_subjects
    from processor.keyword_trends import keywords

    assert subject_tags(
        ["ainews: weekday roundups", "Thought Leadership", "Release", "cond-mat.dis-nn",
         "School of Engineering", "physics.chem-ph", "Anthropic"]
    ) == ["Anthropic"]
    assert subject_tags(["Generative AI", "生成式 AI", "Health care", "Health"]) == [
        "生成式 AI", "Health"
    ]
    assert evidence_subjects([], "Anthropic announces Claude Opus 5.6", "") == [
        "Claude", "Anthropic", "Opus 5.6"
    ]
    assert "MIT" not in keywords("MIT license on GitHub")
    assert "AI 484" not in keywords("Import AI 484: new papers")
    assert "GPT-6.3" in keywords("Introducing GPT‑6.3 Astra")


def test_keyword_discovery_preserves_project_names_and_exact_model_versions():
    from ai_stack.topic_groups import evidence_subjects
    from processor.keyword_trends import keyword_events, keywords

    assert keywords("MO-GEPA: RUA‑R1 and AHa-3D") == ["MO-GEPA", "RUA-R1", "AHa-3D"]
    assert keywords("Gemini Live 1 and Gemini Live Duplex 1") == [
        "Gemini", "Gemini Live 1", "Gemini Live Duplex 1"
    ]
    assert keywords("Top 100 SOTA models Under 50 MB") == []
    for title in ("GPT-6.30", "GPT-6.3.1", "AGPT6.3", "GPT-6.3Beta"):
        assert "GPT-6.3" not in evidence_subjects([], title, "")
    rows = sample({"a": (3, 0)}, {})
    for row, title in zip(
        rows, ["体验GPT6.3Astra建模", "GPT‑6.3 Astra", "GPT-6.3."], strict=True
    ):
        row.update(title=title, topics=evidence_subjects([], title, ""))
    assert [e["topics"] for e in keyword_events(rows, cutoff=CUT)] == [["GPT-6.3"]] * 3


def test_recent_discoveries_are_not_displaced_by_alphabetical_order():
    from processor.keyword_trends import discover

    events = sample({"a": (24, 0)}, {"a": (24, 0)})
    for i, event in enumerate(events[:24]):
        event["occurred_at"] = (CUT - timedelta(hours=i + 1)).isoformat()
        event["topics"] = [f"Word{24 - i:02d}"]
    board = discover(events, cutoff=CUT, duration=SPAN)
    assert [row["name"] for row in board[:3]] == ["Word24", "Word23", "Word22"]
    assert all(row["state"] == "watch" for row in board)


def test_developer_subjects_require_a_specific_headline_or_existing_tag():
    from ai_stack.topic_groups import evidence_subjects

    assert evidence_subjects([], "Modern JavaScript and its developer tools", "") == [
        "JavaScript", "Developer tools"
    ]
    assert evidence_subjects([], "从 Java 到 Kotlin 与 Android", "") == [
        "Java", "Kotlin", "Android"
    ]
    assert evidence_subjects([], "Google Antigravity ACP", "") == ["ACP"]
    assert evidence_subjects([], "ACP activity in soil", "Rust and Python") == []
    assert evidence_subjects([], "Python on K8s", "") == ["Python", "Kubernetes"]


def test_ontology_covers_the_registry_and_keeps_brand_and_discovery_channels_separate():
    from ai_stack.topic_groups import _config, _glossary, _registry, topic_kind, topic_scenarios

    groups, _, _ = _registry()
    glossary = _glossary()
    assert all(entry.get("kind") for entry in glossary.values())
    assert all(term in glossary for term, group in groups.items() if group)
    assert all(groups.get(rule["term"]) for rule in _config()["evidence"])
    assert topic_kind("Anthropic") == topic_kind("OpenAI") == "机构"
    assert topic_kind("Mistral") == "品牌"
    assert topic_kind("Claude Code") == "工具"
    assert topic_kind("Claude") == "模型"
    assert topic_kind("MCP") == "协议"
    assert topic_scenarios(["AI 编程", "OpenAI", "Text-to-SQL", "知识蒸馏"]) == ["AI 编程", "Text-to-SQL"]
    assert subject_tags(["掘金", "Hacker News", "博客与播客", "cs.CL", "GitHub", "arXiv"]) == []


def test_concrete_subjects_come_from_bounded_source_evidence_only():
    from ai_stack.topic_groups import evidence_subjects, post_subjects, topic_scenarios

    text = (
        "## 要点解读\n\n### 用在哪里\n\n数据库、代码生成、智能体评测、强化学习。\n\n"
        "## 来源摘要/节选\n\n> We introduce stored records for coding agents.\n>\n"
        "> We use semantic caching to reuse successful queries.\n\n"
        "## 来源说明\n\n我们还推荐阅读多智能体和视频编辑的文章。"
    )
    info = {"title": "A new text-to-SQL assistant", "content_mode": "interpreted_brief", "tags": ["AI"]}
    topics = post_subjects(info, text)
    assert topics == ["Text-to-SQL", "AI 编程", "智能体记忆", "语义缓存", "AI Agent"]
    assert topic_scenarios(topics) == ["Text-to-SQL", "AI 编程"]
    assert "代码审查" not in evidence_subjects([], "", "。" * 1500 + "代码审查")
    assert "模型裁判" in evidence_subjects([], "Auditing LLM-as-a-Judge Biases", "")
    assert "大语言模型" not in evidence_subjects([], "Small Language Models", "")
    assert "大语言模型" not in evidence_subjects([], "Vision-Language Models", "")
    assert "大语言模型" in evidence_subjects([], "LLMs with Sparse Attention", "")
    assert "模型微调" not in evidence_subjects(
        ["模型微调"], "Without any fine-tuning", "Our baseline uses fine-tuning."
    )
    assert "模型微调" not in evidence_subjects(["模型微调"], "免微调的方案", "")
    assert "模型微调" in evidence_subjects([], "Fine-tuning an LLM", "")
    assert evidence_subjects(["数据库", "大语言模型"], "OpenAI is expanding storage", "") == ["OpenAI"]


def test_technical_capacity_is_not_consumed_by_vendor_names():
    from processor.stack_trends import BRAND_TREND_LIMIT, TECHNICAL_TREND_LIMIT, _window_candidates

    brands = [{"topic": name} for name in ("OpenAI", "Anthropic", "Google DeepMind", "Mistral", "METR")]
    methods = [{"topic": "方法" + str(n)} for n in range(TECHNICAL_TREND_LIMIT + 3)]
    ordered = [brands[0], methods[0], *brands[1:], *methods[1:]]
    result = _window_candidates(ordered)
    assert result[:2] == ordered[:2]
    assert [row for row in result if row in methods] == methods[:TECHNICAL_TREND_LIMIT]
    assert [row for row in result if row in brands] == brands[:BRAND_TREND_LIMIT]


def test_full_graph_uses_subject_types_and_names_mixed_communities_after_a_technical_topic(tmp_path):
    from processor.tag_graph import TagGraphBuilder, build_weighted_tag_communities

    builder = TagGraphBuilder(str(tmp_path), enable_content_mining=False)
    builder._parse_article_tags(
        tmp_path / "report.md",
        content="## 来源摘要/节选\n\n> We study reinforcement learning.",
        frontmatter={"content_mode": "source_brief", "title": "OpenAI model evaluation"},
    )
    by_name = {n["name"]: n["category"] for n in builder.get_tag_nodes()}
    assert by_name["OpenAI"] == "机构"
    assert by_name["强化学习"] == "方法"
    nodes = [
        {"id": "tag:OpenAI", "name": "OpenAI", "category": "机构", "article_count": 50},
        {"id": "tag:强化学习", "name": "强化学习", "category": "方法", "article_count": 4},
    ]
    edges = [{"type": "cooccurrence", "source": nodes[0]["id"], "target": nodes[1]["id"], "weight": 2}]
    group, = build_weighted_tag_communities(nodes, edges)["communities"]
    assert group["name"] == "强化学习"

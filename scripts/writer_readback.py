"""Offline checks for the source text, chart and single editorial sentence."""

from __future__ import annotations

from processor.reading_article import VERSION, article_plan, paragraphs
from processor.reading_perspective import editorial_line
from processor.reading_structure import valid_outline
from processor.writing import Material


def article_readback(material: Material, data: dict | None) -> dict:
    """A private score sheet covers exactly the selected words, including the chart."""
    if data is None:
        if article_plan(material):
            raise ValueError("missing source article")
        return {"error": "source_only", "text": ""}
    blocks = paragraphs(material, data)
    if line := editorial_line(data):
        blocks.insert(0, "编辑观点\n" + line)
    outline = material.outline
    if not valid_outline(material.passage, outline):
        raise ValueError("invalid evidence for chart")
    # As in reading-context.html, a measured relationship can be illustrated
    # only if the full supporting sentence is visible in these paragraphs.
    figure = {}
    if outline.get("result") in data["spans"]:
        if "compare" in outline:
            label, before, after = outline["compare"]
            blocks.append(f"原句中的{label}变化\n原先 {before}%\n变化后 {after}%")
            figure = {"compare": outline["compare"]}
        elif "rate" in outline:
            label, rate, scope = outline["rate"]
            blocks.append(f"{scope} 上的测试结果\n{label} {rate}%")
            figure = {"rate": outline["rate"]}
    return {"error": "", "text": "\n\n".join(blocks), "figure": figure}


def completed_batch(run: dict) -> bool:
    """Zero starts are valid only for an explicitly recorded no-inference batch."""
    if not run.get("stopped"):
        return False
    if run.get("starts") == 1:
        return run.get("variant") != "extractive" and run.get("requests", 1) > 0
    if run.get("starts") != 0 or run.get("requests") != 0 or run.get("tokens") != 0:
        return False
    return (
        run.get("sample", {}).get("article_mode") == VERSION
        and bool(run.get("attempts"))
        and all(
            row["task"] == "article"
            and not row["prompt_digest"]
            and not (row.get("article_data") or {}).get("adapter")
            for row in run["attempts"]
        )
    )

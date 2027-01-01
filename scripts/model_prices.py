"""Capture the vendors' posted USD rates. Benchmark medians stay in model_benchmarks."""

from __future__ import annotations

import argparse
import json
import re
from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, date, datetime
from decimal import Decimal
from pathlib import Path

import requests
from bs4 import BeautifulSoup

from scripts.model_benchmarks import number, read, require

FILE = Path("blog/data/model_prices.json")
URLS = {
    "DeepSeek": "https://api-docs.deepseek.com/quick_start/pricing/",
    "Z.ai": "https://docs.z.ai/guides/overview/pricing",
    "MiniMax": "https://platform.minimax.io/docs/pricing/overview",
    "OpenAI": "https://developers.openai.com/api/docs/pricing",
    "Anthropic": "https://platform.claude.com/docs/en/about-claude/pricing",
    "Google": "https://aistudio.google.com/docs/pricing",
    "Grok API": "https://docs.grok.com/developers/models",
    "Grok": "https://docs.grok.com/developers/models/grok-imagine-video-1.5",
    "Alibaba Cloud": "https://www.alibabacloud.com/help/en/model-studio/model-pricing",
}
# An explicit billing basis prevents mixing seconds, tokens, audio and images.
BASIS = {
    "OpenAI": {"short", "image", "live", "transcribe", "translate"},
    "Anthropic": {"base"},
    "Google": {"standard", "omni"},
    "Grok": {"output"},
    "Grok API": {"grok-api"},
    "Alibaba Cloud": {
        "duration",
        "qwen",
        "qwen-plain",
        "qwen-thinking",
        "wan-t2v",
        "wanx-i2v",
        "happywan-video-generation",
        "qwen-image-generation-and-editing",
        "qwen-asr",
        "qwen-asr-realtime",
        "qwen-tts",
        "qwen-tts-realtime",
    },
    "DeepSeek": {"off-peak", "peak"},
    "Z.ai": {"glm"},
    "MiniMax": {"minimax", "h3"},
}
GEMINI = ("gemini-4-carbon", "gemini-4-neon", "gemini-4-hydrogen", "gemini-helium")
WAN = ("wan3.0-video", "wan3.0-video-prime")
BAND = r"(?:0|[0-9]{1,4}[KM])<Token≤[0-9]{1,4}[KM]"
MONEY = r"\$(\d{1,5}(?:\.\d{1,8})?)"


def dollars(text):
    match = re.fullmatch(MONEY, text)
    require(match, "not a single dollar price")
    return float(match[1])


def cells(row):
    return [" ".join(c.get_text(" ", strip=True).split()) for c in row.find_all(["td", "th"])]


def openai(page):
    text = page.get_text(" ", strip=True)
    require(
        "Prices per 1M tokens" in text and "272,000 input tokens" in text, "OpenAI pricing basis"
    )
    table = page.select_one('#content-switcher-latest-pricing [data-value="standard"] table')
    rows = table.find_all("tr")
    require(cells(rows[1])[:3] == ["Model", "Input", "Output"], "text header")

    def short(value):
        match = re.fullmatch("Short " + MONEY + " Long " + MONEY, value)
        require(match, "changed context bands")
        return float(match[1])

    for row in rows[2:]:
        name, inp, out = cells(row)[:3]
        yield {"name": name, "basis": "short", "input": short(inp), "output": short(out)}
    images = page.select_one(
        '#content-switcher-multimodal-image-pricing [data-value="standard"] table'
    )
    rows = images.find_all("tr")
    require(cells(rows[0])[:4] == ["Model", "Modality", "Input", "Output"], "image header")
    for row in rows[1:]:
        values = cells(row)
        if values[1] == "Image":
            yield {
                "name": values[0],
                "basis": "image",
                "input": dollars(values[2]),
                "output": dollars(values[3]),
            }
    live = next(
        t
        for t in page.select("table")
        if cells(t.tr) == ["Model", "Active audio", "Active audio and video", "Standby"]
    )
    for row in live.find_all("tr")[1:]:
        model, active, _, _ = cells(row)
        require(active.endswith(" / minute"), "audio unit")
        yield {"name": model, "basis": "live", "output": dollars(active.removesuffix(" / minute"))}
    speech = page.find(id="transcription-and-speech").find_next("table")
    require(cells(speech.tr)[-1] == "Estimated cost", "expected per-minute estimates")
    for row in speech.select("tr")[1:]:
        name, use, *_, price = cells(row)
        require(price.endswith(" / minute"), "no minute unit")
        basis = {"Live translation": "translate", "Live transcription": "transcribe"}[use]
        yield dict(name=name, basis=basis, output=dollars(price.removesuffix(" / minute")))


def anthropic(page):
    table = next(t for t in page.select("table") if "Base tokens" in t.get_text(" ", strip=True))
    rows = table.find_all("tr")
    require(cells(rows[1])[:3] == ["Name", "Input", "Output"], "Anthropic base header")
    for row in rows[2:]:
        if not row.select_one("td[data-featured]"):
            continue
        name = next(row.td.stripped_strings)
        _, inp, out = cells(row)[:3]
        # Exclude stepped rates; using their first price would lose the condition.
        if not all(re.fullmatch(MONEY + " / MTok", v) for v in (inp, out)):
            continue
        yield {
            "name": name,
            "basis": "base",
            "input": dollars(inp.split()[0]),
            "output": dollars(out.split()[0]),
        }


def google(page):
    # The official AI Studio document publishes Markdown including HTML tables.
    document = page.find("pre").get_text()
    for name in (*GEMINI, "gemini-omni-1.2-flash"):
        section = document.split("{#" + name + "}", 1)[1].split("\n## ", 1)[0]
        require(
            "[`" + name + "`]" in section
            and section.split("<table>")[0].rstrip().endswith("Standard"),
            "Google standard tier",
        )
        rows = BeautifulSoup(section, "html.parser").find("table").find_all("tr")
        require(cells(rows[0])[-1] == "Paid Tier, per 1M tokens in USD", "Google units")
        source, target = cells(rows[1]), cells(rows[2])
        require(
            source[0] == "Input price" and target[0] == "Output price (including thinking tokens)",
            "Google columns",
        )
        if name in GEMINI:
            yield {
                "name": name,
                "basis": "standard",
                "input": dollars(source[-1]),
                "output": dollars(target[-1]),
            }
        else:
            rate = re.fullmatch(MONEY + r" \(text\) " + MONEY + r" \(video\)\*", target[-1])
            tokens = re.search(
                r"([0-9,]+) tokens per second of 720p video", " ".join(section.split())
            )
            require(rate and tokens, "unknown video tokenization")
            yield {
                "name": name,
                "basis": "omni",
                "resolution": "720p",
                "tokens": int(tokens[1].replace(",", "")),
                "output": float(rate[2]),
            }


def grok_text(body):
    """Publish complete token tiers only. Grok uses decimal k and an inclusive upper tariff."""
    header = (
        "| Model | Context | Input / 1M tokens | Cached input / 1M tokens | Output / 1M tokens |"
    )
    chart = body.partition("### Text API Pricing")[2].partition("\n### ")[0].strip()
    require(
        chart.startswith(header + "\n") and "higher rate for all tokens in the request" in chart,
        "Grok token basis",
    )
    for line in chart.split("\n\n", 1)[0].splitlines()[2:]:
        fields = [value.strip() for value in line.strip("|").split("|")]
        require(len(fields) == 5, "Grok API columns")
        model, context, *amounts = fields
        label = re.fullmatch(
            r"(grok-[a-z0-9.-]+)( \(Beta\))? \((<|≥) (\d+)k prompt tokens\)", model
        )
        size = re.fullmatch(r"(\d+)(k|M)", context)
        require(label and size, "Grok context label")
        name, beta, op, minimum = label.groups()
        rate = dict(
            name=name,
            basis="grok-api",
            band="long" if op == "≥" else "short",
            threshold=int(minimum) * 1000,
            context=int(size[1]) * (1000 if size[2] == "k" else 1000000),
            beta=bool(beta),
        )
        if beta:
            footer = next(
                (s for s in chart.splitlines() if "(" + chr(96) + name + chr(96) + ")" in s), ""
            )
            require(
                "50% off list price during the beta" in footer
                and "limited to selected enterprise teams" in footer,
                "unverified beta terms",
            )
        for field, value in zip(("input", "cached", "output"), amounts, strict=True):
            if beta:
                offer = re.fullmatch(MONEY + r" \(list price " + MONEY + r"\)", value)
                require(
                    offer and Decimal(offer[1]) * 2 == Decimal(offer[2]),
                    "invalid Grok beta discount",
                )
                rate[field] = float(offer[1])
            else:
                rate[field] = dollars(value)
        yield rate


def grok(page):
    name = "grok-imagine-video-1.5"
    require(name in page.get_text(" ", strip=True), "Grok video model")
    row = next(t.tr for t in page.select("table") if cells(t.tr)[:1] == ["Output"])
    value = cells(row)[1]
    require(value.endswith(" per second"), "Grok unit")
    yield {"name": name, "basis": "output", "output": dollars(value.removesuffix(" per second"))}


def singapore_table(page, key):
    table = page.find(id=key).find_next("table")
    headings = table.find_all_previous(["h3", "h4", "h5", "h6"], limit=3)
    require(any(h.get_text(strip=True) == "Singapore" for h in headings[:2]), "wrong region")
    require(cells(table.tr)[:2] == ["Model ID", "Service Deployment Scope"], "missing scope")
    return table


def alibaba_media(page):
    for key in ("qwen-asr", "qwen-asr-realtime", "qwen-tts", "qwen-tts-realtime"):
        table = singapore_table(page, key)
        speech = key.startswith("qwen-tts")
        header = "Input unit price" + (" (per 10,000 characters)" if speech else "")
        require(cells(table.tr)[2] == header, "wrong speech units")
        for tr in table.select("tr")[1:]:
            name, region, price = cells(tr)[:3]
            if region != "International":
                continue
            require(speech or price.endswith("/s"), "expected per-second ASR")
            yield dict(name=name, basis=key, output=dollars(price if speech else price[:-2]))
    for key in (
        "wan-t2v",
        "wanx-i2v",
        "happywan-video-generation",
        "qwen-image-generation-and-editing",
    ):
        table = singapore_table(page, key)
        cols = cells(table.tr)
        image = key == "qwen-image-generation-and-editing"
        dual = image or key == "happywan-video-generation"
        suffix = "/image" if image else "/s"
        expected = "Output image resolution" if image else "Output video resolution"
        if key == "happywan-video-generation":
            expected = "Output video specifications"
        start = cols.index(expected)
        require(cols[start + 1 + int(dual)] == "Output unit price", "wrong output billing")
        if dual:
            require(cols[start + 1] == "Input unit price", "wrong input billing")
        model = input_rate = None
        for tr in table.select("tr")[1:]:
            values = cells(tr)
            if len(values) >= start + 2:
                model = values[0] if values[1] == "International" else None
                if key == "wanx-i2v":
                    require(values[2] == "Video with audio", "wrong video mode")
                values = values[start:]
                input_rate = None
            if not model:
                continue
            size = values[0].lower()
            # Some rows share the previous row's input price through rowspan.
            if dual and len(values) >= 3:
                require(values[1].endswith(suffix), "input price unit")
                input_rate = dollars(values[1].removesuffix(suffix))
                price = values[2]
            else:
                price = values[1]
            require(price.endswith(suffix), "output price unit")
            row = dict(
                name=model, basis=key, resolution=size, output=dollars(price.removesuffix(suffix))
            )
            if dual:
                require(input_rate is not None, "ambiguous media price")
                row["input"] = input_rate
            yield row


def alibaba(page):
    yield from qwen(page)
    yield from alibaba_media(page)
    table = page.select_one("#wan3-0-video-generation").find_next("table")
    require(table.find_previous("h4").get_text(strip=True) == "Singapore", "Wan region")
    rows = table.find_all("tr")
    require(
        cells(rows[0])[:4]
        == [
            "Model ID",
            "Service Deployment Scope",
            "Output video resolution",
            "Input and output unit prices",
        ],
        "Wan units",
    )
    model = None
    for row in rows[1:]:
        values = cells(row)
        if len(values) >= 4:
            model = values[0] if values[0] in WAN and values[1] == "International" else None
            values = values[2:]
        if model:
            quality, rate = values[:2]
            require(quality in ("480P", "720P", "1080P") and rate.endswith("/s"), "Wan rate")
            yield {
                "name": model,
                "basis": "duration",
                "resolution": quality.lower(),
                "output": dollars(rate.removesuffix("/s")),
            }


def qwen(page):
    # Compare uncached International rates in Singapore. Never take a global
    # rate for an International row, nor the price of the adjacent tier.
    for header in (
        "qwen-max",
        "qwen-plus",
        "qwen-flash",
        "qwencoder",
        "qwen4",
        "qwen3-8",
        "qwen3-6",
        "qwen3-5",
    ):
        table = page.find(id=header).find_next("table")
        require(table.find_previous("h4").get_text(strip=True) == "Singapore", "Qwen region")
        columns = cells(table.tr)
        require(
            columns[0] == "Model ID"
            and columns[1] == "Service Deployment Scope"
            and "Input unit price (per million tokens)" in columns
            and any(c.startswith("Output unit price (per million tokens)") for c in columns),
            "Qwen billing units",
        )
        name = None
        for tr in table.select("tr")[1:]:
            ds = tr.find_all("td")
            if not ds:
                continue
            values = cells(tr)
            first = next(ds[0].stripped_strings, "")
            if first.lower().startswith("qwen"):
                name = first if values[1] == "International" else None
            if not name:
                continue
            start = next((index for index, v in enumerate(values) if re.fullmatch(BAND, v)), None)
            if start is None:
                name = None
                continue
            quotes = values[start + 1 :]
            if len(quotes) < 2 or not all(re.fullmatch(MONEY, q) for q in quotes[:2]):
                # A promotion or incomplete quote has no unambiguous base charge.
                name = None
                continue
            rate = {"name": name, "band": values[start], "input": dollars(quotes[0])}
            if (
                header in ("qwen-plus", "qwen3-5", "qwen3-6")
                and len(quotes) > 2
                and re.fullmatch(MONEY, quotes[2])
                and quotes[2] != quotes[1]
            ):
                yield dict(rate, basis="qwen-plain", output=dollars(quotes[1]))
                yield dict(rate, basis="qwen-thinking", output=dollars(quotes[2]))
            else:
                yield dict(rate, basis="qwen", output=dollars(quotes[1]))


def deepseek(page):
    text = " ".join(page.get_text(" ", strip=True).split())
    require(
        "Peak hours are 01:00 - 04:00 and 06:00 - 10:00 UTC, "
        "Monday through Friday, excluding Chinese public holidays." in text,
        "DeepSeek hours changed",
    )
    rows = [cells(tr) for tr in page.find("table").select("tr")]
    models = next(row for row in rows if row[0] == "MODEL VERSION")[1:]
    require(len(models) >= 2, "incomplete DeepSeek table")

    def pair(label):
        i = next(i for i, r in enumerate(rows) if label in r)
        require(rows[i][:2] == [label, "OFF-PEAK"] and rows[i + 1][0] == "PEAK", "wrong time bands")
        return rows[i][2:], rows[i + 1][1:]

    inputs = pair("1M INPUT TOKENS (CACHE MISS)")
    outputs = pair("1M OUTPUT TOKENS")
    for band, inc, out in zip(("off-peak", "peak"), inputs, outputs, strict=True):
        for name, cost_in, cost_out in zip(models, inc, out, strict=True):
            yield dict(name=name, basis=band, input=dollars(cost_in), output=dollars(cost_out))


def zhipu(page):
    text = page.get_text(" ", strip=True)
    require("Prices per 1M tokens." in text and "prices are in USD" in text, "GLM billing units")
    for table in page.find_all("table"):
        if cells(table.tr) != ["Model", "Input", "Cached Input", "Cached Input Storage", "Output"]:
            continue
        for tr in table.select("tr")[1:]:
            name, inc, _, _, out = cells(tr)
            if name.startswith("GLM-"):
                if inc == out == "Free":
                    yield dict(name=name, basis="glm", input=0, output=0)
                else:
                    yield dict(name=name, basis="glm", input=dollars(inc), output=dollars(out))


def minimax(page):
    table = next(
        t
        for t in page.select("table")
        if cells(t.tr)[:3] == ["Model", "Input $ / M tokens", "Output $ / M tokens"]
    )
    for row in table.select("tr")[1:]:
        name, inc, out = cells(row)[:3]
        if re.fullmatch(r"MiniMax-M[\d.]+(?:-[a-zA-Z]+)?", name):
            yield dict(name=name, basis="minimax", input=dollars(inc), output=dollars(out))
    videos = next(
        t
        for t in page.select("table")
        if cells(t.tr)[:3] == ["Model", "Output Resolution", "Output Video per second"]
    )
    name = None
    for row in videos.select("tr")[1:]:
        ds = row.find_all("td")
        vals = cells(row)
        if vals[0].startswith("MiniMax-"):
            name = next(ds[0].stripped_strings)
            vals = vals[1:]
        if name and name.startswith("MiniMax-H3"):
            yield dict(name=name, basis="h3", resolution=vals[0].lower(), output=dollars(vals[1]))


PARSERS = {
    "DeepSeek": deepseek,
    "Z.ai": zhipu,
    "MiniMax": minimax,
    "OpenAI": openai,
    "Anthropic": anthropic,
    "Google": google,
    "Grok": grok,
    "Grok API": grok_text,
    "Alibaba Cloud": alibaba,
}


def validate(vendor, data, today):
    require(
        set(data) == {"source", "checked", "retained", "rates"} and data["source"] == URLS[vendor],
        "unexpected source",
    )
    stamp = date.fromisoformat(data["checked"])
    require(
        stamp.isoformat() == data["checked"] and stamp <= today and type(data["retained"]) is bool,
        "invalid date",
    )
    rates = data["rates"]
    require(isinstance(rates, list) and 1 <= len(rates) <= 300, "invalid price count")
    require({r["basis"] for r in rates} == BASIS[vendor], "incomplete price categories")
    seen = set()
    for row in rates:
        name, mode = row["name"], row["basis"]
        require(
            re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9 +.-]{1,78}", name) and name == name.strip(),
            "invalid API ID",
        )
        unit = (name, mode, row.get("resolution"), row.get("band"))
        require(unit not in seen, "duplicate price")
        seen.add(unit)
        keys = {"name", "basis", "output"}
        if mode not in (
            "omni",
            "output",
            "live",
            "duration",
            "h3",
            "wan-t2v",
            "wanx-i2v",
            "qwen-asr",
            "qwen-asr-realtime",
            "qwen-tts",
            "qwen-tts-realtime",
            "transcribe",
            "translate",
        ):
            keys.add("input")
        if mode in ("qwen", "qwen-plain", "qwen-thinking"):
            keys.add("band")
            require(name.startswith("qwen") and re.fullmatch(BAND, row["band"]), "wrong qwen tier")
        if mode in (
            "wan-t2v",
            "wanx-i2v",
            "happywan-video-generation",
            "qwen-image-generation-and-editing",
        ):
            keys.add("resolution")
            allowed = {
                "wan-t2v": ("480p", "720p", "1080p"),
                "wanx-i2v": ("720p", "1080p"),
                "happywan-video-generation": ("480p", "720p", "1080p", "4k", "4k hdr"),
                "qwen-image-generation-and-editing": ("1k", "2k"),
            }
            require(row["resolution"] in allowed[mode], "unrecognized media resolution")
        if mode == "h3":
            keys.add("resolution")
            require(
                name.startswith("MiniMax-H3") and row["resolution"] in ("480p", "768p", "2k"),
                "invalid MiniMax tier",
            )
        if mode == "omni":
            keys.update(("tokens", "resolution"))
            require(
                name == "gemini-omni-1.2-flash" and row["resolution"] == "720p", "invalid Omni rate"
            )
            require(
                type(row["tokens"]) is int and 1 <= row["tokens"] <= 100000,
                "invalid token conversion",
            )
        if mode == "duration":
            keys.add("resolution")
            require(
                name in WAN and row["resolution"] in ("480p", "720p", "1080p"), "invalid Wan rate"
            )
        if mode == "grok-api":
            keys.update(("band", "context", "threshold", "cached", "beta"))
            require(
                re.fullmatch(r"grok-[a-z0-9.-]+", name)
                and row["band"] in ("short", "long")
                and type(row["beta"]) is bool
                and type(row["context"]) is int
                and type(row["threshold"]) is int
                and 0 < row["threshold"] < row["context"] <= 100000000,
                "invalid Grok context",
            )
        if mode == "output":
            require(name == "grok-imagine-video-1.5", "invalid Grok ID")
        require(set(row) == keys, "unexpected rate fields")
        for key in keys & {"input", "cached", "output"}:
            rate = number(row[key], 10000)
            require(
                (rate > 0 or (mode == "glm" and row["input"] == row["output"] == 0))
                and Decimal(str(rate)).as_tuple().exponent >= -8,
                "bad rate",
            )
    if vendor == "Grok API":
        for name in {r["name"] for r in rates}:
            pair = [r for r in rates if r["name"] == name]
            require(
                len(pair) == 2
                and len({(r["threshold"], r["context"], r["beta"]) for r in pair}) == 1,
                "incomplete Grok price tiers",
            )
    if vendor == "Alibaba Cloud":
        require(sum(row["basis"] == "duration" for row in rates) == 6, "missing Wan resolution")
    if vendor == "Google":
        require(
            {r["name"] for r in rates if r["basis"] == "standard"} == set(GEMINI),
            "incomplete Google tiers",
        )


def verify(snapshot, today):
    require(set(snapshot) == set(URLS), "incomplete API price sources")
    for vendor, data in snapshot.items():
        validate(vendor, data, today)


def fetch(vendor):
    if vendor == "Grok API":
        return list(grok_text(read(URLS[vendor] + ".md")[0]))
    html, _ = read(URLS[vendor])
    return list(PARSERS[vendor](BeautifulSoup(html, "html.parser")))


def refresh(previous, today, reader=fetch):
    result = {}
    with ThreadPoolExecutor(max_workers=3) as pool:
        jobs = {v: pool.submit(reader, v) for v in URLS}
        for vendor, job in jobs.items():
            try:
                data = dict(
                    source=URLS[vendor],
                    rates=job.result(),
                    checked=today.isoformat(),
                    retained=False,
                )
                validate(vendor, data, today)
                print(f"API prices {vendor}: {len(data['rates'])} rates in USD")
            except (
                ValueError,
                TypeError,
                AttributeError,
                IndexError,
                KeyError,
                StopIteration,
                OverflowError,
                RuntimeError,
                requests.RequestException,
            ) as exc:
                if vendor not in previous:
                    raise ValueError(f"No verified API rates for {vendor}") from exc
                data = dict(previous[vendor], retained=True)
                print(
                    f"::warning::{vendor} rates kept from {data['checked']} ({type(exc).__name__})"
                )
            result[vendor] = data
    verify(result, today)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--check", action="store_true")
    group.add_argument("--refresh", action="store_true")
    args = parser.parse_args()
    today = datetime.now(UTC).date()
    data = {}
    if FILE.exists() or args.check:
        data = json.loads(FILE.read_bytes())
        verify(data, today)
    if args.refresh:
        current = refresh(data, today)
        if current != data:
            temp = FILE.with_suffix(".tmp")
            temp.write_text(
                json.dumps(current, ensure_ascii=False, indent=2, allow_nan=False) + "\n",
                encoding="utf-8",
            )
            temp.replace(FILE)
    else:
        print(f"Verified API price sheets: {len(data)} vendors.")


if __name__ == "__main__":
    main()

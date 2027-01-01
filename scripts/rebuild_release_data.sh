#!/usr/bin/env bash
# 在无网络、无密钥环境中按依赖顺序重建所有 Post 派生发布数据。
set -euo pipefail

export PYTHONPATH="${PYTHONPATH:-$(pwd)}"

# Historical repairs are deliberately offline at release time.  A release may
# consume previously captured evidence, but it must never mutate or re-fetch
# historical Posts while producing deterministic derived assets.
python3 scripts/repair_historical_content.py --check
python3 -m crawler.model_events --check
python3 scripts/model_benchmarks.py --check
python3 -m scripts.model_prices --check
python3 -m scripts.model_catalog --check

# PR1 兼容尚无 lineage 的 main；第二门加入配置后即 fail-closed 强制。
if [[ -f config/lineage.yaml ]]; then
  test -f scripts/build_lineage.py
  # Capture lineage on first publication. Current canonical/noindex values
  # are applied to the isolated Hugo input by scripts/render_posts.py.
  python3 scripts/build_lineage.py --apply-post-metadata --new-posts-only
  python3 scripts/verify_lineage.py --verify-hashes
fi

python3 scripts/build_content_quality_manifest.py \
  --content-root blog/content \
  --output blog/data/content_quality.json \
  --fail-on-quarantine \
  --fail-on-structural-warning \
  --fail-on-unverified-provenance

# Audit the public offsets and source bindings offline, including newly
# generated Posts. A release never downloads or runs the optional model.
python3 scripts/build_reading_guides.py --check

python3 scripts/build_stack_trends.py \
  --content-root blog/content \
  --quality-manifest blog/data/content_quality.json \
  --output blog/static/data/stack-trends
python3 scripts/verify_stack_trends.py \
  --root blog/static/data/stack-trends \
  --verify-hashes

TAG_GRAPH_ENABLE_CONTENT_MINING=0 \
TAG_INTRO_ENABLED=0 \
TAG_INTRO_MAX_NEW=0 \
  python3 -m processor.tag_graph
python3 scripts/release_marker.py prune-product \
  --root blog/static/data/tag-graph
python3 scripts/verify_graph.py --assets-only --public-dir blog/static

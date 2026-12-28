import assert from "node:assert/strict";
import { createHash } from "node:crypto";
import { createRequire } from "node:module";
import test from "node:test";

const require = createRequire(import.meta.url);
const Intelligence = require("../../blog/static/js/graph-intelligence.js");
const Trends = require("../../blog/static/js/trends.js");

function bytes(value) {
  return new TextEncoder().encode(`${JSON.stringify(value)}\n`);
}

function response(body) {
  return {
    ok: true,
    status: 200,
    async arrayBuffer() {
      return body.buffer.slice(body.byteOffset, body.byteOffset + body.byteLength);
    },
  };
}

test("graph detail loads at most six safe article links from a v2 topic shard", async () => {
  const evidence = Array.from({ length: 8 }, (_, index) => ({
    id: `evt_${String(index).padStart(64, "0")}`,
    observation_id: `obs_${String(index).padStart(64, "0")}`,
    title: `Evidence ${index}`,
    summary: "Verified summary",
    source: "publisher",
    published_at: "2026-07-20T00:00:00Z",
    internal_url: `/posts/evidence-${index}/`,
    relation: index ? "syndicated" : "original",
    associated_observations: index ? 2 : 1,
    related_reports: index ? [{
      observation_id: `obs_${String(index + 20).padStart(64, "0")}`,
      title: "Related",
      source: "wire",
      internal_url: "/posts/related/",
      relation: "syndicated",
      published_at: "2026-07-20T00:01:00Z",
    }] : [],
  }));
  const topic = {
    schema_version: "stack_trends_topic_v2",
    id: "tag:LLM",
    topic: "LLM",
    graph_node_id: "tag:LLM",
    data_as_of: "2026-07-20T00:00:00Z",
    description: "LLM evidence",
    windows: { "24h": null, "7d": null, "30d": null },
    related_topics: [], sources: [], scenarios: [], categories: [], evidence,
  };
  const topicBytes = bytes(topic);
  const digest = createHash("sha256").update(topicBytes).digest("hex");
  const index = {
    schema_version: "stack_trends_index_v2",
    topics: {
      "tag:LLM": {
        path: `topics/llm-${digest.slice(0, 12)}.json`,
        sha256: digest,
        bytes: topicBytes.byteLength,
      },
    },
  };
  const indexBytes = bytes(index);
  const root = "https://ai-stack.site/archive/data/stack-trends/";
  const requests = [];
  const result = await Intelligence.loadNodeIntelligence({
    indexUrl: `${root}index.json`,
    nodeId: "tag:LLM",
    baseUrl: "https://ai-stack.site/archive/scenarios/",
    fetchFn: async (url) => {
      requests.push(String(url));
      return response(String(url).endsWith("index.json") ? indexBytes : topicBytes);
    },
  });

  assert.equal(requests.length, 2);
  assert.equal(result.articles.length, 6);
  assert.equal(result.articles[0].article_url, "/archive/posts/evidence-0/");
  assert.equal(result.articles[1].lineage_url, "/archive/posts/evidence-1/#intelligence-lineage");
  assert.equal(result.trend_url, "/archive/trends/?window=30d&topic=tag%3ALLM");
});

test("graph filters evidence by the selected snapshot before limiting to six links", async () => {
  const cutoff = "2026-07-20T12:00:00Z";
  const index = { data_as_of: cutoff };
  const nodeId = "tag:LLM";
  const dates = [
    "2026-07-13T11:59:59Z", "2026-07-20T12:00:01Z", "2026-07-13T12:00:00Z",
    ...Array(6).fill(cutoff),
  ];
  const evidence = dates.map((published_at, i) => ({
    title: "Event " + i, published_at, source: "publisher", relation: "original",
    internal_url: "/posts/a" + i + "/",
  }));
  let requests = 0;
  const options = {
    index, nodeId, indexUrl: "/data/stack-trends/index.json",
    windowData: {
      window: "7d", basis: { as_of: cutoff }, data_as_of: cutoff, trends: [{ graph_node_id: nodeId }],
    },
    windowEvidence: Trends.windowEvidence,
    source: {
      async loadTopic(snapshot, id) {
        assert.equal(snapshot, index);
        assert.equal(id, nodeId);
        requests += 1;
        return { id, graph_node_id: id, schema_version: "stack_trends_topic_v2", evidence };
      },
    },
  };
  const result = await Intelligence.loadNodeIntelligence(options);
  assert.deepEqual(result.articles.map((article) => article.title), evidence.slice(2, 8).map((e) => e.title));
  assert.equal(result.trend_url, "/trends/?window=7d&topic=tag%3ALLM");
  await assert.rejects(Intelligence.loadNodeIntelligence({ ...options, nodeId: "tag:Other" }), /window topic/);
  await assert.rejects(Intelligence.loadNodeIntelligence({
    ...options, index: { data_as_of: "2026-07-21T12:00:00Z" },
  }), /window topic/);
  assert.equal(requests, 1);
});

test("graph intelligence accepts v1 fallback and fails closed on tampering", async () => {
  const topic = {
    schema_version: "stack_trends_topic_v1",
    id: "tag:LLM",
    topic: "LLM",
    graph_node_id: "tag:LLM",
    evidence: [{
      id: "evt-legacy", title: "Legacy", summary: "", source: "feed",
      published_at: "2026-07-20T00:00:00Z", internal_url: "/posts/legacy/",
    }],
  };
  const topicBytes = bytes(topic);
  const digest = createHash("sha256").update(topicBytes).digest("hex");
  const indexBytes = bytes({
    schema_version: "stack_trends_index_v1",
    topics: { "tag:LLM": { path: "topics/llm.json", sha256: digest, bytes: topicBytes.byteLength } },
  });
  const fetchFn = async (url) => response(String(url).endsWith("index.json") ? indexBytes : topicBytes);
  const result = await Intelligence.loadNodeIntelligence({
    indexUrl: "/data/stack-trends/index.json", nodeId: "tag:LLM",
    baseUrl: "https://ai-stack.site/scenarios/", fetchFn,
  });
  assert.equal(result.articles[0].role, "original");

  const corrupted = new Uint8Array(topicBytes);
  corrupted[0] ^= 1;
  await assert.rejects(Intelligence.loadNodeIntelligence({
    indexUrl: "/data/stack-trends/index.json", nodeId: "tag:LLM",
    baseUrl: "https://ai-stack.site/scenarios/",
    fetchFn: async (url) => response(String(url).endsWith("index.json") ? indexBytes : corrupted),
  }), /integrity/i);
});

/* All hint templates precede this async script. No DOM, style or layout
 * dependency on the workbench. It still owns execution and retries. */
(() => {
  "use strict";
  const params = new URLSearchParams(location.search);
  const archive = ["overview", "focus", "community"].includes(params.get("mode")?.toLowerCase());
  const name = ["24h", "7d"].includes(params.get("window")) ? params.get("window") : "30d";
  // Take only a prevalidated same-site hint. A structural visit does not
  // need the keyword archive until the reader opens a chart.
  const inputs = document.getElementById("graph-window-preloads");
  for (const hint of inputs?.content?.querySelectorAll("link") || []) {
    if (hint.dataset.window ? hint.dataset.window === name : !archive) {
      document.head.append(hint.cloneNode(false));
    }
  }
  if (!archive) return;
  const runtime = document.getElementById("graph-archive-runtime");
  if (!runtime?.content) return;
  for (const entry of runtime.content.querySelectorAll("script[src]")) {
    const link = document.createElement("link");
    link.rel = "preload";
    link.as = "script";
    link.href = entry.getAttribute("src");
    document.head.append(link);
  }
})();

/* The short, deferred motion bundle usually arrives before the full
 * workbench. A deep link can start its extra downloads at that point.
 * Execution, retries and errors still belong to graph-workbench.js. */
(() => {
  "use strict";
  const mode = new URLSearchParams(location.search).get("mode");
  if (!["overview", "focus", "community"].includes(mode?.toLowerCase())) return;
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

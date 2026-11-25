# PX-147 — Adjusted price history changes between requests

**Reporter:** Charting team · **Priority:** High · **Component:** pxhist · **Affects:** 2.3.0

Since the 2.3 release, split-adjusted charts for ACME (4:1 split, ex-date
2024-06-10) are unstable. The first load looks right, but each refresh makes the
pre-split part of the chart smaller. After that, switching the chart to
"unadjusted" also shows wrong prices. Restarting the service fixes it until the
next few refreshes.

## Acceptance criteria

1. Repeated `get_history` calls with the same arguments return identical results
   within one process.
2. Producing adjusted history never changes what later raw (`adjusted=False`)
   requests return.
3. Adjusted output follows the README "Adjustment rules".
4. The per-process bar cache from PX-131 stays in place (it was added to meet a
   latency target).

## Out of scope

Dividend adjustment (PX-98), cache eviction/sizing, and changes to CLI or API
response formats.

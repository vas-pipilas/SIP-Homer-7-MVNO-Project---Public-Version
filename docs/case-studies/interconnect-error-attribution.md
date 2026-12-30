# Case study — From SIP 5xx observations to explainable interconnect KPIs

## The challenge

When investigating failures across a multi-hop SIP network, the same response can appear at more than one capture point. Counting each observation overstates failures. Counting only distinct Call-IDs is also insufficient: forks, retransmissions and separate signaling legs make the population ambiguous.

The engineering goal was to add a useful external-boundary error metric to the existing platform without creating a parallel data pipeline.

## Define the population first

The accepted design correlates eligible initial INVITE requests with matching SIP response codes in the 5xx class, within a bounded response window. Ownership belongs to the original request's event-time interval. Correlation uses dialog and transaction evidence, including the signaling leg; it does not guess from subscriber numbers.

The chosen boundary excludes repeated internal observations. Distinct supported response forks and response codes can be distinct errors. Ambiguous, orphaned, in-dialog and late events outside the allowed window are not reinterpreted as eligible initial failures. Unknown route classification remains unknown.

Consider this fictional example, in which the observations belong to the same eligible request at the same boundary:

| Observation | Result |
|---|---|
| Initial INVITE | One eligible attempt |
| Matched final 503 response | One error; one affected attempt |
| Retransmitted identical 503 | No additional error |
| Same response mirrored on an internal hop | No additional boundary error |
| Distinct valid response fork, 504 | One additional error; still one affected attempt |

The three primitives are therefore 1 eligible attempt, 1 affected attempt and 2 consumed errors. These values answer different questions. Separate signaling legs may have unrelated Call-IDs: the KPI does not claim unique end-to-end customers, failed calls, or the identity of the originating party. A boundary observation is evidence of signaling behavior, not definitive fault assignment.

An all-code total must not be added to its own per-code breakdown. Ratios, where meaningful, use the same explicitly defined populations.

## Engineering decisions

- Use registered source and endpoint scope; derive dimensions from reviewed configuration, with an explicit unclassified category.
- Reuse the canonical calculation, single-owner publication, typed receipts, selective recovery and six-hour aggregation framework.
- Publish independently provable early scope, then the authoritative full interval when all required correlation evidence exists.
- Keep existing coarser historical series valid. Introduce actual native minute detail at an explicit activation boundary; do not interpolate or backfill detail that was never captured in the metric.
- Select phase before filtering and aggregation; keep stable legends, meaningful interval boundaries and clear descriptions. Heatmaps represent counts over their cell widths, so widths must be visible.

## Result and what we learned

The completed system supported trends, a heatmap and code/route breakdowns. Short and long dashboard ranges were exercised against available retained history, including a ninety-day selection. Fixed-population checks compared aggregate outputs across tiers; the metric was also accepted through natural publication, recovery and typed readback.

The important lesson was not merely adding another graph. Establish actual stored resolution and consumer semantics before the first publication. A minute-level SQL scan does not automatically produce a minute-level time series. A late discovery of this mismatch caused unnecessary rework and introduced a legitimate compatibility exception. Future additive metrics use native minute primitives by design; the old accepted historical series remain intact.

No actual operator relationships, route maps, traffic volumes, dashboard exports or production query text are included in this case study.

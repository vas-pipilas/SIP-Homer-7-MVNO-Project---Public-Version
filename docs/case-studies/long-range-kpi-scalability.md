# Case study — Long-range dashboards without sacrificing correctness

## Problem

A high-resolution operational graph is valuable during an incident, but the same query across months can produce excessive input rows and series. Several long-range consumers became slow or timed out. Simply increasing request timeouts or downsampling every query would not solve the underlying problem.

## Design

Separate native storage grain from visualization grain. Keep minute-level additive primitives for detailed inspection, and introduce a shared persisted six-hour tier for high-cost long-range consumers. Each output interval must be assembled from complete, certified hourly contributors. Physical typed readback and completion evidence make partial materialization distinguishable from a usable aggregate.

Use consistent UTC boundaries and choose a single authoritative phase. Display aggregation must not manufacture detail that the stored source cannot support.

### Why aggregate the primitives?

The following values are made up solely to illustrate the mathematics.

| Interval | Answers | Attempts | ASR |
|---|---:|---:|---:|
| A | 9 | 10 | 90% |
| B | 10 | 100 | 10% |
| Combined | 19 | 110 | 17.27% |

Averaging 90% and 10% gives 50%, which is not the ASR of the combined attempts. The correct result is 19 / 110. Mean delays similarly use the sum and count of valid samples, not equal weighting of already computed means.

P95 delay is different: percentiles cannot be reconstructed by averaging smaller-window percentiles. Use properly qualified exact statistic tiers or clearly state that the metric is unavailable.

### What changes in query workload?

For a fictional series with one point per minute, assuming aligned, complete days:

| Window | Native minute points | Six-hour points |
|---|---:|---:|
| 30 days | 43,200 | 120 |
| 90 days | 129,600 | 360 |

That is a theoretical 360-fold reduction in point count for the same series. It is not a measured query-speed multiplier and excludes metadata, query-plan and cardinality effects.

## Operational acceptance

The production project qualified the relevant traffic, answer-rate and delay/setup-time consumers using saved query definitions, historical evidence and operator observation. Selected previously expensive long-range consumers returned in under a second in the observed acceptance checks. That is a bounded observation, not an SLA, and it does not prove a fully populated future ninety-day dataset or all dashboards will perform identically.

Qualification compared equivalent fixed cohorts across tiers, preserved already certified data and made unavailable historical intervals explicit. When retained source evidence had expired, gaps remained gaps. Longer query selection is not evidence that the whole period is populated.

## Reusable value

New KPI specifications now evaluate range and cardinality proactively. Reuse an existing tier where possible, initialize the shared six-hour capability only when justified, and retain finer native storage separately. Benchmark heavy representative units and long-range consumers before release. This turns the performance fix into a platform feature instead of a bespoke optimization for each chart.

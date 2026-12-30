# From SIP capture to a trustworthy KPI platform

The original operations toolkit has evolved into an end-to-end voice analytics system. This is a deliberately generalized description of the engineering, not a deployment blueprint. All identities and examples in this edition are fictional.

## 1. Architecture: separate data, evidence and control

```mermaid
flowchart TD
    A["Registered capture sources"] --> B["Discovery and PCAP admission"]
    B --> C["HEP delivery"]
    C --> D["PostgreSQL / Homer"]
    D --> E["Canonical SQL and KPI modules"]
    B --> F["Source completeness evidence"]
    D --> F
    F --> E
    E --> G["Controlled single-owner publication"]
    G --> H["InfluxDB: typed native points"]
    G --> I["Durable receipts and independent readback"]
    H --> J["Certified long-range aggregates"]
    I --> J
    H --> K["Grafana: adaptive resolution"]
    J --> K
    I --> L["Read-only inventory and scoped recovery"]
    F --> L
    L -. "authorized missing-only work" .-> G
```

| Layer | Responsibility | What it must not assume |
|---|---|---|
| Capture | Discover complete files from eligible sources | A missing file means zero calls |
| Delivery | Validate input, reserve identity and transmit HEP | Successful transport means every message was persisted |
| PostgreSQL | Calculate consistent, event-time metrics | Duplicate observation means distinct call |
| Source authority | Certify expected membership, time coverage and correlation window | An incomplete hour is complete because rows exist |
| Module registry | Bind metric, schema, dependencies and activation scope | Each new KPI needs a scheduler or database of its own |
| Publication | Serialize writes, confirm physical field identity, value and type | Successful process exit means durable delivery |
| InfluxDB / Grafana | Preserve time series, select qualified tiers and display coverage | Missing history can be filled from nothing |

Source proof is distinct from metric-value authority. A receipt records what was delivered; the reviewed calculation establishes what the metric should mean. Readback tests that the stored value and type actually match the expected output.

## 2. Source coverage and time

The data pipeline operates on explicit UTC intervals with a versioned, configuration-driven source registry. An expected source set is determined for an interval, not inferred from whatever happens to show up. Membership changes can be handled without rewriting previously certified history.

SIP events may span capture boundaries. A response observed in a later capture can belong to a request in an earlier interval. Correlation therefore uses a declared lookback/lookahead window while the KPI retains the time of its owning event. A filename or local clock is not sufficient event-time authority; daylight-saving folds and skipped local times must be resolved from independent evidence or held as ambiguous.

Publication moves through two coverage states where the metric allows:

- **EARLY:** the smallest independently provable portion of an interval, published with its true scope.
- **FULL:** the complete interval, including all necessary source evidence. A valid FULL replaces EARLY in the reader, even if FULL contains no matching rows.

A newer incomplete interval does not prevent independent work from progressing. The reader chooses coverage authority *before* applying a site, carrier or code filter. Otherwise a certified-empty FULL result could incorrectly fall back to stale EARLY observations.

Zero measured events, certified empty results, undefined statistics and unproved coverage are different states. The latter must not be presented as a reassuring zero.

## 3. Metric families

| Metric | Stored or retained mathematical primitives | Interpretation |
|---|---|---|
| Traffic | Observed event counts | Volume at the declared observation boundary |
| ASR (Answer Seizure Rate) | Answered attempts and eligible attempts | Ratio of totals; no unweighted averaging of percentages |
| Mean Post-Dial Delay (PDD) | Sum of valid delay samples and sample count (or equivalent weighted primitives) | Weighted mean; null when no valid samples |
| Mean Call Setup Time (CST) | Sum and sample count | Same weighted aggregation principle |
| P95 PDD | Qualified exact percentile tiers and coverage | Not an average of hourly percentiles |
| SIP responses and failures | Count primitives with explicit scope and code classifications | Protocol observations, not necessarily failed subscribers |
| Interconnect 5xx | Eligible initial requests, affected requests and distinct matched error observations | Error counts at an external signaling boundary, not network-wide availability |

The attribution case study explains why SIP retransmissions, forks and separate call legs matter. See [Interconnect error attribution](case-studies/interconnect-error-attribution.md).

## 4. Native versus display resolution

An additive operational KPI should normally publish real UTC-aligned minute primitives. A short-range chart can read those points directly; intermediate ranges can aggregate the same native data. A qualified physically stored six-hour tier is an optional shared capability for long-range reads, not a separate pipeline.

For example, a consumer might choose:

| Requested span | Typical qualified view |
|---|---|
| Up to two days | Native minute detail |
| Up to seven days | Five-minute aggregation |
| Up to thirty days | Thirty-minute aggregation |
| Longer historical range | Sealed six-hour aggregates when justified |

These are illustrative cutovers, not universal defaults. The real decision depends on series cardinality, cost, retention and metric semantics. Some compatible historical series have only coarser native points; a reader may use explicitly labelled fallback, never fabricate minute observations. An exact non-additive statistic may require a separately qualified tier.

A six-hour interval is built only from its eligible, complete hourly contributors. Its data and completion evidence must both be durable, and previously certified contributors must remain consistent. Ratios and means are calculated from the summed primitives in the selected window.

See [Scaling long-range monitoring](case-studies/long-range-kpi-scalability.md).

## 5. Modular engineering: add a KPI without rebuilding the platform

The project uses a practical four-stage lifecycle.

1. **Agree the contract.** Define the metric, identity, correlation, inclusions, denominator, native grain, timestamp, coverage, activation, schema, historical availability and consumer requirements. Decide whether existing aggregation is sufficient using representative query cost.
2. **Implement and qualify the smallest module.** Reuse source authority, publication and recovery. Keep metric-specific logic isolated. Test known answers, duplicate events, late source, empty versus missing, exact types and independent sibling behavior. Use real database/transport fixtures when the changed boundary requires them.
3. **Release and accept.** Validate proposed configuration through the canonical owner before changing it, preserve single-writer semantics and await authorized natural-cycle evidence. Confirm actual stored points, receipt state and saved dashboard queries. Timeouts and source waits are different failures.
4. **Reconcile.** Ensure accepted runtime bytes, regression tests and documentation match the reviewed repository baseline. Record the limitations, rollback and recovery procedure once. Do not leave an accepted deployment as an untracked patch.

The same philosophy applies to a new capture source: extend the registry, establish the interval at which it becomes eligible, qualify it and retain the membership of historical intervals. N+1 is a contract, not a hard-coded node count.

The aim is **fix one, break zero**: independently isolate the affected work, keep existing controls, and add no redundant state machine or approval gate when a shared mechanism already solves the problem.

## 6. Try the concept, safely

The [synthetic KPI lab](../examples/kpi_lab/README.md) is a small, runnable teaching implementation of selected ideas: complete-window aggregation, phase precedence, typed readback planning and explicit gaps. It uses no external services or real records. It is not the production writer, ledger, scheduler or a deployment utility.

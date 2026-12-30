# Case study — Recovering a monitoring gap without replaying everything

## Problem

A dashboard stopped receiving fresh data. The symptom alone did not identify whether voice service was unavailable, captures were delayed, ingestion failed, source proof stalled, KPI publication was blocked or only a display query was affected.

The system needed a repeatable, narrow recovery workflow that protects previously durable data and minimizes interference with normal capture and publication.

## The evidence chain

| Question | Appropriate evidence |
|---|---|
| Are the expected captures available? | Read-only inventory and producer completion |
| Were they accepted for ingestion? | Source identity, reservation and importer disposition |
| Did the collector persist the records? | Independently checked PostgreSQL observations; exact reconciliation when possible |
| Is the calculation eligible? | Correct time scope, registry membership and closure evidence |
| Did the KPI reach time-series storage? | Receipt plus field identity, value and type readback |
| Is the dashboard showing the expected population? | Saved query, fixed cohort parity, range and display checks |

Boundary fingerprints are useful witnesses of persistence; they are not an exhaustive message-multiplicity comparison. A transport acknowledgment is not persistence proof. A successful process exit does not prove the downstream graph.

## Recovery strategy

```mermaid
flowchart TD
    A["Identify first affected interval"] --> B["Inventory expected versus proven state"]
    B --> C{"What is missing?"}
    C -->|"Source evidence"| D["Recover or wait for eligible source"]
    C -->|"KPI fields"| E["Qualify exact missing field identities"]
    C -->|"Uncertain prior send"| F["Quarantine; validate before any reuse"]
    C -->|"Already durable"| G["Preserve; no resend"]
    D --> B
    E --> H["Authorized bounded recovery"]
    H --> I["Independent typed readback"]
    I --> J["Observe next ordinary schedule"]
    F --> B
    G --> J
```

Use one canonical writer and exclusive ownership for state-changing work. Recovery processes bounded, restartable units and yields to regular scheduled operation. An unresolved send intent is not permission to resend. If an existing value differs from the canonical calculation, route it to a separate authorized correction workflow rather than overwrite it as missing data.

The team reused existing admission, verification and repair mechanisms through multiple incidents, including an external upstream capture-delivery disruption and configuration-related publication interruption. Restoration was accepted by progressing the actual capture, database, KPI and dashboard evidence chain. A monitoring gap is not by itself proof of a voice-network outage.

## Root-cause and prevention lessons

- **Source availability:** Forward ingestion may not automatically revisit an older gap. Recover the exact producer-completed candidates; never blindly replay an entire time range.
- **Time authority:** Local-time ambiguity must be reconciled against UTC event ownership and retained evidence. When certainty is impossible, leave the affected interval unqualified.
- **Configuration:** Validate the exact candidate through the real canonical parser and admission path before installation. A successful syntax check or a partial fixture is insufficient.
- **Dependency changes:** A trusted packaged executable can legitimately change. Authenticate the package/index and installed bytes before a controlled pin transition; do not disable integrity checks to make the scheduler run.
- **Failure isolation:** Local source or metric errors must not globally stall independent eligible work.
- **Evidence hygiene:** Distinguish exact readback, boundary observations, natural-cycle acceptance and untested assumptions. Report retention-limited history honestly.

## Result

Recovery became an operational capability rather than a collection of emergency scripts. Exact inventory, bounded repair, validated reuse and natural-cycle checks enabled restoration without a broad replay or a production redesign. The same mechanisms now inform normal KPI onboarding and disposable integration qualification.

This narrative deliberately omits actual incidents' dates, scale, service identities, configuration, commands and evidence artifacts.

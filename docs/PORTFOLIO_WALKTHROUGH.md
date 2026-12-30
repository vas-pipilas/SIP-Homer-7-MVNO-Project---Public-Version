# Five-Minute Portfolio Walkthrough

This is a curated engineering portfolio, not a production deployment package. For a technical interview or resume review, follow the path below.

## Minute 1 — Understand the system

Read the [README](../README.md) and [current KPI architecture](KPI_PLATFORM.md). The project started with SIP capture and operations tooling and grew into an end-to-end source-aware analytics platform.

Look for the independent source, calculation, publication, storage and recovery responsibilities. They enable new metrics and sources without rebuilding the platform.

## Minute 2 — Understand the metric

Read the [interconnect error attribution case study](case-studies/interconnect-error-attribution.md). The important part is precise event identity, transaction correlation, fork and retransmission treatment, response ownership and counting scope.

A distinct observation is not necessarily a distinct call or subscriber. The older [ASR investigation](case-studies/asr-investigation.md) shows the same evidence-first reasoning.

## Minute 3 — Run the engineering demonstration

The [synthetic lab](../examples/kpi_lab/README.md) runs locally with Python and no external dependencies.

```bash
python3 -m examples.kpi_lab.lab
python3 -m unittest discover -s tests -v
```

Observe FULL precedence, certified zero versus missing coverage, weighted math, complete-window rollup and typed recovery classification. For the practical scaling rationale, read [long-range KPI scalability](case-studies/long-range-kpi-scalability.md).

## Minute 4 — Review operational resilience

Read [pipeline recovery](case-studies/verified-pipeline-recovery.md) and [deployment and rollback safety](case-studies/safe-deployment-and-rollback.md).

Then review the older [backup verification](case-studies/backup-verification.md) and its selected code in [scripts/](../scripts/). The same discipline applies throughout: independently verify the outcome instead of trusting an exit status.

## Minute 5 — Review how the project is built

Read [human-led, AI-assisted engineering](ENGINEERING_WITH_AI.md). The engineer establishes the network meaning and retains production control; the AI helps design, implement, qualify and reconcile reusable changes with explicit evidence.

The established operations toolkit also includes [recoverable user provisioning](case-studies/guided-user-provisioning.md) and an [operator console](../scripts/homer-menu.sh) that distinguishes read-only and high-risk actions.

## Interview discussion prompts

- Why is successful HEP transport not proof of database persistence?
- What is the difference between source completeness and calculation correctness?
- Why must phase selection precede cohort filtering?
- Why can't exact percentiles be composed by averaging percentiles?
- How can a ninety-day query be fast without proving ninety days of complete history?
- Why is an unresolved send not a missing-only repair candidate?
- When is AI-assisted implementation qualified for an actual operator-controlled release?

All examples are fictionalized and the production repository is not mirrored. See [publication policy](PUBLIC_SANITIZATION.md).

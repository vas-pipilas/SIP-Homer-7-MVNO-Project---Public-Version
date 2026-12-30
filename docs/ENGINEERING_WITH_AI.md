# Human-led, AI-assisted production engineering

This portfolio documents a collaboration between a telecom engineer and an AI engineering assistant. The value comes from combining domain knowledge and production accountability with rapid implementation, investigation and repeatable qualification.

## How we work

| Human engineer | AI engineering assistant |
|---|---|
| Defines operational meaning, priorities and acceptable tradeoffs | Converts the requirement into a scoped implementation and testable contract |
| Supplies sanitized observations and validates real network behavior | Investigates hypotheses, studies failure boundaries and implements modular changes |
| Approves production actions and observes real services and dashboards | Prepares immutable reviewed procedures, assesses results and identifies gaps |
| Decides whether residual limitations are acceptable | Reconciles code, acceptance evidence and documentation; proposes targeted prevention |

The live system is not delegated to an autonomous agent. Production authority remains with the operator. Repository governance provides a durable checkpoint that is independent of any individual conversation.

## A practical operating loop

Requirements and evidence → smallest modular change → executable offline qualification → reviewed immutable release → authorized natural operation → repository reconciliation.

The loop is intentionally short. It does not confuse a code commit, green static check, installed package, successful service exit or verified production outcome. Each is a different kind of evidence. A failed test should narrow the problem, not automatically generate a new framework.

## What the collaboration created

- A source-aware analytics pipeline that separates capture completeness from metric meaning and publication state.
- A reusable modular contract for KPI and source expansion.
- Evidence-driven recovery and selective repair instead of blind replay.
- Native time-series detail and qualified multi-resolution historical analytics.
- Actual database, transport and scheduler integration qualification in a disposable environment, alongside lightweight synthetic tests.
- A repeatable release and reconciliation discipline that preserves working sibling workflows.

## Lessons, not just successes

Early designs occasionally over-constrained independent work, confused calculation grain with published grain, or relied on fixtures that did not exercise the actual worker. Some recovery attempts accumulated unnecessary gates before the actual scope was understood.

The collaboration responded by reducing duplicated orchestration, testing physical outcomes at the changed seams, using the existing canonical mechanisms, and defining a concise four-stage KPI onboarding contract. The recurring principle is modularity: solve the real problem, preserve working functionality and make the result reusable.

This is an engineering portfolio, not a claim that AI output is automatically correct or that all possible operational conditions have been proven. The public lab is a simplified educational reimplementation; the operational acceptance described in the case studies was performed on the private system and is not reproducible from this curated repository alone.

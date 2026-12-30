# SIP Homer 7 — Voice Observability & Production Engineering

[![Public portfolio safety](https://github.com/vas-pipilas/SIP-Homer-7-MVNO-Project---Public-Version/actions/workflows/public-safety.yml/badge.svg)](https://github.com/vas-pipilas/SIP-Homer-7-MVNO-Project---Public-Version/actions/workflows/public-safety.yml)

A sanitized portfolio edition of tooling built around **Homer 7**, PostgreSQL, InfluxDB, Grafana and Linux for production SIP/VoIP operations.

This repository is intentionally **not a production mirror**. It demonstrates the engineering patterns, safety controls, automation and troubleshooting workflows developed for a real multi-site voice platform while replacing or removing organization-specific topology, addressing, provider names, usernames, domains, credentials and operational identifiers.

> **Portfolio goal:** demonstrate the evolution of a SIP capture platform into a source-aware, modular voice analytics and operations system, built through human-led, AI-assisted engineering.

## Latest engineering showcase — December 2026

The original operations toolkit has grown into a KPI platform with a complete evidence chain from capture through dashboard. New capabilities include:

| Capability | Engineering value |
|---|---|
| Source-aware ingestion | Distinguishes expected, missing, verified and duplicate inputs; preserves event-time authority |
| Evidence-driven KPI delivery | Separates source proof, SQL calculation, typed publication and physical readback |
| Independent EARLY / FULL coverage | Publishes provable scope promptly without treating incomplete coverage as zero |
| Modular KPI and source expansion | Reuses the registry, single owner, transport, recovery and aggregation contracts |
| Multi-resolution historical analytics | Real native minute detail, adaptive dashboard views and qualified six-hour storage for long ranges |
| Interconnect error attribution | Correlates eligible SIP transactions, deduplicates observations and separates error counts from affected attempts |
| Selective recovery | Repairs exact missing fields/units, preserves accepted output and quarantines unconfirmed sends |
| Executable qualification | Synthetic regression tests, disposable database/transport integration and natural-cycle acceptance |

**Read the new architecture:** [Trustworthy KPI platform](docs/KPI_PLATFORM.md) · [Human-led, AI-assisted engineering](docs/ENGINEERING_WITH_AI.md)

**Explore three new case studies:**

- [Interconnect SIP 5xx attribution](docs/case-studies/interconnect-error-attribution.md)
- [Scalable long-range KPI dashboards](docs/case-studies/long-range-kpi-scalability.md)
- [Evidence-driven pipeline recovery](docs/case-studies/verified-pipeline-recovery.md)

Selected long-range consumers improved from slow or timing-out queries to sub-second responses in observed acceptance checks on available history. Exact production volumes, topology and deployment details are withheld; this is not a general performance guarantee.

**Run a safe, entirely fictional example** of coverage, aggregation and typed recovery planning:

```bash
python3 -m examples.kpi_lab.lab
python3 -m unittest discover -s tests -v
```

[Lab guide](examples/kpi_lab/README.md) — Python 3.10+, standard library only; no external services or privileged access.

**Short on time?** Start with the [`Five-Minute Portfolio Walkthrough`](docs/PORTFOLIO_WALKTHROUGH.md).

## What this project demonstrates

The project evolved well beyond a set of monitoring scripts. The operational layer now covers:

- SIP KPI and call-quality analytics;
- interconnect/SBC route classification and historical reporting;
- automated PCAP ingestion and HEP delivery patterns;
- full PostgreSQL backups with immediate verification;
- real restore/deep-verification testing in disposable database instances;
- daily backup-health reporting so silence is never mistaken for success;
- emergency and deep platform health checks;
- guarded configuration/recovery concepts;
- Git-to-production deployment controls with provenance and checksums;
- curated `KNOWN_GOOD` recovery points and controlled rollback design;
- privilege-aware operator consoles;
- guided multi-interface user provisioning with safe resume behavior;
- security-sensitive audit logging without credential leakage;
- consistent terminal UX for normal, privileged and high-risk actions.

## Architecture at a glance

```text
        registered SIP capture sources
                     |
                     v
          discovery / PCAP admission
                     |
                     v
             HEP delivery / collector
                     |
                     v
             PostgreSQL / Homer
                  |      |
                  |      +--------------------> Homer GUI
                  v
       source coverage + canonical KPI SQL
                  |
                  v
           single publication owner
                  |
                  v
       typed InfluxDB data + receipts
                  |
                  +--------> certified rollups
                  |                 |
                  +--------+--------+
                           v
                     Grafana views

       Operational tooling: health, recovery, backup,
            deployment, rollback, user lifecycle
```

See [the generalized architecture](docs/ARCHITECTURE.md) and [the KPI platform deep dive](docs/KPI_PLATFORM.md) for component boundaries and evidence contracts.

## Established operations toolkit highlights

### 1. Backup verification that proves restoreability

The backup design does not stop at “the file exists”. It combines online PostgreSQL base backup, immediate manifest/checksum verification, retention safety, and a separate deep verification workflow that restores the backup into a disposable PostgreSQL instance and proves it is queryable. A lightweight daily reporter exposes backup age and restore-verification state between weekly backup runs.

**Case study:** [`Proving a Backup Actually Restores, Not Just Exists`](docs/case-studies/backup-verification.md)

### 2. SIP KPI investigation instead of assumption-driven fixes

The call-statistics layer calculates operational metrics such as ASR, PDD and call setup time across capture tiers. One production investigation followed multiple competing hypotheses before isolating the actual reason for a persistent metric discrepancy — and caught a flawed first fix before it reached production.

**Case study:** [`Chasing a Phantom 5-Point Metric Gap`](docs/case-studies/asr-investigation.md)

### 3. Safe Git-to-production deployment and recovery

The operational model adds release-engineering discipline around shell tooling:

- compare repository source against the live runtime copy;
- syntax validation before deployment;
- operator confirmation for writes;
- timestamped live backup before replacement;
- deployment ledger entries with Git commit and SHA256 provenance;
- curated `KNOWN_GOOD` restore points;
- rollback preview with checksum/provenance validation;
- no rewriting of Git history merely to make runtime rollback look clean.

**Case study:** [`Turning Shell Scripts into a Controlled Production Deployment System`](docs/case-studies/safe-deployment-and-rollback.md)

Design overview: [`docs/SAFETY_AND_RECOVERY.md`](docs/SAFETY_AND_RECOVERY.md)

### 4. Guided lifecycle across multiple account planes

User onboarding is treated as a recoverable workflow instead of a checklist of unrelated administration screens. The orchestrator preflights each account plane, explains the plan, invokes the existing guarded child workflow, verifies outcomes and safely resumes after partial completion or interruption.

The orchestration layer never handles passwords owned by the child systems.

**Case study:** [`Turning Multi-System User Creation into a Recoverable Workflow`](docs/case-studies/guided-user-provisioning.md)

Design overview: [`docs/USER_LIFECYCLE.md`](docs/USER_LIFECYCLE.md)

## Curated code worth reviewing

| Component | Engineering focus |
|---|---|
| [Synthetic KPI lab](examples/kpi_lab/README.md) | Executable educational model of phase precedence, complete rollups and typed missing-only planning |
| [`homer-callstats.sh`](scripts/homer-callstats.sh) | ASR/PDD/CST analytics, explicit exclusion accounting, ingestion-lag fallback |
| [`homer-sbc-routes.sh`](scripts/homer-sbc-routes.sh) | Address-derived direction, R-URI/`rn=` route classification, visible unmatched routes |
| [`homer-db-backup.sh`](scripts/homer-db-backup.sh) | Online base backup, fail-fast prerequisites, verification-before-retention |
| [`homer-db-backup-deep-verify.sh`](scripts/homer-db-backup-deep-verify.sh) | Disposable PostgreSQL restore, WAL replay, recovery-state verification, cleanup traps |
| [`homer-db-backup-status.sh`](scripts/homer-db-backup-status.sh) | Lightweight daily recoverability/status reporting |
| [`homer-emergency-healthcheck.sh`](scripts/homer-emergency-healthcheck.sh) | Plain-language incident triage with non-blocking privilege handling |
| [`homer-deploy.sh`](scripts/homer-deploy.sh) | Diff, validation, pre-change backup, SHA256 and Git provenance ledger |
| [`homer-known-good.sh`](scripts/homer-known-good.sh) | Explicit recovery-point curation and rejected-artifact handling |
| [`homer-rollback.sh`](scripts/homer-rollback.sh) | KNOWN_GOOD-only recovery with preview and byte-level validation |
| [`homer-user-provision.sh`](scripts/homer-user-provision.sh) | Multi-plane orchestration, idempotent resume, interrupt/partial-state handling |
| [`homer-menu.sh`](scripts/homer-menu.sh) | Operator UX and visible separation of read-only vs privileged workflows |

The public script set is deliberately curated. It demonstrates the engineering decisions without reproducing every private operational utility.

## Sanitized output previews

For a quick visual feel of the operator workflows:

- [`examples/backup-status-preview.txt`](examples/backup-status-preview.txt)
- [`examples/deployment-preview.txt`](examples/deployment-preview.txt)
- [`examples/provisioning-preview.txt`](examples/provisioning-preview.txt)

## Repository layout

```text
.
├── README.md
├── .github/workflows/public-safety.yml
├── docs/
│   ├── KPI_PLATFORM.md
│   ├── ENGINEERING_WITH_AI.md
│   ├── ARCHITECTURE.md
│   ├── PORTFOLIO_WALKTHROUGH.md
│   ├── SAFETY_AND_RECOVERY.md
│   ├── USER_LIFECYCLE.md
│   ├── PUBLIC_SANITIZATION.md
│   └── case-studies/
├── examples/
│   └── kpi_lab/
├── scripts/
├── sql/
├── tests/
└── tools/
```

## Design principles

**Modular by design.** Reuse the canonical source, calculation, storage, receipt and recovery boundaries. Prove the smallest useful unit and isolate failures rather than building a parallel owner for each KPI.

**Read-only by default.** Reporting and diagnostics should not require elevated privileges unless the underlying data genuinely requires them.

**Fail closed for sensitive writes.** Privileged lifecycle actions stop when required validation, backup or audit prerequisites are unavailable.

**Verify outcomes, not commands.** Successful process exit is useful, but important workflows verify the resulting state independently.

**Separate orchestration from credential handling.** Guided workflows reuse established child implementations instead of moving passwords through wrappers.

**Never treat silence as health.** Scheduled backup/reporting states expose durable status so an empty rotated log cannot be mistaken for successful execution.

**Recovery is curated.** Rollback targets are explicit known-good artifacts, not arbitrary historical files.

**Operator UX matters.** Terminal menus use consistent sections, status colors and stronger visual treatment for privileged or high-risk operations.

## Publication safety

The repo includes an automated publication gate that performs:

- `bash -n` syntax validation for every shell script;
- Python syntax and synthetic KPI regression tests;
- rejection of real-looking email domains outside `example.com/.net/.org`;
- rejection of IP addresses outside loopback and documented example ranges;
- rejection of unapproved URLs and unsupported or binary artifacts;
- detection of private-key material and obvious literal-secret assignments.

Every refresh also receives a local disclosure review before any Git object is published. Automated checks supplement that review; they cannot recognize all private names or relationships.

The scanner deliberately uses generic classes rather than a public denylist of private identifiers.

Full policy: [`docs/PUBLIC_SANITIZATION.md`](docs/PUBLIC_SANITIZATION.md)

## Stack

Homer 7 · heplify-server · PostgreSQL · InfluxDB · Grafana · Telegraf · TimescaleDB · Ubuntu Linux · Bash · Python · SQL · Git

## Scope note

This repository demonstrates production engineering patterns and selected sanitized implementations. It is **not** a turnkey deployment package and intentionally omits production secrets, exact topology, organization-specific configuration and some internal automation.

# Synthetic KPI lab

A small, safe Python demonstration of selected concepts from the production analytics platform. It is an independently written educational model: no production code, SQL, data, secret handling, file importer, writer, API or network connections.

Requires Python 3.10 or later (standard library only). From the repository root:

```bash
python3 -m examples.kpi_lab.lab
python3 -m unittest discover -s tests -v
```

The example shows:

- a fictional two-source coverage envelope;
- EARLY and FULL precedence before filtering, including a certified empty result;
- six-hour rollup only after six complete UTC-aligned hourly receipts;
- correct ASR and weighted mean using additive primitives;
- typed recovery planning: reuse, missing-only, conflict, quarantine and unproved coverage.

All records, timestamps, group identifiers and counts are invented. The half-hour EARLY interval in this lab is for teaching only; actual source and correlation coverage depends on the metric.

The example trusts an in-memory receipt object; it does not authenticate source proof, physically verify storage, protect concurrent writers or implement the production correction protocol. It does not calculate SIP metrics from packet captures or implement exact P95. It demonstrates the contracts, not production readiness.

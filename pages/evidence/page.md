# Evidence

## Current authoritative artifacts

- outputs/verdict_all.json — cumulative machine result
- outputs/claim1_formulation.json through outputs/claim6_election.json —
  per-claim outputs
- evidence/CLAIM4_SOURCE_AUDIT.md — exact-rational independent audit
- data/POBE_R_data.tab — bundled public Ono–Burden input for Claim 6
- reports/gjblfvjcmb-repro/report.md — full narrative report
- AUDIT_REPORT.md — scope-aware audit summary
- publication_gate.json — machine-readable release status

Regenerate the cumulative evidence with:

```bash
bash repro/src/run.sh
```

The historical outputs/verdict.json remains available for provenance but is
the rejected three-attribute toy baseline, not the current result.

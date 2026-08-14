# Branch audit

## Target policy

- Default branch: main
- Public branches: 6
- Legacy refs to remove: master and every orx/* branch
- Purpose prefixes: baseline/*, research/*, and release/*
- Reachable commit identity: MachineLearning-Nerd
  <MachineLearning-Nerd@users.noreply.github.com>

## Mapping

| Final branch | Source ref | Purpose |
| --- | --- | --- |
| main | master | Publication surface and final audit documentation. |
| baseline/claim4-exact | orx/baseline-uv-env-claim-4-exact | Locked environment and exact Proposition 1 baseline. |
| research/formulation-minimax | orx/claims-1-3-faithful-q-pi-formulation-minimax-von | Q formulation and minimax LP claims. |
| research/delta-method | orx/claim-2-delta-method-fitted-model-asymptotic-val | Fitted OLS, Jacobian, and Delta coverage. |
| research/simulation-coverage | orx/claim-5-simulation-sweep-rmse-adversarial-covera | RMSE and adversarial coverage simulation. |
| release/full-scale-election | orx/claim-6-2016-election-application-real-ono-burde | Final cumulative verifier and real-data application. |

## Cleanup record

The historical names remain in this mapping for provenance only. The GitHub
migration is complete: the remote has exactly six branches, default `main`,
no `master` or `orx/*` refs, and MachineLearning-Nerd is the only reachable
author/committer identity.

Verified on 2026-08-14 with `git ls-remote`, the GitHub repository API, local
identity scans, and a clean worktree.

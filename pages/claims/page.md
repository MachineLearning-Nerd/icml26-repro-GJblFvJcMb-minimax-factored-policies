# Claims — current scoped verdicts

| # | Claim | Producer | Verdict |
| --- | --- | --- | --- |
| 1 | Stochastic-policy formulation Q | repro/src/claim1_formulation.py | VERIFIED_SCOPED |
| 2 | Fitted-model Delta method and coverage | repro/src/claim2_delta_method.py | VERIFIED_SCOPED |
| 3 | Zero-sum minimax equilibrium | repro/src/claim3_minimax.py | VERIFIED_SCOPED |
| 4 | Proposition 1 closed form | repro/src/verify_claim4_closed_form.py plus independent checker | VERIFIED_SCOPED |
| 5 | RMSE and adversarial uncertainty | repro/src/claim5_simulation.py | VERIFIED_SCOPED_VALUE_ONLY |
| 6 | 2016 election alignment | repro/src/claim6_election.py | VERIFIED_SCOPED_SYMMETRIC_GAME |

The cumulative result is six passing local contracts, not a competition score.
Claim 5’s adversarial coverage is for equilibrium value, and Claim 6 uses a
symmetric two-party reduction. See the individual pages for exact values,
controls, and limitations.

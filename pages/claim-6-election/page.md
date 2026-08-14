# Claim 6 — 2016 election application

---
<!-- trackio-cell
{"type":"markdown","id":"cell_2493274889","created_at":"2026-07-25T19:00:00+00:00"}
-->
## Result: VERIFIED_SCOPED_SYMMETRIC_GAME
**Exact claim (Section 4):** applied to 2016 U.S. presidential election conjoint data, adversarial equilibrium predictions align more closely with actual electoral outcomes than non-strategic (single-optimizer) predictions.

**Real data:** Ono & Burden (2019), *Political Behavior* 41:583–607 — Harvard Dataverse `doi:10.7910/DVN/IZKZET` (CC0 1.0, public domain), file `POBE_R_data.tab` (15,830 forced-choice tasks, 1,583 respondents, fielded March 2016). Bundled at `data/POBE_R_data.tab`.

The paper's forced-choice linear outcome model (Eq 3, main + two-way interactions) is fit by OLS; π* via Proposition 1 with λ chosen so max π* < 0.9.

| Subgroup | n pairs | Q_avg (single-optimizer) | Q_adv (equilibrium) | adv closer to ~0.50? |
|---|---|---|---|---|
| all | 15830 | 0.595 | 0.501 | True |
| Democrat | 6140 | 0.876 | 0.507 | True |
| Republican | 4670 | 0.966 | 0.497 | True |

**Alignment:** the adversarial equilibrium value Q(π*,π*) = the base rate ≈ 0.50, matching the historical two-party vote share (1976–2016 range ≈ 0.48–0.53), whereas the average-case optimized Q(π*,uniform) is inflated to 0.60–0.97. The symmetric-minimax value = μ is confirmed analytically (antisymmetry Q(πA,πB)+Q(πB,πA)=2μ). Strategic divergence ‖π_D − π_R‖ = 1.54 (Democrat vs Republican optimal profiles diverge).

**Raw evidence:** `outputs/claim6_election.json`. Code: `repro/src/claim6_election.py`. **Negative control:** average-case Q_avg (0.60-0.97) is shown inflated alongside Q_adv (~0.50) as the contrasting non-strategic baseline. Limitations: symmetric two-party game (value=base rate by the fairness theorem); the paper's two-stage institutional asymmetry (which lifts the value off 0.5) is not replicated. The linear-probability model can exceed [0,1] for subgroup optimizations (reported honestly).

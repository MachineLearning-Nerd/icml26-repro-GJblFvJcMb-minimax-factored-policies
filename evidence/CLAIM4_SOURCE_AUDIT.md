# Claim 4 source audit

Paper: `GJblFvJcMb`, *MiniMax Learning of Interpretable Factored Stochastic
Policies from Conjoint Data, with Uncertainty Quantification*.

- Primary source: `https://ar5iv.labs.arxiv.org/html/2504.19043`
- Fetched HTML SHA-256: `8e4c28d5531b01ed34861a140646cfaae8216a87c87b5e972f561d026f615fde`
- Audited scope: Section 2.2, Proposition 1, and Appendix I.0.2.
- Authors' code: `https://github.com/cjerzak/strategize-software`
- Audited code commit: `03f14c5fa4cf48ba27e3a647dc14fd750f660698`

Proposition 1 states that under two-way interactions the large-enough-L2
regularized average-case policy is `pi* = C^-1 B`. Appendix I.0.2 supplies the
free-level objective and the entries of `C` and `B`. The audit independently
differentiates that objective, checks exact coefficient equality, solves the
system over rational numbers, certifies that the solution lies in every
factor's simplex, and uses the quadratic identity plus a negative-definite
Hessian bound to establish the unique global maximum rather than merely a
local stationary point.

The paper notes that small regularization can violate non-negativity. This
audit does not weaken that caveat: every case enforces the proposition's
"large enough" condition and checks the full implied probabilities explicitly.

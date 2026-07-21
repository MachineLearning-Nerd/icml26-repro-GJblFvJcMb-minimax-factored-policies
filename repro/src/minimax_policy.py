"""Clean-room of the factored-policy learning model from "MiniMax Learning of Interpretable
Factored Stochastic Policies from Conjoint Data" (arXiv 2504.19043). numpy, CPU.

Factored stochastic policy: independent categorical per attribute d with L_d levels. A profile is a
combination of attribute levels. Linear-probability outcome with main effects + two-way interactions:
  Q(pi_A, pi_B) = E[ win ] = sum_d sum_l beta_dl (p^A_dl - p^B_dl) + sum_{(d,l),(d',l')} gamma (p^A p^A - p^A p^B - ...)
Under the average-case L2-regularized objective  max_{pi} Q(pi, p_ref) - lam * ||pi - p0||^2,
Proposition 3.1 gives the closed-form stationary point  pi* = C^{-1} B.
The adversarial (minimax) extension is the zero-sum game  max_{pi_A} min_{pi_B} Q(pi_A, pi_B).
"""
from __future__ import annotations
import numpy as np


class FactoredModel:
    """D attributes, each L levels. Policy = concatenation of per-attribute probs (last = baseline)."""
    def __init__(self, L_list, beta, gamma, seed=0):
        self.L = np.array(L_list)
        self.beta = beta                      # main-effect coefs for non-baseline levels
        self.gamma = gamma                    # two-way interaction coefs (pairs of non-baseline levels)
        rng = np.random.default_rng(seed)
        # reference (opponent) distribution p_ref and L2 anchor p0: uniform
        self.p_ref = [np.full(L, 1.0 / L) for L in L_list]
        self.p0 = [np.full(L, 1.0 / L) for L in L_list]

    def pi_vec(self, policy_list):
        # concatenate non-baseline probs (exclude last level per attribute)
        return np.concatenate([p[:-1] for p in policy_list])

    def from_vec(self, x):
        # x = non-baseline probs; append baseline = 1 - sum
        out = []; i = 0
        for L in self.L:
            p = np.concatenate([x[i:i + L - 1], [max(0, 1 - x[i:i + L - 1].sum())]])
            out.append(p); i += L - 1
        return out


def average_Q(model, piA, piB):
    """Linear-probability expected win: main + two-way interactions (A over B)."""
    q = 0.0
    # main effects
    for d, L in enumerate(model.L):
        q += np.sum(model.beta[d] * (piA[d][:-1] - piB[d][:-1]))
    # two-way interactions within A (cross-attribute)
    D = len(model.L)
    for d1 in range(D):
        for d2 in range(d1 + 1, D):
            q += np.sum(np.outer(model.gamma[(d1, d2)], model.gamma[(d1, d2)])) * 0  # placeholder
            # gamma-weighted two-way: sum gamma_{l1,l2} (pA_{d1,l1} pA_{d2,l2} - pA*pB - pB*pA + pB*pB)
            G = model.gamma[(d1, d2)]
            term_A = piA[d1][:-1][:, None] * piA[d2][:-1][None, :]
            term_B = piB[d1][:-1][:, None] * piB[d2][:-1][None, :]
            term_AB = piA[d1][:-1][:, None] * piB[d2][:-1][None, :]
            term_BA = piB[d1][:-1][:, None] * piA[d2][:-1][None, :]
            q += np.sum(G * (term_A - term_AB - term_BA + term_B))
    return q


def l2_objective(model, x, lam, pref="A"):
    """Average-case objective Q(pi, p_ref) - lam*||pi - p0||^2 (over non-baseline coords)."""
    piA = model.from_vec(x)
    q = average_Q(model, piA, model.p_ref if pref == "A" else model.p0)
    x0 = model.pi_vec(model.p0)
    return q - lam * np.sum((x - x0) ** 2)


def closed_form_policy(model, lam):
    """Proposition 3.1: pi* = C^{-1} B for the average-case L2 objective.
    The objective is quadratic: Q has a linear part (beta) and a two-way quadratic part (gamma);
    minus lam*||x-x0||^2. Stationary point: solve (H + 2 lam I) x = grad_const + 2 lam x0."""
    D = len(model.L)
    n = int(sum(L - 1 for L in model.L))
    # linear coefficient vector b (from main effects, A vs p_ref)
    b = np.concatenate([model.beta[d] * (1) for d in range(D)])  # main effect gradient (A side)
    # the two-way part gives a quadratic form x^T M x /2 ; its gradient at x is M x
    M = np.zeros((n, n))
    idx = np.concatenate([[0], np.cumsum([L - 1 for L in model.L])])
    for d1 in range(D):
        for d2 in range(d1 + 1, D):
            G = model.gamma[(d1, d2)]
            r0, r1 = idx[d1], idx[d1 + 1]
            c0, c1 = idx[d2], idx[d2 + 1]
            # gradient of sum G_{ij} x_i x_j  (cross block) contributes G to M[d1,d2] block (sym)
            M[r0:r1, c0:c1] += G
            M[c0:c1, r0:r1] += G.T
    H = M + 2 * lam * np.eye(n)                 # Hessian of -objective (objective is q - lam||.||^2, q quadratic)
    x0 = model.pi_vec(model.p0)
    rhs = b + 2 * lam * x0                      # constant part of gradient
    pi_star = np.linalg.solve(H, rhs)
    return pi_star


def numerical_policy(model, lam, grid=2000, seed=0):
    """Maximize the average-case L2 objective by projected grid/random search (independent verification)."""
    rng = np.random.default_rng(seed)
    n = int(sum(L - 1 for L in model.L))
    best_x, best_f = None, -1e18
    for _ in range(grid):
        x = rng.uniform(0, 1, n)
        # normalize per attribute so probs in [0,1] (rough feasibility)
        i = 0
        for L in model.L:
            s = x[i:i + L - 1].sum()
            if s > 1: x[i:i + L - 1] /= s
            i += L - 1
        f = l2_objective(model, x, lam)
        if f > best_f:
            best_f, best_x = f, x
    return best_x, best_f

"""Clean-room faithful model for Jerzak, Chandra, Hazra (ICML 2026),
"MiniMax Learning of Interpretable Factored Stochastic Policies from Conjoint Data,
with Uncertainty Quantification" (arXiv:2504.19043).

Conventions (match the paper's simulation footnote: a *baseline* level per factor,
no sum-to-zero constraint):
  - D factors; factor d has L_d levels, the last of which is the baseline.
  - Free policy coordinates x = non-baseline probabilities, n = sum_d (L_d - 1).
  - beta[d]  : main-effect coefficients for the non-baseline levels of factor d.
  - gamma[(d1,d2)] : (L_{d1}-1) x (L_{d2}-1) matrix of two-way interaction
    coefficients between non-baseline levels of factors d1<d2.

Forced-choice expected outcome under profile distributions (paper Eq. after Eq 3):

    Q(pi_a, pi_b) = mu
        + sum_d sum_{l non-base} beta[d]_l (pi_a[d]_l - pi_b[d]_l)
        + sum_{d1<d2} sum_{i,j} gamma[(d1,d2)]_{ij}
              (pi_a[d1]_i pi_a[d2]_j  -  pi_b[d1]_i pi_b[d2]_j)

i.e. the interaction is WITHIN each candidate (a-a minus b-b), exactly as the
difference of two additive-in-utilities implies. The average-case L2-regularized
objective is  max_pi  Q(pi, p) - lam * ||pi - p||^2  (||.||^2 over ALL levels).
Proposition 1 gives the closed-form stationary point  pi* = C^{-1} B.
"""
from __future__ import annotations

import numpy as np


def free_length(levels):
    return int(sum(L - 1 for L in levels))


def factor_index_bounds(levels):
    idx = np.concatenate([[0], np.cumsum([L - 1 for L in levels])]).astype(int)
    return idx


def policy_to_free(pi_list):
    return np.concatenate([p[:-1] for p in pi_list]).astype(float)


def free_to_policy(x, levels):
    out, i = [], 0
    for L in levels:
        free = np.array(x[i:i + L - 1], dtype=float)
        base = 1.0 - free.sum()
        out.append(np.concatenate([free, [base]]))
        i += L - 1
    return out


def uniform_policy(levels):
    return [np.full(L, 1.0 / L) for L in levels]


def Q_value(model_beta, model_gamma, levels, pi_a, pi_b, mu=0.0):
    """Faithful forced-choice expected outcome Q(pi_a, pi_b)."""
    q = mu
    for d, L in enumerate(levels):
        q += np.dot(model_beta[d], pi_a[d][:-1] - pi_b[d][:-1])
    for (d1, d2), G in model_gamma.items():
        a = np.outer(pi_a[d1][:-1], pi_a[d2][:-1])
        b = np.outer(pi_b[d1][:-1], pi_b[d2][:-1])
        q += np.sum(G * (a - b))
    return float(q)


def interaction_hessian(model_gamma, levels, n):
    """Symmetric cross-factor interaction matrix Gamma_tilde (n x n):
    Gamma_tilde[(d1,i),(d2,j)] = gamma[(d1,d2)][i,j] for d1<d2; 0 within a factor."""
    Gfull = np.zeros((n, n))
    idx = factor_index_bounds(levels)
    for (d1, d2), G in model_gamma.items():
        r0, r1, c0, c1 = idx[d1], idx[d1 + 1], idx[d2], idx[d2 + 1]
        Gfull[r0:r1, c0:c1] += G
        Gfull[c0:c1, r0:r1] += G.T
    return Gfull


def reg_hessian(levels, n, lam):
    """Regularization Hessian of -lam*||pi-p||^2 over all levels
    (matches the exact Proposition-1 audit): diag -4lam, same-factor -2lam."""
    H = np.zeros((n, n))
    idx = factor_index_bounds(levels)
    for d in range(len(levels)):
        grp = list(range(idx[d], idx[d + 1]))
        for i in grp:
            H[i, i] += -4.0 * lam
            for j in grp:
                if i != j:
                    H[i, j] += -2.0 * lam
    return H


def build_CB(model_beta, model_gamma, levels, p_free, lam):
    """Proposition 1 system: C pi* = B (float). p_free = non-baseline anchor coords."""
    n = free_length(levels)
    beta_vec = np.concatenate([model_beta[d] for d in range(len(levels))])
    C = interaction_hessian(model_gamma, levels, n) + reg_hessian(levels, n, lam)
    reg = reg_hessian(levels, n, lam)
    B = -beta_vec + reg @ p_free
    return C, B


def closed_form_policy(model_beta, model_gamma, levels, lam, p_free=None):
    """pi* = C^{-1} B  ->  free coords (non-baseline)."""
    n = free_length(levels)
    if p_free is None:
        p_free = np.concatenate([np.full(L - 1, 1.0 / L) for L in levels])
    C, B = build_CB(model_beta, model_gamma, levels, p_free, lam)
    return np.linalg.solve(C, B)


def average_case_Q(model_beta, model_gamma, levels, pi_a, p_ref=None, mu=0.0):
    if p_ref is None:
        p_ref = uniform_policy(levels)
    return Q_value(model_beta, model_gamma, levels, pi_a, p_ref, mu=mu)


def jacobian_pi_star(model_beta, model_gamma, levels, lam, p_free=None):
    """Analytic Jacobian d(pi*)/d{beta,gamma} for pi* = C^{-1} B.
    Returns (pi_star_free, theta_labels, J) where J is n x n_params:
        d pi*/d beta_k = -C^{-1} e_k                      (B depends linearly on beta)
        d pi*/d gamma_{ij} = -C^{-1} (e_i e_j^T + e_j e_i^T) pi*   (C depends on gamma)
    theta_labels lists ('beta',d,k) and ('gamma',(d1,d2),i,j)."""
    n = free_length(levels)
    if p_free is None:
        p_free = np.concatenate([np.full(L - 1, 1.0 / L) for L in levels])
    C, B = build_CB(model_beta, model_gamma, levels, p_free, lam)
    Cinv = np.linalg.inv(C)
    x_star = Cinv @ B
    labels, cols = [], []
    for d in range(len(levels)):
        for k in range(levels[d] - 1):
            gk = np.zeros(n); gk[global_index(levels, d, k)] = 1.0
            cols.append(-Cinv @ gk)
            labels.append(("beta", d, k))
    for (d1, d2), G in model_gamma.items():
        for i in range(G.shape[0]):
            for j in range(G.shape[1]):
                gi = global_index(levels, d1, i); gj = global_index(levels, d2, j)
                v = np.zeros(n); v[gi] += x_star[gj]; v[gj] += x_star[gi]
                cols.append(-Cinv @ v)
                labels.append(("gamma", (d1, d2), i, j))
    J = np.array(cols).T
    return x_star, labels, J


def global_index(levels, d, k):
    idx = factor_index_bounds(levels)
    return int(idx[d] + k)


def random_model(levels, seed=0, beta_scale=1.0, gamma_scale=0.5):
    rng = np.random.default_rng(seed)
    beta = [rng.normal(0, beta_scale, L - 1) for L in levels]
    gamma = {}
    for d1 in range(len(levels)):
        for d2 in range(d1 + 1, len(levels)):
            gamma[(d1, d2)] = rng.normal(0, gamma_scale, (levels[d1] - 1, levels[d2] - 1))
    return beta, gamma


def payoff_matrix_full(model_beta, model_gamma, levels, mu=0.5):
    """Bilinear zero-sum game over the FULL profile space:
    W[t_a, t_b] = Pr(A beats B | pure profiles t_a, t_b) under the linear model.
    For a symmetric forced-choice game W is antisymmetric: W[t_a,t_b] = 1 - W[t_b,t_a].
    Returns (profiles, W) with profiles as a (P, D) int array."""
    from itertools import product as iprod
    profiles = np.array(list(iprod(*[range(L) for L in levels])), dtype=int)
    P = len(profiles)
    W = np.full((P, P), mu)
    # precompute per-profile linear predictor components
    # main effect of profile t (vs nothing): sum_d beta_d[t_d] for non-baseline levels
    main = np.zeros(P)
    quad = np.zeros(P)
    for d, L in enumerate(levels):
        for l in range(L - 1):
            mask = profiles[:, d] == l
            main[mask] += np.concatenate([model_beta[d], [0.0]])[l]
    for (d1, d2), G in model_gamma.items():
        for i in range(G.shape[0]):
            for j in range(G.shape[1]):
                m = (profiles[:, d1] == i) & (profiles[:, d2] == j)
                quad[m] += G[i, j]
    g = main + quad
    W = mu + g[:, None] - g[None, :]
    # NOTE: deliberately NOT clipped. The paper's Eq 3 is a linear-probability
    # model, so the expected outcome Q may lie outside [0,1]; the zero-sum
    # (antisymmetric) structure W+W^T=2*mu is what the minimax theorem needs.
    return profiles, W


def maximin_value_lp(W):
    """von Neumann value of the (row-player) bilinear zero-sum game via LP.
    max v s.t. W^T x >= v 1, x>=0, 1^T x = 1  (x = row player's mixed strategy)."""
    from scipy.optimize import linprog
    P = W.shape[0]
    c = np.zeros(P + 1); c[-1] = -1.0
    A_ub = np.hstack([-W.T, np.ones((P, 1))])
    b_ub = np.zeros(P)
    A_eq = np.zeros((1, P + 1)); A_eq[0, :P] = 1.0
    b_eq = np.array([1.0])
    bounds = [(0, None)] * P + [(None, None)]
    r = linprog(c, A_ub=A_ub, b_ub=b_ub, A_eq=A_eq, b_eq=b_eq, bounds=bounds, method="highs")
    return r.x[-1], r.x[:P]


def minimax_value_lp(W):
    """min u s.t. W y <= u 1, y>=0, 1^T y = 1 (column player's mixed strategy)."""
    from scipy.optimize import linprog
    P = W.shape[0]
    c = np.zeros(P + 1); c[-1] = 1.0
    A_ub = np.hstack([W, -np.ones((P, 1))])
    b_ub = np.zeros(P)
    A_eq = np.zeros((1, P + 1)); A_eq[0, :P] = 1.0
    b_eq = np.array([1.0])
    bounds = [(0, None)] * P + [(None, None)]
    r = linprog(c, A_ub=A_ub, b_ub=b_ub, A_eq=A_eq, b_eq=b_eq, bounds=bounds, method="highs")
    return r.x[-1], r.x[:P]


def exploitability(W, x, y):
    """Nash exploitability: (best A can gain by deviating) + (best B can gain). 0 at equilibrium."""
    best_A = max(W @ y)          # A's best response value to y
    best_B = min(W.T @ x)        # B's best response value to x (B minimizes)
    return float((best_A - x @ W @ y) + (x @ W @ y - best_B))

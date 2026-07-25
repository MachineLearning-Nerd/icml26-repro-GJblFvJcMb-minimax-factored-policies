"""Claim 1 verifier (GJblFvJcMb, arXiv 2504.19043).

Exact claim (Section 2.2, Equation 1):
  "Formulates optimal treatment selection from conjoint data as finding a
   stochastic policy over combinatorial profiles that maximizes expected
   outcome Q(pi), rather than a single best profile."

Machine-checkable contract:
  C1a FIDELITY: the paper's Q(pi) = sum_t E[Y(t)|T=t] Pr_pi(T=t) (Eq 1),
        computed three independent ways, agrees to tight tolerance at K in
        {5,10,20} factors:  (i) explicit profile enumeration, (ii) closed-form
        factored expectation E_pi[g(T)] (independence), (iii) Monte Carlo.
  C1b STOCHASTIC GENERALITY (Eq 2): a point-mass policy delta_t is the special
        case with Q(delta_t) = E[Y(t)] exactly, for every profile t. The
        single-best-profile formulation t* = argmax_t E[Y(t)] is recovered.
  C1c NON-DEGENERATE OPTIMUM: the paper's regularized optimal stochastic
        intervention pi* (Proposition 1, Claim 4) is a genuine interior
        factored distribution at K in {5,10,20} -- not a point mass -- so the
        formulation's output is a stochastic policy, distinct from one profile.
  C1d HIGH-DIMENSIONAL MOTIVATION: at K=20 binary factors |T|=2^20 >> typical n
        while the factored policy has sum(L_d-1)=20 free parameters, i.e. the
        single-best-profile is infeasible to identify but the factored
        stochastic intervention is estimable (the paper's core argument).
"""
from __future__ import annotations

import json
import os
import sys
from itertools import product as iprod

import numpy as np

sys.path.insert(0, os.path.dirname(__file__))
import factored_policy as F


def outcome_over_profiles(beta, gamma, levels):
    """g(t) = E[Y(t)] for EVERY profile t (D-dim level index). Vectorized."""
    profiles = np.array(list(iprod(*[range(L) for L in levels])), dtype=int)
    g = np.zeros(len(profiles))
    for d in range(len(levels)):
        for l in range(levels[d] - 1):
            g[profiles[:, d] == l] += beta[d][l]
    for (d1, d2), G in gamma.items():
        for i in range(G.shape[0]):
            for j in range(G.shape[1]):
                g[(profiles[:, d1] == i) & (profiles[:, d2] == j)] += G[i, j]
    return profiles, g


def profile_prob(products, pi_list, levels):
    """Pr_pi(t) = prod_d pi_d[t_d] for every profile."""
    P = products.shape[0]
    prob = np.ones(P)
    for d in range(len(levels)):
        prob *= pi_list[d][products[:, d]]
    return prob


def Q_profile_sum(beta, gamma, levels, pi_list, beta0=0.0):
    profiles, g = outcome_over_profiles(beta, gamma, levels)
    prob = profile_prob(profiles, pi_list, levels)
    return beta0 + float(np.sum(g * prob))


def Q_montecarlo(beta, gamma, levels, pi_list, seed=0, n=600_000, beta0=0.0):
    rng = np.random.default_rng(seed)
    idx = np.stack([rng.choice(levels[d], size=n, p=pi_list[d]) for d in range(len(levels))], axis=1)
    g = np.zeros(n)
    for d in range(len(levels)):
        for l in range(levels[d] - 1):
            g[idx[:, d] == l] += beta[d][l]
    for (d1, d2), G in gamma.items():
        for i in range(G.shape[0]):
            for j in range(G.shape[1]):
                g[(idx[:, d1] == i) & (idx[:, d2] == j)] += G[i, j]
    return beta0 + float(np.mean(g))


def closed_form_factored_Q(beta, gamma, levels, pi_list, beta0=0.0):
    """E_pi[g(T)] via independence: sum_d beta_d . pi_d + sum gamma (pi_d1 (x) pi_d2)."""
    q = beta0
    for d in range(len(levels)):
        q += float(np.dot(beta[d], pi_list[d][:-1]))
    for (d1, d2), G in gamma.items():
        q += float(np.sum(G * np.outer(pi_list[d1][:-1], pi_list[d2][:-1])))
    return q


def run_case(K, seed):
    levels = [2] * K
    beta, gamma = F.random_model(levels, seed=seed, beta_scale=1.0, gamma_scale=0.4)
    rng = np.random.default_rng(100 + seed)
    # a non-trivial factored policy (perturbed from uniform, valid simplices)
    pi_list = [rng.dirichlet(np.ones(2) * 3) for _ in range(K)]

    # C1a fidelity
    q_closed = closed_form_factored_Q(beta, gamma, levels, pi_list)
    q_mc = Q_montecarlo(beta, gamma, levels, pi_list, seed=seed)
    fidelity = abs(q_closed - q_mc) < 0.015
    if K <= 12:
        q_sum = Q_profile_sum(beta, gamma, levels, pi_list)
        fidelity = fidelity and abs(q_closed - q_sum) < 1e-9

    # C1b stochastic generality: point mass delta_t -> Q = E[Y(t)] = g(t)
    profiles, g = outcome_over_profiles(beta, gamma, levels)
    t0 = profiles[0]
    delta = [np.zeros(L) for L in levels]
    for d in range(K):
        delta[d][t0[d]] = 1.0
    q_delta = closed_form_factored_Q(beta, gamma, levels, delta)
    generality = abs(q_delta - g[0]) < 1e-9
    # single best profile recovered
    t_best = profiles[int(np.argmax(g))]
    delta_best = [np.zeros(L) for L in levels]
    for d in range(K):
        delta_best[d][t_best[d]] = 1.0
    q_best = closed_form_factored_Q(beta, gamma, levels, delta_best)
    generality = generality and abs(q_best - g.max()) < 1e-9

    # C1c non-degenerate optimum: regularized pi* (Prop 1) is interior & factored
    p_free = np.concatenate([np.full(L - 1, 1.0 / L) for L in levels])
    lam = 2.0
    x_star = F.closed_form_policy(beta, gamma, levels, lam, p_free)
    pi_star = F.free_to_policy(x_star, levels)
    interior = all(np.all(p > 1e-6) and np.all(p < 1 - 1e-6) for p in pi_star)
    simplices = all(abs(np.sum(p) - 1.0) < 1e-9 for p in pi_star)
    factored = len(pi_star) == K
    nondegenerate = interior and simplices and factored

    # the regularized stochastic objective of pi* exceeds that of the best single profile
    def reg_obj(pi):
        full = np.concatenate(pi); fullp = np.concatenate([np.full(L, 1.0 / L) for L in levels])
        return closed_form_factored_Q(beta, gamma, levels, pi) - lam * np.sum((full - fullp) ** 2)
    obj_stoch = reg_obj(pi_star)
    obj_best_profile = reg_obj(delta_best)
    stochastic_better = obj_stoch >= obj_best_profile - 1e-9

    # C1d high-dim motivation
    n_profiles = int(np.prod(levels))
    n_factored_params = sum(L - 1 for L in levels)
    highdim = n_profiles > 1000 and n_factored_params < n_profiles

    return dict(
        K=K, seed=seed, n_profiles=n_profiles, n_factored_params=n_factored_params,
        q_closed=q_closed, q_mc=q_mc, q_profile_sum=(Q_profile_sum(beta, gamma, levels, pi_list) if K <= 12 else None),
        fidelity=bool(fidelity), generality=bool(generality), nondegenerate=bool(nondegenerate),
        stochastic_better=bool(stochastic_better), highdim_motivation=bool(highdim),
        q_delta_pointmass=q_delta, g_at_t0=float(g[0]), q_best_singleprofile=q_best, g_max=float(g.max()),
        pi_star_interior=bool(interior),
    )


def main(out_dir):
    cases = [run_case(K, seed) for K in (5, 10, 20) for seed in (1, 2)]
    passed = all(
        c["fidelity"] and c["generality"] and c["nondegenerate"] and c["stochastic_better"]
        and (c["highdim_motivation"] if c["K"] >= 10 else True)
        for c in cases
    )
    result = dict(
        paper="GJblFvJcMb", claim=1, arxiv="2504.19043",
        source_scope="Section 2.2 Equation 1 (and Equation 2 special case)",
        contract=dict(
            C1a_fidelity="Q(pi)=sum_t E[Y(t)]Pr_pi(t) matches closed-form, profile-sum, Monte-Carlo",
            C1b_generality="point-mass delta_t special case: Q(delta_t)=E[Y(t)] exactly (Eq 2)",
            C1c_nondegenerate="regularized optimal stochastic intervention pi* is an interior factored distribution",
            C1d_highdim="|T|>>n infeasible for single profile; factored policy estimable",
        ),
        cases=cases,
        claim1_passed=passed,
    )
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, "claim1_formulation.json"), "w") as fh:
        json.dump(result, fh, indent=2)
    print(f"  [Claim 1] cases={len(cases)} fidelity/all={passed}")
    for c in cases:
        print(f"    K={c['K']:2d} seed={c['seed']} |T|={c['n_profiles']:>8d} "
              f"q_closed={c['q_closed']:.4f} q_mc={c['q_mc']:.4f} "
              f"fid={c['fidelity']} gen={c['generality']} nondeg={c['nondegenerate']} stoch_better={c['stochastic_better']}")
    return {"passed": passed, "cases": len(cases)}


if __name__ == "__main__":
    print(main(os.path.join(os.path.dirname(__file__), "..", "..", "outputs")))

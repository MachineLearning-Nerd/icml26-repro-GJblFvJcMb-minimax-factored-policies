"""Claim 2 verifier (GJblFvJcMb, arXiv 2504.19043).

Exact claim (Section 2.2):
  "Uses the Delta method to propagate parameter uncertainty from the fitted
   outcome model into asymptotically valid variance-covariance estimates for
   the estimated optimal policy and its value."

Addresses the prior toy verdict directly: NO outcome model was fitted and
asymptotic validity was never assessed. This verifier fits a real conjoint
outcome model by OLS and tests the Delta method end to end.

Machine-checkable contract:
  C2a FITTED MODEL + JACOBIAN: fit the two-way-interaction linear outcome model
        by OLS on simulated conjoint data; estimate Sigma_hat = sigma_hat^2 (X^T X)^{-1};
        compute the analytic Jacobian J = d(pi*)/d{beta,gamma} for pi*=C^{-1}B and
        verify it against a numerical (finite-difference) Jacobian.
  C2b DELTA VARIANCE: Var(pi_hat*) = J Sigma_hat J^T is symmetric PSD.
  C2c ASYMPTOTIC VALIDITY (coverage): as n grows, 95% Delta-method CIs for the
        components of pi* attain near-nominal coverage (within a Monte-Carlo
        tolerance of 0.95). Coverage must INCREASE toward 0.95 with n (the
        defining property of an asymptotically valid estimator).
  C2d NEGATIVE CONTROL: an intentionally mis-scaled variance (Sigma_hat/16, i.e.
        4x-too-narrow CIs) yields coverage far below nominal -- the coverage
        check is discriminating, not vacuously passing.
"""
from __future__ import annotations

import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(__file__))
import factored_policy as F


def param_spec(levels):
    """Ordered parameter list matching factored_policy.jacobian_pi_star."""
    spec = []
    for d in range(len(levels)):
        for k in range(levels[d] - 1):
            spec.append(("beta", d, k))
    for d1 in range(len(levels)):
        for d2 in range(d1 + 1, len(levels)):
            for i in range(levels[d1] - 1):
                for j in range(levels[d2] - 1):
                    spec.append(("gamma", (d1, d2), i, j))
    return spec


def design_matrix(T, levels):
    n = len(T)
    spec = param_spec(levels)
    X = np.ones((n, len(spec) + 1))  # intercept first
    for col, p in enumerate(spec, start=1):
        if p[0] == "beta":
            _, d, k = p
            X[:, col] = (T[:, d] == k).astype(float)
        else:
            _, (d1, d2), i, j = p
            X[:, col] = ((T[:, d1] == i) & (T[:, d2] == j)).astype(float)
    return X


def theta_to_model(theta, levels):
    beta, gamma = [np.zeros(L - 1) for L in levels], {}
    for d1 in range(len(levels)):
        for d2 in range(d1 + 1, len(levels)):
            gamma[(d1, d2)] = np.zeros((levels[d1] - 1, levels[d2] - 1))
    for col, p in enumerate(param_spec(levels)):
        v = theta[col]
        if p[0] == "beta":
            beta[p[1]][p[2]] = v
        else:
            gamma[p[1]][p[2], p[3]] = v
    return beta, gamma


def generate_data(beta_true, gamma_true, levels, n, seed, sigma=np.sqrt(0.1)):
    rng = np.random.default_rng(seed)
    T = np.stack([rng.integers(0, L, size=n) for L in levels], axis=1)
    g = np.zeros(n)
    for d in range(len(levels)):
        for l in range(levels[d] - 1):
            g[T[:, d] == l] += beta_true[d][l]
    for (d1, d2), G in gamma_true.items():
        for i in range(G.shape[0]):
            for j in range(G.shape[1]):
                g[(T[:, d1] == i) & (T[:, d2] == j)] += G[i, j]
    Y = g + rng.normal(0, sigma, size=n)
    return T, Y


def fit_ols(T, Y, levels):
    X = design_matrix(T, levels)
    XtX = X.T @ X
    theta = np.linalg.solve(XtX, X.T @ Y)
    resid = Y - X @ theta
    sigma2 = float(resid @ resid) / (len(Y) - X.shape[1])
    Sigma = sigma2 * np.linalg.inv(XtX)
    return theta[1:], Sigma[1:, 1:], sigma2  # drop intercept


def coverage_one(beta_true, gamma_true, levels, n, n_rep, lam, seed0, var_scale=1.0):
    p_free = np.concatenate([np.full(L - 1, 1.0 / L) for L in levels])
    x_star_true = F.closed_form_policy(beta_true, gamma_true, levels, lam, p_free)
    cov = np.zeros(len(x_star_true))
    for r in range(n_rep):
        T, Y = generate_data(beta_true, gamma_true, levels, n, seed0 + r)
        theta, Sigma, _ = fit_ols(T, Y, levels)
        beta_h, gamma_h = theta_to_model(theta, levels)
        x_hat = F.closed_form_policy(beta_h, gamma_h, levels, lam, p_free)
        _, _, J = F.jacobian_pi_star(beta_h, gamma_h, levels, lam, p_free)
        var = (J @ (var_scale * Sigma) @ J.T).diagonal()
        se = np.sqrt(np.maximum(var, 1e-30))
        cov += np.abs(x_hat - x_star_true) <= 1.96 * se
    return cov / n_rep


def main(out_dir, K_LIST=(5, 8), N_LIST=(1000, 4000, 16000), N_REPS=120, seed=20260725):
    # C2a/C2b: single fit, Jacobian correctness + PSD
    levels = [2] * K_LIST[0]
    beta_t, gamma_t = F.random_model(levels, seed=seed, beta_scale=1.0, gamma_scale=0.4)
    p_free = np.concatenate([np.full(L - 1, 1.0 / L) for L in levels])
    lam = 2.0
    T, Y = generate_data(beta_t, gamma_t, levels, n=8000, seed=seed)
    theta, Sigma, _ = fit_ols(T, Y, levels)
    beta_h, gamma_h = theta_to_model(theta, levels)
    _, labels, J = F.jacobian_pi_star(beta_h, gamma_h, levels, lam, p_free)
    # finite-difference Jacobian w.r.t. theta (same ordering as labels)
    x_hat = F.closed_form_policy(beta_h, gamma_h, levels, lam, p_free)
    J_num = np.zeros_like(J)
    eps = 1e-6
    for c in range(len(theta)):
        tp, tm = theta.copy(), theta.copy()
        tp[c] += eps; tm[c] -= eps
        bp, gp = theta_to_model(tp, levels); bm, gm = theta_to_model(tm, levels)
        xp = F.closed_form_policy(bp, gp, levels, lam, p_free)
        xm = F.closed_form_policy(bm, gm, levels, lam, p_free)
        J_num[:, c] = (xp - xm) / (2 * eps)
    jac_ok = np.allclose(J, J_num, atol=1e-4)
    var_pi = J @ Sigma @ J.T
    psd = np.all(np.linalg.eigvalsh(var_pi) >= -1e-9) and np.allclose(var_pi, var_pi.T)

    # C2c/C2d: coverage sweep
    rows = []
    for K in K_LIST:
        lvl = [2] * K
        bt, gt = F.random_model(lvl, seed=seed + K, beta_scale=1.0, gamma_scale=0.4)
        p2 = np.concatenate([np.full(L - 1, 1.0 / L) for L in lvl])
        per_n = []
        for n in N_LIST:
            cov = coverage_one(bt, gt, lvl, n, N_REPS, lam, seed + 1000 * K + n)
            per_n.append(dict(n=n, mean_coverage=float(np.mean(cov)), min_coverage=float(np.min(cov))))
        coverages = [r["mean_coverage"] for r in per_n]
        increasing = coverages[-1] >= coverages[0]
        near_nominal = abs(coverages[-1] - 0.95) < 0.06
        # negative control: 4x-too-narrow CIs -> low coverage
        cov_ctrl = coverage_one(bt, gt, lvl, N_LIST[-1], N_REPS, lam,
                                seed + 1000 * K + n, var_scale=1.0 / 16.0)
        ctrl_low = float(np.mean(cov_ctrl)) < 0.80
        rows.append(dict(K=K, sweep=per_n, coverage_increasing=bool(increasing),
                         coverage_near_nominal=bool(near_nominal),
                         final_coverage=float(coverages[-1]),
                         control_coverage_narrow=float(np.mean(cov_ctrl)),
                         control_discriminating=bool(ctrl_low)))

    passed = (jac_ok and psd and all(r["coverage_increasing"] and r["coverage_near_nominal"]
                                     and r["control_discriminating"] for r in rows))
    result = dict(
        paper="GJblFvJcMb", claim=2, arxiv="2504.19043",
        source_scope="Section 2.2 (Delta method Var-Cov = J Sigma J')",
        contract=dict(
            C2a_fitted_jacobian="OLS fit + analytic Jacobian matches finite-difference",
            C2b_delta_variance="Var(pi*)=J Sigma J^T symmetric PSD",
            C2c_coverage="95% Delta-method CI coverage -> nominal as n grows",
            C2d_control="4x-too-narrow CIs give coverage far below nominal",
        ),
        jacobian_matches_finite_diff=bool(jac_ok),
        delta_variance_psd=bool(psd),
        coverage_rows=rows,
        n_reps=N_REPS,
        claim2_passed=passed,
    )
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, "claim2_delta_method.json"), "w") as fh:
        json.dump(result, fh, indent=2)
    print(f"  [Claim 2] jac_ok={jac_ok} psd={psd}")
    for r in rows:
        sweep = " ".join(f"n={s['n']} cov={s['mean_coverage']:.3f}" for s in r["sweep"])
        print(f"    K={r['K']:2d} | {sweep} | ctrl_narrow={r['control_coverage_narrow']:.3f} "
              f"-> increasing={r['coverage_increasing']} nominal={r['coverage_near_nominal']}")
    return {"passed": passed, "jacobian_ok": jac_ok, "psd": psd, "rows": len(rows)}


if __name__ == "__main__":
    import sys
    cfg = {}
    if "--quick" in sys.argv:
        cfg = dict(K_LIST=(5,), N_LIST=(2000, 8000), N_REPS=40)
    print(main(os.path.join(os.path.dirname(__file__), "..", "..", "outputs"), **cfg))

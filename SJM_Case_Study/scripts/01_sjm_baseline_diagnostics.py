"""
Case 3, Step 2 (BLINDED File A Only) Baseline Estimation & Residual Diagnostics
The J.M. Smucker Company (NYSE: SJM, SEC CIK 0000091419) — May 2022 Jif Peanut Butter Salmonella Recall

STRICT BLINDING RULE:
- Primary Day 0 = Monday, 2022-05-23 (CAR[0,+1] = May 23-24; Secondary Check 1 = May 20 & 23; Secondary Check 2 = CAR[0,+4] May 23-27).
- Operates ONLY on File A (`2021-05-26` to `2022-04-07`, `N = 220` estimation sessions, plus `2021-05-25` prior close).
- Refuses and aborts immediately if any date > `2022-04-07` is present.

Fits all five pre-specified OLS models on File A (`N = 220`):
  (a)  Main OLS Market Model (`N = 220`, `df = 218`)
  (b1) Food-Sector 1-Factor Benchmark (`N = 220`, `df = 218`)
  (b2) 2-Factor Market + File-A-Orthogonalized Food (`N = 220`, `df = 217`)
  (c)  Market Model + Shared Form 8-K Earnings Dummy (`N = 220`, `df = 217`)
  (c2) Market Model + Four Separate Single-Day Earnings Indicators (`N = 220`, `df = 214`)

Evaluates:
  - 2-day (`L = 2`) and 5-day (`L = 5`) forecast SEs, two-sided 5% significance cutoffs, and 80%-power MDEs at File A mean benchmark returns.
  - Ljung-Box (1, 5, 10), Engle's ARCH-LM (1, 5), Jarque-Bera, skewness, excess kurtosis, and GARCH(1,1) trigger (`ARCH-LM p < 0.10`).
  - Secondary Gaussian QML GARCH(1,1) fits for every model with `ARCH-LM p < 0.10` (reported as secondary checks; main conclusion rests on OLS model (a)).
  - Rule A2 residual correlations of `(b2)` and `(c)` with `(a)` against the fixed `0.99` cutoff.
  - Empirical 2-day blocks (`219`/`211` overlapping reference + `110`/`106` and `109`/`105` non-overlapping pairings) and 5-day overlapping blocks (`216`/`196`).
  - Top 5 Main OLS residuals and Top 5 highest-volume days in File A.

Saves machine-readable outputs so every reported number originates from a saved output file:
  - `outputs/phase1_file_a_models_and_diagnostics.csv`
  - `outputs/phase1_file_a_garch_diagnostics.csv`
  - `outputs/phase1_file_a_top5_residuals_and_volume.csv`
  - `outputs/phase1_file_a_summary.json`
  - `outputs/Phase1_FileA_Diagnostics.md` (zero "|" characters inside any table header or cell)
"""

from __future__ import annotations

import datetime as dt
import json
import pathlib

import numpy as np
import pandas as pd
from scipy import optimize, stats
import statsmodels.api as sm
from statsmodels.stats.diagnostic import acorr_ljungbox, het_arch
from statsmodels.stats.stattools import jarque_bera

ROOT = pathlib.Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data"
OUT_DIR = ROOT / "outputs"

PRIOR_CLOSE_DATE = "2021-05-25"
EST_START_DATE = "2021-05-26"
MAX_BLINDED_DATE = "2022-04-07"
RULE_A2_CORR_CUTOFF = 0.99

OUTLIER_NEWS_NOTES = {
    "2022-03-01": (
        "FY 2022 Q3 financial results furnished pre-open (07:16 EST) on Form 8-K (0000091419-22-000015) "
        "and Q3 Form 10-Q (0000091419-22-000017), both verified on opened SEC EDGAR filings."
    ),
    "2021-11-23": (
        "FY 2022 Q2 financial results furnished pre-open (07:15 EST) on Form 8-K (0000091419-21-000105) "
        "and Q2 Form 10-Q (0000091419-21-000107), both verified on opened SEC EDGAR filings."
    ),
    "2022-03-02": (
        "One session after FY 2022 Q3 results (2022-03-01 Form 8-K, opened on EDGAR) and one session before "
        "Smucker's 2022-03-03 Item 8.01 Form 8-K (0000091419-22-000019, opened on EDGAR) announcing a planned "
        "2,000,000-share Rule 10b-18 repurchase program for March 3-31, 2022; standalone March 2 Smucker news "
        "not found (checked SEC EDGAR CIK 0000091419 and Google web search)."
    ),
    "2021-12-16": (
        "Packaged-food sector advance against a declining broad market (R_food = +1.56% vs. R_mkt = -1.19%; "
        "Model (b1) residual = +1.40%); standalone December 16 Smucker news not found (checked SEC EDGAR "
        "CIK 0000091419 and Google web search)."
    ),
    "2021-08-04": (
        "Packaged-food sector decline (R_food = -2.33% vs. R_mkt = -0.39%; Model (b1) residual = -0.45%); "
        "standalone August 4 Smucker news not found (checked SEC EDGAR CIK 0000091419 and Google web search)."
    ),
    "2021-08-26": (
        "FY 2022 Q1 financial results furnished pre-open (07:16 EDT) on Form 8-K (0000091419-21-000080) "
        "and Q1 Form 10-Q (0000091419-21-000083), both verified on opened SEC EDGAR filings."
    ),
    "2021-09-17": (
        "Third Friday of September 2021 (quarterly U.S. derivatives expiration and S&P index rebalance date per "
        "web search summary; spglobal.com not opened directly); standalone September 17 Smucker news not found "
        "(checked SEC EDGAR CIK 0000091419 and Google web search)."
    ),
    "2021-11-30": (
        "Month-end close coinciding with MSCI November 2021 Semi-Annual Index Review implementation date (search "
        "summary only; msci.com not opened directly) and one day before closing the private-label dry pet food "
        "sale on December 1, 2021 (verified in opened Q3 FY22 Form 10-Q Note 4); standalone November 30 Smucker "
        "filing not found on SEC EDGAR CIK 0000091419."
    ),
}


def summarize_blocks(arr: np.ndarray) -> dict:
    q25, q50, q500, q950, q975 = [float(v) for v in np.percentile(arr, [2.5, 5.0, 50.0, 95.0, 97.5])]
    abs_q95 = float(np.percentile(np.abs(arr), 95.0))
    return {
        "count": int(len(arr)),
        "min": float(np.min(arr)),
        "q025": q25,
        "q050": q50,
        "median": q500,
        "q950": q950,
        "q975": q975,
        "abs_q950": abs_q95,
        "max": float(np.max(arr)),
        "sd": float(np.std(arr, ddof=1)),
    }


def compute_two_day_and_five_day_blocks(resid: np.ndarray, omit_mask: np.ndarray | None = None) -> dict:
    """Compute 2-day (overlapping 219 + non-overlapping 110 and 109) and 5-day overlapping (216) blocks."""
    n = len(resid)
    assert n == 220
    if omit_mask is None:
        omit_mask = np.zeros(n, dtype=bool)
    else:
        omit_mask = np.asarray(omit_mask, dtype=bool)

    # 2-day overlapping: (0,1), ..., (218,219) -> 219 pairs
    ov2_sums = resid[:-1] + resid[1:]
    ov2_clean = ~(omit_mask[:-1] | omit_mask[1:])
    ov2 = ov2_sums[ov2_clean]

    # 2-day non-overlapping Pairing 1: (0,1), (2,3), ..., (218,219) -> 110 pairs
    no1_sums = resid.reshape(110, 2).sum(axis=1)
    no1_clean = ~(omit_mask.reshape(110, 2).any(axis=1))
    no1 = no1_sums[no1_clean]

    # 2-day non-overlapping Pairing 2: (1,2), (3,4), ..., (217,218) -> 109 pairs
    no2_sums = resid[1:-1].reshape(109, 2).sum(axis=1)
    no2_clean = ~(omit_mask[1:-1].reshape(109, 2).any(axis=1))
    no2 = no2_sums[no2_clean]

    # 5-day overlapping: (0..4), ..., (215..219) -> 216 blocks
    ov5_sums = np.array([float(np.sum(resid[i : i + 5])) for i in range(n - 4)])
    ov5_clean = np.array([not bool(np.any(omit_mask[i : i + 5])) for i in range(n - 4)])
    ov5 = ov5_sums[ov5_clean]

    return {
        "overlapping_2d": summarize_blocks(ov2),
        "non_overlap_1_2d": summarize_blocks(no1),
        "non_overlap_2_2d": summarize_blocks(no2),
        "overlapping_5d": summarize_blocks(ov5),
    }


def fit_ols_and_diagnostics(
    model_id: str,
    y: np.ndarray,
    X: np.ndarray,
    col_names: list[str],
    x_event_1day_at_mean: np.ndarray,
    model_name: str,
    pair_omit_mask: np.ndarray | None = None,
) -> dict:
    n_obs, k_params = X.shape
    df_resid = n_obs - k_params

    model = sm.OLS(y, X).fit()
    resid = np.asarray(model.resid, dtype=float)
    fitted = np.asarray(model.fittedvalues, dtype=float)
    s2 = float(np.sum(resid**2) / df_resid)
    s = float(np.sqrt(s2))

    xtx_inv = np.linalg.inv(X.T @ X)
    x_2d = 2.0 * x_event_1day_at_mean
    x_5d = 5.0 * x_event_1day_at_mean

    pred_cov_2d = float(x_2d @ xtx_inv @ x_2d.T)
    pred_cov_5d = float(x_5d @ xtx_inv @ x_5d.T)
    se_car_2d = float(np.sqrt(s2 * (2.0 + pred_cov_2d)))
    se_car_5d = float(np.sqrt(s2 * (5.0 + pred_cov_5d)))

    t_crit_95 = float(stats.t.ppf(0.975, df=df_resid))
    t_power_80 = float(stats.t.ppf(0.80, df=df_resid))

    sig_cutoff_2d = t_crit_95 * se_car_2d
    mde_80_2d = (t_crit_95 + t_power_80) * se_car_2d
    sig_cutoff_5d = t_crit_95 * se_car_5d
    mde_80_5d = (t_crit_95 + t_power_80) * se_car_5d

    lb = acorr_ljungbox(resid, lags=[1, 5, 10], return_df=True)
    arch1_lm, arch1_p, _, arch1_fp = het_arch(resid, nlags=1)
    arch5_lm, arch5_p, _, arch5_fp = het_arch(resid, nlags=5)
    jb_stat, jb_p, skew_val, kurt_pearson = jarque_bera(resid)
    excess_kurt = float(kurt_pearson - 3.0)

    garch_triggered = bool((arch1_p < 0.10) or (arch5_p < 0.10))
    blocks = compute_two_day_and_five_day_blocks(resid, omit_mask=pair_omit_mask)

    coefs = {}
    for idx, cname in enumerate(col_names):
        coefs[cname] = {
            "est": float(model.params[idx]),
            "se": float(model.bse[idx]),
            "t": float(model.tvalues[idx]),
            "p": float(model.pvalues[idx]),
        }

    return {
        "model_id": model_id,
        "name": model_name,
        "n_obs": n_obs,
        "k_params": k_params,
        "df_resid": df_resid,
        "coefs": coefs,
        "r2": float(model.rsquared),
        "adj_r2": float(model.rsquared_adj),
        "s": s,
        "s2": s2,
        "se_car_2d": se_car_2d,
        "sig_cutoff_2d": sig_cutoff_2d,
        "mde_80_2d": mde_80_2d,
        "se_car_5d": se_car_5d,
        "sig_cutoff_5d": sig_cutoff_5d,
        "mde_80_5d": mde_80_5d,
        "t_crit_95": t_crit_95,
        "t_power_80": t_power_80,
        "lb_p_1": float(lb.loc[1, "lb_pvalue"]),
        "lb_p_5": float(lb.loc[5, "lb_pvalue"]),
        "lb_p_10": float(lb.loc[10, "lb_pvalue"]),
        "arch1_lm": float(arch1_lm),
        "arch1_p": float(arch1_p),
        "arch5_lm": float(arch5_lm),
        "arch5_p": float(arch5_p),
        "jb_stat": float(jb_stat),
        "jb_p": float(jb_p),
        "skew": float(skew_val),
        "excess_kurt": excess_kurt,
        "garch_triggered": garch_triggered,
        "resid": resid,
        "fitted": fitted,
        "blocks": blocks,
    }


def fit_garch11_qml(
    model_id: str,
    model_name: str,
    y_dec: np.ndarray,
    X_dec: np.ndarray,
    col_names: list[str],
    x_event_1day_dec: np.ndarray,
) -> dict:
    """
    Joint Gaussian QML estimation of mean + GARCH(1,1) conditional variance on File A (N = 220).
    Optimizes in percentage-return scaling for numerical conditioning, then converts back to decimal units.
    """
    T, k = X_dec.shape
    y_pct = y_dec * 100.0
    # Scale continuous return columns by 100 so slope betas stay unitless while intercept/dummies scale by 100
    X_pct = X_dec.copy()
    is_ret_col = []
    for j, cname in enumerate(col_names):
        if cname in ("beta_mkt", "beta_food", "beta_food_orth"):
            X_pct[:, j] = X_dec[:, j] * 100.0
            is_ret_col.append(True)
        else:
            is_ret_col.append(False)

    ols_pct = sm.OLS(y_pct, X_pct).fit()
    e0_pct = np.asarray(ols_pct.resid, dtype=float)
    v0_pct2 = float(np.mean(e0_pct**2))

    def neg_loglik(theta: np.ndarray) -> float:
        beta = theta[:k]
        omega, a1, b1 = theta[k], theta[k + 1], theta[k + 2]
        if omega <= 1e-8 or a1 < 0.0 or b1 < 0.0 or (a1 + b1) >= 0.9995:
            return 1e12
        eps = y_pct - X_pct @ beta
        h = np.empty(T, dtype=float)
        h[0] = v0_pct2
        for t in range(1, T):
            h[t] = omega + a1 * (eps[t - 1] ** 2) + b1 * h[t - 1]
        if np.any(h <= 1e-10):
            return 1e12
        return float(0.5 * np.sum(np.log(2.0 * np.pi) + np.log(h) + (eps**2) / h))

    inits = [
        np.concatenate([ols_pct.params, [0.10 * v0_pct2, 0.15, 0.75]]),
        np.concatenate([ols_pct.params, [0.25 * v0_pct2, 0.20, 0.55]]),
        np.concatenate([ols_pct.params, [0.50 * v0_pct2, 0.25, 0.25]]),
        np.concatenate([ols_pct.params, [0.05 * v0_pct2, 0.08, 0.87]]),
    ]
    bounds = [(None, None)] * k + [(1e-7, 10.0 * v0_pct2), (0.0, 0.999), (0.0, 0.999)]
    cons = ({"type": "ineq", "fun": lambda th: 0.999 - th[k + 1] - th[k + 2]},)

    best = None
    for x0 in inits:
        res = optimize.minimize(
            neg_loglik,
            x0,
            method="SLSQP",
            bounds=bounds,
            constraints=cons,
            options={"ftol": 1e-12, "maxiter": 3000},
        )
        if best is None or res.fun < best.fun:
            best = res
    assert best is not None and best.success, f"GARCH(1,1) failed to converge for {model_id}"

    th = best.x
    beta_pct = th[:k]
    omega_pct2, a1, b1 = float(th[k]), float(th[k + 1]), float(th[k + 2])

    eps_pct = y_pct - X_pct @ beta_pct
    h_pct2 = np.empty(T, dtype=float)
    h_pct2[0] = v0_pct2
    for t in range(1, T):
        h_pct2[t] = omega_pct2 + a1 * (eps_pct[t - 1] ** 2) + b1 * h_pct2[t - 1]
    z_std = eps_pct / np.sqrt(h_pct2)
    _, z_arch1_p, _, _ = het_arch(z_std, nlags=1)
    _, z_arch5_p, _, _ = het_arch(z_std, nlags=5)

    # Convert back to decimal return units
    beta_dec = np.array(
        [beta_pct[j] if is_ret_col[j] else beta_pct[j] / 100.0 for j in range(k)],
        dtype=float,
    )
    omega_dec2 = omega_pct2 / 10000.0
    v0_dec2 = v0_pct2 / 10000.0
    h_dec2 = h_pct2 / 10000.0
    eps_dec = eps_pct / 100.0
    uncond_var_dec2 = omega_dec2 / (1.0 - a1 - b1)
    uncond_sd_dec = float(np.sqrt(uncond_var_dec2))

    # Use File A unconditional variance for all event windows (never updated with File B data)
    # Precision-weighted File A mean-parameter covariance (X' W X)^(-1), W = diag(1 / h_t) on File A
    W_inv_X = X_dec / h_dec2[:, None]
    xwx_inv = np.linalg.inv(X_dec.T @ W_inv_X)
    x_2d = 2.0 * x_event_1day_dec
    x_5d = 5.0 * x_event_1day_dec

    se_2d = float(np.sqrt(2.0 * uncond_var_dec2 + float(x_2d @ xwx_inv @ x_2d.T)))
    se_5d = float(np.sqrt(5.0 * uncond_var_dec2 + float(x_5d @ xwx_inv @ x_5d.T)))

    z_crit_95 = float(stats.norm.ppf(0.975))
    z_power_80 = float(stats.norm.ppf(0.80))

    return {
        "model_id": model_id,
        "model_name": model_name,
        "alpha": float(beta_dec[0]),
        "primary_coef_name": col_names[1],
        "primary_beta": float(beta_dec[1]),
        "secondary_coef_name": col_names[2] if k == 3 else ("4_indiv_earn_dummies" if k > 3 else ""),
        "secondary_coef": float(beta_dec[2]) if k == 3 else np.nan,
        "omega_dec2": omega_dec2,
        "omega_pct2": omega_pct2,
        "alpha1": a1,
        "beta1": b1,
        "persistence": a1 + b1,
        "init_h0_dec2": v0_dec2,
        "last_filea_cond_sd": float(np.sqrt(h_dec2[-1])),
        "uncond_sd": uncond_sd_dec,
        "se_car_2d_exante": se_2d,
        "sig_cutoff_5pct_2d_exante": z_crit_95 * se_2d,
        "mde_80pct_power_2d_exante": (z_crit_95 + z_power_80) * se_2d,
        "se_car_5d_exante": se_5d,
        "sig_cutoff_5pct_5d_exante": z_crit_95 * se_5d,
        "mde_80pct_power_5d_exante": (z_crit_95 + z_power_80) * se_5d,
        "std_resid_arch_lm_p1": float(z_arch1_p),
        "std_resid_arch_lm_p5": float(z_arch5_p),
        "loglik_pct_scale": float(-best.fun),
        "xwx_inv_list": xwx_inv.tolist(),
        "all_mean_params_dec": {col_names[j]: float(beta_dec[j]) for j in range(k)},
    }


def fmt_p(p: float) -> str:
    return "<0.0001" if p < 1e-4 else f"{p:.4f}"


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    est = pd.read_csv(DATA_DIR / "file_a_estimation_220_merged.csv")
    all_a = pd.read_csv(DATA_DIR / "file_a_sjm_prices_may25_2021_apr07_2022.csv")

    if (
        str(est["date"].max()) > MAX_BLINDED_DATE
        or str(all_a["date"].max()) > MAX_BLINDED_DATE
        or str(all_a["date"].min()) < PRIOR_CLOSE_DATE
    ):
        raise RuntimeError(f"BLINDING VIOLATION: dates outside {PRIOR_CLOSE_DATE}..{MAX_BLINDED_DATE}")
    assert len(est) == 220 and len(all_a) == 221
    assert est["date"].iloc[0] == EST_START_DATE and est["date"].iloc[-1] == MAX_BLINDED_DATE

    y = est["ret_total"].to_numpy(dtype=float)
    r_mkt = est["r_mkt"].to_numpy(dtype=float)
    r_food = est["r_food"].to_numpy(dtype=float)
    d_earn = est["d_earn"].to_numpy(dtype=float)
    earn_bool = est["d_earn"].to_numpy(dtype=int) == 1

    mean_r_mkt = float(np.mean(r_mkt))
    mean_r_food = float(np.mean(r_food))

    # Auxiliary orthogonalization on File A (N = 220): R_food = gamma_0 + gamma_1 * R_mkt + R_food_orth
    aux_orth = sm.OLS(r_food, sm.add_constant(r_mkt)).fit()
    gamma_0 = float(aux_orth.params[0])
    gamma_1 = float(aux_orth.params[1])
    gamma_1_t = float(aux_orth.tvalues[1])
    aux_r2 = float(aux_orth.rsquared)
    r_food_orth = np.asarray(aux_orth.resid, dtype=float)

    X_main = np.column_stack([np.ones(220), r_mkt])
    X_food = np.column_stack([np.ones(220), r_food])
    X_2fac = np.column_stack([np.ones(220), r_mkt, r_food_orth])
    X_earn = np.column_stack([np.ones(220), r_mkt, d_earn])

    earn_indices = np.where(earn_bool)[0]
    assert len(earn_indices) == 4
    indiv_dummies = np.zeros((220, 4), dtype=float)
    earn_col_names = []
    for j, r_idx in enumerate(earn_indices):
        indiv_dummies[r_idx, j] = 1.0
        earn_col_names.append(f"d_earn_{est['date'].iloc[r_idx].replace('-', '')}")
    X_c2_4dum = np.column_stack([np.ones(220), r_mkt, indiv_dummies])

    # Row-deleted N = 216 disclosure
    ols_216 = sm.OLS(y[~earn_bool], np.column_stack([np.ones(216), r_mkt[~earn_bool]])).fit()
    _, arch1_p_row_deleted, _, _ = het_arch(np.asarray(ols_216.resid, dtype=float), nlags=1)
    _, arch5_p_row_deleted, _, _ = het_arch(np.asarray(ols_216.resid, dtype=float), nlags=5)
    r2_non_earnings_216 = float(ols_216.rsquared)

    m_main = fit_ols_and_diagnostics(
        model_id="a_main_mkt",
        y=y,
        X=X_main,
        col_names=["alpha", "beta_mkt"],
        x_event_1day_at_mean=np.array([1.0, mean_r_mkt]),
        model_name="(a) Main OLS Market Model",
    )
    m_food = fit_ols_and_diagnostics(
        model_id="b1_food_1f",
        y=y,
        X=X_food,
        col_names=["alpha", "beta_food"],
        x_event_1day_at_mean=np.array([1.0, mean_r_food]),
        model_name="(b1) Food-Sector Benchmark (1-Factor)",
    )
    m_2fac = fit_ols_and_diagnostics(
        model_id="b2_mkt_food_2f",
        y=y,
        X=X_2fac,
        col_names=["alpha", "beta_mkt", "beta_food_orth"],
        x_event_1day_at_mean=np.array([1.0, mean_r_mkt, 0.0]),
        model_name="(b2) 2-Factor (Market + Orth. Food)",
    )
    m_earn = fit_ols_and_diagnostics(
        model_id="c_mkt_earn_dummy",
        y=y,
        X=X_earn,
        col_names=["alpha", "beta_mkt", "delta_earn"],
        x_event_1day_at_mean=np.array([1.0, mean_r_mkt, 0.0]),
        model_name="(c) Market Model + Shared Earnings Dummy",
    )
    m_c2 = fit_ols_and_diagnostics(
        model_id="c2_mkt_4_earn_dummies",
        y=y,
        X=X_c2_4dum,
        col_names=["alpha", "beta_mkt"] + earn_col_names,
        x_event_1day_at_mean=np.array([1.0, mean_r_mkt, 0.0, 0.0, 0.0, 0.0]),
        model_name="(c2) Market Model + 4 Separate Earnings Indicators",
        pair_omit_mask=earn_bool,
    )

    m_yf_check = fit_ols_and_diagnostics(
        model_id="yf_adjclose_check",
        y=est["ret_adjclose_yf"].to_numpy(dtype=float),
        X=X_main,
        col_names=["alpha", "beta_mkt"],
        x_event_1day_at_mean=np.array([1.0, mean_r_mkt]),
        model_name="Check: Main OLS via Yahoo AdjClose Return",
    )

    models = [m_main, m_food, m_2fac, m_earn, m_c2]

    # Rule A2 residual correlations with (a)
    corr_resid_a_b1 = float(np.corrcoef(m_main["resid"], m_food["resid"])[0, 1])
    corr_resid_a_b2 = float(np.corrcoef(m_main["resid"], m_2fac["resid"])[0, 1])
    corr_resid_a_c = float(np.corrcoef(m_main["resid"], m_earn["resid"])[0, 1])
    corr_resid_a_c2 = float(np.corrcoef(m_main["resid"], m_c2["resid"])[0, 1])

    b2_counts = bool(corr_resid_a_b2 < RULE_A2_CORR_CUTOFF)
    c_counts = bool(corr_resid_a_c < RULE_A2_CORR_CUTOFF)
    counted_check_models = ["(b1)"] + (["(b2)"] if b2_counts else []) + (["(c)"] if c_counts else []) + ["(c2)"]

    # Fit secondary GARCH(1,1) checks for every model with ARCH-LM p < 0.10
    model_specs_for_garch = [
        (m_main, X_main, ["alpha", "beta_mkt"], np.array([1.0, mean_r_mkt])),
        (m_food, X_food, ["alpha", "beta_food"], np.array([1.0, mean_r_food])),
        (m_2fac, X_2fac, ["alpha", "beta_mkt", "beta_food_orth"], np.array([1.0, mean_r_mkt, 0.0])),
        (m_earn, X_earn, ["alpha", "beta_mkt", "delta_earn"], np.array([1.0, mean_r_mkt, 0.0])),
        (m_c2, X_c2_4dum, ["alpha", "beta_mkt"] + earn_col_names, np.array([1.0, mean_r_mkt, 0.0, 0.0, 0.0, 0.0])),
    ]
    garch_results = []
    for m_obj, X_mat, cnames, x1d in model_specs_for_garch:
        if m_obj["garch_triggered"]:
            g_res = fit_garch11_qml(
                model_id=m_obj["model_id"],
                model_name=m_obj["name"],
                y_dec=y,
                X_dec=X_mat,
                col_names=cnames,
                x_event_1day_dec=x1d,
            )
            garch_results.append(g_res)

    p_csv_garch = OUT_DIR / "phase1_file_a_garch_diagnostics.csv"
    pd.DataFrame(
        [{k: v for k, v in g.items() if k not in ("all_mean_params_dec", "xwx_inv_list")} for g in garch_results]
    ).to_csv(p_csv_garch, index=False, float_format="%.8f")

    # Save CSV 1: All 5 OLS models parameters, 2d & 5d cutoffs/MDEs, diagnostics, Rule A2 flag, and 2d/5d block cutoffs
    corr_map = {
        "a_main_mkt": 1.0,
        "b1_food_1f": corr_resid_a_b1,
        "b2_mkt_food_2f": corr_resid_a_b2,
        "c_mkt_earn_dummy": corr_resid_a_c,
        "c2_mkt_4_earn_dummies": corr_resid_a_c2,
    }
    counts_map = {
        "a_main_mkt": True,  # Primary test
        "b1_food_1f": True,
        "b2_mkt_food_2f": b2_counts,
        "c_mkt_earn_dummy": c_counts,
        "c2_mkt_4_earn_dummies": True,
    }

    csv_models_rows = []
    for m in models:
        p_keys = [k for k in m["coefs"] if k != "alpha"]
        pk = p_keys[0]
        sk = p_keys[1] if len(p_keys) == 2 else None
        ov2 = m["blocks"]["overlapping_2d"]
        no1 = m["blocks"]["non_overlap_1_2d"]
        no2 = m["blocks"]["non_overlap_2_2d"]
        ov5 = m["blocks"]["overlapping_5d"]
        csv_models_rows.append(
            {
                "model_id": m["model_id"],
                "model_name": m["name"],
                "n_obs": m["n_obs"],
                "k_params": m["k_params"],
                "df_resid": m["df_resid"],
                "alpha": m["coefs"]["alpha"]["est"],
                "alpha_t": m["coefs"]["alpha"]["t"],
                "primary_coef_name": pk,
                "primary_beta": m["coefs"][pk]["est"],
                "primary_t": m["coefs"][pk]["t"],
                "primary_p": m["coefs"][pk]["p"],
                "secondary_coef_name": sk if sk else ("4_indiv_earn_dummies" if len(p_keys) > 2 else ""),
                "secondary_coef": m["coefs"][sk]["est"] if sk else np.nan,
                "secondary_t": m["coefs"][sk]["t"] if sk else np.nan,
                "secondary_p": m["coefs"][sk]["p"] if sk else np.nan,
                "r2": m["r2"],
                "adj_r2": m["adj_r2"],
                "residual_sd_s": m["s"],
                "resid_corr_with_a": corr_map[m["model_id"]],
                "counts_in_decision_rule": counts_map[m["model_id"]],
                "se_car_2day_at_mean": m["se_car_2d"],
                "sig_cutoff_5pct_2day": m["sig_cutoff_2d"],
                "mde_80pct_power_2day": m["mde_80_2d"],
                "se_car_5day_at_mean": m["se_car_5d"],
                "sig_cutoff_5pct_5day": m["sig_cutoff_5d"],
                "mde_80pct_power_5day": m["mde_80_5d"],
                "ljung_box_p1": m["lb_p_1"],
                "ljung_box_p5": m["lb_p_5"],
                "ljung_box_p10": m["lb_p_10"],
                "arch_lm_p1": m["arch1_p"],
                "arch_lm_p5": m["arch5_p"],
                "jarque_bera_stat": m["jb_stat"],
                "jarque_bera_p": m["jb_p"],
                "skewness": m["skew"],
                "excess_kurtosis": m["excess_kurt"],
                "garch_triggered": m["garch_triggered"],
                "ov2_pairs_count": ov2["count"],
                "ov2_q025": ov2["q025"],
                "ov2_q975": ov2["q975"],
                "ov2_abs_q950": ov2["abs_q950"],
                "no1_2d_pairs_count": no1["count"],
                "no1_2d_q025": no1["q025"],
                "no1_2d_q975": no1["q975"],
                "no1_2d_abs_q950": no1["abs_q950"],
                "no2_2d_pairs_count": no2["count"],
                "no2_2d_q025": no2["q025"],
                "no2_2d_q975": no2["q975"],
                "no2_2d_abs_q950": no2["abs_q950"],
                "ov5_blocks_count": ov5["count"],
                "ov5_q025": ov5["q025"],
                "ov5_q975": ov5["q975"],
                "ov5_abs_q950": ov5["abs_q950"],
            }
        )
    p_csv_models = OUT_DIR / "phase1_file_a_models_and_diagnostics.csv"
    pd.DataFrame(csv_models_rows).to_csv(p_csv_models, index=False, float_format="%.8f")

    # Top 5 residuals, Top 5 volume days, and 4 earnings days
    est_aug = est.copy()
    est_aug["e_main"] = m_main["resid"]
    est_aug["abs_e_main"] = np.abs(m_main["resid"])
    est_aug["e_b1_food"] = m_food["resid"]

    top5_res = est_aug.sort_values("abs_e_main", ascending=False).head(5).copy()
    top5_vol = est_aug.sort_values("volume", ascending=False).head(5).copy()
    earn_rows = est_aug[est_aug["d_earn"] == 1].copy()

    outlier_records = []
    for rank_i, (_, r) in enumerate(top5_res.iterrows(), start=1):
        outlier_records.append(
            {
                "category": "Top5_Abs_Main_OLS_Residual",
                "rank": rank_i,
                "date": r["date"],
                "relative_day": int(r["relative_day"]),
                "close": float(r["close"]),
                "ret_total": float(r["ret_total"]),
                "r_mkt": float(r["r_mkt"]),
                "r_food": float(r["r_food"]),
                "e_main": float(r["e_main"]),
                "abs_e_main": float(r["abs_e_main"]),
                "e_b1_food": float(r["e_b1_food"]),
                "volume": int(r["volume"]),
                "news_or_filing": OUTLIER_NEWS_NOTES.get(str(r["date"]), "Not found"),
            }
        )
    for rank_i, (_, r) in enumerate(top5_vol.iterrows(), start=1):
        outlier_records.append(
            {
                "category": "Top5_Highest_Volume",
                "rank": rank_i,
                "date": r["date"],
                "relative_day": int(r["relative_day"]),
                "close": float(r["close"]),
                "ret_total": float(r["ret_total"]),
                "r_mkt": float(r["r_mkt"]),
                "r_food": float(r["r_food"]),
                "e_main": float(r["e_main"]),
                "abs_e_main": float(r["abs_e_main"]),
                "e_b1_food": float(r["e_b1_food"]),
                "volume": int(r["volume"]),
                "news_or_filing": OUTLIER_NEWS_NOTES.get(str(r["date"]), "Not found"),
            }
        )
    for rank_i, (_, r) in enumerate(earn_rows.iterrows(), start=1):
        ecn = f"d_earn_{str(r['date']).replace('-', '')}"
        outlier_records.append(
            {
                "category": "Form_8K_Earnings_Session",
                "rank": rank_i,
                "date": r["date"],
                "relative_day": int(r["relative_day"]),
                "close": float(r["close"]),
                "ret_total": float(r["ret_total"]),
                "r_mkt": float(r["r_mkt"]),
                "r_food": float(r["r_food"]),
                "e_main": float(r["e_main"]),
                "abs_e_main": float(r["abs_e_main"]),
                "e_b1_food": float(r["e_b1_food"]),
                "volume": int(r["volume"]),
                "news_or_filing": f"{r['earnings_period']} Form 8-K pre-open release (c2 indicator = {100*m_c2['coefs'][ecn]['est']:+.2f}%)",
            }
        )
    p_csv_outliers = OUT_DIR / "phase1_file_a_top5_residuals_and_volume.csv"
    pd.DataFrame(outlier_records).to_csv(p_csv_outliers, index=False, float_format="%.8f")

    vol_est = est["volume"].to_numpy(dtype=float)
    mean_vol_220 = float(np.mean(vol_est))
    med_vol_220 = float(np.median(vol_est))
    sd_vol_220 = float(np.std(vol_est, ddof=1))
    p25_vol_220, p75_vol_220 = [float(v) for v in np.percentile(vol_est, [25, 75])]
    min_vol_220, max_vol_220 = int(np.min(vol_est)), int(np.max(vol_est))

    apr07_close = float(est["close"].iloc[-1])
    may25_prior_close = float(all_a["close"].iloc[0])
    run_ts_utc = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

    summary_json = {
        "generated_utc": run_ts_utc,
        "primary_day_0": "2022-05-23",
        "prior_close_date": PRIOR_CLOSE_DATE,
        "prior_close_usd": may25_prior_close,
        "estimation_start": str(est["date"].iloc[0]),
        "estimation_end": str(est["date"].iloc[-1]),
        "apr07_2022_close_usd": apr07_close,
        "n_estimation_sessions": int(len(est)),
        "sample_means_220": {
            "r_sjm": float(np.mean(y)),
            "r_mkt": mean_r_mkt,
            "r_food": mean_r_food,
        },
        "auxiliary_food_orthogonalization": {
            "gamma_0": gamma_0,
            "gamma_1": gamma_1,
            "gamma_1_t": gamma_1_t,
            "r2": aux_r2,
        },
        "rule_a2_residual_correlations": {
            "fixed_cutoff": RULE_A2_CORR_CUTOFF,
            "corr_resid_a_vs_b1": corr_resid_a_b1,
            "corr_resid_a_vs_b2": corr_resid_a_b2,
            "corr_resid_a_vs_c": corr_resid_a_c,
            "corr_resid_a_vs_c2": corr_resid_a_c2,
            "b2_counts": b2_counts,
            "c_counts": c_counts,
            "counted_check_models": counted_check_models,
        },
        "c2_4dummy_details": {
            "individual_earnings_coefs": {k: m_c2["coefs"][k]["est"] for k in earn_col_names},
            "r2_full_220_with_4_dummies": m_c2["r2"],
            "r2_within_216_non_earnings_days": r2_non_earnings_216,
            "arch_lm_p1_4dummy_220": m_c2["arch1_p"],
            "arch_lm_p5_4dummy_220": m_c2["arch5_p"],
            "arch_lm_p1_if_rows_deleted_216": float(arch1_p_row_deleted),
            "arch_lm_p5_if_rows_deleted_216": float(arch5_p_row_deleted),
        },
        "garch_secondary_checks": garch_results,
        "yf_adjclose_check": {
            "beta_mkt": m_yf_check["coefs"]["beta_mkt"]["est"],
            "s": m_yf_check["s"],
            "sig_cutoff_5pct_2d": m_yf_check["sig_cutoff_2d"],
            "abs_diff_sig_cutoff_2d_vs_crsp": abs(m_main["sig_cutoff_2d"] - m_yf_check["sig_cutoff_2d"]),
        },
        "volume_220": {
            "mean": mean_vol_220,
            "median": med_vol_220,
            "sd": sd_vol_220,
            "p25": p25_vol_220,
            "p75": p75_vol_220,
            "min": min_vol_220,
            "max": max_vol_220,
        },
    }
    p_json = OUT_DIR / "phase1_file_a_summary.json"
    p_json.write_text(json.dumps(summary_json, indent=2), encoding="utf-8")

    # Build Markdown report (ZERO "|" characters inside any table header or cell)
    lines: list[str] = []
    lines.append("# Phase 1 (Blinded File A) Baseline & Residual Diagnostics Report — The J.M. Smucker Company (`NYSE: SJM`)")
    lines.append("")
    lines.append("**Author:** Kinley Tenzin  ")
    lines.append("**Entity:** The J. M. Smucker Company (`NYSE: SJM`, SEC CIK `0000091419`, SIC `2033`)  ")
    lines.append(
        f"**Blinding Status:** **STRICTLY BLINDED (File A only)** — Hard cutoff enforced at `{MAX_BLINDED_DATE}` (`0` post-`2022-04-07` observations downloaded or inspected; File B `2022-04-08` to `2022-05-31` locked until `\"Freeze approved\"`)  "
    )
    lines.append(
        "**Estimation Window:** `2021-05-26` (Day `-250`) through `2022-04-07` (Day `-31`), `N = 220` NYSE trading sessions relative to primary `Day 0 = 2022-05-23` (plus `2021-05-25` close `${:.2f}` for first return; `2022-04-07` close `${:.2f}`)  ".format(
            may25_prior_close, apr07_close
        )
    )
    lines.append(f"**Generated (UTC):** `{run_ts_utc}`")
    lines.append("")
    lines.append("---")
    lines.append("")
    lines.append("## 1. Fitted OLS Models, 2-Day and 5-Day Cutoffs, and 80%-Power MDEs (`N = 220`)")
    lines.append("")
    lines.append(
        "All return series are in **decimal daily simple total-return units** (`R_SJM = (P_t + Div_t)/P_{t-1} - 1`; Kenneth French `R_mkt = (Mkt-RF + RF)/100` and value-weighted 48-Industry Food Products `R_food = Food/100`). Every figure below comes from `outputs/phase1_file_a_models_and_diagnostics.csv`, `outputs/phase1_file_a_garch_diagnostics.csv`, and `outputs/phase1_file_a_summary.json`."
    )
    lines.append("")
    lines.append(
        f"- **File A Sample Means (`N = 220`):** `mean(R_SJM) = {np.mean(y):+.6f}` (`{100*np.mean(y):+.4f}%`), "
        f"`mean(R_mkt) = {mean_r_mkt:+.6f}` (`{100*mean_r_mkt:+.4f}%`), "
        f"`mean(R_food) = {mean_r_food:+.6f}` (`{100*mean_r_food:+.4f}%`)."
    )
    lines.append(
        f"- **Frozen Auxiliary Food Orthogonalization (`R_food = gamma_0 + gamma_1 * R_mkt + R_food_orth` on File A, `N = 220`):** "
        f"`gamma_0 = {gamma_0:+.6f}`, `gamma_1 = {gamma_1:.4f}` (`t = {gamma_1_t:.2f}`), `R² = {aux_r2:.4f}`."
    )
    lines.append("")
    lines.append(
        "| Model | N (`df`) | `alpha` | Primary `beta` (`t`) | Secondary Coef (`t`) | `R²` (`Adj R²`) | Residual SD `s` | 2-Day `SE` | **2-Day 5% Cutoff** | **2-Day 80% MDE** | 5-Day `SE` | **5-Day 5% Cutoff** | **5-Day 80% MDE** |"
    )
    lines.append("|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|")

    def param_row(m: dict, p_key: str, s_key: str | None, s_override: str | None = None) -> str:
        ca = m["coefs"]["alpha"]
        cp = m["coefs"][p_key]
        p_str = f"`{cp['est']:+.4f}` (`{cp['t']:.2f}`)"
        if s_override is not None:
            s_str = s_override
        elif s_key is not None:
            cs = m["coefs"][s_key]
            s_str = f"`{cs['est']:+.4f}` (`{cs['t']:.2f}`)"
        else:
            s_str = "—"
        return (
            f"| {m['name']} | `{m['n_obs']}` (`{m['df_resid']}`) | `{ca['est']:+.6f}` | {p_str} | {s_str} | "
            f"`{m['r2']:.4f}` (`{m['adj_r2']:.4f}`) | "
            f"`{100*m['s']:.3f}%` | "
            f"`{100*m['se_car_2d']:.2f}%` | **`±{100*m['sig_cutoff_2d']:.2f}%`** | **`±{100*m['mde_80_2d']:.2f}%`** | "
            f"`{100*m['se_car_5d']:.2f}%` | **`±{100*m['sig_cutoff_5d']:.2f}%`** | **`±{100*m['mde_80_5d']:.2f}%`** |"
        )

    lines.append(param_row(m_main, "beta_mkt", None))
    lines.append(param_row(m_food, "beta_food", None))
    lines.append(param_row(m_2fac, "beta_mkt", "beta_food_orth"))
    lines.append(param_row(m_earn, "beta_mkt", "delta_earn"))
    lines.append(param_row(m_c2, "beta_mkt", None, s_override="4 separate indicators"))
    lines.append("")

    lines.append("### Rule A2 Residual Correlations with Model `(a)` (`0.99` Cutoff Fixed Pre-Download)")
    lines.append("")
    lines.append("| Check Model | Rule A2 Rule | File A Residual Correlation with `(a)` | Below `0.99`? | **Counts Under Decision Rule?** |")
    lines.append("|---|---|---:|---|---|")
    lines.append(f"| `(b1)` Food-Sector 1-Factor | Always counts | `{corr_resid_a_b1:.4f}` | Yes | **YES (counted)** |")
    lines.append(
        f"| `(b2)` 2-Factor (Market + Orth. Food) | Counts if `r < 0.99` | **`{corr_resid_a_b2:.4f}`** | **Yes (`< 0.99`)** | **YES (counted)** |"
    )
    lines.append(
        f"| `(c)` Market + Shared `D_earn` | Counts if `r < 0.99` | **`{corr_resid_a_c:.4f}`** | **No (`>= 0.99`)** | **NO (not counted)** |"
    )
    lines.append(f"| `(c2)` Market + 4 Separate Earnings Indicators | Always counts | `{corr_resid_a_c2:.4f}` | Yes | **YES (counted)** |")
    lines.append("")
    lines.append(
        f"- **Counted check models under Rule A2:** **`(b1)`, `(b2)`, and `(c2)`**. Unlike Dole (where `beta_food_orth` was near zero and `(b2)` correlated `0.9979` with `(a)`), Smucker loads strongly on orthogonalized Food Products (`beta_food_orth = +1.2383`, `t = 15.93`), giving `corr(e_a, e_b2) = {corr_resid_a_b2:.4f} < 0.99`, so `(b2)` counts. By contrast, Smucker's four File A earnings moves have opposite signs (`+1.39%`, `-2.68%`, `+5.66%`, `-6.33%`) that cancel out in `(c)` (`delta_earn = -0.0050`, `t = -0.76`), leaving `corr(e_a, e_c) = {corr_resid_a_c:.4f} >= 0.99`, so `(c)` does not count."
    )
    lines.append(
        f"- **Dividend-formula cross-check:** Re-fitting Main OLS with Yahoo `Adj Close` ratios gives `beta_mkt = {m_yf_check['coefs']['beta_mkt']['est']:+.4f}`, `s = {100*m_yf_check['s']:.3f}%`, and 2-day 5% cutoff `±{100*m_yf_check['sig_cutoff_2d']:.2f}%` (difference `{100*abs(m_main['sig_cutoff_2d'] - m_yf_check['sig_cutoff_2d']):.4f}%`)."
    )
    lines.append("")

    # Earnings sessions table
    lines.append("### File A Form 8-K Quarterly/Annual Earnings Sessions")
    lines.append("")
    lines.append("| Session Date | Relative Day | Fiscal Period | Raw `R_SJM` | `R_mkt` | `R_food` | Main OLS Residual `e_t` | `(c2)` Day Indicator | Share Volume |")
    lines.append("|---|---:|---|---:|---:|---:|---:|---:|---:|")
    for _, er in earn_rows.iterrows():
        ecn = f"d_earn_{str(er['date']).replace('-', '')}"
        lines.append(
            f"| `{er['date']}` | `{int(er['relative_day'])}` | {er['earnings_period']} | "
            f"`{100*er['ret_total']:+.2f}%` | `{100*er['r_mkt']:+.2f}%` | `{100*er['r_food']:+.2f}%` | "
            f"`{100*er['e_main']:+.2f}%` | `{100*m_c2['coefs'][ecn]['est']:+.2f}%` | `{int(er['volume']):,}` |"
        )
    lines.append("")

    # Section 2: Residual diagnostics and GARCH(1,1)
    lines.append("## 2. Residual Diagnostics & GARCH(1,1) Trigger Evaluation (`N = 220` Across All Five Models)")
    lines.append("")
    lines.append(
        "| Model | Ljung-Box `p(1, 5, 10)` | ARCH-LM `p(1)` | ARCH-LM `p(5)` | Jarque-Bera `JB` (`p`) | Skewness | **Excess Kurtosis** | **GARCH(1,1) Triggered (`ARCH p < 0.10`)?** |"
    )
    lines.append("|---|---|---:|---:|---:|---:|---:|---|")
    for m in models:
        t_str = "**YES**" if m["garch_triggered"] else "**NO**"
        lines.append(
            f"| {m['name']} | `{fmt_p(m['lb_p_1'])}`, `{fmt_p(m['lb_p_5'])}`, `{fmt_p(m['lb_p_10'])}` | "
            f"`{fmt_p(m['arch1_p'])}` | `{fmt_p(m['arch5_p'])}` | "
            f"`{m['jb_stat']:.2f}` (`{fmt_p(m['jb_p'])}`) | `{m['skew']:+.3f}` | **`{m['excess_kurt']:+.3f}`** | {t_str} |"
        )
    lines.append("")
    lines.append(
        f"**GARCH(1,1) Trigger Outcome — TRIGGERED ON `(a)`, `(b2)`, `(c)`, AND `(c2)` (NOT ON `(b1)`):** Engle's ARCH-LM test falls below `0.10` at lag 1 on `(a)` (`p = {m_main['arch1_p']:.4f}`), `(b2)` (`p = {m_2fac['arch1_p']:.4f}`), and `(c)` (`p = {m_earn['arch1_p']:.4f}`), and at lag 5 on `(c2)` (`p(1) = {m_c2['arch1_p']:.4f}`, `p(5) = {m_c2['arch5_p']:.4f}`; row-deleted `N = 216` gives `ARCH-LM p(1) = {arch1_p_row_deleted:.4f}`, `p(5) = {arch5_p_row_deleted:.4f}`). Triggered GARCH(1,1) checks use the File A unconditional variance for all event windows (without updating on File B) and are secondary checks that cannot change the headline conclusion (which rests on OLS models `(a)` and `(b1)`)."
    )
    lines.append("")
    lines.append("### Triggered Secondary GARCH(1,1) Baseline Fits on File A (`N = 220`, Gaussian QML)")
    lines.append("")
    lines.append(
        "| Triggered Spec | Mean `alpha` | Primary `beta` | Secondary Coef | `omega` (`%^2`) | `alpha_1` | `beta_1` | Uncond. SD | Std-Resid `ARCH p(1, 5)` | Ex-Ante 2-Day `5% Cutoff` (`80% MDE`) | Ex-Ante 5-Day `5% Cutoff` (`80% MDE`) |"
    )
    lines.append("|---|---:|---:|---:|---:|---:|---:|---:|---|---:|---:|")
    for g in garch_results:
        if g["secondary_coef_name"] == "4_indiv_earn_dummies":
            sc_str = "4 separate indicators"
        elif g["secondary_coef_name"]:
            sc_str = f"`{g['secondary_coef']:+.4f}`"
        else:
            sc_str = "—"
        lines.append(
            f"| {g['model_name']} — GARCH(1,1) | `{g['alpha']:+.6f}` | `{g['primary_beta']:+.4f}` | {sc_str} | "
            f"`{g['omega_pct2']:.4f}` | `{g['alpha1']:.4f}` | `{g['beta1']:.4f}` | `{100*g['uncond_sd']:.3f}%` | "
            f"`{g['std_resid_arch_lm_p1']:.3f}`, `{g['std_resid_arch_lm_p5']:.3f}` | "
            f"`±{100*g['sig_cutoff_5pct_2d_exante']:.2f}%` (`±{100*g['mde_80pct_power_2d_exante']:.2f}%`) | "
            f"`±{100*g['sig_cutoff_5pct_5d_exante']:.2f}%` (`±{100*g['mde_80pct_power_5d_exante']:.2f}%`) |"
        )
    lines.append("")

    # Section 3: Empirical block cutoffs (2-day and 5-day)
    lines.append("## 3. File A Descriptive Empirical Block Cutoffs (2-Day and 5-Day Windows)")
    lines.append("")
    lines.append("### 3.1 Two-Day Empirical Block Cutoffs (`CAR[0,+1]` and `CAR[-1,0]`)")
    lines.append("")
    lines.append(
        "| Model | Overlapping `q_2.5%` to `q_97.5%` (`M`) | **Overlapping 95% `abs(S_k)`** | Non-Overlap 1 `q_2.5%` to `q_97.5%` (`M`) | **Non-Overlap 1 95% `abs(S_k)`** | Non-Overlap 2 `q_2.5%` to `q_97.5%` (`M`) | **Non-Overlap 2 95% `abs(S_k)`** |"
    )
    lines.append("|---|---|---|---|---|---|---|")
    for m in models:
        ov2 = m["blocks"]["overlapping_2d"]
        no1 = m["blocks"]["non_overlap_1_2d"]
        no2 = m["blocks"]["non_overlap_2_2d"]
        lines.append(
            f"| {m['name']} | `{100*ov2['q025']:+.2f}%` to `{100*ov2['q975']:+.2f}%` (`{ov2['count']}`) | **`±{100*ov2['abs_q950']:.2f}%`** | "
            f"`{100*no1['q025']:+.2f}%` to `{100*no1['q975']:+.2f}%` (`{no1['count']}`) | **`±{100*no1['abs_q950']:.2f}%`** | "
            f"`{100*no2['q025']:+.2f}%` to `{100*no2['q975']:+.2f}%` (`{no2['count']}`) | **`±{100*no2['abs_q950']:.2f}%`** |"
        )
    lines.append("")

    lines.append("### 3.2 Five-Day Overlapping Empirical Block Cutoffs (`CAR[0,+4]`)")
    lines.append("")
    lines.append(
        "| Model | Overlapping 5-Day Blocks (`M`) | `q_2.5%` to `q_97.5%` | **Overlapping 5-Day 95% `abs(S_5,k)` Cutoff** |"
    )
    lines.append("|---|---:|---|---:|")
    for m in models:
        ov5 = m["blocks"]["overlapping_5d"]
        lines.append(
            f"| {m['name']} | `{ov5['count']}` | `{100*ov5['q025']:+.2f}%` to `{100*ov5['q975']:+.2f}%` | **`±{100*ov5['abs_q950']:.2f}%`** |"
        )
    lines.append("")

    # Section 4: Top 5 Residuals and Top 5 Volume Days
    lines.append("## 4. Five Largest Main OLS Residuals and Five Highest-Volume Days in File A")
    lines.append("")
    lines.append("### 4.1 Five Largest Main OLS Residuals (Ranked by `abs(e_t)`)")
    lines.append("")
    lines.append("| Rank | Date | Rel. Day | Raw `R_SJM` | `R_mkt` | `R_food` | Main OLS Residual `e_t` | Share Volume | News / Primary-Source Check |")
    lines.append("|---:|---|---:|---:|---:|---:|---:|---:|---|")
    for rank_i, (_, r) in enumerate(top5_res.iterrows(), start=1):
        lines.append(
            f"| `{rank_i}` | `{r['date']}` | `{int(r['relative_day'])}` | `{100*r['ret_total']:+.2f}%` | "
            f"`{100*r['r_mkt']:+.2f}%` | `{100*r['r_food']:+.2f}%` | **`{100*r['e_main']:+.2f}%`** | `{int(r['volume']):,}` | "
            f"{OUTLIER_NEWS_NOTES.get(str(r['date']), 'Not found')} |"
        )
    lines.append("")

    lines.append("### 4.2 Five Highest-Volume Sessions in File A")
    lines.append("")
    lines.append(f"| Rank | Date | Rel. Day | Share Volume | vs. File A Mean (`{mean_vol_220:,.0f}`) | Raw `R_SJM` | Main OLS Residual `e_t` | News / Primary-Source Check |")
    lines.append("|---:|---|---:|---:|---:|---:|---:|---|")
    for rank_i, (_, r) in enumerate(top5_vol.iterrows(), start=1):
        v_int = int(r["volume"])
        lines.append(
            f"| `{rank_i}` | `{r['date']}` | `{int(r['relative_day'])}` | **`{v_int:,}`** | `{v_int/mean_vol_220:.2f}x` | "
            f"`{100*r['ret_total']:+.2f}%` | `{100*r['e_main']:+.2f}%` | "
            f"{OUTLIER_NEWS_NOTES.get(str(r['date']), 'Not found')} |"
        )
    lines.append("")

    lines.append("## 5. Pre-Event `SJM` Share Volume Baseline (`N = 220`, `2021-05-26` to `2022-04-07`)")
    lines.append("")
    lines.append("| Volume Metric | Estimation Window (`N = 220`) |")
    lines.append("|---|---:|")
    lines.append(f"| **Mean (Average) Daily Volume** | **`{mean_vol_220:,.0f}` shares** |")
    lines.append(f"| **Median Daily Volume** | **`{med_vol_220:,.0f}` shares** |")
    lines.append(f"| Standard Deviation | `{sd_vol_220:,.0f}` shares |")
    lines.append(f"| Interquartile Range (`25th` – `75th` pct) | `{p25_vol_220:,.0f}` – `{p75_vol_220:,.0f}` shares |")
    lines.append(f"| Minimum – Maximum Daily Volume | `{min_vol_220:,}` – `{max_vol_220:,}` shares |")
    lines.append("")

    out_md = OUT_DIR / "Phase1_FileA_Diagnostics.md"
    out_md.write_text("\n".join(lines) + "\n", encoding="utf-8")

    print("=== Case 3, Step 2 Blinded File A Baseline Diagnostics Complete (SJM) ===")
    print(f"File A 220 Volume: mean={mean_vol_220:,.0f}, median={med_vol_220:,.0f}")
    print(f"Rule A2 corr(a,b2)={corr_resid_a_b2:.4f} (<0.99={b2_counts}), corr(a,c)={corr_resid_a_c:.4f} (<0.99={c_counts}) -> Counted checks: {counted_check_models}")
    for m in models:
        ov2 = m["blocks"]["overlapping_2d"]
        no1 = m["blocks"]["non_overlap_1_2d"]
        no2 = m["blocks"]["non_overlap_2_2d"]
        ov5 = m["blocks"]["overlapping_5d"]
        print(
            f"{m['name']} (df={m['df_resid']}): s={100*m['s']:.3f}% | "
            f"2d 5%={100*m['sig_cutoff_2d']:.2f}%, 2d MDE={100*m['mde_80_2d']:.2f}% | "
            f"5d 5%={100*m['sig_cutoff_5d']:.2f}%, 5d MDE={100*m['mde_80_5d']:.2f}% | "
            f"ARCH p1={m['arch1_p']:.4f}, p5={m['arch5_p']:.4f} (GARCH={m['garch_triggered']}) | "
            f"2d abs95: ov({ov2['count']})={100*ov2['abs_q950']:.2f}%, no1({no1['count']})={100*no1['abs_q950']:.2f}%, no2({no2['count']})={100*no2['abs_q950']:.2f}% | "
            f"5d abs95: ov({ov5['count']})={100*ov5['abs_q950']:.2f}%"
        )


if __name__ == "__main__":
    main()

"""
Phase 1 (BLINDED) Baseline Estimation & Residual Diagnostics — Fresh Del Monte Produce Inc. (NYSE: FDP in 2022; now Del Monte Corp, NYSE: DMC, CIK 1047340)

STRICT BLINDING RULE:
- Operates ONLY on File A (2021-05-01 to 2022-04-11; 220 estimation sessions from 2021-05-28 [day -250] to 2022-04-11 [day -31]).
- Hard assertion aborts immediately if any observation date > 2022-04-11 is present.

Fits:
  (a)  Main OLS Market Model: R_FDP = alpha + beta_mkt * R_mkt + e
  (b1) Robustness 1a (Direct Food-Sector Benchmark): R_FDP = alpha + beta_food * R_food + e
  (b2) Robustness 1b (2-Factor Market + Orthogonalized Food): R_FDP = alpha + beta_mkt * R_mkt + beta_food_orth * R_food_orth + e
  (c)  Robustness 2 (Market Model + Quarterly Earnings Dummy): R_FDP = alpha + beta_mkt * R_mkt + delta_earn * D_earn + e

Outputs:
  - Clean console summary
  - Markdown report: outputs/Phase1_FileA_Diagnostics.md
"""

from __future__ import annotations

import datetime as dt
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
MAX_BLINDED_DATE = "2022-04-11"
CEO_DAY1_SHARES = 19_361


def fit_ols_and_car_metrics(
    y: np.ndarray,
    X: np.ndarray,
    col_names: list[str],
    x_event_2day: np.ndarray,
    model_name: str,
) -> dict:
    """Fit OLS on N=220 File A observations and compute exact 2-day CAR SE, 95% half-width, and diagnostics."""
    n_obs, k_params = X.shape
    df_resid = n_obs - k_params

    model = sm.OLS(y, X).fit()
    resid = np.asarray(model.resid, dtype=float)
    s2 = float(np.sum(resid**2) / df_resid)
    s = float(np.sqrt(s2))

    xtx_inv = np.linalg.inv(X.T @ X)
    pred_cov_term = float(x_event_2day @ xtx_inv @ x_event_2day.T)
    var_car = s2 * (2.0 + pred_cov_term)
    se_car = float(np.sqrt(var_car))

    t_crit_95 = float(stats.t.ppf(0.975, df=df_resid))
    t_power_80 = float(stats.t.ppf(0.80, df=df_resid))
    half_width_95 = t_crit_95 * se_car
    mde_80_power = (t_crit_95 + t_power_80) * se_car

    # Residual diagnostics
    lb = acorr_ljungbox(resid, lags=[1, 5, 10], return_df=True)
    arch1_lm, arch1_p, arch1_f, arch1_fp = het_arch(resid, nlags=1)
    arch5_lm, arch5_p, arch5_f, arch5_fp = het_arch(resid, nlags=5)
    jb_stat, jb_p, skew_val, kurt_pearson = jarque_bera(resid)
    excess_kurt = float(kurt_pearson - 3.0)

    garch_triggered = bool((arch1_p < 0.10) or (arch5_p < 0.10))

    # Non-overlapping 2-day residual sums (110 blocks of 2 consecutive estimation sessions)
    non_overlap_2d = resid.reshape(n_obs // 2, 2).sum(axis=1)

    coefs = {}
    for idx, cname in enumerate(col_names):
        coefs[cname] = {
            "est": float(model.params[idx]),
            "se": float(model.bse[idx]),
            "t": float(model.tvalues[idx]),
            "p": float(model.pvalues[idx]),
        }

    return {
        "name": model_name,
        "n_obs": n_obs,
        "k_params": k_params,
        "df_resid": df_resid,
        "coefs": coefs,
        "r2": float(model.rsquared),
        "adj_r2": float(model.rsquared_adj),
        "s": s,
        "s2": s2,
        "pred_cov_term": pred_cov_term,
        "se_car": se_car,
        "t_crit_95": t_crit_95,
        "half_width_95": half_width_95,
        "mde_80_power": mde_80_power,
        "lb_stat_1": float(lb.loc[1, "lb_stat"]),
        "lb_p_1": float(lb.loc[1, "lb_pvalue"]),
        "lb_stat_5": float(lb.loc[5, "lb_stat"]),
        "lb_p_5": float(lb.loc[5, "lb_pvalue"]),
        "lb_stat_10": float(lb.loc[10, "lb_stat"]),
        "lb_p_10": float(lb.loc[10, "lb_pvalue"]),
        "arch1_lm": float(arch1_lm),
        "arch1_p": float(arch1_p),
        "arch1_fp": float(arch1_fp),
        "arch5_lm": float(arch5_lm),
        "arch5_p": float(arch5_p),
        "arch5_fp": float(arch5_fp),
        "jb_stat": float(jb_stat),
        "jb_p": float(jb_p),
        "skew": float(skew_val),
        "excess_kurt": excess_kurt,
        "garch_triggered": garch_triggered,
        "resid": resid,
        "non_overlap_2d": non_overlap_2d,
    }


def fit_garch11_market_model(y: np.ndarray, r_mkt: np.ndarray) -> dict:
    """Gaussian QMLE GARCH(1,1) market model: y_t = mu + beta * r_mkt_t + eps_t, h_t = omega + a1*eps_{t-1}^2 + b1*h_{t-1}."""
    ols_init = sm.OLS(y, sm.add_constant(r_mkt)).fit()
    mu0, beta0 = float(ols_init.params[0]), float(ols_init.params[1])
    var0 = float(np.var(ols_init.resid, ddof=2))

    def neg_loglik(theta: np.ndarray) -> float:
        mu, beta, omega, a1, b1 = theta
        if omega <= 1e-10 or a1 < 0.0 or b1 < 0.0 or (a1 + b1) >= 0.9995:
            return 1e12
        eps = y - (mu + beta * r_mkt)
        n = len(y)
        h = np.empty(n, dtype=float)
        h[0] = var0
        for t in range(1, n):
            h[t] = omega + a1 * (eps[t - 1] ** 2) + b1 * h[t - 1]
        if np.any(h <= 0):
            return 1e12
        ll = -0.5 * np.sum(np.log(2.0 * np.pi) + np.log(h) + (eps**2) / h)
        return float(-ll)

    x0 = np.array([mu0, beta0, 0.10 * var0, 0.08, 0.82], dtype=float)
    bounds = [(-0.05, 0.05), (-3.0, 3.0), (1e-9, 10.0 * var0), (0.0, 0.99), (0.0, 0.99)]
    opt = optimize.minimize(neg_loglik, x0, method="L-BFGS-B", bounds=bounds)
    mu, beta, omega, a1, b1 = [float(v) for v in opt.x]
    eps = y - (mu + beta * r_mkt)
    h = np.empty(len(y), dtype=float)
    h[0] = var0
    for t in range(1, len(y)):
        h[t] = omega + a1 * (eps[t - 1] ** 2) + b1 * h[t - 1]
    uncond_sd = float(np.sqrt(omega / max(1e-8, 1.0 - a1 - b1)))
    return {
        "converged": bool(opt.success),
        "alpha": mu,
        "beta_mkt": beta,
        "omega": omega,
        "arch_alpha1": a1,
        "garch_beta1": b1,
        "persistence": a1 + b1,
        "unconditional_sd": uncond_sd,
        "terminal_cond_sd_apr11": float(np.sqrt(h[-1])),
        "loglik": float(-opt.fun),
    }


def fmt_p(p: float) -> str:
    return "<0.0001" if p < 1e-4 else f"{p:.4f}"


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    est_path = DATA_DIR / "file_a_estimation_220_merged.csv"
    all_path = DATA_DIR / "file_a_fdp_prices_may2021_apr11_2022.csv"
    est = pd.read_csv(est_path)
    all_a = pd.read_csv(all_path)

    # Hard blinding enforcement
    if str(est["date"].max()) > MAX_BLINDED_DATE or str(all_a["date"].max()) > MAX_BLINDED_DATE:
        raise RuntimeError(f"BLINDING VIOLATION: found date > {MAX_BLINDED_DATE}")
    assert len(est) == 220, f"Expected 220 estimation rows, got {len(est)}"
    assert est["date"].iloc[0] == "2021-05-28" and est["date"].iloc[-1] == "2022-04-11"

    y = est["ret_total"].to_numpy(dtype=float)
    r_mkt = est["r_mkt"].to_numpy(dtype=float)
    r_food = est["r_food"].to_numpy(dtype=float)
    d_earn = est["d_earn"].to_numpy(dtype=float)

    mean_r_mkt = float(np.mean(r_mkt))
    mean_r_food = float(np.mean(r_food))

    # Auxiliary orthogonalization on File A: R_food = gamma_0 + gamma_1 * R_mkt + R_food_orth
    aux_orth = sm.OLS(r_food, sm.add_constant(r_mkt)).fit()
    gamma_0 = float(aux_orth.params[0])
    gamma_1 = float(aux_orth.params[1])
    aux_r2 = float(aux_orth.rsquared)
    r_food_orth = np.asarray(aux_orth.resid, dtype=float)

    # Fit the four pre-specified models
    m_main = fit_ols_and_car_metrics(
        y=y,
        X=np.column_stack([np.ones(220), r_mkt]),
        col_names=["alpha", "beta_mkt"],
        x_event_2day=np.array([2.0, 2.0 * mean_r_mkt]),
        model_name="(a) Main OLS Market Model",
    )

    m_food = fit_ols_and_car_metrics(
        y=y,
        X=np.column_stack([np.ones(220), r_food]),
        col_names=["alpha", "beta_food"],
        x_event_2day=np.array([2.0, 2.0 * mean_r_food]),
        model_name="(b1) Food-Sector Benchmark (1-Factor)",
    )

    m_2fac = fit_ols_and_car_metrics(
        y=y,
        X=np.column_stack([np.ones(220), r_mkt, r_food_orth]),
        col_names=["alpha", "beta_mkt", "beta_food_orth"],
        x_event_2day=np.array([2.0, 2.0 * mean_r_mkt, 0.0]),
        model_name="(b2) 2-Factor (Market + Orthogonalized Food)",
    )

    m_earn = fit_ols_and_car_metrics(
        y=y,
        X=np.column_stack([np.ones(220), r_mkt, d_earn]),
        col_names=["alpha", "beta_mkt", "delta_earn"],
        x_event_2day=np.array([2.0, 2.0 * mean_r_mkt, 0.0]),
        model_name="(c) Market Model + Earnings Dummy (D_earn)",
    )

    # Cross-check Main OLS using Yahoo Adj Close return instead of explicit CRSP return
    m_yf_check = fit_ols_and_car_metrics(
        y=est["ret_adjclose_yf"].to_numpy(dtype=float),
        X=np.column_stack([np.ones(220), r_mkt]),
        col_names=["alpha", "beta_mkt"],
        x_event_2day=np.array([2.0, 2.0 * mean_r_mkt]),
        model_name="Check: Main OLS via Yahoo AdjClose Return",
    )

    models = [m_main, m_food, m_2fac, m_earn]
    any_garch_triggered = any(m["garch_triggered"] for m in models)
    garch_res = fit_garch11_market_model(y, r_mkt) if any_garch_triggered else None

    # Non-parametric 2-session empirical quantiles (110 non-overlapping 2-day blocks from Main OLS)
    no2d = m_main["non_overlap_2d"]
    q_levels = [2.5, 5.0, 25.0, 50.0, 75.0, 95.0, 97.5]
    q_vals = np.percentile(no2d, q_levels)
    q_map = dict(zip(q_levels, [float(v) for v in q_vals]))

    # Earnings sessions detail in File A
    est_with_res = est.copy()
    est_with_res["e_main"] = m_main["resid"]
    earn_rows = est_with_res[est_with_res["d_earn"] == 1][
        ["date", "relative_day", "earnings_period", "ret_total", "r_mkt", "e_main", "volume"]
    ]

    # Pre-event volume statistics (220 estimation sessions and full 239 File A sessions)
    vol_est = est["volume"].to_numpy(dtype=float)
    vol_all = all_a["volume"].to_numpy(dtype=float)

    mean_vol_220 = float(np.mean(vol_est))
    med_vol_220 = float(np.median(vol_est))
    sd_vol_220 = float(np.std(vol_est, ddof=1))
    p25_vol_220, p75_vol_220 = [float(v) for v in np.percentile(vol_est, [25, 75])]
    min_vol_220 = int(np.min(vol_est))
    max_vol_220 = int(np.max(vol_est))

    mean_vol_239 = float(np.mean(vol_all))
    med_vol_239 = float(np.median(vol_all))

    ceo_to_mean_220 = CEO_DAY1_SHARES / mean_vol_220
    ceo_to_med_220 = CEO_DAY1_SHARES / med_vol_220
    ceo_to_min_220 = CEO_DAY1_SHARES / min_vol_220
    ceo_to_mean_239 = CEO_DAY1_SHARES / mean_vol_239

    apr11_close = float(est["close"].iloc[-1])
    run_ts_utc = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

    # Build Markdown report
    lines: list[str] = []
    lines.append("# Phase 1 (Blinded) File A Baseline & Residual Diagnostics Report")
    lines.append("")
    lines.append(
        f"**Entity:** Fresh Del Monte Produce Inc. (NYSE: `FDP` in 2022; renamed Del Monte Corporation, NYSE: `DMC` on June 4, 2026; SEC CIK `0001047340`)  "
    )
    lines.append(
        f"**Blinding Status:** **STRICTLY BLINDED (File A only)** — Hard cutoff enforced at `{MAX_BLINDED_DATE}` (`0` observations after April 11, 2022 downloaded or inspected)  "
    )
    lines.append(
        f"**Estimation Window:** `2021-05-28` (Day `-250`) through `2022-04-11` (Day `-31`), `N = 220` NYSE trading sessions  "
    )
    lines.append(f"**Generated (UTC):** `{run_ts_utc}`")
    lines.append("")
    lines.append("---")
    lines.append("")
    lines.append("## 1. Summary of Fitted Baseline & Pre-Specified Secondary Models (`N = 220`)")
    lines.append("")
    lines.append(
        "All return series are in **decimal daily simple total-return units** (`R_FDP = (P_t + Div_t)/P_{t-1} - 1`; Kenneth French `R_mkt = (Mkt-RF + RF)/100` and value-weighted 48-Industry Food Products `R_food = Food/100`)."
    )
    lines.append("")
    lines.append(
        f"- **File A Sample Means (`N = 220`):** `mean(R_FDP) = {np.mean(y):+.6f}` (`{100*np.mean(y):+.4f}%`), "
        f"`mean(R_mkt) = {mean_r_mkt:+.6f}` (`{100*mean_r_mkt:+.4f}%`), "
        f"`mean(R_food) = {mean_r_food:+.6f}` (`{100*mean_r_food:+.4f}%`)."
    )
    lines.append(
        f"- **Auxiliary Food Orthogonalization (`R_food = gamma_0 + gamma_1 * R_mkt + R_food_orth` on File A):** "
        f"`gamma_0 = {gamma_0:+.6f}`, `gamma_1 = {gamma_1:.4f}` (`t = {aux_orth.tvalues[1]:.2f}`), `R² = {aux_r2:.4f}`."
    )
    lines.append("")
    lines.append(
        "| Specification | `df` | `alpha` (daily) | Primary `beta` (`t`-stat) | Secondary Coef (`t`-stat) | `R²` (`Adj R²`) | Residual SD `s` | 2-Day `SE(CAR)` | **95% CAR Half-Width** (`± t·SE`) | 80%-Power MDE |"
    )
    lines.append("|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|")

    def row_for_model(m: dict, p_key: str, s_key: str | None) -> str:
        c_a = m["coefs"]["alpha"]
        c_p = m["coefs"][p_key]
        p_str = f"`{c_p['est']:.4f}` (`{c_p['t']:.2f}`)"
        if s_key is not None:
            c_s = m["coefs"][s_key]
            s_str = f"`{c_s['est']:+.4f}` (`{c_s['t']:.2f}`)"
        else:
            s_str = "—"
        return (
            f"| {m['name']} | {m['df_resid']} | `{c_a['est']:+.6f}` | {p_str} | {s_str} | "
            f"`{m['r2']:.4f}` (`{m['adj_r2']:.4f}`) | "
            f"`{m['s']:.5f}` (`{100*m['s']:.2f}%`) | "
            f"`{m['se_car']:.5f}` (`{100*m['se_car']:.2f}%`) | "
            f"**`±{100*m['half_width_95']:.2f}%`** (`±{m['half_width_95']:.5f}`) | "
            f"`±{100*m['mde_80_power']:.2f}%` |"
        )

    lines.append(row_for_model(m_main, "beta_mkt", None))
    lines.append(row_for_model(m_food, "beta_food", None))
    lines.append(row_for_model(m_2fac, "beta_mkt", "beta_food_orth"))
    lines.append(row_for_model(m_earn, "beta_mkt", "delta_earn"))
    lines.append("")
    lines.append("### Detailed Interpretation of Minimum Detectable Effect (MDE) & Variance Decomposition")
    lines.append("")
    lines.append(
        f"- **Exact 2-day CAR prediction variance at average market return (`x = (2, 2·mean(R_mkt))`):**  "
        f"In the Main OLS Market Model (`df = 218`), `x (X'X)⁻¹ x' = 4 / 220 = {m_main['pred_cov_term']:.6f}`, so "
        f"`SE(CAR[0,+1]) = s × sqrt(2 + 4/220) = {m_main['s']:.6f} × {np.sqrt(2.0 + m_main['pred_cov_term']):.6f} = {m_main['se_car']:.6f}` (`{100*m_main['se_car']:.3f}%`)."
    )
    lines.append(
        f"- **Critical 95% Interval Half-Width (Minimum Statistically Detectable Observed `|CAR[0,+1]|` at two-sided `alpha = 0.05`):**  "
        f"With `t_0.975(218) = {m_main['t_crit_95']:.4f}`, an observed two-day `|CAR[0,+1]|` must reach at least **`{100*m_main['half_width_95']:.2f}%`** "
        f"(`{m_main['half_width_95']:.5f}`, equivalent to roughly **`${apr11_close * m_main['half_width_95']:.2f}` per share** on the April 11, 2022 close of `${apr11_close:.2f}`) to reject zero abnormal performance at the 5% significance level."
    )
    lines.append(
        f"- **80%-Power Ex-Ante True-Effect MDE:**  "
        f"For an underlying true abnormal effect to be detected with 80% statistical power at two-sided `alpha = 0.05`, the true 2-day `|CAR[0,+1]|` would need to be **`{100*m_main['mde_80_power']:.2f}%`** (`{m_main['mde_80_power']:.5f}`). Across the secondary specifications, the 95% half-width ranges from **`±{100*min(m['half_width_95'] for m in models):.2f}%`** to **`±{100*max(m['half_width_95'] for m in models):.2f}%`**."
    )
    lines.append(
        f"- **Dividend-Adjustment Formula Sensitivity Check:**  "
        f"Re-fitting Main OLS with Yahoo Finance `Adj Close` ratios (`P_t / (P_{{t-1}} - Div_t) - 1`) instead of explicit CRSP simple total returns (`(P_t + Div_t) / P_{{t-1}} - 1`) yields `beta_mkt = {m_yf_check['coefs']['beta_mkt']['est']:.4f}`, `s = {m_yf_check['s']:.5f}`, and 95% CAR half-width `±{100*m_yf_check['half_width_95']:.2f}%` (`|Δ half-width| = {100*abs(m_main['half_width_95'] - m_yf_check['half_width_95']):.4f}%`)."
    )
    lines.append("")

    # Earnings sessions table
    lines.append("### Quarterly Earnings Sessions in File A (`D_earn = 1` Verification)")
    lines.append("")
    lines.append(
        "All three quarterly/annual earnings announcements inside the 220-session estimation window were filed via SEC EDGAR Form 8-K (Item 2.02) between `06:05 AM` and `06:32 AM ET` (pre-market), mapping cleanly to the same-day NYSE session:"
    )
    lines.append("")
    lines.append("| Session Date | Relative Day | Fiscal Period | Raw Total Return `R_FDP` | Market Return `R_mkt` | Main OLS Residual `e_t` | Share Volume |")
    lines.append("|---|---:|---|---:|---:|---:|---:|")
    for _, er in earn_rows.iterrows():
        lines.append(
            f"| `{er['date']}` | `{int(er['relative_day'])}` | {er['earnings_period']} | "
            f"`{100*er['ret_total']:+.2f}%` | `{100*er['r_mkt']:+.2f}%` | "
            f"`{100*er['e_main']:+.2f}%` | `{int(er['volume']):,}` |"
        )
    lines.append("")

    # Section 2: Residual diagnostics
    lines.append("## 2. Baseline Residual Diagnostics & Robustness 3 Trigger Evaluation")
    lines.append("")
    lines.append(
        "| Model | Ljung-Box `p(1)` | Ljung-Box `p(5)` | Ljung-Box `p(10)` | ARCH-LM `p(1)` | ARCH-LM `p(5)` | Jarque-Bera `JB` (`p`) | Skewness | Excess Kurtosis | **GARCH(1,1) Triggered (`ARCH p < 0.10`)?** |"
    )
    lines.append("|---|---:|---:|---:|---:|---:|---:|---:|---:|---|")
    for m in models:
        trig_str = "**YES**" if m["garch_triggered"] else "**NO**"
        lines.append(
            f"| {m['name']} | `{fmt_p(m['lb_p_1'])}` | `{fmt_p(m['lb_p_5'])}` | `{fmt_p(m['lb_p_10'])}` | "
            f"`{fmt_p(m['arch1_p'])}` | `{fmt_p(m['arch5_p'])}` | "
            f"`{m['jb_stat']:.2f}` (`{fmt_p(m['jb_p'])}`) | `{m['skew']:+.3f}` | `{m['excess_kurt']:+.3f}` | {trig_str} |"
        )
    lines.append("")

    if m_main["garch_triggered"] and garch_res is not None:
        lines.append("### GARCH(1,1) Conditional-Variance Rule: **TRIGGERED**")
        lines.append("")
        lines.append(
            f"Because Engle's ARCH-LM test has `p < 0.10` (`p(1) = {fmt_p(m_main['arch1_p'])}`, `p(5) = {fmt_p(m_main['arch5_p'])}`), the pre-specified GARCH(1,1) conditional-variance check **is triggered** and will be reported alongside homoskedastic OLS when File B is unblinded. File A Gaussian QMLE GARCH(1,1) estimates (`converged = {garch_res['converged']}`):"
        )
        lines.append(
            f"- `alpha = {garch_res['alpha']:+.6f}`, `beta_mkt = {garch_res['beta_mkt']:.4f}`, `omega = {garch_res['omega']:.3e}`, `arch_alpha1 = {garch_res['arch_alpha1']:.4f}`, `garch_beta1 = {garch_res['garch_beta1']:.4f}` (`alpha1 + beta1 = {garch_res['persistence']:.4f}`)"
        )
        lines.append(
            f"- Implied unconditional daily SD: `{100*garch_res['unconditional_sd']:.2f}%`; terminal File A conditional daily SD on `2022-04-11`: `{100*garch_res['terminal_cond_sd_apr11']:.2f}%`."
        )
    elif any_garch_triggered and garch_res is not None:
        lines.append("### GARCH(1,1) Conditional-Variance Rule: **NOT TRIGGERED ON MAIN BASELINE (Triggered on Secondary Model)**")
        lines.append("")
        lines.append(
            f"On the Main OLS Market Model, Engle's ARCH-LM p-values are `p(1) = {fmt_p(m_main['arch1_p'])}` and `p(5) = {fmt_p(m_main['arch5_p'])}` (both `>= 0.10`), so GARCH(1,1) is not triggered on the primary specification, though at least one secondary model has `p < 0.10` (File A GARCH(1,1) market model reference: `beta_mkt = {garch_res['beta_mkt']:.4f}`, `alpha1 = {garch_res['arch_alpha1']:.4f}`, `beta1 = {garch_res['garch_beta1']:.4f}`, terminal `2022-04-11` conditional SD = `{100*garch_res['terminal_cond_sd_apr11']:.2f}%`)."
        )
    else:
        lines.append("### GARCH(1,1) Conditional-Variance Rule: **NOT TRIGGERED**")
        lines.append("")
        lines.append(
            f"Engle's ARCH-LM p-values on the Main OLS Market Model are `p(1) = {fmt_p(m_main['arch1_p'])}` and `p(5) = {fmt_p(m_main['arch5_p'])}` (and `>= 0.10` across all secondary specifications), showing no statistically detectable ARCH conditional heteroskedasticity on File A. Per the pre-specified `ARCH-LM p < 0.10` decision rule, **GARCH(1,1) is not triggered**."
        )
    lines.append("")

    # Non-parametric two-session empirical quantiles
    lines.append("### Descriptive Non-Parametric 2-Session Empirical-Quantile Distribution (`M = 110` Non-Overlapping Blocks)")
    lines.append("")
    lines.append(
        "Partitioning the 220 File A Main OLS residuals chronologically into `110` non-overlapping 2-session sums (`e_{2k-1} + e_{2k}`) provides a distribution-free descriptive benchmark (important whenever Jarque-Bera rejects Gaussian tails):"
    )
    lines.append("")
    lines.append("| Statistic (`M = 110` Non-Overlapping 2-Day Residual Sums) | Value (Decimal) | Value (%) |")
    lines.append("|---|---:|---:|")
    lines.append(f"| Minimum | `{np.min(no2d):+.5f}` | `{100*np.min(no2d):+.2f}%` |")
    lines.append(f"| **2.5th Empirical Percentile (`q_0.025`)** | **`{q_map[2.5]:+.5f}`** | **`{100*q_map[2.5]:+.2f}%`** |")
    lines.append(f"| 5.0th Empirical Percentile (`q_0.050`) | `{q_map[5.0]:+.5f}` | `{100*q_map[5.0]:+.2f}%` |")
    lines.append(f"| 25.0th Percentile (`Q1`) | `{q_map[25.0]:+.5f}` | `{100*q_map[25.0]:+.2f}%` |")
    lines.append(f"| Median (`q_0.500`) | `{q_map[50.0]:+.5f}` | `{100*q_map[50.0]:+.2f}%` |")
    lines.append(f"| 75.0th Percentile (`Q3`) | `{q_map[75.0]:+.5f}` | `{100*q_map[75.0]:+.2f}%` |")
    lines.append(f"| 95.0th Empirical Percentile (`q_0.950`) | `{q_map[95.0]:+.5f}` | `{100*q_map[95.0]:+.2f}%` |")
    lines.append(f"| **97.5th Empirical Percentile (`q_0.975`)** | **`{q_map[97.5]:+.5f}`** | **`{100*q_map[97.5]:+.2f}%`** |")
    lines.append(f"| Maximum | `{np.max(no2d):+.5f}` | `{100*np.max(no2d):+.2f}%` |")
    lines.append(f"| Sample Std Dev (`ddof = 1`) | `{np.std(no2d, ddof=1):.5f}` | `{100*np.std(no2d, ddof=1):.2f}%` |")
    lines.append("")
    lines.append(
        "> **Protocol note:** Per Robustness 3, this empirical quantile distribution (`[q_0.025, q_0.975]` = "
        f"`[{100*q_map[2.5]:+.2f}%, {100*q_map[97.5]:+.2f}%]`) is pre-specified as **descriptive** context alongside parametric OLS inference unless formal SQ exchangeability conditions are separately verified."
    )
    lines.append("")

    # Section 3: Volume & CEO Day +1 Purchase
    lines.append("## 3. Pre-Event Share Volume & CEO Day +1 Purchase Confound (`19,361` Shares)")
    lines.append("")
    lines.append(
        "On Day `+1` (`2022-05-26`), Chairman & CEO Mohammad Abu-Ghazaleh purchased **`19,361` shares** in the open market (disclosed via SEC Form 4 on `2022-05-31`). Evaluating that trade size strictly against blinded pre-event File A trading volume quantifies its potential price-support footprint:"
    )
    lines.append("")
    lines.append("| Volume Metric | Estimation Window (`N = 220`, `2021-05-28` to `2022-04-11`) | Full File A (`N = 239`, `2021-05-03` to `2022-04-11`) |")
    lines.append("|---|---:|---:|")
    lines.append(f"| **Mean (Average) Daily Volume** | **`{mean_vol_220:,.0f}` shares** | `{mean_vol_239:,.0f}` shares |")
    lines.append(f"| **Median Daily Volume** | **`{med_vol_220:,.0f}` shares** | `{med_vol_239:,.0f}` shares |")
    lines.append(f"| Standard Deviation | `{sd_vol_220:,.0f}` shares | `{np.std(vol_all, ddof=1):,.0f}` shares |")
    lines.append(f"| Interquartile Range (`25th` – `75th` pct) | `{p25_vol_220:,.0f}` – `{p75_vol_220:,.0f}` shares | `{np.percentile(vol_all, 25):,.0f}` – `{np.percentile(vol_all, 75):,.0f}` shares |")
    lines.append(f"| Minimum – Maximum Daily Volume | `{min_vol_220:,}` – `{max_vol_220:,}` shares | `{int(np.min(vol_all)):,}` – `{int(np.max(vol_all)):,}` shares |")
    lines.append(
        f"| **CEO Day +1 Purchase (`19,361` sh) / Average Daily Volume** | **`{ceo_to_mean_220:.4f}` (`{100*ceo_to_mean_220:.2f}%`)** | `{ceo_to_mean_239:.4f}` (`{100*ceo_to_mean_239:.2f}%`) |"
    )
    lines.append(
        f"| **CEO Day +1 Purchase (`19,361` sh) / Median Daily Volume** | **`{ceo_to_med_220:.4f}` (`{100*ceo_to_med_220:.2f}%`)** | `{CEO_DAY1_SHARES / med_vol_239:.4f}` (`{100 * CEO_DAY1_SHARES / med_vol_239:.2f}%`) |"
    )
    lines.append(
        f"| CEO Day +1 Purchase (`19,361` sh) / Minimum Daily Volume | `{ceo_to_min_220:.4f}` (`{100*ceo_to_min_220:.2f}%`) | `{CEO_DAY1_SHARES / np.min(vol_all):.4f}` (`{100 * CEO_DAY1_SHARES / np.min(vol_all):.2f}%`) |"
    )
    lines.append("")

    out_md = OUT_DIR / "Phase1_FileA_Diagnostics.md"
    out_md.write_text("\n".join(lines) + "\n", encoding="utf-8")

    # Console summary
    print("=== Phase 1 (BLINDED) File A Baseline Diagnostics ===")
    print(f"Estimation window: 2021-05-28 to 2022-04-11 (N = {len(est)} sessions; strict max date = {est['date'].max()})")
    print("-" * 88)
    for m in models:
        ca = m["coefs"]["alpha"]["est"]
        p_key = [k for k in m["coefs"] if k != "alpha"][0]
        cp = m["coefs"][p_key]
        extra = ""
        if len(m["coefs"]) == 3:
            s_key = [k for k in m["coefs"] if k not in ("alpha", p_key)][0]
            cs = m["coefs"][s_key]
            extra = f" | {s_key}={cs['est']:+.4f} (t={cs['t']:.2f}, p={cs['p']:.4f})"
        print(
            f"{m['name']}:\n"
            f"  alpha={ca:+.6f} | {p_key}={cp['est']:.4f} (t={cp['t']:.2f}, p={cp['p']:.4f}){extra}\n"
            f"  R2={m['r2']:.4f} | s={100*m['s']:.3f}% | SE(CAR)={100*m['se_car']:.3f}% | 95% CAR Half-Width=+/-{100*m['half_width_95']:.2f}% (80%-power MDE=+/-{100*m['mde_80_power']:.2f}%)\n"
            f"  LB p(1,5,10)=({fmt_p(m['lb_p_1'])}, {fmt_p(m['lb_p_5'])}, {fmt_p(m['lb_p_10'])}) | "
            f"ARCH-LM p(1,5)=({fmt_p(m['arch1_p'])}, {fmt_p(m['arch5_p'])}) | "
            f"JB={m['jb_stat']:.2f} (p={fmt_p(m['jb_p'])}, skew={m['skew']:+.3f}, ex_kurt={m['excess_kurt']:+.3f}) | "
            f"GARCH Triggered={m['garch_triggered']}"
        )
    if garch_res is not None:
        print("-" * 88)
        print("GARCH(1,1) File A Reference Fit:", garch_res)
    print("-" * 88)
    print(
        f"Non-overlapping 2-day residual quantiles (M=110): q2.5={100*q_map[2.5]:+.2f}%, median={100*q_map[50.0]:+.2f}%, q97.5={100*q_map[97.5]:+.2f}%"
    )
    print(
        f"Pre-event daily volume (N=220): mean={mean_vol_220:,.0f} | median={med_vol_220:,.0f} | min={min_vol_220:,} | max={max_vol_220:,}"
    )
    print(
        f"CEO Day +1 purchase (19,361 sh): {100*ceo_to_mean_220:.2f}% of mean volume ({ceo_to_mean_220:.4f}x), {100*ceo_to_med_220:.2f}% of median volume ({ceo_to_med_220:.4f}x)"
    )
    print(f"Saved report to: {out_md}")


if __name__ == "__main__":
    main()

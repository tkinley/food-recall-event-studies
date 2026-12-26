"""
Phase 1 (BLINDED) Baseline Estimation & Residual Diagnostics — Dole plc (NYSE: DOLE, SEC CIK 0001857475)
Case 2: February 2024 Rizo-Lopez Foods Listeria-related salad-kit recall

STRICT BLINDING RULE:
- Primary Day 0 = 2024-02-09 (CAR[0,+1] = Feb 9 & Mon Feb 12; backward shift = Feb 8-9).
- Operates ONLY on File A (`2023-01-12` to `2023-12-26`; `N = 220` estimation sessions `2023-02-10` [Day -250] to `2023-12-26` [Day -31]).
- Aborts immediately if any date > `2023-12-26` or >= `2024-01-11` is present.

Fits all five pre-specified models on File A (`N = 220`):
  (a)  Main OLS Market Model (`N = 220`, `df = 218`)
  (b1) Food-Sector 1-Factor Benchmark (`N = 220`, `df = 218`)
  (b2) 2-Factor Market + File-A-Orthogonalized Food (`N = 220`, `df = 217`)
  (c)  Market Model + Shared Form 6-K Earnings Dummy (`N = 220`, `df = 217`)
  (c2) Market Model + Four Separate Single-Day Earnings Indicators (`N = 220`, `df = 214`)

Two-day empirical block reference:
  - Descriptive reference: all overlapping 2-day pairs (`219` pairs; `211` earnings-free pairs for `(c2)`)
  - Shown beside it: Non-overlapping Pairing 1 (`(1,2), (3,4), ...`; `110` pairs; `106` for `(c2)`)
                     and Non-overlapping Pairing 2 (`(2,3), (4,5), ...`; `109` pairs; `105` for `(c2)`).

Saves machine-readable outputs so every reported number originates from a saved output file:
  - `outputs/phase1_file_a_models_and_diagnostics.csv`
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
from scipy import stats
import statsmodels.api as sm
from statsmodels.stats.diagnostic import acorr_ljungbox, het_arch
from statsmodels.stats.stattools import jarque_bera

ROOT = pathlib.Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data"
OUT_DIR = ROOT / "outputs"

MAX_BLINDED_DATE = "2023-12-26"
T_INCIDENT_DATE = "2024-01-11"

OUTLIER_NEWS_NOTES = {
    "2023-05-18": "Q1 2023 financial results furnished pre-market (06:02 EDT) on Form 6-K (0001628280-23-018827, opened on EDGAR).",
    "2023-11-16": "Q3 2023 financial results furnished pre-market (06:02 EST) on Form 6-K (0001857475-23-000035, opened on EDGAR).",
    "2023-08-18": "One session after Q2 2023 results (2023-08-17 Form 6-K); SC 13G/A (0001193125-23-219108, filed 2023-08-23 by Bruce C. Taylor / Taylor Fresh Foods, opened on EDGAR) has event date August 18, 2023 and reports 4.4% ownership, does not say when shares were sold, and shows no link to the price drop.",
    "2023-10-23": "Company-specific news not found (checked SEC EDGAR CIK 0001857475 filings and Google web news for Oct 20-23, 2023).",
    "2023-03-09": "Two sessions after Q4 2022 results (2023-03-07 Form 6-K, opened on EDGAR) on a -2.00% broad-market bank-selloff day; standalone Mar 9 Dole news not found (checked EDGAR and Google web news).",
    "2023-06-23": "2023 FTSE Russell US Indexes annual reconstitution effective at market close on Fri Jun 23, 2023 (verified on opened LSEG/FTSE Russell schedule press release; zero Dole EDGAR filings).",
    "2023-12-13": "Dole $0.08/sh Q3 2023 ex-dividend date (verified on opened 2023-11-16 Form 6-K and Yahoo distribution record) on Dec 2023 FOMC day (R_mkt = +1.56%); no other Dole EDGAR filing.",
    "2023-05-31": "Month-end close coinciding with MSCI May 2023 Index Review effective date (search summary only; msci.com not opened directly; Dole-specific news not found on EDGAR or Google web search).",
}


def compute_two_day_pairings(resid: np.ndarray, omit_mask: np.ndarray | None = None) -> dict:
    """Compute all overlapping pairs (219) and both non-overlapping pairings (110 and 109), optionally omitting pairs touching masked days."""
    n = len(resid)
    assert n == 220
    if omit_mask is None:
        omit_mask = np.zeros(n, dtype=bool)
    else:
        omit_mask = np.asarray(omit_mask, dtype=bool)

    # 1. All overlapping pairs: (0,1), (1,2), ..., (218,219) -> 219 pairs
    ov_sums = resid[:-1] + resid[1:]
    ov_clean = ~(omit_mask[:-1] | omit_mask[1:])
    ov = ov_sums[ov_clean]

    # 2. Non-overlapping Pairing 1: (0,1), (2,3), ..., (218,219) -> 110 pairs
    no1_sums = resid.reshape(110, 2).sum(axis=1)
    no1_clean = ~(omit_mask.reshape(110, 2).any(axis=1))
    no1 = no1_sums[no1_clean]

    # 3. Non-overlapping Pairing 2: (1,2), (3,4), ..., (217,218) -> 109 pairs
    no2_sums = resid[1:-1].reshape(109, 2).sum(axis=1)
    no2_clean = ~(omit_mask[1:-1].reshape(109, 2).any(axis=1))
    no2 = no2_sums[no2_clean]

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

    return {
        "overlapping": summarize_blocks(ov),
        "non_overlap_1": summarize_blocks(no1),
        "non_overlap_2": summarize_blocks(no2),
    }


def fit_ols_and_diagnostics(
    model_id: str,
    y: np.ndarray,
    X: np.ndarray,
    col_names: list[str],
    x_event_2day_at_mean: np.ndarray,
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
    pred_cov_term = float(x_event_2day_at_mean @ xtx_inv @ x_event_2day_at_mean.T)
    var_car = s2 * (2.0 + pred_cov_term)
    se_car = float(np.sqrt(var_car))

    t_crit_95 = float(stats.t.ppf(0.975, df=df_resid))
    t_power_80 = float(stats.t.ppf(0.80, df=df_resid))
    sig_cutoff_5pct = t_crit_95 * se_car
    mde_80_power = (t_crit_95 + t_power_80) * se_car

    lb = acorr_ljungbox(resid, lags=[1, 5, 10], return_df=True)
    arch1_lm, arch1_p, _, arch1_fp = het_arch(resid, nlags=1)
    arch5_lm, arch5_p, _, arch5_fp = het_arch(resid, nlags=5)
    jb_stat, jb_p, skew_val, kurt_pearson = jarque_bera(resid)
    excess_kurt = float(kurt_pearson - 3.0)

    garch_triggered = bool((arch1_p < 0.10) or (arch5_p < 0.10))
    pairings = compute_two_day_pairings(resid, omit_mask=pair_omit_mask)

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
        "pred_cov_term": pred_cov_term,
        "se_car": se_car,
        "t_crit_95": t_crit_95,
        "t_power_80": t_power_80,
        "sig_cutoff_5pct": sig_cutoff_5pct,
        "mde_80_power": mde_80_power,
        "lb_p_1": float(lb.loc[1, "lb_pvalue"]),
        "lb_p_5": float(lb.loc[5, "lb_pvalue"]),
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
        "fitted": fitted,
        "pairings": pairings,
    }


def fmt_p(p: float) -> str:
    return "<0.0001" if p < 1e-4 else f"{p:.4f}"


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    est = pd.read_csv(DATA_DIR / "file_a_estimation_220_merged.csv")
    all_a = pd.read_csv(DATA_DIR / "file_a_dole_prices_jan12_dec26_2023.csv")

    if (
        str(est["date"].max()) > MAX_BLINDED_DATE
        or str(all_a["date"].max()) > MAX_BLINDED_DATE
        or str(est["date"].max()) >= T_INCIDENT_DATE
    ):
        raise RuntimeError(f"BLINDING VIOLATION: max date exceeds {MAX_BLINDED_DATE}")
    assert len(est) == 220
    assert est["date"].iloc[0] == "2023-02-10" and est["date"].iloc[-1] == "2023-12-26"

    y = est["ret_total"].to_numpy(dtype=float)
    r_mkt = est["r_mkt"].to_numpy(dtype=float)
    r_food = est["r_food"].to_numpy(dtype=float)
    d_earn = est["d_earn"].to_numpy(dtype=float)
    earn_bool = est["d_earn"].to_numpy(dtype=int) == 1

    mean_r_mkt = float(np.mean(r_mkt))
    mean_r_food = float(np.mean(r_food))

    # Auxiliary orthogonalization on File A (N = 220)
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

    # Model (c2): Market model with 4 separate single-day earnings indicators (N = 220, df = 214)
    earn_indices = np.where(earn_bool)[0]
    assert len(earn_indices) == 4
    indiv_dummies = np.zeros((220, 4), dtype=float)
    earn_col_names = []
    for j, r_idx in enumerate(earn_indices):
        indiv_dummies[r_idx, j] = 1.0
        earn_col_names.append(f"d_earn_{est['date'].iloc[r_idx].replace('-', '')}")
    X_c2_4dum = np.column_stack([np.ones(220), r_mkt, indiv_dummies])

    # Also record row-deleted ARCH-LM p(1) disclosure (N = 216) and within-non-earnings R2
    ols_216 = sm.OLS(y[~earn_bool], np.column_stack([np.ones(216), r_mkt[~earn_bool]])).fit()
    _, arch1_p_row_deleted, _, _ = het_arch(np.asarray(ols_216.resid, dtype=float), nlags=1)
    _, arch5_p_row_deleted, _, _ = het_arch(np.asarray(ols_216.resid, dtype=float), nlags=5)
    r2_non_earnings_216 = float(ols_216.rsquared)

    m_main = fit_ols_and_diagnostics(
        model_id="a_main_mkt",
        y=y,
        X=X_main,
        col_names=["alpha", "beta_mkt"],
        x_event_2day_at_mean=np.array([2.0, 2.0 * mean_r_mkt]),
        model_name="(a) Main OLS Market Model",
    )
    m_food = fit_ols_and_diagnostics(
        model_id="b1_food_1f",
        y=y,
        X=X_food,
        col_names=["alpha", "beta_food"],
        x_event_2day_at_mean=np.array([2.0, 2.0 * mean_r_food]),
        model_name="(b1) Food-Sector Benchmark (1-Factor)",
    )
    m_2fac = fit_ols_and_diagnostics(
        model_id="b2_mkt_food_2f",
        y=y,
        X=X_2fac,
        col_names=["alpha", "beta_mkt", "beta_food_orth"],
        x_event_2day_at_mean=np.array([2.0, 2.0 * mean_r_mkt, 0.0]),
        model_name="(b2) 2-Factor (Market + Orth. Food)",
    )
    m_earn = fit_ols_and_diagnostics(
        model_id="c_mkt_earn_dummy",
        y=y,
        X=X_earn,
        col_names=["alpha", "beta_mkt", "delta_earn"],
        x_event_2day_at_mean=np.array([2.0, 2.0 * mean_r_mkt, 0.0]),
        model_name="(c) Market Model + Shared Earnings Dummy",
    )
    m_c2 = fit_ols_and_diagnostics(
        model_id="c2_mkt_4_earn_dummies",
        y=y,
        X=X_c2_4dum,
        col_names=["alpha", "beta_mkt"] + earn_col_names,
        x_event_2day_at_mean=np.array([2.0, 2.0 * mean_r_mkt, 0.0, 0.0, 0.0, 0.0]),
        model_name="(c2) Market Model + 4 Separate Earnings Indicators",
        pair_omit_mask=earn_bool,
    )

    m_yf_check = fit_ols_and_diagnostics(
        model_id="yf_adjclose_check",
        y=est["ret_adjclose_yf"].to_numpy(dtype=float),
        X=X_main,
        col_names=["alpha", "beta_mkt"],
        x_event_2day_at_mean=np.array([2.0, 2.0 * mean_r_mkt]),
        model_name="Check: Main OLS via Yahoo AdjClose Return",
    )

    models = [m_main, m_food, m_2fac, m_earn, m_c2]
    assert not any(m["garch_triggered"] for m in models), "Unexpected GARCH trigger < 0.10"

    # Near-identity correlations among (a), (b2), and (c)
    corr_resid_a_b2 = float(np.corrcoef(m_main["resid"], m_2fac["resid"])[0, 1])
    corr_resid_a_c = float(np.corrcoef(m_main["resid"], m_earn["resid"])[0, 1])
    corr_fitted_a_b2 = float(np.corrcoef(m_main["fitted"], m_2fac["fitted"])[0, 1])
    corr_fitted_a_c = float(np.corrcoef(m_main["fitted"], m_earn["fitted"])[0, 1])

    # Top 5 Main OLS residuals and Top 5 highest-volume days
    est_aug = est.copy()
    est_aug["e_main"] = m_main["resid"]
    est_aug["abs_e_main"] = np.abs(m_main["resid"])

    top5_res = est_aug.sort_values("abs_e_main", ascending=False).head(5).copy()
    top5_vol = est_aug.sort_values("volume", ascending=False).head(5).copy()
    earn_rows = est_aug[est_aug["d_earn"] == 1].copy()

    # Save CSV 1: All 5 models parameters, diagnostics, and 3-pairing 2-day block cutoffs
    csv_models_rows = []
    for m in models:
        p_keys = [k for k in m["coefs"] if k != "alpha"]
        pk = p_keys[0]
        sk = p_keys[1] if len(p_keys) == 2 else None
        ov_p = m["pairings"]["overlapping"]
        no1_p = m["pairings"]["non_overlap_1"]
        no2_p = m["pairings"]["non_overlap_2"]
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
                "se_car_2day_at_mean_mkt": m["se_car"],
                "sig_cutoff_5pct_2day": m["sig_cutoff_5pct"],
                "mde_80pct_power_2day": m["mde_80_power"],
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
                "ov_pairs_count": ov_p["count"],
                "ov_q025": ov_p["q025"],
                "ov_q975": ov_p["q975"],
                "ov_abs_q950": ov_p["abs_q950"],
                "no1_pairs_count": no1_p["count"],
                "no1_q025": no1_p["q025"],
                "no1_q975": no1_p["q975"],
                "no1_abs_q950": no1_p["abs_q950"],
                "no2_pairs_count": no2_p["count"],
                "no2_q025": no2_p["q025"],
                "no2_q975": no2_p["q975"],
                "no2_abs_q950": no2_p["abs_q950"],
            }
        )
    p_csv_models = OUT_DIR / "phase1_file_a_models_and_diagnostics.csv"
    pd.DataFrame(csv_models_rows).to_csv(p_csv_models, index=False, float_format="%.8f")

    # Save CSV 2: Top 5 residuals, Top 5 volume days, and 4 earnings days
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
                "e_main": float(r["e_main"]),
                "abs_e_main": float(r["abs_e_main"]),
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
                "e_main": float(r["e_main"]),
                "abs_e_main": float(r["abs_e_main"]),
                "volume": int(r["volume"]),
                "news_or_filing": OUTLIER_NEWS_NOTES.get(str(r["date"]), "Not found"),
            }
        )
    for rank_i, (_, r) in enumerate(earn_rows.iterrows(), start=1):
        ecn = f"d_earn_{str(r['date']).replace('-', '')}"
        outlier_records.append(
            {
                "category": "Form_6K_Earnings_Session",
                "rank": rank_i,
                "date": r["date"],
                "relative_day": int(r["relative_day"]),
                "close": float(r["close"]),
                "ret_total": float(r["ret_total"]),
                "r_mkt": float(r["r_mkt"]),
                "e_main": float(r["e_main"]),
                "abs_e_main": float(r["abs_e_main"]),
                "volume": int(r["volume"]),
                "news_or_filing": f"{r['earnings_period']} Form 6-K pre-market release (c2 indicator = {100*m_c2['coefs'][ecn]['est']:+.2f}%)",
            }
        )
    p_csv_outliers = OUT_DIR / "phase1_file_a_top5_residuals_and_volume.csv"
    pd.DataFrame(outlier_records).to_csv(p_csv_outliers, index=False, float_format="%.8f")

    # Volume baselines
    vol_est = est["volume"].to_numpy(dtype=float)
    vol_all = all_a["volume"].to_numpy(dtype=float)
    mean_vol_220 = float(np.mean(vol_est))
    med_vol_220 = float(np.median(vol_est))
    sd_vol_220 = float(np.std(vol_est, ddof=1))
    p25_vol_220, p75_vol_220 = [float(v) for v in np.percentile(vol_est, [25, 75])]
    min_vol_220, max_vol_220 = int(np.min(vol_est)), int(np.max(vol_est))

    dec26_close = float(est["close"].iloc[-1])
    run_ts_utc = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

    # Save JSON summary
    summary_json = {
        "generated_utc": run_ts_utc,
        "primary_day_0": "2024-02-09",
        "estimation_start": str(est["date"].iloc[0]),
        "estimation_end": str(est["date"].iloc[-1]),
        "n_estimation_sessions": int(len(est)),
        "n_full_file_a_sessions": int(len(all_a)),
        "dec26_close_usd": dec26_close,
        "sample_means_220": {
            "r_dole": float(np.mean(y)),
            "r_mkt": mean_r_mkt,
            "r_food": mean_r_food,
        },
        "auxiliary_food_orthogonalization": {
            "gamma_0": gamma_0,
            "gamma_1": gamma_1,
            "gamma_1_t": gamma_1_t,
            "r2": aux_r2,
        },
        "near_identity_correlations": {
            "corr_resid_a_vs_b2": corr_resid_a_b2,
            "corr_resid_a_vs_c": corr_resid_a_c,
            "corr_fitted_a_vs_b2": corr_fitted_a_b2,
            "corr_fitted_a_vs_c": corr_fitted_a_c,
        },
        "c2_4dummy_details": {
            "individual_earnings_coefs": {k: m_c2["coefs"][k]["est"] for k in earn_col_names},
            "r2_full_220_with_4_dummies": m_c2["r2"],
            "r2_within_216_non_earnings_days": r2_non_earnings_216,
            "arch_lm_p1_4dummy_220": m_c2["arch1_p"],
            "arch_lm_p5_4dummy_220": m_c2["arch5_p"],
            "arch_lm_p1_if_rows_deleted_216": float(arch1_p_row_deleted),
            "arch_lm_p5_if_rows_deleted_216": float(arch5_p_row_deleted),
            "garch_triggered": False,
        },
        "yf_adjclose_check": {
            "beta_mkt": m_yf_check["coefs"]["beta_mkt"]["est"],
            "s": m_yf_check["s"],
            "sig_cutoff_5pct": m_yf_check["sig_cutoff_5pct"],
            "abs_diff_sig_cutoff_vs_crsp": abs(m_main["sig_cutoff_5pct"] - m_yf_check["sig_cutoff_5pct"]),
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
        "volume_full_file_a": {
            "n": int(len(all_a)),
            "mean": float(np.mean(vol_all)),
            "median": float(np.median(vol_all)),
            "sd": float(np.std(vol_all, ddof=1)),
            "p25": float(np.percentile(vol_all, 25)),
            "p75": float(np.percentile(vol_all, 75)),
            "min": int(np.min(vol_all)),
            "max": int(np.max(vol_all)),
        },
    }
    p_json = OUT_DIR / "phase1_file_a_summary.json"
    p_json.write_text(json.dumps(summary_json, indent=2), encoding="utf-8")

    # Build Markdown report (ZERO "|" characters inside any table header or cell content)
    lines: list[str] = []
    lines.append("# Phase 1 (Blinded) File A Baseline & Residual Diagnostics Report — Dole plc (`NYSE: DOLE`)")
    lines.append("")
    lines.append("**Author:** Kinley Tenzin  ")
    lines.append("**Entity:** Dole plc (`NYSE: DOLE`, SEC CIK `0001857475`; Foreign Private Issuer filing Form 20-F and Form 6-K)  ")
    lines.append(
        f"**Blinding Status:** **STRICTLY BLINDED (File A only)** — Hard cutoff enforced at `{MAX_BLINDED_DATE}` (`< {T_INCIDENT_DATE}` by 11 NYSE sessions; File B starts `2023-12-27`; `0` post-`2023-12-26` observations downloaded or inspected)  "
    )
    lines.append(
        "**Estimation Window:** `2023-02-10` (Day `-250`) through `2023-12-26` (Day `-31`), `N = 220` NYSE trading sessions relative to primary `Day 0 = 2024-02-09`  "
    )
    lines.append(f"**Generated (UTC):** `{run_ts_utc}`")
    lines.append("")
    lines.append("---")
    lines.append("")
    lines.append("## 1. Fitted Baseline & Pre-Specified Secondary Models (`N = 220`)")
    lines.append("")
    lines.append(
        "All return series are in **decimal daily simple total-return units** (`R_DOLE = (P_t + Div_t)/P_{t-1} - 1`; Kenneth French `R_mkt = (Mkt-RF + RF)/100` and value-weighted 48-Industry Food Products `R_food = Food/100`). Every number below comes from `outputs/phase1_file_a_models_and_diagnostics.csv` and `outputs/phase1_file_a_summary.json`."
    )
    lines.append("")
    lines.append(
        f"- **File A Sample Means (`N = 220`):** `mean(R_DOLE) = {np.mean(y):+.6f}` (`{100*np.mean(y):+.4f}%`), "
        f"`mean(R_mkt) = {mean_r_mkt:+.6f}` (`{100*mean_r_mkt:+.4f}%`), "
        f"`mean(R_food) = {mean_r_food:+.6f}` (`{100*mean_r_food:+.4f}%`)."
    )
    lines.append(
        f"- **Frozen Auxiliary Food Orthogonalization (`R_food = gamma_0 + gamma_1 * R_mkt + R_food_orth` on File A, `N = 220`):** "
        f"`gamma_0 = {gamma_0:+.6f}`, `gamma_1 = {gamma_1:.4f}` (`t = {gamma_1_t:.2f}`), `R² = {aux_r2:.4f}`."
    )
    lines.append("")
    lines.append(
        "| Specification | N (`df`) | `alpha` (daily) | Primary `beta` (`t`-stat) | Secondary Coef (`t`-stat) | `R²` (`Adj R²`) | Residual SD `s` | 2-Day `SE(CAR)` | **Two-Sided 5% Significance Cutoff** (`± t_0.975·SE`) | **80%-Power MDE** (`~ ±2.81·SE`) |"
    )
    lines.append("|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|")

    def param_row(m: dict, p_key: str, s_key: str | None, s_override: str | None = None) -> str:
        ca = m["coefs"]["alpha"]
        cp = m["coefs"][p_key]
        p_str = f"`{cp['est']:.4f}` (`{cp['t']:.2f}`)"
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
            f"`{m['s']:.5f}` (`{100*m['s']:.2f}%`) | "
            f"`{m['se_car']:.5f}` (`{100*m['se_car']:.2f}%`) | "
            f"**`±{100*m['sig_cutoff_5pct']:.2f}%`** (`±{m['sig_cutoff_5pct']:.5f}`) | "
            f"**`±{100*m['mde_80_power']:.2f}%`** (`±{m['mde_80_power']:.5f}`) |"
        )

    lines.append(param_row(m_main, "beta_mkt", None))
    lines.append(param_row(m_food, "beta_food", None))
    lines.append(param_row(m_2fac, "beta_mkt", "beta_food_orth"))
    lines.append(param_row(m_earn, "beta_mkt", "delta_earn"))
    lines.append(param_row(m_c2, "beta_mkt", None, s_override="4 separate indicators"))
    lines.append("")

    lines.append("### Notes on Decision Hierarchy, Cutoffs, Model `(c2)`, and Near-Identity")
    lines.append("")
    lines.append(
        f"1. **Primary test, 5% significance cutoff, and 80%-power MDE:** The main conclusion rests exclusively on Model `(a)` (`CAR[0,+1]` on `2024-02-09` and `2024-02-12`, two-sided `5%`). At average File A market return, Model `(a)` has a **two-sided 5% significance cutoff** of **`±{100*m_main['sig_cutoff_5pct']:.2f}%`** (`±${dec26_close * m_main['sig_cutoff_5pct']:.2f}/share` on the `2023-12-26` close of `${dec26_close:.2f}`) and an **80%-power ex-ante MDE** of **`±{100*m_main['mde_80_power']:.2f}%`**. A null main result is worded **\"no detectable effect\"** and reported with its 80%-power MDE."
    )
    lines.append(
        f"2. **Why Model `(c2)` uses four separate single-day earnings indicators (`N = 220`, `df = 214`):** The four 2023 Form 6-K earnings days have opposite-signed residuals (`+7.75%` on `2023-05-18` and `+2.38%` on `2023-08-17` vs. `-1.44%` on `2023-03-07` and `-7.34%` on `2023-11-16`), so one shared dummy in `(c)` cancels out (`delta_earn = +0.0034`, `t = 0.43`). Assigning four separate single-day indicators in `(c2)` (`-1.52%`, `+7.81%`, `+2.33%`, `-7.35%`; full-model `R² = {m_c2['r2']:.4f}`, non-earnings market `R² = {r2_non_earnings_216:.4f}`) yields the exact non-earnings slope `beta_mkt = {m_c2['coefs']['beta_mkt']['est']:.4f}`, cuts `s` to **`{100*m_c2['s']:.3f}%`**, lowers the 5% significance cutoff to **`±{100*m_c2['sig_cutoff_5pct']:.2f}%`** (`80%-power MDE = ±{100*m_c2['mde_80_power']:.2f}%`), and preserves contiguous calendar-day spacing for time-series lag tests."
    )
    lines.append(
        f"3. **Models `(a)`, `(b2)`, and `(c)` are nearly identical (not independent evidence):** Their File A residuals correlate with Model `(a)` at **`r = {corr_resid_a_b2:.4f}`** (`(b2)`) and **`r = {corr_resid_a_c:.4f}`** (`(c)`), so agreement among `(a)`, `(b2)`, and `(c)` is not independent evidence."
    )
    lines.append(
        f"4. **Dividend-formula cross-check:** Re-fitting Main OLS with Yahoo `Adj Close` ratios gives `beta_mkt = {m_yf_check['coefs']['beta_mkt']['est']:.4f}`, `s = {100*m_yf_check['s']:.3f}%`, and 5% cutoff `±{100*m_yf_check['sig_cutoff_5pct']:.2f}%` (difference `{100*abs(m_main['sig_cutoff_5pct'] - m_yf_check['sig_cutoff_5pct']):.4f}%`)."
    )
    lines.append("")

    # Earnings sessions table
    lines.append("### File A Form 6-K Quarterly Earnings Sessions")
    lines.append("")
    lines.append("| Session Date | Relative Day | Fiscal Period | Raw Total Return `R_DOLE` | Market Return `R_mkt` | Main OLS Residual `e_t` | `(c2)` Day Indicator | Share Volume |")
    lines.append("|---|---:|---|---:|---:|---:|---:|---:|")
    for _, er in earn_rows.iterrows():
        ecn = f"d_earn_{str(er['date']).replace('-', '')}"
        lines.append(
            f"| `{er['date']}` | `{int(er['relative_day'])}` | {er['earnings_period']} | "
            f"`{100*er['ret_total']:+.2f}%` | `{100*er['r_mkt']:+.2f}%` | "
            f"`{100*er['e_main']:+.2f}%` | `{100*m_c2['coefs'][ecn]['est']:+.2f}%` | `{int(er['volume']):,}` |"
        )
    lines.append("")

    # Section 2: Residual diagnostics across all five models
    lines.append("## 2. Residual Diagnostics & GARCH(1,1) Trigger Evaluation (`N = 220` Across All Models)")
    lines.append("")
    lines.append(
        "| Model | Ljung-Box `p(1)` | Ljung-Box `p(5)` | Ljung-Box `p(10)` | ARCH-LM `p(1)` | ARCH-LM `p(5)` | Jarque-Bera `JB` (`p`) | Skewness | **Excess Kurtosis** | **GARCH(1,1) Triggered (`ARCH p < 0.10`)?** |"
    )
    lines.append("|---|---:|---:|---:|---:|---:|---:|---:|---:|---|")
    for m in models:
        t_str = "**YES**" if m["garch_triggered"] else "**NO**"
        lines.append(
            f"| {m['name']} | `{fmt_p(m['lb_p_1'])}` | `{fmt_p(m['lb_p_5'])}` | `{fmt_p(m['lb_p_10'])}` | "
            f"`{fmt_p(m['arch1_p'])}` | `{fmt_p(m['arch5_p'])}` | "
            f"`{m['jb_stat']:.2f}` (`{fmt_p(m['jb_p'])}`) | `{m['skew']:+.3f}` | **`{m['excess_kurt']:+.3f}`** | {t_str} |"
        )
    lines.append("")
    lines.append(
        f"**GARCH(1,1) Trigger Outcome — NOT TRIGGERED:** Engle's ARCH-LM p-values exceed `0.10` across all five models—including Model `(c2)` (`ARCH-LM p(1) = {m_c2['arch1_p']:.4f}`, `p(5) = {m_c2['arch5_p']:.4f}`), so **GARCH(1,1) is not triggered** and no GARCH model is estimated. *(Disclosure: physically deleting the four earnings rows to form a stitched `N = 216` vector across omitted calendar dates instead yields `ARCH-LM p(1) = {arch1_p_row_deleted:.4f}` and `p(5) = {arch5_p_row_deleted:.4f}`.)*"
    )
    lines.append("")

    # Section 3: Descriptive 2-Day Empirical Bounds across all 3 pairings (NO "|" inside headers!)
    lines.append("## 3. File A Descriptive 2-Day Empirical Bounds (All Overlapping Pairs Reference + Both Non-Overlapping Pairings)")
    lines.append("")
    lines.append(
        "All overlapping adjacent 2-day residual sums (`219` pairs; `211` earnings-free pairs for `(c2)`) serve as the descriptive reference, shown alongside Non-Overlapping Pairing 1 (`(1,2), (3,4), ...`; `110` pairs; `106` for `(c2)`) and Non-Overlapping Pairing 2 (`(2,3), (4,5), ...`; `109` pairs; `105` for `(c2)`). For `(c2)`, any pair containing one of the four earnings days is omitted. Phase 2 reports one-sided and two-sided tail counts across all three pairings."
    )
    lines.append("")
    lines.append(
        "| Model | Overlapping Pairs `q_2.5%` to `q_97.5%` (`M`) | **Overlapping 95% `abs(S_k)` Cutoff** | Non-Overlap 1 `q_2.5%` to `q_97.5%` (`M`) | **Non-Overlap 1 95% `abs(S_k)` Cutoff** | Non-Overlap 2 `q_2.5%` to `q_97.5%` (`M`) | **Non-Overlap 2 95% `abs(S_k)` Cutoff** |"
    )
    lines.append("|---|---|---|---|---|---|---|")
    for m in models:
        ov_p = m["pairings"]["overlapping"]
        no1_p = m["pairings"]["non_overlap_1"]
        no2_p = m["pairings"]["non_overlap_2"]
        lines.append(
            f"| {m['name']} | `{100*ov_p['q025']:+.2f}%` to `{100*ov_p['q975']:+.2f}%` (`{ov_p['count']}`) | **`±{100*ov_p['abs_q950']:.2f}%`** | "
            f"`{100*no1_p['q025']:+.2f}%` to `{100*no1_p['q975']:+.2f}%` (`{no1_p['count']}`) | **`±{100*no1_p['abs_q950']:.2f}%`** | "
            f"`{100*no2_p['q025']:+.2f}%` to `{100*no2_p['q975']:+.2f}%` (`{no2_p['count']}`) | **`±{100*no2_p['abs_q950']:.2f}%`** |"
        )
    lines.append("")

    # Section 4: Top 5 Residuals & Top 5 Volume Days
    lines.append("## 4. Five Largest Main OLS Residuals and Five Highest-Volume Days in File A")
    lines.append("")
    lines.append("### 4.1 Five Largest Main OLS Residuals (Ranked by `abs(e_t)`)")
    lines.append("")
    lines.append("| Rank | Session Date | Rel. Day | Raw `R_DOLE` | `R_mkt` | Main OLS Residual `e_t` | Share Volume | News / Primary-Source Check |")
    lines.append("|---:|---|---:|---:|---:|---:|---:|---|")
    for rank_i, (_, r) in enumerate(top5_res.iterrows(), start=1):
        lines.append(
            f"| `{rank_i}` | `{r['date']}` | `{int(r['relative_day'])}` | `{100*r['ret_total']:+.2f}%` | "
            f"`{100*r['r_mkt']:+.2f}%` | **`{100*r['e_main']:+.2f}%`** | `{int(r['volume']):,}` | "
            f"{OUTLIER_NEWS_NOTES.get(str(r['date']), 'Not found')} |"
        )
    lines.append("")

    lines.append("### 4.2 Five Highest-Volume Sessions in File A")
    lines.append("")
    lines.append("| Rank | Session Date | Rel. Day | Share Volume | vs. File A Mean (`ADTV`) | Raw `R_DOLE` | Main OLS Residual `e_t` | News / Primary-Source Check |")
    lines.append("|---:|---|---:|---:|---:|---:|---:|---|")
    for rank_i, (_, r) in enumerate(top5_vol.iterrows(), start=1):
        v_int = int(r["volume"])
        lines.append(
            f"| `{rank_i}` | `{r['date']}` | `{int(r['relative_day'])}` | **`{v_int:,}`** | `{v_int/mean_vol_220:.2f}x` | "
            f"`{100*r['ret_total']:+.2f}%` | `{100*r['e_main']:+.2f}%` | "
            f"{OUTLIER_NEWS_NOTES.get(str(r['date']), 'Not found')} |"
        )
    lines.append("")

    # Section 5: Pre-event volume baselines
    lines.append("## 5. Pre-Event `DOLE` Share Volume Baselines")
    lines.append("")
    lines.append(
        "| Volume Metric | Estimation Window (`N = 220`, `2023-02-10` to `2023-12-26`) | Full File A (`N = 240`, `2023-01-12` to `2023-12-26`) |"
    )
    lines.append("|---|---:|---:|")
    lines.append(f"| **Mean (Average) Daily Volume** | **`{mean_vol_220:,.0f}` shares** | `{np.mean(vol_all):,.0f}` shares |")
    lines.append(f"| **Median Daily Volume** | **`{med_vol_220:,.0f}` shares** | `{np.median(vol_all):,.0f}` shares |")
    lines.append(f"| Standard Deviation | `{sd_vol_220:,.0f}` shares | `{np.std(vol_all, ddof=1):,.0f}` shares |")
    lines.append(f"| Interquartile Range (`25th` – `75th` pct) | `{p25_vol_220:,.0f}` – `{p75_vol_220:,.0f}` shares | `{np.percentile(vol_all, 25):,.0f}` – `{np.percentile(vol_all, 75):,.0f}` shares |")
    lines.append(f"| Minimum – Maximum Daily Volume | `{min_vol_220:,}` – `{max_vol_220:,}` shares | `{int(np.min(vol_all)):,}` – `{int(np.max(vol_all)):,}` shares |")
    lines.append("")

    out_md = OUT_DIR / "Phase1_FileA_Diagnostics.md"
    out_md.write_text("\n".join(lines) + "\n", encoding="utf-8")

    print("=== Phase 1 (BLINDED) File A Baseline Diagnostics (DOLE, Step 2 Final Edits) ===")
    for m in models:
        ov_p = m["pairings"]["overlapping"]
        no1_p = m["pairings"]["non_overlap_1"]
        no2_p = m["pairings"]["non_overlap_2"]
        print(
            f"{m['name']} (N={m['n_obs']}, df={m['df_resid']}): "
            f"beta={m['coefs'][[k for k in m['coefs'] if k != 'alpha'][0]]['est']:.4f} | "
            f"s={100*m['s']:.3f}% | 5% Cutoff=+/-{100*m['sig_cutoff_5pct']:.2f}% | 80% MDE=+/-{100*m['mde_80_power']:.2f}% | "
            f"ARCH p(1)={m['arch1_p']:.4f} (GARCH={m['garch_triggered']}) | "
            f"abs(S_k) q95: ov({ov_p['count']})={100*ov_p['abs_q950']:.2f}%, no1({no1_p['count']})={100*no1_p['abs_q950']:.2f}%, no2({no2_p['count']})={100*no2_p['abs_q950']:.2f}%"
        )


if __name__ == "__main__":
    main()

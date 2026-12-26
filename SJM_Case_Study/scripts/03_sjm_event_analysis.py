"""
Case 3, Step 3 Event-Window Analysis — The J.M. Smucker Company (NYSE: SJM, SEC CIK 0000091419)
May 2022 Jif Peanut Butter Salmonella Recall

Strictly applies the FROZEN File A (`N = 220`, `2021-05-26` to `2022-04-07`) estimates
to File B (`2022-04-08` to `2022-05-31`, `36` sessions) WITHOUT refitting any parameter on File B.
All GARCH(1,1) secondary checks use the File A unconditional variance without updating on File B.

Verifies frozen protocol SHA-256 first, then produces:
  - `outputs/sjm_event_results.csv` (Tables 2 to 5 + [-5, +5] trajectory rows)
  - `outputs/sjm_event_summary.json` (structured decision-rule verdict & tables)
  - `outputs/sjm_car_plot.png` (Figure 1: 2-panel CAR[-5, t] and daily volume trajectory with plain labels)
"""

from __future__ import annotations

import datetime as dt
import hashlib
import json
import pathlib

import matplotlib
matplotlib.use("Agg")
import matplotlib.patches as mpatches
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import stats

ROOT = pathlib.Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data"
OUT_DIR = ROOT / "outputs"

PROTOCOL_PATH = ROOT / "SJM-Project-Note-and-Draft-Protocol.md"
FROZEN_BACKUP_PATH = ROOT / "backups" / "SJM_Protocol_FROZEN.md"
FREEZE_RECORD_PATH = DATA_DIR / "protocol_freeze_record.json"

FILE_A_EST_PATH = DATA_DIR / "file_a_estimation_220_merged.csv"
FILE_B_MERGED_PATH = DATA_DIR / "file_b_merged_36_sessions.csv"
PHASE1_CSV_PATH = OUT_DIR / "phase1_file_a_models_and_diagnostics.csv"
PHASE1_GARCH_CSV_PATH = OUT_DIR / "phase1_file_a_garch_diagnostics.csv"
PHASE1_JSON_PATH = OUT_DIR / "phase1_file_a_summary.json"


def sha256_file(path: pathlib.Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def verify_frozen_protocol() -> dict:
    freeze_rec = json.loads(FREEZE_RECORD_PATH.read_text(encoding="utf-8"))
    expected_sha = freeze_rec["protocol_sha256"]
    sha_proto = sha256_file(PROTOCOL_PATH)
    sha_bak = sha256_file(FROZEN_BACKUP_PATH)
    if sha_proto != expected_sha or sha_bak != expected_sha:
        raise RuntimeError(
            f"Protocol SHA-256 mismatch! expected={expected_sha}, proto={sha_proto}, bak={sha_bak}"
        )
    return freeze_rec


def build_empirical_blocks(resid: np.ndarray, omit_mask: np.ndarray | None = None) -> dict[str, np.ndarray]:
    n = len(resid)
    if omit_mask is None:
        omit = np.zeros(n, dtype=bool)
    else:
        omit = np.asarray(omit_mask, dtype=bool)

    ov2 = np.array([resid[i] + resid[i + 1] for i in range(n - 1) if not (omit[i] or omit[i + 1])], dtype=float)
    no1 = np.array([resid[i] + resid[i + 1] for i in range(0, n - 1, 2) if not (omit[i] or omit[i + 1])], dtype=float)
    no2 = np.array([resid[i] + resid[i + 1] for i in range(1, n - 1, 2) if not (omit[i] or omit[i + 1])], dtype=float)
    ov5 = np.array(
        [float(np.sum(resid[i : i + 5])) for i in range(n - 4) if not bool(np.any(omit[i : i + 5]))],
        dtype=float,
    )
    return {
        "Overlapping_2Day": ov2,
        "NonOverlap_2Day_Pairing1": no1,
        "NonOverlap_2Day_Pairing2": no2,
        "Overlapping_5Day": ov5,
    }


def load_frozen_file_a_models() -> tuple[list[dict], list[dict], dict]:
    est = pd.read_csv(FILE_A_EST_PATH).sort_values("date").reset_index(drop=True)
    assert len(est) == 220
    assert est["date"].iloc[0] == "2021-05-26" and est["date"].iloc[-1] == "2022-04-07"

    p1_csv = pd.read_csv(PHASE1_CSV_PATH).set_index("model_id")
    p1_json = json.loads(PHASE1_JSON_PATH.read_text(encoding="utf-8"))

    y = est["ret_total"].to_numpy(dtype=float)
    r_mkt = est["r_mkt"].to_numpy(dtype=float)
    r_food = est["r_food"].to_numpy(dtype=float)
    d_earn = est["d_earn"].to_numpy(dtype=float)
    earn_bool = est["d_earn"].to_numpy(dtype=int) == 1
    ones = np.ones(len(est), dtype=float)

    # Frozen File A auxiliary orthogonalization: R_food = gamma_0 + gamma_1 * R_mkt + R_food_orth
    X_aux = np.column_stack([ones, r_mkt])
    gamma_hat = np.linalg.solve(X_aux.T @ X_aux, X_aux.T @ r_food)
    gamma_0, gamma_1 = float(gamma_hat[0]), float(gamma_hat[1])
    assert abs(gamma_0 - p1_json["auxiliary_food_orthogonalization"]["gamma_0"]) < 1e-10
    assert abs(gamma_1 - p1_json["auxiliary_food_orthogonalization"]["gamma_1"]) < 1e-10
    r_food_orth_a = r_food - (X_aux @ gamma_hat)

    earn_dates = est.loc[earn_bool, "date"].tolist()
    assert len(earn_dates) == 4
    indiv_dummies = np.column_stack([(est["date"] == dt_s).to_numpy(dtype=float) for dt_s in earn_dates])

    x_builders = {
        "a_main_mkt": lambda row: np.array([1.0, row["r_mkt"]], dtype=float),
        "b1_food_1f": lambda row: np.array([1.0, row["r_food"]], dtype=float),
        "b2_mkt_food_2f": lambda row: np.array([1.0, row["r_mkt"], row["r_food_orth"]], dtype=float),
        "c_mkt_earn_dummy": lambda row: np.array([1.0, row["r_mkt"], 0.0], dtype=float),
        "c2_mkt_4_earn_dummies": lambda row: np.array([1.0, row["r_mkt"], 0.0, 0.0, 0.0, 0.0], dtype=float),
    }

    specs = [
        {
            "model_id": "a_main_mkt",
            "short_label": "(a) Market model [co-headline]",
            "model_name": "(a) Main OLS Market Model",
            "X": np.column_stack([ones, r_mkt]),
            "omit_mask": None,
        },
        {
            "model_id": "b1_food_1f",
            "short_label": "(b1) Food-stock model [co-headline]",
            "model_name": "(b1) Food-Sector Benchmark (1-Factor)",
            "X": np.column_stack([ones, r_food]),
            "omit_mask": None,
        },
        {
            "model_id": "b2_mkt_food_2f",
            "short_label": "(b2) Market + food (2-factor)",
            "model_name": "(b2) 2-Factor (Market + Orth. Food)",
            "X": np.column_stack([ones, r_mkt, r_food_orth_a]),
            "omit_mask": None,
        },
        {
            "model_id": "c_mkt_earn_dummy",
            "short_label": "(c) Market + shared earnings day",
            "model_name": "(c) Market Model + Shared Earnings Dummy",
            "X": np.column_stack([ones, r_mkt, d_earn]),
            "omit_mask": None,
        },
        {
            "model_id": "c2_mkt_4_earn_dummies",
            "short_label": "(c2) Market + 4 earnings days",
            "model_name": "(c2) Market Model + 4 Separate Earnings Indicators",
            "X": np.column_stack([ones, r_mkt, indiv_dummies]),
            "omit_mask": earn_bool,
        },
    ]

    ols_models = []
    for sp in specs:
        mid = sp["model_id"]
        X = sp["X"]
        n, k = X.shape
        df_resid = n - k
        xtx_inv = np.linalg.inv(X.T @ X)
        b_hat = xtx_inv @ (X.T @ y)
        resid = y - (X @ b_hat)
        s2 = float((resid @ resid) / df_resid)
        s = float(np.sqrt(s2))

        saved_row = p1_csv.loc[mid]
        assert abs(float(b_hat[0]) - float(saved_row["alpha"])) < 1e-7
        assert abs(float(b_hat[1]) - float(saved_row["primary_beta"])) < 1e-7
        assert abs(s - float(saved_row["residual_sd_s"])) < 1e-7
        assert int(df_resid) == int(saved_row["df_resid"])

        blocks = build_empirical_blocks(resid, sp["omit_mask"])
        assert len(blocks["Overlapping_2Day"]) == int(saved_row["ov2_pairs_count"])
        assert len(blocks["NonOverlap_2Day_Pairing1"]) == int(saved_row["no1_2d_pairs_count"])
        assert len(blocks["NonOverlap_2Day_Pairing2"]) == int(saved_row["no2_2d_pairs_count"])
        assert len(blocks["Overlapping_5Day"]) == int(saved_row["ov5_blocks_count"])

        ols_models.append(
            {
                "estimator": "OLS",
                "model_id": mid,
                "short_label": sp["short_label"],
                "model_name": sp["model_name"],
                "n_obs": n,
                "k_params": k,
                "df_resid": df_resid,
                "b_hat": b_hat,
                "xtx_inv": xtx_inv,
                "s2": s2,
                "s": s,
                "mde_2d_exante": float(saved_row["mde_80pct_power_2day"]),
                "mde_5d_exante": float(saved_row["mde_80pct_power_5day"]),
                "x_builder": x_builders[mid],
                "blocks": blocks,
            }
        )

    # Load frozen File A GARCH(1,1) checks (using File A unconditional variance only — never updated on File B)
    garch_models = []
    col_order_map = {
        "a_main_mkt": ["alpha", "beta_mkt"],
        "b2_mkt_food_2f": ["alpha", "beta_mkt", "beta_food_orth"],
        "c_mkt_earn_dummy": ["alpha", "beta_mkt", "delta_earn"],
        "c2_mkt_4_earn_dummies": ["alpha", "beta_mkt"] + [f"d_earn_{d.replace('-', '')}" for d in earn_dates],
    }
    for g_rec in p1_json["garch_secondary_checks"]:
        base_id = g_rec["model_id"]
        c_order = col_order_map[base_id]
        b_hat_g = np.array([float(g_rec["all_mean_params_dec"][cn]) for cn in c_order], dtype=float)
        xwx_inv_g = np.array(g_rec["xwx_inv_list"], dtype=float)
        uncond_sd = float(g_rec["uncond_sd"])
        uncond_var = uncond_sd**2
        garch_models.append(
            {
                "estimator": "GARCH(1,1)_UncondVar",
                "model_id": f"{base_id}_garch11",
                "base_model_id": base_id,
                "model_name": f"{g_rec['model_name']} — GARCH(1,1) Uncond. Var.",
                "n_obs": 220,
                "k_params": len(c_order) + 3,
                "df_resid": np.nan,
                "b_hat": b_hat_g,
                "xwx_inv": xwx_inv_g,
                "uncond_var": uncond_var,
                "uncond_sd": uncond_sd,
                "mde_2d_exante": float(g_rec["mde_80pct_power_2d_exante"]),
                "mde_5d_exante": float(g_rec["mde_80pct_power_5d_exante"]),
                "x_builder": x_builders[base_id],
            }
        )

    meta_a = {
        "gamma_0": gamma_0,
        "gamma_1": gamma_1,
        "mean_vol_220": float(p1_json["volume_220"]["mean"]),
        "median_vol_220": float(p1_json["volume_220"]["median"]),
    }
    return ols_models, garch_models, meta_a


def compute_window_inference(
    df_b_idx: pd.DataFrame,
    window_dates: list[str],
    window_label: str,
    ols_models: list[dict],
    garch_models: list[dict],
) -> list[dict]:
    L = len(window_dates)
    rows_w = [df_b_idx.loc[d] for d in window_dates]
    out: list[dict] = []

    # 1. Frozen OLS models (exact t(df) inference)
    for m in ols_models:
        xs = [m["x_builder"](rw) for rw in rows_w]
        x_sum = np.sum(xs, axis=0)
        preds = [float(x @ m["b_hat"]) for x in xs]
        ars = [float(rw["ret_total"] - pr) for rw, pr in zip(rows_w, preds)]
        car = float(np.sum(ars))

        f_mult = float(L + x_sum @ m["xtx_inv"] @ x_sum)
        se_car = float(np.sqrt(m["s2"] * f_mult))
        df = m["df_resid"]
        t_crit = float(stats.t.ppf(0.975, df=df))
        t_pow80 = float(stats.t.ppf(0.80, df=df))

        sig_cutoff = t_crit * se_car
        mde_80_actual = (t_crit + t_pow80) * se_car
        mde_80_exante = m["mde_2d_exante"] if L == 2 else m["mde_5d_exante"]
        t_stat = car / se_car
        p_val = float(2.0 * (1.0 - stats.t.cdf(abs(t_stat), df=df)))

        out.append(
            {
                "estimator": "OLS",
                "window_label": window_label,
                "window_length_days": L,
                "window_dates": ",".join(window_dates),
                "model_id": m["model_id"],
                "model_name": m["model_name"],
                "n_obs": m["n_obs"],
                "df_resid": df,
                "pred_sum": float(np.sum(preds)),
                "daily_ars": ars,
                "car": car,
                "se_car": se_car,
                "sig_cutoff_5pct_actual": sig_cutoff,
                "mde_80pct_actual": mde_80_actual,
                "mde_80pct_exante": mde_80_exante,
                "ci95_low": car - sig_cutoff,
                "ci95_high": car + sig_cutoff,
                "t_or_z_stat": t_stat,
                "p_two_sided": p_val,
                "significant_5pct_two_sided": bool(p_val < 0.05),
            }
        )

    # 2. Frozen GARCH(1,1) secondary checks (using File A unconditional variance only — never updated on File B)
    z_crit = float(stats.norm.ppf(0.975))
    z_pow80 = float(stats.norm.ppf(0.80))
    for g in garch_models:
        xs = [g["x_builder"](rw) for rw in rows_w]
        x_sum = np.sum(xs, axis=0)
        preds = [float(x @ g["b_hat"]) for x in xs]
        ars = [float(rw["ret_total"] - pr) for rw, pr in zip(rows_w, preds)]
        car = float(np.sum(ars))

        var_car = float(L * g["uncond_var"] + float(x_sum @ g["xwx_inv"] @ x_sum))
        se_car = float(np.sqrt(var_car))
        sig_cutoff = z_crit * se_car
        mde_80_actual = (z_crit + z_pow80) * se_car
        mde_80_exante = g["mde_2d_exante"] if L == 2 else g["mde_5d_exante"]
        z_stat = car / se_car
        p_val = float(2.0 * (1.0 - stats.norm.cdf(abs(z_stat))))

        out.append(
            {
                "estimator": "GARCH(1,1)_UncondVar",
                "window_label": window_label,
                "window_length_days": L,
                "window_dates": ",".join(window_dates),
                "model_id": g["model_id"],
                "model_name": g["model_name"],
                "n_obs": g["n_obs"],
                "df_resid": np.nan,
                "pred_sum": float(np.sum(preds)),
                "daily_ars": ars,
                "car": car,
                "se_car": se_car,
                "sig_cutoff_5pct_actual": sig_cutoff,
                "mde_80pct_actual": mde_80_actual,
                "mde_80pct_exante": mde_80_exante,
                "ci95_low": car - sig_cutoff,
                "ci95_high": car + sig_cutoff,
                "t_or_z_stat": z_stat,
                "p_two_sided": p_val,
                "significant_5pct_two_sided": bool(p_val < 0.05),
            }
        )
    return out


def evaluate_frozen_decision_rules(tab3_ols_by_id: dict[str, dict], all_secondary_ols: list[dict]) -> dict:
    ra = tab3_ols_by_id["a_main_mkt"]
    rb1 = tab3_ols_by_id["b1_food_1f"]
    rb2 = tab3_ols_by_id["b2_mkt_food_2f"]
    rc2 = tab3_ols_by_id["c2_mkt_4_earn_dummies"]

    sig_a = ra["significant_5pct_two_sided"]
    sig_b1 = rb1["significant_5pct_two_sided"]
    sign_a = 1 if ra["car"] > 0 else (-1 if ra["car"] < 0 else 0)
    sign_b1 = 1 if rb1["car"] > 0 else (-1 if rb1["car"] < 0 else 0)

    if sig_a and sig_b1 and (sign_a == sign_b1):
        base_verdict = "detectable loss" if sign_a < 0 else "detectable gain"
        b2_ok = rb2["significant_5pct_two_sided"] and ((1 if rb2["car"] > 0 else -1) == sign_a)
        c2_ok = rc2["significant_5pct_two_sided"] and ((1 if rc2["car"] > 0 else -1) == sign_a)
        if not (b2_ok and c2_ok):
            headline_verdict = f"{base_verdict}, but not robust"
        else:
            headline_verdict = base_verdict
    elif (not sig_a) and (not sig_b1):
        headline_verdict = "no detectable effect"
    elif sig_b1 and (not sig_a):
        headline_verdict = "mixed: SJM moved differently from food stocks, but the market-model test finds no detectable effect"
    elif sig_a and (not sig_b1):
        headline_verdict = "mixed: the market-model test finds an effect, but SJM did not move detectably differently from food stocks"
    else:
        headline_verdict = "mixed: the two tests disagree on direction"

    # Also evaluate Model (a) alone using Dole's wording for cross-case comparison with Cases 1 and 2
    other_sigs = [r["significant_5pct_two_sided"] for r in all_secondary_ols]
    if not sig_a and not any(other_sigs):
        dole_wording_on_a = "no detectable effect"
    elif not sig_a and any(other_sigs):
        dole_wording_on_a = "no detectable effect in the main test; secondary results differ"
    elif sig_a and (not sig_b1 or not rc2["significant_5pct_two_sided"]):
        dole_wording_on_a = "significant in the main test, but not robust"
    else:
        dole_wording_on_a = "significant in the main test and robust across (b1) and (c2)"

    return {
        "co_headline_verdict": headline_verdict,
        "model_a_dole_wording_for_comparison": dole_wording_on_a,
    }


def make_car_plot(
    plot_df: pd.DataFrame,
    daily_ar_by_model: dict[str, np.ndarray],
    ols_models: list[dict],
    primary_a: dict,
    primary_b1: dict,
    sec_5d_a: dict,
    sec_5d_b1: dict,
    headline_verdict: str,
    meta_a: dict,
    out_png: pathlib.Path,
) -> None:
    plt.rcParams.update(
        {
            "font.family": "DejaVu Sans",
            "font.size": 9.5,
            "axes.titlesize": 11.5,
            "axes.labelsize": 10.0,
        }
    )
    fig, (ax1, ax2) = plt.subplots(
        2,
        1,
        figsize=(13.0, 9.0),
        dpi=300,
        gridspec_kw={"height_ratios": [2.30, 1.15], "hspace": 0.13},
        sharex=True,
    )

    x_idx = np.arange(len(plot_df))
    rel_days = plot_df["relative_day"].to_numpy(dtype=int)
    dates = plot_df["date"].tolist()
    x_labels = [
        f"Day {rd:+d}\n{dt.datetime.strptime(d, '%Y-%m-%d').strftime('%b %d').replace(' 0', ' ')}"
        for rd, d in zip(rel_days, dates)
    ]
    x_labels = [lbl.replace("Day +0", "Day 0") for lbl in x_labels]

    idx_m4 = int(np.where(rel_days == -4)[0][0])
    idx_m1 = int(np.where(rel_days == -1)[0][0])
    idx_0 = int(np.where(rel_days == 0)[0][0])
    idx_p1 = int(np.where(rel_days == 1)[0][0])
    idx_p2 = int(np.where(rel_days == 2)[0][0])
    idx_p3 = int(np.where(rel_days == 3)[0][0])
    idx_p4 = int(np.where(rel_days == 4)[0][0])

    # Shade primary [0, +1] window (May 23-24), 5-day extension [+2, +4] (May 25-27), and backward-shift Day -1 (May 20)
    for ax in (ax1, ax2):
        ax.axvspan(idx_0 - 0.38, idx_p1 + 0.38, color="#FFF2CC", alpha=0.90, zorder=0)
        ax.axvspan(idx_p1 + 0.38, idx_p4 + 0.38, color="#FCF3CF", alpha=0.45, zorder=0)
        ax.axvspan(idx_m1 - 0.38, idx_0 - 0.38, color="#EAECEE", alpha=0.55, zorder=0)
        ax.grid(True, linestyle=":", linewidth=0.65, color="#CCCCCC", alpha=0.85, zorder=1)
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)

    style_map = {
        "a_main_mkt": dict(
            color="#1B365D", lw=2.5, ls="-", marker="o", ms=6.0, zorder=6, label="(a) Market model [co-headline]"
        ),
        "b1_food_1f": dict(
            color="#008080", lw=2.3, ls="--", marker="s", ms=5.4, zorder=6, label="(b1) Food-stock model [co-headline]"
        ),
        "c2_mkt_4_earn_dummies": dict(
            color="#C0392B", lw=1.85, ls="-.", marker="D", ms=4.7, zorder=5, label="(c2) Market + 4 earnings days"
        ),
        "b2_mkt_food_2f": dict(
            color="#5D6D7E", lw=1.45, ls=":", marker="^", ms=4.5, zorder=4, label="(b2) Market + food (2-factor)"
        ),
        "c_mkt_earn_dummy": dict(
            color="#8E44AD", lw=1.2, ls=(0, (3, 2, 1, 2)), marker="v", ms=4.0, zorder=4, label="(c) Market + shared earnings day"
        ),
    }

    ax1.axhline(0.0, color="#444444", linewidth=0.95, linestyle="-", zorder=2)

    cum_by_id = {}
    all_cars_pct = []
    for m in ols_models:
        mid = m["model_id"]
        cum_ar_pct = 100.0 * np.cumsum(daily_ar_by_model[mid])
        cum_by_id[mid] = cum_ar_pct
        all_cars_pct.extend(cum_ar_pct.tolist())
        ax1.plot(x_idx, cum_ar_pct, **style_map[mid])

    y_min_data = min(all_cars_pct + [-2.0])
    y_max_data = max(all_cars_pct + [1.5])
    span_data = max(y_max_data - y_min_data, 8.0)
    # Reserve clear top band for event callouts and clear bottom band for co-headline summary box
    top_band_1 = y_max_data + 0.16 * span_data + 1.2
    top_band_2 = y_max_data + 0.34 * span_data + 2.2
    y_high = top_band_2 + 0.13 * span_data + 1.4
    y_low = y_min_data - 0.38 * span_data - 3.6

    ax1.set_ylim(y_low, y_high)
    ax1.set_xlim(-0.55, len(plot_df) - 0.45)

    # Plain-English event callouts placed strictly in the reserved upper band above all trajectories
    callouts = [
        (idx_m4, "May 17-18: Walmart & Target\nretail margin selloff", "#616A6B", top_band_2, "left", 0.08),
        (
            idx_m1,
            "May 20: FDA notice (untimed) &\nSmucker PR Newswire 9:40 PM ET\n(CDC notice Sat May 21)",
            "#34495E",
            top_band_1,
            "right",
            -0.08,
        ),
        (idx_0, "May 23: First trading day\nafter recall release (Day 0)", "#B7950B", top_band_2, "left", 0.08),
        (idx_p2, "May 25: Fed minutes\n(2:00 PM ET)", "#616A6B", top_band_1, "left", 0.08),
        (idx_p3, "May 26: FDA & CDC\noutbreak update", "#7D6608", top_band_2, "left", 0.08),
    ]
    for cx, ctext, ccol, y_pos, h_align, x_off in callouts:
        ax1.axvline(cx, color=ccol, linestyle="--", linewidth=0.9, alpha=0.80, zorder=2)
        ax1.text(
            cx + x_off,
            y_pos,
            ctext,
            fontsize=7.85,
            color="#1C2833",
            va="center",
            ha=h_align,
            bbox=dict(boxstyle="round,pad=0.23", facecolor="white", edgecolor=ccol, alpha=0.95, lw=0.85),
            zorder=7,
        )

    summary_text = (
        f"Co-Headline Tests — CAR[0,+1] (May 23 & May 24, 2022):\n"
        f"  (a) Market model:      CAR[0,+1] = {100*primary_a['car']:+.2f}%  "
        f"(95% CI [{100*primary_a['ci95_low']:+.2f}%, {100*primary_a['ci95_high']:+.2f}%], p = {primary_a['p_two_sided']:.4f}, 5% cutoff ±{100*primary_a['sig_cutoff_5pct_actual']:.2f}%)\n"
        f"  (b1) Food-stock model: CAR[0,+1] = {100*primary_b1['car']:+.2f}%  "
        f"(95% CI [{100*primary_b1['ci95_low']:+.2f}%, {100*primary_b1['ci95_high']:+.2f}%], p = {primary_b1['p_two_sided']:.4f}, 5% cutoff ±{100*primary_b1['sig_cutoff_5pct_actual']:.2f}%)\n"
        f"  5-day CAR[0,+4] (May 23-27): (a) {100*sec_5d_a['car']:+.2f}% (p = {sec_5d_a['p_two_sided']:.4f})  |  "
        f"(b1) {100*sec_5d_b1['car']:+.2f}% (p = {sec_5d_b1['p_two_sided']:.4f})\n"
        f"  Headline conclusion: \"{headline_verdict}\""
    )
    ax1.text(
        0.012,
        0.025,
        summary_text,
        transform=ax1.transAxes,
        fontsize=7.95,
        va="bottom",
        ha="left",
        family="DejaVu Sans",
        bbox=dict(boxstyle="round,pad=0.34", facecolor="#F8F9F9", edgecolor="#1B365D", lw=1.0, alpha=0.96),
        zorder=8,
    )

    ax1.set_ylabel("Cumulative Abnormal Return CAR[-5, t] (%)")

    handles, _ = ax1.get_legend_handles_labels()
    p_prim = mpatches.Patch(facecolor="#FFF2CC", edgecolor="#D4AC0D", label="Main window [0,+1] (May 23-24)")
    p_ext = mpatches.Patch(facecolor="#FCF3CF", edgecolor="#F4D03F", label="5-day extension [+2,+4] (May 25-27)")
    p_back = mpatches.Patch(facecolor="#EAECEE", edgecolor="#ABB2B9", label="May 20 check Day -1")
    ax1.legend(
        handles=handles + [p_prim, p_ext, p_back],
        bbox_to_anchor=(0.5, 1.015),
        loc="lower center",
        fontsize=7.8,
        ncol=4,
        frameon=True,
        facecolor="white",
        edgecolor="#CCCCCC",
    )

    fig.suptitle(
        "The J.M. Smucker Company (NYSE: SJM) — May 2022 Jif Peanut Butter Recall Trajectory (Day -5 to Day +5)",
        fontsize=12.0,
        fontweight="bold",
        y=0.985,
    )

    # Bottom panel: Daily share volume (thousands) vs File A mean and median
    vols_k = plot_df["volume"].to_numpy(dtype=float) / 1000.0
    bar_colors = []
    for rd in rel_days:
        if rd in (0, 1):
            bar_colors.append("#1B365D")
        elif 2 <= rd <= 4:
            bar_colors.append("#2E86C1")
        elif rd == -1:
            bar_colors.append("#5D6D7E")
        else:
            bar_colors.append("#AAB7B8")

    bars = ax2.bar(x_idx, vols_k, width=0.54, color=bar_colors, edgecolor="#2C3E50", linewidth=0.6, zorder=3)
    mean_k = meta_a["mean_vol_220"] / 1000.0
    med_k = meta_a["median_vol_220"] / 1000.0

    ax2.axhline(mean_k, color="#C0392B", linestyle="--", linewidth=1.3, zorder=4, label=f"File A mean volume ({mean_k:,.1f}k)")
    ax2.axhline(med_k, color="#1E8449", linestyle="-.", linewidth=1.3, zorder=4, label=f"File A median volume ({med_k:,.1f}k)")

    max_v = max(float(np.max(vols_k)), mean_k) * 1.28
    ax2.set_ylim(0, max_v)
    for bar, vk in zip(bars, vols_k):
        ax2.text(
            bar.get_x() + bar.get_width() / 2.0,
            vk + 0.022 * max_v,
            f"{vk:,.0f}k",
            ha="center",
            va="bottom",
            fontsize=7.8,
            color="#1C2833",
            bbox=dict(boxstyle="round,pad=0.10", facecolor="white", edgecolor="none", alpha=0.82),
            zorder=5,
        )

    ax2.set_ylabel("Daily Share Volume (thousands)")
    ax2.set_xticks(x_idx)
    ax2.set_xticklabels(x_labels, fontsize=8.4)
    leg2 = ax2.legend(loc="upper right", fontsize=8.3, frameon=True, facecolor="white", edgecolor="#CCCCCC")
    leg2.set_zorder(6)

    fig.subplots_adjust(left=0.07, right=0.98, bottom=0.095, top=0.880, hspace=0.13)
    fig.text(
        0.5,
        0.011,
        "Caption: Cumulative lines start at Day -5 (2022-05-16), before Smucker's recall announcement; line (c) lies under line (a) throughout the window (NYSE closed Mon May 30 for Memorial Day).\n"
        "Source: Frozen File A OLS estimates (2021-05-26 to 2022-04-07, N = 220) applied without refitting to File B Yahoo Finance SJM & Kenneth French daily returns.",
        ha="center",
        fontsize=7.75,
        color="#444444",
    )
    fig.savefig(out_png, dpi=300)
    plt.close(fig)


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    freeze_rec = verify_frozen_protocol()
    ols_models, garch_models, meta_a = load_frozen_file_a_models()

    df_b = pd.read_csv(FILE_B_MERGED_PATH).sort_values("date").reset_index(drop=True)
    assert str(df_b["date"].max()) <= "2022-05-31", "Refusing dates after 2022-05-31"
    # Apply frozen File A auxiliary Food orthogonalization without refitting
    df_b["r_food_orth"] = df_b["r_food"] - (meta_a["gamma_0"] + meta_a["gamma_1"] * df_b["r_mkt"])
    df_b_idx = df_b.set_index("date", drop=False)

    # Extract [-5, +5] trajectory window (2022-05-16 to 2022-05-31, 11 NYSE sessions; Mon May 30 Memorial Day closed)
    plot_df = df_b[(df_b["relative_day"] >= -5) & (df_b["relative_day"] <= 5)].copy().reset_index(drop=True)
    assert len(plot_df) == 11
    assert plot_df["date"].iloc[0] == "2022-05-16" and plot_df["date"].iloc[-1] == "2022-05-31"

    context_notes = {
        -5: "Mon May 16: Pre-event [-5,+5] trajectory start",
        -4: "Tue May 17: Walmart Q1 margin compression selloff",
        -3: "Wed May 18: Target Q1 margin compression consumer-staples selloff",
        -2: "Thu May 19: Pre-recall session (Table 2 start)",
        -1: "Fri May 20: Untimed FDA outbreak/recall pages; Smucker PR Newswire 301552366 at 9:40 PM ET (after close; CDC notice Sat May 21)",
        0: "Mon May 23: Primary Day 0 (first trading session after Fri 9:40 PM ET PR Newswire & weekend CDC/CFIA notices)",
        1: "Tue May 24: Primary Day +1 (end of CAR[0,+1]; initial downstream recalls)",
        2: "Wed May 25: Day +2 (Federal Reserve May FOMC minutes at 2:00 PM ET; inside 5-day CAR[0,+4])",
        3: "Thu May 26: Day +3 (FDA & CDC outbreak update to 16 cases; U.S. Q1 GDP 2nd est. 8:30 AM ET; inside CAR[0,+4])",
        4: "Fri May 27: Day +4 (end of 5-day CAR[0,+4]; U.S. Apr PCE inflation 8:30 AM ET)",
        5: "Tue May 31: Day +5 (first session after Mon May 30 Memorial Day closure; end of [-5,+5] trajectory)",
    }

    csv_rows: list[dict] = []
    daily_ar_by_model: dict[str, np.ndarray] = {}

    # 1. Table 2 (Days -2 to +5: 2022-05-19 to 2022-05-31) + Figure 1 extra trajectory days (-5 to -3)
    for m in ols_models:
        ars_list = []
        cum_ar = 0.0
        for _, row in plot_df.iterrows():
            rd = int(row["relative_day"])
            x_t = m["x_builder"](row)
            pred = float(x_t @ m["b_hat"])
            ar = float(row["ret_total"] - pred)
            ars_list.append(ar)
            cum_ar += ar

            se_1d = float(np.sqrt(m["s2"] * (1.0 + float(x_t @ m["xtx_inv"] @ x_t))))
            t_1d = ar / se_1d
            p_1d = float(2.0 * (1.0 - stats.t.cdf(abs(t_1d), df=m["df_resid"])))

            table_tag = "Table2_Daily_Arithmetic" if (-2 <= rd <= 5) else "Figure1_Trajectory_Extra"
            csv_rows.append(
                {
                    "table_id": table_tag,
                    "estimator": "OLS",
                    "window_or_date": str(row["date"]),
                    "relative_day": str(rd),
                    "window_length_days": 1,
                    "model_id": m["model_id"],
                    "model_name": m["model_name"],
                    "pairing_name": "",
                    "n_or_m": m["n_obs"],
                    "df_resid": m["df_resid"],
                    "prev_close": float(row["prev_close"]),
                    "close": float(row["close"]),
                    "dividend": float(row["dividend"]),
                    "split_factor": float(row["split_factor"]),
                    "volume": int(row["volume"]),
                    "vol_ratio_vs_mean_807043": float(row["volume"]) / meta_a["mean_vol_220"],
                    "vol_ratio_vs_median_722700": float(row["volume"]) / meta_a["median_vol_220"],
                    "r_sjm": float(row["ret_total"]),
                    "r_mkt": float(row["r_mkt"]),
                    "r_food": float(row["r_food"]),
                    "r_food_orth": float(row["r_food_orth"]),
                    "pred_return": pred,
                    "ar": ar,
                    "se_ar": se_1d,
                    "t_stat_ar": t_1d,
                    "p_two_sided_ar": p_1d,
                    "cum_ar_from_day_minus5": cum_ar,
                    "car": np.nan,
                    "se_car": np.nan,
                    "sig_cutoff_5pct_actual": np.nan,
                    "mde_80pct_actual": np.nan,
                    "mde_80pct_exante": np.nan,
                    "ci95_low": np.nan,
                    "ci95_high": np.nan,
                    "t_or_z_stat": np.nan,
                    "p_two_sided": np.nan,
                    "significant_5pct_two_sided": "",
                    "emp_q025": np.nan,
                    "emp_q975": np.nan,
                    "emp_abs_q950": np.nan,
                    "count_le_car": np.nan,
                    "prop_le_car": np.nan,
                    "count_ge_car": np.nan,
                    "prop_ge_car": np.nan,
                    "count_abs_ge_abs_car": np.nan,
                    "prop_abs_ge_abs_car": np.nan,
                    "context_note": context_notes[rd],
                }
            )
        daily_ar_by_model[m["model_id"]] = np.array(ars_list, dtype=float)

    # 2. Table 3: Primary CAR[0,+1] (Mon 2022-05-23 & Tue 2022-05-24)
    w_prim_dates = ["2022-05-23", "2022-05-24"]
    tab3_all = compute_window_inference(df_b_idx, w_prim_dates, "CAR[0,+1] (2022-05-23 & 2022-05-24)", ols_models, garch_models)

    # 3. Table 4: Secondary Check 1 CAR[-1,0] (Fri 2022-05-20 & Mon 2022-05-23) & Secondary Check 2 CAR[0,+4] (May 23-27)
    w_back_dates = ["2022-05-20", "2022-05-23"]
    w_ext5_dates = ["2022-05-23", "2022-05-24", "2022-05-25", "2022-05-26", "2022-05-27"]
    tab4_back_all = compute_window_inference(df_b_idx, w_back_dates, "CAR[-1,0] (2022-05-20 & 2022-05-23)", ols_models, garch_models)
    tab4_ext5_all = compute_window_inference(df_b_idx, w_ext5_dates, "CAR[0,+4] (2022-05-23 to 2022-05-27)", ols_models, garch_models)

    def append_window_rows(table_tag: str, rel_label: str, w_dates: list[str], res_list: list[dict], note_fn) -> None:
        r_sjm_sum = float(df_b_idx.loc[w_dates, "ret_total"].sum())
        r_mkt_sum = float(df_b_idx.loc[w_dates, "r_mkt"].sum())
        r_food_sum = float(df_b_idx.loc[w_dates, "r_food"].sum())
        r_fo_sum = float(df_b_idx.loc[w_dates, "r_food_orth"].sum())
        for res in res_list:
            csv_rows.append(
                {
                    "table_id": table_tag,
                    "estimator": res["estimator"],
                    "window_or_date": res["window_label"],
                    "relative_day": rel_label,
                    "window_length_days": res["window_length_days"],
                    "model_id": res["model_id"],
                    "model_name": res["model_name"],
                    "pairing_name": "",
                    "n_or_m": res["n_obs"],
                    "df_resid": res["df_resid"],
                    "prev_close": np.nan,
                    "close": np.nan,
                    "dividend": np.nan,
                    "split_factor": np.nan,
                    "volume": np.nan,
                    "vol_ratio_vs_mean_807043": np.nan,
                    "vol_ratio_vs_median_722700": np.nan,
                    "r_sjm": r_sjm_sum,
                    "r_mkt": r_mkt_sum,
                    "r_food": r_food_sum,
                    "r_food_orth": r_fo_sum,
                    "pred_return": res["pred_sum"],
                    "ar": np.nan,
                    "se_ar": np.nan,
                    "t_stat_ar": np.nan,
                    "p_two_sided_ar": np.nan,
                    "cum_ar_from_day_minus5": np.nan,
                    "car": res["car"],
                    "se_car": res["se_car"],
                    "sig_cutoff_5pct_actual": res["sig_cutoff_5pct_actual"],
                    "mde_80pct_actual": res["mde_80pct_actual"],
                    "mde_80pct_exante": res["mde_80pct_exante"],
                    "ci95_low": res["ci95_low"],
                    "ci95_high": res["ci95_high"],
                    "t_or_z_stat": res["t_or_z_stat"],
                    "p_two_sided": res["p_two_sided"],
                    "significant_5pct_two_sided": res["significant_5pct_two_sided"],
                    "emp_q025": np.nan,
                    "emp_q975": np.nan,
                    "emp_abs_q950": np.nan,
                    "count_le_car": np.nan,
                    "prop_le_car": np.nan,
                    "count_ge_car": np.nan,
                    "prop_ge_car": np.nan,
                    "count_abs_ge_abs_car": np.nan,
                    "prop_abs_ge_abs_car": np.nan,
                    "context_note": note_fn(res),
                }
            )

    append_window_rows(
        "Table3_Primary_CAR_0_plus1",
        "0,+1",
        w_prim_dates,
        tab3_all,
        lambda r: (
            "Co-headline primary test"
            if r["model_id"] in ("a_main_mkt", "b1_food_1f")
            else ("Secondary GARCH(1,1) uncond.-var. check" if r["estimator"] != "OLS" else "Secondary OLS check")
        ),
    )
    append_window_rows(
        "Table4_Secondary_CAR_minus1_0",
        "-1,0",
        w_back_dates,
        tab4_back_all,
        lambda r: "Secondary Check 1 (May 20 & May 23 untimed FDA check)",
    )
    append_window_rows(
        "Table4_Secondary_CAR_0_plus4",
        "0,+4",
        w_ext5_dates,
        tab4_ext5_all,
        lambda r: "Secondary Check 2 (May 23 to May 27 5-day window)",
    )

    # 4. Table 5: Descriptive Empirical Block Tail Counts (2-day across 3 pairings + 5-day overlapping)
    ols_lookup = {m["model_id"]: m for m in ols_models}
    tab3_ols = [r for r in tab3_all if r["estimator"] == "OLS"]
    tab4_back_ols = [r for r in tab4_back_all if r["estimator"] == "OLS"]
    tab4_ext5_ols = [r for r in tab4_ext5_all if r["estimator"] == "OLS"]

    tab5_records = []
    block_configs = [
        ("CAR[0,+1] (May 23 & 24)", "0,+1", 2, tab3_ols, ["Overlapping_2Day", "NonOverlap_2Day_Pairing1", "NonOverlap_2Day_Pairing2"]),
        ("CAR[-1,0] (May 20 & 23)", "-1,0", 2, tab4_back_ols, ["Overlapping_2Day", "NonOverlap_2Day_Pairing1", "NonOverlap_2Day_Pairing2"]),
        ("CAR[0,+4] (May 23 to 27)", "0,+4", 5, tab4_ext5_ols, ["Overlapping_5Day"]),
    ]
    for win_tag, rel_str, w_len, win_res_list, p_names in block_configs:
        for res in win_res_list:
            m = ols_lookup[res["model_id"]]
            car_val = res["car"]
            for p_name in p_names:
                blocks = m["blocks"][p_name]
                m_cnt = int(len(blocks))
                c_le = int(np.sum(blocks <= car_val))
                c_ge = int(np.sum(blocks >= car_val))
                c_abs = int(np.sum(np.abs(blocks) >= abs(car_val)))
                q025, q975 = [float(v) for v in np.percentile(blocks, [2.5, 97.5])]
                abs_q950 = float(np.percentile(np.abs(blocks), 95.0))

                rec5 = {
                    "window_label": win_tag,
                    "window_length_days": w_len,
                    "model_id": res["model_id"],
                    "model_name": res["model_name"],
                    "pairing_name": p_name,
                    "m_blocks": m_cnt,
                    "car": car_val,
                    "emp_q025": q025,
                    "emp_q975": q975,
                    "emp_abs_q950": abs_q950,
                    "count_le_car": c_le,
                    "prop_le_car": c_le / m_cnt,
                    "count_ge_car": c_ge,
                    "prop_ge_car": c_ge / m_cnt,
                    "count_abs_ge_abs_car": c_abs,
                    "prop_abs_ge_abs_car": c_abs / m_cnt,
                }
                tab5_records.append(rec5)
                csv_rows.append(
                    {
                        "table_id": "Table5_Empirical_Block_Tails",
                        "estimator": "Empirical_FileA_Blocks",
                        "window_or_date": win_tag,
                        "relative_day": rel_str,
                        "window_length_days": w_len,
                        "model_id": res["model_id"],
                        "model_name": res["model_name"],
                        "pairing_name": p_name,
                        "n_or_m": m_cnt,
                        "df_resid": m["df_resid"],
                        "prev_close": np.nan,
                        "close": np.nan,
                        "dividend": np.nan,
                        "split_factor": np.nan,
                        "volume": np.nan,
                        "vol_ratio_vs_mean_807043": np.nan,
                        "vol_ratio_vs_median_722700": np.nan,
                        "r_sjm": np.nan,
                        "r_mkt": np.nan,
                        "r_food": np.nan,
                        "r_food_orth": np.nan,
                        "pred_return": np.nan,
                        "ar": np.nan,
                        "se_ar": np.nan,
                        "t_stat_ar": np.nan,
                        "p_two_sided_ar": np.nan,
                        "cum_ar_from_day_minus5": np.nan,
                        "car": car_val,
                        "se_car": np.nan,
                        "sig_cutoff_5pct_actual": np.nan,
                        "mde_80pct_actual": np.nan,
                        "mde_80pct_exante": np.nan,
                        "ci95_low": np.nan,
                        "ci95_high": np.nan,
                        "t_or_z_stat": np.nan,
                        "p_two_sided": np.nan,
                        "significant_5pct_two_sided": "",
                        "emp_q025": q025,
                        "emp_q975": q975,
                        "emp_abs_q950": abs_q950,
                        "count_le_car": c_le,
                        "prop_le_car": c_le / m_cnt,
                        "count_ge_car": c_ge,
                        "prop_ge_car": c_ge / m_cnt,
                        "count_abs_ge_abs_car": c_abs,
                        "prop_abs_ge_abs_car": c_abs / m_cnt,
                        "context_note": f"Descriptive File A {w_len}-day empirical block tail check",
                    }
                )

    # 5. Evaluate Frozen Decision Rule
    t3_ols_by_id = {r["model_id"]: r for r in tab3_ols}
    t4_ext5_ols_by_id = {r["model_id"]: r for r in tab4_ext5_ols}
    all_sec_for_dole_rule = (
        [r for r in tab3_all if r["model_id"] != "a_main_mkt"]
        + tab4_back_all
        + tab4_ext5_all
    )
    verdicts = evaluate_frozen_decision_rules(t3_ols_by_id, all_sec_for_dole_rule)

    out_csv = OUT_DIR / "sjm_event_results.csv"
    pd.DataFrame(csv_rows).to_csv(out_csv, index=False, float_format="%.8f")

    out_png = OUT_DIR / "sjm_car_plot.png"
    make_car_plot(
        plot_df=plot_df,
        daily_ar_by_model=daily_ar_by_model,
        ols_models=ols_models,
        primary_a=t3_ols_by_id["a_main_mkt"],
        primary_b1=t3_ols_by_id["b1_food_1f"],
        sec_5d_a=t4_ext5_ols_by_id["a_main_mkt"],
        sec_5d_b1=t4_ext5_ols_by_id["b1_food_1f"],
        headline_verdict=verdicts["co_headline_verdict"],
        meta_a=meta_a,
        out_png=out_png,
    )

    summary_out = {
        "verified_protocol_sha256": freeze_rec["protocol_sha256"],
        "protocol_freeze_timestamp_ct": freeze_rec["freeze_timestamp_ct"],
        "co_headline_verdict": verdicts["co_headline_verdict"],
        "model_a_dole_wording_for_comparison": verdicts["model_a_dole_wording_for_comparison"],
        "table3_primary_car_0_plus1": tab3_all,
        "table4_secondary_car_minus1_0": tab4_back_all,
        "table4_secondary_car_0_plus4": tab4_ext5_all,
        "table5_empirical_blocks": tab5_records,
        "results_csv_sha256": sha256_file(out_csv),
        "plot_png_sha256": sha256_file(out_png),
    }
    (OUT_DIR / "sjm_event_summary.json").write_text(json.dumps(summary_out, indent=2), encoding="utf-8")

    print("=== Case 3, Step 3 Event-Window Analysis Complete (SJM) ===")
    print(f"Headline Decision-Rule Conclusion: \"{verdicts['co_headline_verdict']}\"")
    print(f"Model (a) Alone (Dole Wording for Cases 1-2 Comparison): \"{verdicts['model_a_dole_wording_for_comparison']}\"")
    print("\n--- Table 3: Primary CAR[0,+1] (Mon May 23 & Tue May 24, 2022) ---")
    for r in tab3_all:
        print(
            f"  {r['model_name']:<58} | CAR={100*r['car']:+6.2f}% | SE={100*r['se_car']:5.2f}% | "
            f"5%cut=±{100*r['sig_cutoff_5pct_actual']:4.2f}% | 95%CI=[{100*r['ci95_low']:+6.2f}%, {100*r['ci95_high']:+6.2f}%] | "
            f"stat={r['t_or_z_stat']:+6.2f} | p={r['p_two_sided']:.4f} | sig={r['significant_5pct_two_sided']}"
        )
    print("\n--- Table 4A: Secondary Check 1 CAR[-1,0] (Fri May 20 & Mon May 23, 2022) ---")
    for r in tab4_back_all:
        print(
            f"  {r['model_name']:<58} | CAR={100*r['car']:+6.2f}% | SE={100*r['se_car']:5.2f}% | "
            f"stat={r['t_or_z_stat']:+6.2f} | p={r['p_two_sided']:.4f} | sig={r['significant_5pct_two_sided']}"
        )
    print("\n--- Table 4B: Secondary Check 2 CAR[0,+4] (Mon May 23 to Fri May 27, 2022) ---")
    for r in tab4_ext5_all:
        print(
            f"  {r['model_name']:<58} | CAR={100*r['car']:+6.2f}% | SE={100*r['se_car']:5.2f}% | "
            f"stat={r['t_or_z_stat']:+6.2f} | p={r['p_two_sided']:.4f} | sig={r['significant_5pct_two_sided']}"
        )


if __name__ == "__main__":
    main()

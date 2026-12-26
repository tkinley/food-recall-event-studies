"""
Phase 2 Event-Window Analysis — Dole plc (NYSE: DOLE, SEC CIK 0001857475)
Case 2: February 2024 Rizo-Lopez Foods Listeria-related salad-kit recall

Strictly applies the FROZEN File A (`N = 220`, `2023-02-10` to `2023-12-26`) estimates
to File B (`2023-12-27` to `2024-02-29`) WITHOUT refitting any parameter on File B.

Verifies frozen protocol SHA-256 first, then produces:
  - `outputs/dole_event_results.csv` (Tables 2 to 5 + [-5, +5] trajectory rows)
  - `outputs/dole_event_summary.json` (structured decision-rule verdict & tables)
  - `outputs/dole_car_plot.png` (Figure 1: 2-panel CAR[-5, t] and daily volume trajectory)
"""

from __future__ import annotations

import datetime as dt
import hashlib
import json
import pathlib
from zoneinfo import ZoneInfo

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import numpy as np
import pandas as pd
from scipy import stats

ROOT = pathlib.Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data"
OUT_DIR = ROOT / "outputs"

PROTOCOL_PATH = ROOT / "DOLE-Project-Note-and-Draft-Protocol.md"
FROZEN_BACKUP_PATH = ROOT / "backups" / "DOLE_Protocol_FROZEN.md"
FREEZE_RECORD_PATH = DATA_DIR / "protocol_freeze_record.json"

FILE_A_EST_PATH = DATA_DIR / "file_a_estimation_220_merged.csv"
FILE_B_MERGED_PATH = DATA_DIR / "file_b_merged_44_sessions.csv"
PHASE1_CSV_PATH = OUT_DIR / "phase1_file_a_models_and_diagnostics.csv"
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


def build_two_day_pairings(resid: np.ndarray, omit_mask: np.ndarray | None = None) -> dict[str, np.ndarray]:
    n = len(resid)
    if omit_mask is None:
        omit = np.zeros(n, dtype=bool)
    else:
        omit = np.asarray(omit_mask, dtype=bool)

    ov = np.array([resid[i] + resid[i + 1] for i in range(n - 1) if not (omit[i] or omit[i + 1])], dtype=float)
    no1 = np.array([resid[i] + resid[i + 1] for i in range(0, n - 1, 2) if not (omit[i] or omit[i + 1])], dtype=float)
    no2 = np.array([resid[i] + resid[i + 1] for i in range(1, n - 1, 2) if not (omit[i] or omit[i + 1])], dtype=float)
    return {
        "Overlapping_All": ov,
        "NonOverlap_Pairing1": no1,
        "NonOverlap_Pairing2": no2,
    }


def load_frozen_file_a_models() -> tuple[list[dict], dict]:
    est = pd.read_csv(FILE_A_EST_PATH).sort_values("date").reset_index(drop=True)
    assert len(est) == 220
    assert est["date"].iloc[0] == "2023-02-10" and est["date"].iloc[-1] == "2023-12-26"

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

    specs = [
        {
            "model_id": "a_main_mkt",
            "short_label": "(a) Main OLS Market",
            "model_name": "(a) Main OLS Market Model",
            "X": np.column_stack([ones, r_mkt]),
            "x_builder": lambda row: np.array([1.0, row["r_mkt"]], dtype=float),
            "omit_mask": None,
        },
        {
            "model_id": "b1_food_1f",
            "short_label": "(b1) Food-Sector 1F",
            "model_name": "(b1) Food-Sector Benchmark (1-Factor)",
            "X": np.column_stack([ones, r_food]),
            "x_builder": lambda row: np.array([1.0, row["r_food"]], dtype=float),
            "omit_mask": None,
        },
        {
            "model_id": "b2_mkt_food_2f",
            "short_label": "(b2) 2-Factor Mkt+Food",
            "model_name": "(b2) 2-Factor (Market + Orth. Food)",
            "X": np.column_stack([ones, r_mkt, r_food_orth_a]),
            "x_builder": lambda row: np.array([1.0, row["r_mkt"], row["r_food_orth"]], dtype=float),
            "omit_mask": None,
        },
        {
            "model_id": "c_mkt_earn_dummy",
            "short_label": "(c) Market + Shared D_earn",
            "model_name": "(c) Market Model + Shared Earnings Dummy",
            "X": np.column_stack([ones, r_mkt, d_earn]),
            "x_builder": lambda row: np.array([1.0, row["r_mkt"], 0.0], dtype=float),
            "omit_mask": None,
        },
        {
            "model_id": "c2_mkt_4_earn_dummies",
            "short_label": "(c2) Market + 4 Earnings Indicators",
            "model_name": "(c2) Market Model + 4 Separate Earnings Indicators",
            "X": np.column_stack([ones, r_mkt, indiv_dummies]),
            "x_builder": lambda row: np.array([1.0, row["r_mkt"], 0.0, 0.0, 0.0, 0.0], dtype=float),
            "omit_mask": earn_bool,
        },
    ]

    models = []
    for sp in specs:
        X = sp["X"]
        n, k = X.shape
        df_resid = n - k
        xtx_inv = np.linalg.inv(X.T @ X)
        b_hat = xtx_inv @ (X.T @ y)
        resid = y - (X @ b_hat)
        s2 = float((resid @ resid) / df_resid)
        s = float(np.sqrt(s2))

        # Cross-verify against saved Phase 1 CSV to guarantee zero refitting or drift
        saved_row = p1_csv.loc[sp["model_id"]]
        assert abs(float(b_hat[0]) - float(saved_row["alpha"])) < 1e-7
        assert abs(float(b_hat[1]) - float(saved_row["primary_beta"])) < 1e-7
        assert abs(s - float(saved_row["residual_sd_s"])) < 1e-7
        assert int(df_resid) == int(saved_row["df_resid"])

        pairings = build_two_day_pairings(resid, sp["omit_mask"])
        assert len(pairings["Overlapping_All"]) == int(saved_row["ov_pairs_count"])
        assert len(pairings["NonOverlap_Pairing1"]) == int(saved_row["no1_pairs_count"])
        assert len(pairings["NonOverlap_Pairing2"]) == int(saved_row["no2_pairs_count"])

        models.append(
            {
                "model_id": sp["model_id"],
                "short_label": sp["short_label"],
                "model_name": sp["model_name"],
                "n_obs": n,
                "k_params": k,
                "df_resid": df_resid,
                "b_hat": b_hat,
                "xtx_inv": xtx_inv,
                "s2": s2,
                "s": s,
                "x_builder": sp["x_builder"],
                "pairings": pairings,
            }
        )

    meta_a = {
        "gamma_0": gamma_0,
        "gamma_1": gamma_1,
        "mean_vol_220": float(p1_json["volume_220"]["mean"]),
        "median_vol_220": float(p1_json["volume_220"]["median"]),
    }
    return models, meta_a


def compute_two_day_window(df_b_idx: pd.DataFrame, d1: str, d2: str, window_label: str, models: list[dict]) -> list[dict]:
    r1 = df_b_idx.loc[d1]
    r2 = df_b_idx.loc[d2]
    out = []
    for m in models:
        x1 = m["x_builder"](r1)
        x2 = m["x_builder"](r2)
        x_sum = x1 + x2
        pred1 = float(x1 @ m["b_hat"])
        pred2 = float(x2 @ m["b_hat"])
        ar1 = float(r1["ret_total"] - pred1)
        ar2 = float(r2["ret_total"] - pred2)
        car = ar1 + ar2

        f_mult = float(2.0 + x_sum @ m["xtx_inv"] @ x_sum)
        var_car = m["s2"] * f_mult
        se_car = float(np.sqrt(var_car))
        df = m["df_resid"]
        t_crit_975 = float(stats.t.ppf(0.975, df=df))
        t_power_80 = float(stats.t.ppf(0.80, df=df))

        sig_cutoff = t_crit_975 * se_car
        mde_80 = (t_crit_975 + t_power_80) * se_car
        t_stat = car / se_car
        p_val = float(2.0 * (1.0 - stats.t.cdf(abs(t_stat), df=df)))
        ci_low = car - sig_cutoff
        ci_high = car + sig_cutoff

        out.append(
            {
                "window_label": window_label,
                "date_day1": d1,
                "date_day2": d2,
                "model_id": m["model_id"],
                "model_name": m["model_name"],
                "n_obs": m["n_obs"],
                "df_resid": df,
                "pred_day1": pred1,
                "pred_day2": pred2,
                "ar_day1": ar1,
                "ar_day2": ar2,
                "car": car,
                "forecast_multiplier": f_mult,
                "se_car": se_car,
                "sig_cutoff_5pct_actual": sig_cutoff,
                "mde_80pct_actual": mde_80,
                "ci95_low": ci_low,
                "ci95_high": ci_high,
                "t_stat": t_stat,
                "p_two_sided": p_val,
                "significant_5pct_two_sided": bool(p_val < 0.05),
            }
        )
    return out


def make_car_plot(
    plot_df: pd.DataFrame,
    daily_ar_by_model: dict[str, np.ndarray],
    models: list[dict],
    primary_a: dict,
    secondary_a: dict,
    verdict_phrase: str,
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
        figsize=(12.6, 8.8),
        dpi=300,
        gridspec_kw={"height_ratios": [2.25, 1.15], "hspace": 0.13},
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

    idx_m3 = int(np.where(rel_days == -3)[0][0])
    idx_m1 = int(np.where(rel_days == -1)[0][0])
    idx_0 = int(np.where(rel_days == 0)[0][0])
    idx_p1 = int(np.where(rel_days == 1)[0][0])
    idx_p2 = int(np.where(rel_days == 2)[0][0])

    # Shade primary [0, +1] window (Feb 9 & Feb 12) and secondary [-1, 0] Day -1 extension
    for ax in (ax1, ax2):
        ax.axvspan(idx_0 - 0.38, idx_p1 + 0.38, color="#FFF2CC", alpha=0.88, zorder=0)
        ax.axvspan(idx_m1 - 0.38, idx_0 - 0.38, color="#EAECEE", alpha=0.60, zorder=0)
        ax.grid(True, linestyle=":", linewidth=0.65, color="#CCCCCC", alpha=0.85, zorder=1)
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)

    # Style definitions for the 5 frozen File A models
    style_map = {
        "a_main_mkt": dict(
            color="#1B365D", lw=2.5, ls="-", marker="o", ms=6.0, zorder=6, label="(a) Main OLS Market [Primary]"
        ),
        "b1_food_1f": dict(
            color="#008080", lw=1.85, ls="--", marker="s", ms=5.0, zorder=5, label="(b1) Food-Sector 1-Factor"
        ),
        "c2_mkt_4_earn_dummies": dict(
            color="#C0392B", lw=1.9, ls="-.", marker="D", ms=4.8, zorder=5, label="(c2) Market + 4 Earnings Indicators"
        ),
        "b2_mkt_food_2f": dict(
            color="#5D6D7E", lw=1.3, ls=":", marker="^", ms=4.2, zorder=4, label="(b2) 2-Factor Mkt + Orth. Food"
        ),
        "c_mkt_earn_dummy": dict(
            color="#8E44AD", lw=1.2, ls=(0, (3, 2, 1, 2)), marker="v", ms=4.0, zorder=4, label="(c) Market + Shared D_earn"
        ),
    }

    ax1.axhline(0.0, color="#444444", linewidth=0.95, linestyle="-", zorder=2)

    all_cars_pct = []
    for m in models:
        mid = m["model_id"]
        cum_ar_pct = 100.0 * np.cumsum(daily_ar_by_model[mid])
        all_cars_pct.extend(cum_ar_pct.tolist())
        st = style_map[mid]
        ax1.plot(x_idx, cum_ar_pct, **st)

    y_min_data = min(all_cars_pct + [-2.5])
    y_max_data = max(all_cars_pct + [0.5])
    y_low = y_min_data - 4.3
    y_high = max(y_max_data + 4.9, 5.2)
    ax1.set_ylim(y_low, y_high)
    ax1.set_xlim(-0.55, len(plot_df) - 0.45)

    # Vertical callout markers placed cleanly in upper positive band (above 0% line, zero legend overlap)
    callouts = [
        (idx_m3, "Feb 5 (8:56 PM) / Feb 6:\ncheese maker expands recall", "#616A6B", 3.95, "right", -0.08),
        (idx_m1, "Feb 8: Peer recalls, untimed\ndole.com & 8:16 PM ET Business Wire", "#34495E", 1.75, "right", -0.08),
        (idx_0, "Feb 9: FDA & CFIA\nDole postings (Day 0)", "#B7950B", 3.95, "left", 0.08),
        (idx_p2, "Feb 13: U.S. Jan CPI\n(8:30 AM ET)", "#616A6B", 1.75, "left", 0.08),
    ]
    for cx, ctext, ccol, y_pos, h_align, x_off in callouts:
        ax1.axvline(cx, color=ccol, linestyle="--", linewidth=0.95, alpha=0.85, zorder=2)
        ax1.text(
            cx + x_off,
            y_pos,
            ctext,
            fontsize=8.0,
            color="#1C2833",
            va="center",
            ha=h_align,
            bbox=dict(boxstyle="round,pad=0.24", facecolor="white", edgecolor=ccol, alpha=0.95, lw=0.85),
            zorder=7,
        )

    # Summary box for Model (a) CAR[0,+1] placed cleanly in lower band below curves
    summary_text = (
        f"Primary Test — Model (a) CAR[0,+1] (Feb 9 & Feb 12):\n"
        f"  CAR[0,+1] = {100*primary_a['car']:+.2f}%  (SE = {100*primary_a['se_car']:.2f}%, t = {primary_a['t_stat']:+.2f}, p = {primary_a['p_two_sided']:.4f})\n"
        f"  95% CI: [{100*primary_a['ci95_low']:+.2f}%, {100*primary_a['ci95_high']:+.2f}%]  |  "
        f"5% cutoff: ±{100*primary_a['sig_cutoff_5pct_actual']:.2f}%  |  80% MDE: ±{100*primary_a['mde_80pct_actual']:.2f}%\n"
        f"  Backward shift CAR[-1,0] (Feb 8–9): {100*secondary_a['car']:+.2f}% (p = {secondary_a['p_two_sided']:.4f})  |  "
        f"Verdict: \"{verdict_phrase}\""
    )
    ax1.text(
        0.012,
        0.03,
        summary_text,
        transform=ax1.transAxes,
        fontsize=8.15,
        va="bottom",
        ha="left",
        family="DejaVu Sans",
        bbox=dict(boxstyle="round,pad=0.36", facecolor="#F8F9F9", edgecolor="#1B365D", lw=1.0, alpha=0.96),
        zorder=8,
    )

    ax1.set_ylabel("Cumulative Abnormal Return CAR[-5, t] (%)")

    # Legend docked cleanly above ax1 so it never overlaps any callout box or trajectory
    handles, _ = ax1.get_legend_handles_labels()
    p_prim = mpatches.Patch(facecolor="#FFF2CC", edgecolor="#D4AC0D", label="Primary window [0,+1] (Feb 9 & 12)")
    p_back = mpatches.Patch(facecolor="#EAECEE", edgecolor="#ABB2B9", label="Backward-shift Day -1 (Feb 8)")
    ax1.legend(
        handles=handles + [p_prim, p_back],
        bbox_to_anchor=(0.5, 1.015),
        loc="lower center",
        fontsize=7.9,
        ncol=4,
        frameon=True,
        facecolor="white",
        edgecolor="#CCCCCC",
    )

    fig.suptitle(
        "Dole plc (NYSE: DOLE) — February 2024 Rizo-Lopez Salad-Kit Recall Event Trajectory (Day -5 to Day +5)",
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
        elif rd == -1:
            bar_colors.append("#5D6D7E")
        else:
            bar_colors.append("#AAB7B8")

    bars = ax2.bar(x_idx, vols_k, width=0.54, color=bar_colors, edgecolor="#2C3E50", linewidth=0.6, zorder=3)
    mean_k = meta_a["mean_vol_220"] / 1000.0
    med_k = meta_a["median_vol_220"] / 1000.0

    ax2.axhline(mean_k, color="#C0392B", linestyle="--", linewidth=1.3, zorder=4, label=f"File A Mean ADTV ({mean_k:,.1f}k)")
    ax2.axhline(med_k, color="#1E8449", linestyle="-.", linewidth=1.3, zorder=4, label=f"File A Median Volume ({med_k:,.1f}k)")

    max_v = max(float(np.max(vols_k)), mean_k) * 1.26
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

    fig.subplots_adjust(left=0.07, right=0.98, bottom=0.095, top=0.885, hspace=0.13)
    fig.text(
        0.5,
        0.011,
        "Caption: Cumulative lines start at Day -5 (2024-02-02), before Dole's announcement; line (c) lies under line (a) throughout the window.\n"
        "Source: Frozen File A OLS estimates (2023-02-10 to 2023-12-26, N = 220) applied without refitting to File B Yahoo Finance DOLE & Kenneth French daily returns.",
        ha="center",
        fontsize=7.75,
        color="#444444",
    )
    fig.savefig(out_png, dpi=300)
    plt.close(fig)


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    freeze_rec = verify_frozen_protocol()
    models, meta_a = load_frozen_file_a_models()

    df_b = pd.read_csv(FILE_B_MERGED_PATH).sort_values("date").reset_index(drop=True)
    # Apply frozen File A auxiliary Food orthogonalization without refitting
    df_b["r_food_orth"] = df_b["r_food"] - (meta_a["gamma_0"] + meta_a["gamma_1"] * df_b["r_mkt"])
    df_b_idx = df_b.set_index("date", drop=False)

    # Extract [-5, +5] trajectory window (2024-02-02 to 2024-02-16, 11 sessions)
    plot_df = df_b[(df_b["relative_day"] >= -5) & (df_b["relative_day"] <= 5)].copy().reset_index(drop=True)
    assert len(plot_df) == 11
    assert plot_df["date"].iloc[0] == "2024-02-02" and plot_df["date"].iloc[-1] == "2024-02-16"

    context_notes = {
        -5: "Pre-event [-5,+5] start",
        -4: "Mon Feb 5: Rizo-Lopez t_scope released after close (8:56 PM ET)",
        -3: "Tue Feb 6: First session after Rizo-Lopez t_scope (context only, not a test of Dole recall)",
        -2: "Wed Feb 7: Initial downstream recalls (Trader Joe's, Rojo's, Fresh Creative)",
        -1: "Thu Feb 8: Peer salad recalls; untimed dole.com; Dole BW 20240208760695 at 8:16 PM ET (after close)",
        0: "Fri Feb 9: Primary Day 0 (first session after 8:16 PM ET BW; FDA & CFIA publish Dole recall)",
        1: "Mon Feb 12: Primary Day +1 (first session after Fri 5:35 PM ET Food Safety News / 6:00 PM CFIA update)",
        2: "Tue Feb 13: U.S. Jan 2024 CPI release (8:30 AM ET); Boston 25 News (7:20 AM ET)",
        3: "Wed Feb 14: Post-event window (+3)",
        4: "Thu Feb 15: Post-event window (+4)",
        5: "Fri Feb 16: Post-event [-5,+5] end (+5)",
    }

    csv_rows: list[dict] = []
    daily_ar_by_model: dict[str, np.ndarray] = {}

    # 1. Compute daily predictions, ARs, 1-day forecast SEs across [-5, +5] (includes Table 2: Days -3 to +2)
    for m in models:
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

            table_tag = "Table2_Daily_Arithmetic" if (-3 <= rd <= 2) else "Figure1_Trajectory_Extra"
            csv_rows.append(
                {
                    "table_id": table_tag,
                    "window_or_date": str(row["date"]),
                    "relative_day": rd,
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
                    "vol_ratio_vs_mean_565926": float(row["volume"]) / meta_a["mean_vol_220"],
                    "vol_ratio_vs_median_429350": float(row["volume"]) / meta_a["median_vol_220"],
                    "r_dole": float(row["ret_total"]),
                    "r_mkt": float(row["r_mkt"]),
                    "r_food": float(row["r_food"]),
                    "r_food_orth": float(row["r_food_orth"]),
                    "pred_return": pred,
                    "ar": ar,
                    "se_ar": se_1d,
                    "t_stat_ar": t_1d,
                    "p_two_sided_ar": p_1d,
                    "cum_ar_from_day_minus5": cum_ar,
                    "ar_day1": np.nan,
                    "ar_day2": np.nan,
                    "car": np.nan,
                    "se_car": np.nan,
                    "sig_cutoff_5pct_actual": np.nan,
                    "mde_80pct_actual": np.nan,
                    "ci95_low": np.nan,
                    "ci95_high": np.nan,
                    "t_stat": np.nan,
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

    # 2. Table 3: Primary CAR[0,+1] (Fri 2024-02-09 & Mon 2024-02-12)
    tab3_results = compute_two_day_window(df_b_idx, "2024-02-09", "2024-02-12", "CAR[0,+1] (2024-02-09 & 2024-02-12)", models)
    for res in tab3_results:
        csv_rows.append(
            {
                "table_id": "Table3_Primary_CAR_0_plus1",
                "window_or_date": res["window_label"],
                "relative_day": "0,+1",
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
                "vol_ratio_vs_mean_565926": np.nan,
                "vol_ratio_vs_median_429350": np.nan,
                "r_dole": float(df_b_idx.loc["2024-02-09", "ret_total"] + df_b_idx.loc["2024-02-12", "ret_total"]),
                "r_mkt": float(df_b_idx.loc["2024-02-09", "r_mkt"] + df_b_idx.loc["2024-02-12", "r_mkt"]),
                "r_food": float(df_b_idx.loc["2024-02-09", "r_food"] + df_b_idx.loc["2024-02-12", "r_food"]),
                "r_food_orth": float(df_b_idx.loc["2024-02-09", "r_food_orth"] + df_b_idx.loc["2024-02-12", "r_food_orth"]),
                "pred_return": res["pred_day1"] + res["pred_day2"],
                "ar": np.nan,
                "se_ar": np.nan,
                "t_stat_ar": np.nan,
                "p_two_sided_ar": np.nan,
                "cum_ar_from_day_minus5": np.nan,
                "ar_day1": res["ar_day1"],
                "ar_day2": res["ar_day2"],
                "car": res["car"],
                "se_car": res["se_car"],
                "sig_cutoff_5pct_actual": res["sig_cutoff_5pct_actual"],
                "mde_80pct_actual": res["mde_80pct_actual"],
                "ci95_low": res["ci95_low"],
                "ci95_high": res["ci95_high"],
                "t_stat": res["t_stat"],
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
                "context_note": "Primary test (Model a governs decision rule)" if res["model_id"] == "a_main_mkt" else "Secondary model",
            }
        )

    # 3. Table 4: Secondary Timing Shift CAR[-1,0] (Thu 2024-02-08 & Fri 2024-02-09)
    tab4_results = compute_two_day_window(df_b_idx, "2024-02-08", "2024-02-09", "CAR[-1,0] (2024-02-08 & 2024-02-09)", models)
    for res in tab4_results:
        csv_rows.append(
            {
                "table_id": "Table4_Secondary_CAR_minus1_0",
                "window_or_date": res["window_label"],
                "relative_day": "-1,0",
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
                "vol_ratio_vs_mean_565926": np.nan,
                "vol_ratio_vs_median_429350": np.nan,
                "r_dole": float(df_b_idx.loc["2024-02-08", "ret_total"] + df_b_idx.loc["2024-02-09", "ret_total"]),
                "r_mkt": float(df_b_idx.loc["2024-02-08", "r_mkt"] + df_b_idx.loc["2024-02-09", "r_mkt"]),
                "r_food": float(df_b_idx.loc["2024-02-08", "r_food"] + df_b_idx.loc["2024-02-09", "r_food"]),
                "r_food_orth": float(df_b_idx.loc["2024-02-08", "r_food_orth"] + df_b_idx.loc["2024-02-09", "r_food_orth"]),
                "pred_return": res["pred_day1"] + res["pred_day2"],
                "ar": np.nan,
                "se_ar": np.nan,
                "t_stat_ar": np.nan,
                "p_two_sided_ar": np.nan,
                "cum_ar_from_day_minus5": np.nan,
                "ar_day1": res["ar_day1"],
                "ar_day2": res["ar_day2"],
                "car": res["car"],
                "se_car": res["se_car"],
                "sig_cutoff_5pct_actual": res["sig_cutoff_5pct_actual"],
                "mde_80pct_actual": res["mde_80pct_actual"],
                "ci95_low": res["ci95_low"],
                "ci95_high": res["ci95_high"],
                "t_stat": res["t_stat"],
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
                "context_note": "Secondary backward shift (untimed dole.com check)",
            }
        )

    # 4. Table 5: Descriptive 2-Day Empirical Block Tail Counts across all 3 pairings
    model_lookup = {m["model_id"]: m for m in models}
    tab5_records = []
    for win_tag, win_results in [("CAR[0,+1] (Feb 9 & 12)", tab3_results), ("CAR[-1,0] (Feb 8 & 9)", tab4_results)]:
        rel_str = "0,+1" if "0,+1" in win_tag else "-1,0"
        for res in win_results:
            m = model_lookup[res["model_id"]]
            car_val = res["car"]
            for p_name, blocks in m["pairings"].items():
                m_cnt = int(len(blocks))
                c_le = int(np.sum(blocks <= car_val))
                c_ge = int(np.sum(blocks >= car_val))
                c_abs = int(np.sum(np.abs(blocks) >= abs(car_val)))
                q025, q975 = [float(v) for v in np.quantile(blocks, [0.025, 0.975])]
                abs_q950 = float(np.quantile(np.abs(blocks), 0.95))

                rec5 = {
                    "window_label": win_tag,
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
                        "window_or_date": win_tag,
                        "relative_day": rel_str,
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
                        "vol_ratio_vs_mean_565926": np.nan,
                        "vol_ratio_vs_median_429350": np.nan,
                        "r_dole": np.nan,
                        "r_mkt": np.nan,
                        "r_food": np.nan,
                        "r_food_orth": np.nan,
                        "pred_return": np.nan,
                        "ar": np.nan,
                        "se_ar": np.nan,
                        "t_stat_ar": np.nan,
                        "p_two_sided_ar": np.nan,
                        "cum_ar_from_day_minus5": np.nan,
                        "ar_day1": np.nan,
                        "ar_day2": np.nan,
                        "car": car_val,
                        "se_car": np.nan,
                        "sig_cutoff_5pct_actual": np.nan,
                        "mde_80pct_actual": np.nan,
                        "ci95_low": np.nan,
                        "ci95_high": np.nan,
                        "t_stat": np.nan,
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
                        "context_note": "Descriptive File A 2-day empirical block check",
                    }
                )

    # 5. Evaluate Frozen Decision Rule
    t3_by_id = {r["model_id"]: r for r in tab3_results}
    t4_by_id = {r["model_id"]: r for r in tab4_results}

    sig_a = t3_by_id["a_main_mkt"]["significant_5pct_two_sided"]
    sig_b1 = t3_by_id["b1_food_1f"]["significant_5pct_two_sided"]
    sig_c2 = t3_by_id["c2_mkt_4_earn_dummies"]["significant_5pct_two_sided"]

    secondary_sigs = [
        r["significant_5pct_two_sided"]
        for r in tab3_results
        if r["model_id"] != "a_main_mkt"
    ] + [r["significant_5pct_two_sided"] for r in tab4_results]
    any_secondary_sig = any(secondary_sigs)

    if not sig_a and not any_secondary_sig:
        verdict_phrase = "no detectable effect"
    elif not sig_a and any_secondary_sig:
        verdict_phrase = "no detectable effect in the main test; secondary results differ"
    elif sig_a and (not sig_b1 or not sig_c2):
        verdict_phrase = "significant in the main test, but not robust"
    else:
        verdict_phrase = "significant in the main test and robust across (b1) and (c2)"

    # Save CSV
    out_csv = OUT_DIR / "dole_event_results.csv"
    pd.DataFrame(csv_rows).to_csv(out_csv, index=False, float_format="%.8f")

    # Save deterministic Form 20-F share-count & Feb 8 close dollar conversion + chronology reference CSV
    feb8_close = float(df_b_idx.loc["2024-02-08", "close"])
    shares_20f = 94929179
    mkt_cap_feb8 = feb8_close * shares_20f
    ci95_low_exact = float(t3_by_id["a_main_mkt"]["ci95_low"])
    ci95_high_exact = float(t3_by_id["a_main_mkt"]["ci95_high"])
    car_a_exact = float(t3_by_id["a_main_mkt"]["car"])
    val_rows = [
        {
            "metric_id": "shares_outstanding_fy2023_20f",
            "value": float(shares_20f),
            "unit": "shares",
            "source_citation": "Dole plc FY 2023 Form 20-F (0001857475-24-000021, filed 2024-03-28), Cover Page (as of 2023-12-31) & Item 7.A (as of 2024-02-29)",
        },
        {
            "metric_id": "feb8_2024_close_price",
            "value": feb8_close,
            "unit": "USD_per_share",
            "source_citation": "data/file_b_dole_prices_dec27_2023_feb29_2024.csv (date=2024-02-08, Day -1)",
        },
        {
            "metric_id": "feb8_2024_market_cap_usd",
            "value": mkt_cap_feb8,
            "unit": "USD",
            "source_citation": "94,929,179 shares * $11.00 close on 2024-02-08",
        },
        {
            "metric_id": "feb8_2024_market_cap_usd_millions",
            "value": mkt_cap_feb8 / 1e6,
            "unit": "USD_millions",
            "source_citation": "94,929,179 shares * $11.00 / 1e6",
        },
        {
            "metric_id": "ci95_low_per_share_usd_exact",
            "value": ci95_low_exact * feb8_close,
            "unit": "USD_per_share",
            "source_citation": "ci95_low (-0.03078874) * $11.00",
        },
        {
            "metric_id": "ci95_low_total_usd_exact",
            "value": ci95_low_exact * mkt_cap_feb8,
            "unit": "USD",
            "source_citation": "ci95_low (-0.03078874) * $1,044,220,969",
        },
        {
            "metric_id": "ci95_low_total_usd_millions_exact",
            "value": (ci95_low_exact * mkt_cap_feb8) / 1e6,
            "unit": "USD_millions",
            "source_citation": "ci95_low (-0.03078874) * $1,044.220969M",
        },
        {
            "metric_id": "ci95_low_total_usd_millions_from_rounded_3_08pct",
            "value": (-0.0308 * mkt_cap_feb8) / 1e6,
            "unit": "USD_millions",
            "source_citation": "-0.0308 * $1,044.220969M",
        },
        {
            "metric_id": "ci95_high_total_usd_millions_exact",
            "value": (ci95_high_exact * mkt_cap_feb8) / 1e6,
            "unit": "USD_millions",
            "source_citation": "ci95_high (+0.05711444) * $1,044.220969M",
        },
        {
            "metric_id": "car_0_plus1_total_usd_millions_exact",
            "value": (car_a_exact * mkt_cap_feb8) / 1e6,
            "unit": "USD_millions",
            "source_citation": "car (+0.01316285) * $1,044.220969M",
        },
        {
            "metric_id": "fresh_vegetables_contract_enterprise_value_usd_millions",
            "value": 293.0,
            "unit": "USD_millions",
            "source_citation": "Dole plc Form 6-K (2024-03-28, 0001857475-24-000019) & FY 2023 Form 20-F",
        },
        {
            "metric_id": "rizo_lopez_jan11_initial_cases",
            "value": 344.0,
            "unit": "cases",
            "source_citation": "Opened FDA recall notice (2024-01-11, Batch 4DW-23318)",
        },
        {
            "metric_id": "fda_feb6_outbreak_illnesses",
            "value": 26.0,
            "unit": "persons",
            "source_citation": "Opened FDA outbreak investigation page (2024-02-06)",
        },
        {
            "metric_id": "fda_feb6_outbreak_hospitalizations",
            "value": 23.0,
            "unit": "persons",
            "source_citation": "Opened FDA outbreak investigation page (2024-02-06)",
        },
        {
            "metric_id": "fda_feb6_outbreak_deaths",
            "value": 2.0,
            "unit": "persons",
            "source_citation": "Opened FDA outbreak investigation page (2024-02-06)",
        },
        {
            "metric_id": "fda_master_table_other_downstream_recalls",
            "value": 17.0,
            "unit": "recalls",
            "source_citation": "Opened FDA master Rizo-Lopez recall list (17 others plus Dole across Feb 7-14, 2024)",
        },
    ]
    pd.DataFrame(val_rows).to_csv(OUT_DIR / "dole_valuation_and_chronology_inputs.csv", index=False, float_format="%.8f")

    # Save Plot
    out_png = OUT_DIR / "dole_car_plot.png"
    make_car_plot(
        plot_df=plot_df,
        daily_ar_by_model=daily_ar_by_model,
        models=models,
        primary_a=t3_by_id["a_main_mkt"],
        secondary_a=t4_by_id["a_main_mkt"],
        verdict_phrase=verdict_phrase,
        meta_a=meta_a,
        out_png=out_png,
    )

    now_ct = dt.datetime.now(dt.timezone.utc).astimezone(ZoneInfo("America/Chicago"))
    summary_out = {
        "generated_ct": now_ct.strftime("%Y-%m-%d %H:%M:%S CT"),
        "verified_protocol_sha256": freeze_rec["protocol_sha256"],
        "decision_rule_verdict_phrase": verdict_phrase,
        "primary_main_test_a": t3_by_id["a_main_mkt"],
        "table3_primary_car_0_plus1": tab3_results,
        "table4_secondary_car_minus1_0": tab4_results,
        "table5_empirical_tails": tab5_records,
    }
    out_json = OUT_DIR / "dole_event_summary.json"
    out_json.write_text(json.dumps(summary_out, indent=2), encoding="utf-8")

    print("=== Phase 2 Frozen Event Study Complete (DOLE) ===")
    print(f"Verified Frozen Protocol SHA-256: {freeze_rec['protocol_sha256']}")
    print(f"Decision-Rule Exact Wording: \"{verdict_phrase}\"")
    print("\n--- Table 2: Daily Arithmetic (Days -3 to +2, Main OLS Model a) ---")
    df_out = pd.DataFrame(csv_rows)
    t2_a = df_out[(df_out["table_id"] == "Table2_Daily_Arithmetic") & (df_out["model_id"] == "a_main_mkt")]
    for _, r in t2_a.iterrows():
        print(
            f"  {r['window_or_date']} (Day {int(r['relative_day']):+d}): "
            f"Close=${r['close']:.2f} (Prev=${r['prev_close']:.2f}) | "
            f"R_DOLE={100*r['r_dole']:+.2f}% | R_mkt={100*r['r_mkt']:+.2f}% | R_food={100*r['r_food']:+.2f}% | "
            f"Pred(a)={100*r['pred_return']:+.2f}% | AR(a)={100*r['ar']:+.2f}% (SE={100*r['se_ar']:.2f}%, t={r['t_stat_ar']:+.2f}, p={r['p_two_sided_ar']:.4f}) | "
            f"Vol={int(r['volume']):,} ({r['vol_ratio_vs_mean_565926']:.2f}x mean)"
        )

    print("\n--- Table 3: Primary CAR[0,+1] (Fri 2024-02-09 & Mon 2024-02-12) ---")
    for r in tab3_results:
        print(
            f"  {r['model_name']}: AR(0)={100*r['ar_day1']:+.2f}%, AR(+1)={100*r['ar_day2']:+.2f}% -> "
            f"CAR[0,+1]={100*r['car']:+.2f}% | SE={100*r['se_car']:.2f}% | "
            f"5% Cutoff=+/-{100*r['sig_cutoff_5pct_actual']:.2f}% | 80% MDE=+/-{100*r['mde_80pct_actual']:.2f}% | "
            f"95% CI=[{100*r['ci95_low']:+.2f}%, {100*r['ci95_high']:+.2f}%] | t={r['t_stat']:+.2f} | p={r['p_two_sided']:.4f}"
        )

    print("\n--- Table 4: Secondary Backward Shift CAR[-1,0] (Thu 2024-02-08 & Fri 2024-02-09) ---")
    for r in tab4_results:
        print(
            f"  {r['model_name']}: AR(-1)={100*r['ar_day1']:+.2f}%, AR(0)={100*r['ar_day2']:+.2f}% -> "
            f"CAR[-1,0]={100*r['car']:+.2f}% | SE={100*r['se_car']:.2f}% | "
            f"5% Cutoff=+/-{100*r['sig_cutoff_5pct_actual']:.2f}% | 80% MDE=+/-{100*r['mde_80pct_actual']:.2f}% | "
            f"95% CI=[{100*r['ci95_low']:+.2f}%, {100*r['ci95_high']:+.2f}%] | t={r['t_stat']:+.2f} | p={r['p_two_sided']:.4f}"
        )


if __name__ == "__main__":
    main()

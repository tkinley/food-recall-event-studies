"""
Phase 2 Out-of-Sample Event-Window Analysis — Fresh Del Monte Produce Inc. (NYSE: FDP in 2022 / DMC, CIK 0001047340)

Strictly applies the FROZEN File A (`N = 220`, `2021-05-28` to `2022-04-11`) fitted parameters
out-of-sample to File B (`2022-04-12` to `2022-06-03`) WITHOUT refitting.

Models evaluated:
  (a)  Main OLS Market Model: R_FDP = alpha + beta_mkt * R_mkt + e
  (b1) Food-Sector 1-Factor Benchmark: R_FDP = alpha + beta_food * R_food + e
  (b2) 2-Factor (Market + File-A-Orthogonalized Food Products): R_FDP = alpha + beta_mkt * R_mkt + beta_food_orth * R_food_orth + e
  (c)  Market Model + Earnings Dummy (D_earn = 0 on May 24-26): R_FDP = alpha + beta_mkt * R_mkt + delta_earn * D_earn + e

Outputs:
  - Detailed console audit including raw arithmetic hand-check for May 24, May 25, and May 26
  - outputs/fdp_event_results.csv
  - outputs/fdp_car_plot.png (2-panel publication-grade figure: cumulative AR [-5,+5] + daily volume vs File A ADTV)
"""

from __future__ import annotations

import pathlib

import matplotlib.pyplot as plt
import matplotlib.ticker as mtick
from matplotlib.patches import Patch
import numpy as np
import pandas as pd
from scipy import stats
import statsmodels.api as sm

ROOT = pathlib.Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data"
OUT_DIR = ROOT / "outputs"

CEO_MAY26_SHARES = 19_361
CEO_MAY27_SHARES = 639


class FrozenOLSModel:
    """Holds File A (`N = 220`) frozen OLS estimates and computes exact out-of-sample forecast inference."""

    def __init__(
        self,
        model_id: str,
        model_name: str,
        y_a: np.ndarray,
        X_a: np.ndarray,
        feature_names: list[str],
    ) -> None:
        self.model_id = model_id
        self.model_name = model_name
        self.feature_names = feature_names
        self.n_obs, self.k_params = X_a.shape
        self.df_resid = self.n_obs - self.k_params

        res = sm.OLS(y_a, X_a).fit()
        self.params = np.asarray(res.params, dtype=float)
        self.bse = np.asarray(res.bse, dtype=float)
        self.r2 = float(res.rsquared)
        self.resid_a = np.asarray(res.resid, dtype=float)

        self.s2 = float(np.sum(self.resid_a**2) / self.df_resid)
        self.s = float(np.sqrt(self.s2))
        self.xtx_inv = np.linalg.inv(X_a.T @ X_a)
        self.t_crit_95 = float(stats.t.ppf(0.975, df=self.df_resid))

        # 110 non-overlapping 2-day residual sums on File A
        self.non_overlap_2d_a = self.resid_a.reshape(self.n_obs // 2, 2).sum(axis=1)

    def evaluate_window(self, y_b_sub: np.ndarray, X_b_sub: np.ndarray) -> dict:
        """Evaluate 1-day or L-day abnormal return sum with exact forecast-error variance."""
        L = len(y_b_sub)
        pred_daily = X_b_sub @ self.params
        ar_daily = y_b_sub - pred_daily

        ar_sum = float(np.sum(ar_daily))
        pred_sum = float(np.sum(pred_daily))
        raw_sum = float(np.sum(y_b_sub))

        x_sum = np.sum(X_b_sub, axis=0)
        cov_term = float(x_sum @ self.xtx_inv @ x_sum.T)
        var_forecast = self.s2 * (float(L) + cov_term)
        se_forecast = float(np.sqrt(var_forecast))

        t_stat = ar_sum / se_forecast
        p_val = float(2.0 * (1.0 - stats.t.cdf(abs(t_stat), df=self.df_resid)))
        ci_low = ar_sum - self.t_crit_95 * se_forecast
        ci_high = ar_sum + self.t_crit_95 * se_forecast

        # Empirical quantile comparison only meaningful for 2-day sums (L == 2)
        if L == 2:
            emp_cdf_pct = float(100.0 * np.mean(self.non_overlap_2d_a <= ar_sum))
            emp_abs_exceed_pct = float(100.0 * np.mean(np.abs(self.non_overlap_2d_a) >= abs(ar_sum)))
        else:
            emp_cdf_pct = np.nan
            emp_abs_exceed_pct = np.nan

        return {
            "n_days": L,
            "raw_ret_sum": raw_sum,
            "predicted_ret_sum": pred_sum,
            "ar_or_car": ar_sum,
            "pred_cov_term": cov_term,
            "se_forecast": se_forecast,
            "t_stat": t_stat,
            "p_value_two_sided": p_val,
            "ci95_low": ci_low,
            "ci95_high": ci_high,
            "emp_2d_cdf_pct": emp_cdf_pct,
            "emp_2d_abs_exceed_pct": emp_abs_exceed_pct,
        }


def build_feature_matrix(
    df: pd.DataFrame, model_id: str, gamma_0_a: float, gamma_1_a: float
) -> np.ndarray:
    n = len(df)
    ones = np.ones(n, dtype=float)
    r_mkt = df["r_mkt"].to_numpy(dtype=float)
    r_food = df["r_food"].to_numpy(dtype=float)
    r_food_orth = r_food - (gamma_0_a + gamma_1_a * r_mkt)
    d_earn = df["d_earn"].to_numpy(dtype=float)

    if model_id == "a_main_mkt":
        return np.column_stack([ones, r_mkt])
    if model_id == "b1_food_1f":
        return np.column_stack([ones, r_food])
    if model_id == "b2_mkt_food_2f":
        return np.column_stack([ones, r_mkt, r_food_orth])
    if model_id == "c_mkt_earn":
        return np.column_stack([ones, r_mkt, d_earn])
    raise ValueError(f"Unknown model_id: {model_id}")


def make_publication_plot(
    win_df: pd.DataFrame,
    car_paths: dict[str, np.ndarray],
    main_car_01: dict,
    mean_vol_a: float,
    med_vol_a: float,
    out_png: pathlib.Path,
) -> None:
    plt.rcParams.update(
        {
            "font.family": "sans-serif",
            "font.sans-serif": ["Segoe UI", "Arial", "DejaVu Sans"],
            "axes.edgecolor": "#334155",
            "axes.linewidth": 0.85,
        }
    )

    fig, (ax1, ax2) = plt.subplots(
        2,
        1,
        figsize=(12.0, 8.0),
        dpi=300,
        sharex=True,
        gridspec_kw={"height_ratios": [1.55, 1.0], "hspace": 0.14},
    )

    x = win_df["relative_day"].to_numpy(dtype=int)
    dates_short = pd.to_datetime(win_df["date"]).dt.strftime("%b %d").tolist()
    xtick_labels = [f"Day {d:+d}\n{ds}" if d != 0 else f"Day 0\n{ds}" for d, ds in zip(x, dates_short)]

    # --- TOP PANEL: Cumulative Abnormal Return from Day -5 to Day +5 ---
    ax1.axvspan(-0.35, 1.35, color="#FEF3C7", alpha=0.72, zorder=1, label="Primary event window [0, +1] (May 25–26)")
    ax1.axhline(0.0, color="#64748B", linestyle="-", linewidth=0.9, zorder=2)

    # Vertical event guide lines
    for xv in [-2, -1, 0, 1]:
        ax1.axvline(xv, color="#CBD5E1", linestyle="--", linewidth=0.75, zorder=1)

    styles = [
        ("a_main_mkt", "(a) Main OLS Market Model", "#0F172A", "-", "o", 2.5, 6.0, 6),
        ("b1_food_1f", "(b1) Food-Sector Benchmark (1-Factor)", "#0D9488", "--", "s", 1.7, 4.8, 5),
        ("b2_mkt_food_2f", "(b2) 2-Factor (Market + Orth. Food)", "#2563EB", "-.", "D", 1.7, 4.6, 5),
        ("c_mkt_earn", "(c) Market Model + Earnings Dummy", "#C2410C", ":", "^", 1.9, 5.2, 5),
    ]

    all_vals = []
    for mid, label, color, ls, marker, lw, ms, z in styles:
        vals_pct = 100.0 * car_paths[mid]
        all_vals.extend(vals_pct.tolist())
        ax1.plot(
            x,
            vals_pct,
            label=label,
            color=color,
            linestyle=ls,
            marker=marker,
            linewidth=lw,
            markersize=ms,
            zorder=z,
        )

    y_min_data = min(all_vals)
    y_max_data = max(all_vals)
    y_span = max(4.0, y_max_data - y_min_data)
    y_low = min(-11.8, y_min_data - 0.62 * y_span)
    y_high = max(5.0, y_max_data + 0.52 * y_span)
    ax1.set_ylim(y_low, y_high)

    main_pts = 100.0 * car_paths["a_main_mkt"]
    idx_map = {int(d): i for i, d in enumerate(x)}

    # Non-overlapping staggered annotations anchored to actual data coordinates
    ax1.annotate(
        "Smucker Jif recall\n(May 20, 9:40 PM ET →\n1st session May 23)",
        xy=(-2, main_pts[idx_map[-2]]),
        xytext=(-3.65, y_low + 0.06 * (y_high - y_low)),
        fontsize=8.3,
        color="#1E293B",
        ha="center",
        va="bottom",
        bbox=dict(boxstyle="round,pad=0.3", fc="#F8FAFC", ec="#94A3B8", lw=0.75),
        arrowprops=dict(arrowstyle="->", color="#475569", lw=0.85, connectionstyle="arc3,rad=0.14"),
        zorder=8,
    )

    ax1.annotate(
        "Dole Q1 earnings pre-open;\nFDP recall 6:00 PM ET (after close)",
        xy=(-1, main_pts[idx_map[-1]]),
        xytext=(-0.85, y_low + 0.08 * (y_high - y_low)),
        fontsize=8.3,
        color="#1E293B",
        ha="center",
        va="bottom",
        bbox=dict(boxstyle="round,pad=0.3", fc="#F8FAFC", ec="#94A3B8", lw=0.75),
        arrowprops=dict(arrowstyle="->", color="#475569", lw=0.85, connectionstyle="arc3,rad=-0.10"),
        zorder=8,
    )

    ax1.annotate(
        "Day 0 (May 25):\n1st FDP recall session\n& FDA notice posted",
        xy=(0, main_pts[idx_map[0]]),
        xytext=(-0.15, y_high - 0.12 * (y_high - y_low)),
        fontsize=8.3,
        fontweight="semibold",
        color="#78350F",
        ha="center",
        va="top",
        bbox=dict(boxstyle="round,pad=0.3", fc="#FFFBEB", ec="#D97706", lw=0.85),
        arrowprops=dict(arrowstyle="->", color="#B45309", lw=0.9, connectionstyle="arc3,rad=-0.08"),
        zorder=8,
    )

    ax1.annotate(
        "Day +1 (May 26):\nCEO buys 19,361 sh\n(Form 4 public May 31)",
        xy=(1, main_pts[idx_map[1]]),
        xytext=(2.65, y_low + 0.10 * (y_high - y_low)),
        fontsize=8.3,
        color="#1E293B",
        ha="center",
        va="bottom",
        bbox=dict(boxstyle="round,pad=0.3", fc="#FFF7ED", ec="#EA580C", lw=0.8),
        arrowprops=dict(arrowstyle="->", color="#C2410C", lw=0.85, connectionstyle="arc3,rad=0.12"),
        zorder=8,
    )

    # Summary box for primary CAR[0,+1]
    summary_txt = (
        f"Primary Result — Main OLS CAR[0,+1] (May 25–26):\n"
        f"CAR[0,+1] = {100*main_car_01['ar_or_car']:+.2f}%  "
        f"(95% CI: [{100*main_car_01['ci95_low']:+.2f}%, {100*main_car_01['ci95_high']:+.2f}%])\n"
        f"t(218) = {main_car_01['t_stat']:+.2f}, two-sided p = {main_car_01['p_value_two_sided']:.3f}"
    )
    ax1.text(
        0.985,
        0.955,
        summary_txt,
        transform=ax1.transAxes,
        fontsize=8.6,
        va="top",
        ha="right",
        bbox=dict(boxstyle="round,pad=0.4", fc="#FFFFFF", ec="#0F172A", lw=0.95, alpha=0.96),
        zorder=9,
    )

    ax1.set_ylabel("Cumulative Abnormal Return from Day -5 (%)", fontsize=10, fontweight="semibold", color="#0F172A")
    ax1.yaxis.set_major_formatter(mtick.PercentFormatter(decimals=1))
    ax1.grid(axis="y", linestyle=":", color="#CBD5E1", linewidth=0.7, zorder=0)
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)
    ax1.legend(loc="upper left", frameon=True, facecolor="#FFFFFF", edgecolor="#CBD5E1", fontsize=8.2)
    ax1.set_title(
        "Fresh Del Monte Produce Inc. (NYSE: FDP / DMC) — May 2022 Jif-Related Recall Event Window",
        fontsize=12.2,
        fontweight="bold",
        color="#0F172A",
        pad=11,
    )

    # --- BOTTOM PANEL: Daily Trading Volume vs File A ADTV ---
    ax2.axvspan(-0.35, 1.35, color="#FEF3C7", alpha=0.55, zorder=1)

    vols_k = win_df["volume"].to_numpy(dtype=float) / 1_000.0
    bar_colors = ["#1E3A8A" if d in (0, 1) else "#94A3B8" for d in x]
    bars = ax2.bar(x, vols_k, width=0.56, color=bar_colors, edgecolor="#1E293B", linewidth=0.65, zorder=3)

    # Overlay CEO May 26 purchase (19.361k shares) on Day +1 bar
    ceo_k = CEO_MAY26_SHARES / 1_000.0
    may26_vol = float(win_df.loc[win_df["relative_day"] == 1, "volume"].iloc[0])
    ceo_pct_may26 = 100.0 * CEO_MAY26_SHARES / may26_vol
    ax2.bar(
        [1],
        [ceo_k],
        width=0.56,
        color="#F59E0B",
        edgecolor="#78350F",
        hatch="///",
        linewidth=0.75,
        zorder=4,
    )

    ax2.axhline(
        mean_vol_a / 1_000.0,
        color="#0F172A",
        linestyle="--",
        linewidth=1.2,
        zorder=5,
        label=f"File A Mean ADTV ({mean_vol_a/1000:.1f}k sh)",
    )
    ax2.axhline(
        med_vol_a / 1_000.0,
        color="#475569",
        linestyle=":",
        linewidth=1.15,
        zorder=5,
        label=f"File A Median Volume ({med_vol_a/1000:.1f}k sh)",
    )

    # Value labels above event-window volume bars
    for d_val, b in zip(x, bars):
        h = b.get_height()
        if d_val in (-2, -1, 0, 1):
            y_lbl = h + max(vols_k) * 0.03 if d_val != 1 else max(h + max(vols_k) * 0.03, (med_vol_a / 1_000.0) + 6.0)
            ax2.text(
                b.get_x() + b.get_width() / 2.0,
                y_lbl,
                f"{h:.1f}k",
                ha="center",
                va="bottom",
                fontsize=8.2,
                fontweight="semibold" if d_val in (0, 1) else "normal",
                color="#0F172A",
                bbox=dict(boxstyle="round,pad=0.12", fc="#FFFFFF", ec="none", alpha=0.88),
                zorder=6,
            )

    ax2.set_ylim(0, max(max(vols_k) * 1.62, (mean_vol_a / 1_000.0) * 1.8))
    ax2.set_ylabel("Daily Volume (Thousands)", fontsize=10, fontweight="semibold", color="#0F172A")
    ax2.set_xticks(x)
    ax2.set_xticklabels(xtick_labels, fontsize=8.6)
    ax2.grid(axis="y", linestyle=":", color="#CBD5E1", linewidth=0.7, zorder=0)
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)

    handles2, labels2 = ax2.get_legend_handles_labels()
    handles2.extend(
        [
            Patch(facecolor="#1E3A8A", edgecolor="#1E293B", label="Event window [0, +1] volume"),
            Patch(
                facecolor="#F59E0B",
                edgecolor="#78350F",
                hatch="///",
                label=f"CEO May 26 purchase (19.4k sh = {ceo_pct_may26:.1f}% of Day +1 vol)",
            ),
        ]
    )
    ax2.legend(handles=handles2, loc="upper right", frameon=True, facecolor="#FFFFFF", edgecolor="#CBD5E1", fontsize=8.1)

    fig.savefig(out_png, dpi=300, bbox_inches="tight", facecolor="#FFFFFF")
    plt.close(fig)


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    est_a = pd.read_csv(DATA_DIR / "file_a_estimation_220_merged.csv")
    file_b = pd.read_csv(DATA_DIR / "file_b_window_37_merged.csv")

    assert len(est_a) == 220 and est_a["date"].max() == "2022-04-11"
    assert len(file_b) == 37 and file_b["date"].min() == "2022-04-12" and file_b["date"].max() == "2022-06-03"

    # Frozen File A auxiliary orthogonalization regression: R_food = gamma_0 + gamma_1 * R_mkt + u
    aux_a = sm.OLS(
        est_a["r_food"].to_numpy(dtype=float),
        sm.add_constant(est_a["r_mkt"].to_numpy(dtype=float)),
    ).fit()
    gamma_0_a = float(aux_a.params[0])
    gamma_1_a = float(aux_a.params[1])

    est_a["r_food_orth"] = est_a["r_food"] - (gamma_0_a + gamma_1_a * est_a["r_mkt"])
    file_b["r_food_orth"] = file_b["r_food"] - (gamma_0_a + gamma_1_a * file_b["r_mkt"])

    y_a = est_a["ret_total"].to_numpy(dtype=float)

    model_specs = [
        ("a_main_mkt", "(a) Main OLS Market Model", ["alpha", "beta_mkt"]),
        ("b1_food_1f", "(b1) Food-Sector Benchmark (1-Factor)", ["alpha", "beta_food"]),
        ("b2_mkt_food_2f", "(b2) 2-Factor (Market + Orth. Food)", ["alpha", "beta_mkt", "beta_food_orth"]),
        ("c_mkt_earn", "(c) Market Model + Earnings Dummy (D_earn)", ["alpha", "beta_mkt", "delta_earn"]),
    ]

    frozen_models: dict[str, FrozenOLSModel] = {}
    for mid, mname, fnames in model_specs:
        X_a = build_feature_matrix(est_a, mid, gamma_0_a, gamma_1_a)
        frozen_models[mid] = FrozenOLSModel(mid, mname, y_a, X_a, fnames)

    # Pre-event File A volume baselines
    mean_vol_a = float(est_a["volume"].mean())
    med_vol_a = float(est_a["volume"].median())

    # Helper to extract subset of File B and evaluate all 4 models
    rows_out: list[dict] = []

    def record_window(section: str, label: str, sub_df: pd.DataFrame) -> dict[str, dict]:
        y_sub = sub_df["ret_total"].to_numpy(dtype=float)
        vol_sum = int(sub_df["volume"].sum())
        ceo_sh = 0
        if "2022-05-26" in sub_df["date"].values and len(sub_df) == 1:
            ceo_sh = CEO_MAY26_SHARES
        elif "2022-05-27" in sub_df["date"].values and len(sub_df) == 1:
            ceo_sh = CEO_MAY27_SHARES
        elif "2022-05-26" in sub_df["date"].values and len(sub_df) == 2:
            ceo_sh = CEO_MAY26_SHARES

        res_by_model: dict[str, dict] = {}
        for mid, mname, _ in model_specs:
            fm = frozen_models[mid]
            X_sub = build_feature_matrix(sub_df, mid, gamma_0_a, gamma_1_a)
            ev = fm.evaluate_window(y_sub, X_sub)
            res_by_model[mid] = ev

            sec_coef = float(fm.params[2]) if len(fm.params) > 2 else np.nan
            rows_out.append(
                {
                    "section": section,
                    "window_label": label,
                    "start_date": str(sub_df["date"].iloc[0]),
                    "end_date": str(sub_df["date"].iloc[-1]),
                    "relative_day_start": int(sub_df["relative_day"].iloc[0]),
                    "relative_day_end": int(sub_df["relative_day"].iloc[-1]),
                    "n_days": ev["n_days"],
                    "model_id": mid,
                    "model_name": mname,
                    "df_resid": fm.df_resid,
                    "file_a_alpha": float(fm.params[0]),
                    "file_a_beta_primary": float(fm.params[1]),
                    "file_a_coef_secondary": sec_coef,
                    "file_a_s": fm.s,
                    "raw_ret_fdp": ev["raw_ret_sum"],
                    "bench_r_mkt": float(sub_df["r_mkt"].sum()),
                    "bench_r_food": float(sub_df["r_food"].sum()),
                    "bench_r_food_orth": float(sub_df["r_food_orth"].sum()),
                    "predicted_ret": ev["predicted_ret_sum"],
                    "ar_or_car": ev["ar_or_car"],
                    "pred_cov_term_x_xtxinv_x": ev["pred_cov_term"],
                    "se_forecast": ev["se_forecast"],
                    "t_stat": ev["t_stat"],
                    "p_value_two_sided": ev["p_value_two_sided"],
                    "ci95_low": ev["ci95_low"],
                    "ci95_high": ev["ci95_high"],
                    "file_a_nonoverlap_2d_cdf_pct": ev["emp_2d_cdf_pct"],
                    "file_a_nonoverlap_2d_abs_exceed_pct": ev["emp_2d_abs_exceed_pct"],
                    "volume_shares": vol_sum,
                    "volume_ratio_to_file_a_mean": (vol_sum / ev["n_days"]) / mean_vol_a,
                    "ceo_shares_bought": ceo_sh,
                    "ceo_pct_of_window_volume": 100.0 * ceo_sh / vol_sum if ceo_sh > 0 else 0.0,
                }
            )
        return res_by_model

    # 1. Primary CAR[0,+1] (May 25-26, 2022)
    sub_01 = file_b[file_b["relative_day"].isin([0, 1])].copy()
    res_01 = record_window("Primary_CAR_0_1", "CAR[0,+1] (2022-05-25 to 2022-05-26)", sub_01)

    # 2. Secondary Timing Check CAR[-1,0] (May 24-25, 2022; Day 0 = May 24)
    sub_m10 = file_b[file_b["relative_day"].isin([-1, 0])].copy()
    res_m10 = record_window("Secondary_CAR_m1_0", "CAR[-1,0] (2022-05-24 to 2022-05-25)", sub_m10)

    # 3. Daily ARs from Day -5 (2022-05-18) to Day +5 (2022-06-02)
    win_m5_p5 = file_b[(file_b["relative_day"] >= -5) & (file_b["relative_day"] <= 5)].copy().reset_index(drop=True)
    daily_ar_by_model: dict[str, list[float]] = {mid: [] for mid, _, _ in model_specs}

    for _, drow in win_m5_p5.iterrows():
        rday = int(drow["relative_day"])
        ddate = str(drow["date"])
        d_sub = win_m5_p5[win_m5_p5["date"] == ddate].copy()
        d_res = record_window("Daily_AR_m5_to_p5", f"Day {rday:+d} ({ddate})" if rday != 0 else f"Day 0 ({ddate})", d_sub)
        for mid in daily_ar_by_model:
            daily_ar_by_model[mid].append(d_res[mid]["ar_or_car"])

    car_paths = {mid: np.cumsum(np.array(ars, dtype=float)) for mid, ars in daily_ar_by_model.items()}

    # Save results CSV
    out_csv = OUT_DIR / "fdp_event_results.csv"
    results_df = pd.DataFrame(rows_out)
    results_df.to_csv(out_csv, index=False, float_format="%.8f")

    # Generate publication-grade 2-panel plot
    out_png = OUT_DIR / "fdp_car_plot.png"
    make_publication_plot(
        win_df=win_m5_p5,
        car_paths=car_paths,
        main_car_01=res_01["a_main_mkt"],
        mean_vol_a=mean_vol_a,
        med_vol_a=med_vol_a,
        out_png=out_png,
    )

    # --- PRINT FULL AUDITABLE CONSOLE SUMMARY & HAND-CHECK ARITHMETIC ---
    print("=" * 96)
    print("PHASE 2 EVENT-WINDOW RESULTS & HAND-CHECK ARITHMETIC (FROZEN FILE A PARAMETERS)")
    print("=" * 96)
    print(f"Frozen File A Orthogonalization: R_food_orth = R_food - ({gamma_0_a:+.8f} + {gamma_1_a:.8f} * R_mkt)")
    print()

    audit_days = file_b[file_b["date"].isin(["2022-05-23", "2022-05-24", "2022-05-25", "2022-05-26", "2022-05-27"])].copy()
    print("--- 1. Raw Price, Volume, and Benchmark Inputs (May 23 to May 27, 2022) ---")
    for _, r in audit_days.iterrows():
        v = int(r["volume"])
        ceo_note = ""
        if r["date"] == "2022-05-26":
            ceo_note = f"  <-- CEO bought 19,361 sh = {100*CEO_MAY26_SHARES/v:.2f}% of May 26 vol"
        elif r["date"] == "2022-05-27":
            ceo_note = f"  <-- CEO bought 639 sh = {100*CEO_MAY27_SHARES/v:.2f}% of May 27 vol"
        print(
            f"  {r['date']} (Day {int(r['relative_day']):+d}): "
            f"PrevClose=${r['prev_close']:.2f} -> Close=${r['close']:.2f} (Div=${r['dividend']:.2f}) | "
            f"R_FDP={100*r['ret_total']:+.4f}% ({r['ret_total']:+.8f}) | "
            f"R_mkt={100*r['r_mkt']:+.4f}% | R_food={100*r['r_food']:+.4f}% | R_food_orth={100*r['r_food_orth']:+.4f}% | "
            f"Vol={v:,} ({v/mean_vol_a:.2f}x File A mean, {v/med_vol_a:.2f}x median){ceo_note}"
        )

    print("\n--- 2. Hand-Check Daily Arithmetic for May 24 (Day -1), May 25 (Day 0), and May 26 (Day +1) ---")
    three_days = file_b[file_b["date"].isin(["2022-05-24", "2022-05-25", "2022-05-26"])].copy()
    for mid, mname, _ in model_specs:
        fm = frozen_models[mid]
        print(f"\nModel {mname} (df={fm.df_resid}, s={100*fm.s:.4f}%):")
        print(f"  Frozen params: {dict(zip(fm.feature_names, [round(float(p), 8) for p in fm.params]))}")
        ars_3 = {}
        for _, r in three_days.iterrows():
            d_df = three_days[three_days["date"] == r["date"]]
            X_1 = build_feature_matrix(d_df, mid, gamma_0_a, gamma_1_a)
            ev1 = fm.evaluate_window(d_df["ret_total"].to_numpy(dtype=float), X_1)
            ars_3[r["date"]] = ev1["ar_or_car"]
            print(
                f"    {r['date']} (Day {int(r['relative_day']):+d}): "
                f"R_FDP = {100*r['ret_total']:+.4f}% | Pred = {100*ev1['predicted_ret_sum']:+.4f}% | "
                f"AR = {100*ev1['ar_or_car']:+.4f}% (SE={100*ev1['se_forecast']:.4f}%, t={ev1['t_stat']:+.3f}, p={ev1['p_value_two_sided']:.4f})"
            )
        check_01 = ars_3["2022-05-25"] + ars_3["2022-05-26"]
        check_m10 = ars_3["2022-05-24"] + ars_3["2022-05-25"]
        e01 = res_01[mid]
        em10 = res_m10[mid]
        assert abs(check_01 - e01["ar_or_car"]) < 1e-12
        assert abs(check_m10 - em10["ar_or_car"]) < 1e-12
        print(
            f"    ==> CAR[0,+1]  (May 25+26) = {100*ars_3['2022-05-25']:+.4f}% + {100*ars_3['2022-05-26']:+.4f}% = "
            f"{100*e01['ar_or_car']:+.4f}% | SE={100*e01['se_forecast']:.4f}% (x'inv(X'X)x={e01['pred_cov_term']:.6f}) | "
            f"t={e01['t_stat']:+.3f} (p={e01['p_value_two_sided']:.4f}) | "
            f"95% CI=[{100*e01['ci95_low']:+.2f}%, {100*e01['ci95_high']:+.2f}%] | "
            f"File A 2d CDF={e01['emp_2d_cdf_pct']:.1f}% (|S|>=|CAR|: {e01['emp_2d_abs_exceed_pct']:.1f}%)"
        )
        print(
            f"    ==> CAR[-1,0]  (May 24+25) = {100*ars_3['2022-05-24']:+.4f}% + {100*ars_3['2022-05-25']:+.4f}% = "
            f"{100*em10['ar_or_car']:+.4f}% | SE={100*em10['se_forecast']:.4f}% (x'inv(X'X)x={em10['pred_cov_term']:.6f}) | "
            f"t={em10['t_stat']:+.3f} (p={em10['p_value_two_sided']:.4f}) | "
            f"95% CI=[{100*em10['ci95_low']:+.2f}%, {100*em10['ci95_high']:+.2f}%] | "
            f"File A 2d CDF={em10['emp_2d_cdf_pct']:.1f}% (|S|>=|CAR|: {em10['emp_2d_abs_exceed_pct']:.1f}%)"
        )

    print("\n--- 3. Cumulative AR Trajectory Day -5 (2022-05-18) to Day +5 (2022-06-02) [Main OLS] ---")
    for idx, r in win_m5_p5.iterrows():
        print(
            f"  Day {int(r['relative_day']):+d} ({r['date']}): "
            f"R_FDP={100*r['ret_total']:+.2f}% | R_mkt={100*r['r_mkt']:+.2f}% | "
            f"AR_main={100*daily_ar_by_model['a_main_mkt'][idx]:+.2f}% | "
            f"Cum_CAR[-5,t]={100*car_paths['a_main_mkt'][idx]:+.2f}% | Vol={int(r['volume']):,}"
        )

    print(f"\nSaved CSV:  {out_csv}")
    print(f"Saved Plot: {out_png}")


if __name__ == "__main__":
    main()

"""
Check this repository. Run from anywhere: python verify_results.py

1. The locked protocols still match their SHA-256 codes.
2. The headline numbers in the README and the comparison memo match the results files.
3. If the price data has been downloaded, refit both models from scratch and compare.
4. If the analysis scripts have been rerun, compare their full output with the published copies.
"""

from __future__ import annotations

import hashlib
import pathlib

import numpy as np
import pandas as pd
from scipy import stats

ROOT = pathlib.Path(__file__).resolve().parent

DOLE_LOCK = "38eb78ae63d9597ebf5d053e551c8c6ca4282c12e63e1d575fee1765769b354e"
SJM_LOCK = "a4e24c40937de4bf07d0716833d7c4daa04757c05ab9a296adacf57fda581532"
LOCKS = {
    "DOLE_Case_Study/DOLE-Project-Note-and-Draft-Protocol.md": DOLE_LOCK,
    "DOLE_Case_Study/backups/DOLE_Protocol_FROZEN.md": DOLE_LOCK,
    "SJM_Case_Study/SJM-Project-Note-and-Draft-Protocol.md": SJM_LOCK,
    "SJM_Case_Study/backups/SJM_Protocol_FROZEN.md": SJM_LOCK,
    "SJM_Case_Study/backups/SJM_Protocol_pre_FileA.md":
        "5e55c7cfab7a7d4c169bd2e5838d67bc149f9e4229b1d19daf5b286d975a472f",
}

# case: (results file name, event-period data file)
CASES = {
    "FDP": ("fdp_event_results", "file_b_window_37_merged.csv"),
    "DOLE": ("dole_event_results", "file_b_merged_44_sessions.csv"),
    "SJM": ("sjm_event_results", "file_b_merged_36_sessions.csv"),
}
MODELS = {"a_main_mkt": "r_mkt", "b1_food_1f": "r_food"}

# Two-day abnormal return and p-value as printed in the README and comparison memo.
HEADLINES = {
    ("FDP", "a_main_mkt"): ("+4.85%", "0.067"),
    ("FDP", "b1_food_1f"): ("+6.86%", "0.004"),
    ("DOLE", "a_main_mkt"): ("+1.32%", "0.556"),
    ("DOLE", "b1_food_1f"): ("+1.84%", "0.422"),
    ("SJM", "a_main_mkt"): ("+0.07%", "0.969"),
    ("SJM", "b1_food_1f"): ("-2.96%", "0.032"),
}

failures: list[str] = []


def check(ok: bool, label: str) -> None:
    print(("  ok    " if ok else "  FAIL  ") + label)
    if not ok:
        failures.append(label)


def primary_results(case: str) -> pd.DataFrame:
    """Two-day window [0,+1], ordinary least squares, one row per model."""
    df = pd.read_csv(ROOT / f"{case}_Case_Study" / "outputs" / f"{CASES[case][0]}_public.csv")
    if case == "FDP":
        df = df[df["section"] == "Primary_CAR_0_1"].rename(
            columns={"ar_or_car": "car", "se_forecast": "se_car", "p_value_two_sided": "p_two_sided"}
        )
    else:
        df = df[df["table_id"] == "Table3_Primary_CAR_0_plus1"]
        if "estimator" in df:
            df = df[df["estimator"] == "OLS"]
    return df.set_index("model_id")[["car", "se_car", "ci95_low", "ci95_high", "p_two_sided"]].astype(float)


def refit(case: str, factor: str) -> dict[str, float]:
    """Fit on the 220 estimation days only, then predict days 0 and +1 without refitting."""
    data = ROOT / f"{case}_Case_Study" / "data"
    est = pd.read_csv(data / "file_a_estimation_220_merged.csv")
    ev = pd.read_csv(data / CASES[case][1])
    ev = ev[ev["relative_day"].isin([0, 1])]
    assert len(est) == 220 and len(ev) == 2
    x = np.column_stack([np.ones(220), est[factor]])
    xtx_inv = np.linalg.inv(x.T @ x)
    beta = xtx_inv @ x.T @ est["ret_total"].to_numpy()
    resid = est["ret_total"].to_numpy() - x @ beta
    df_resid = 220 - 2
    s2 = resid @ resid / df_resid
    x_sum = np.array([2.0, ev[factor].sum()])
    car = ev["ret_total"].sum() - x_sum @ beta
    se = np.sqrt(s2 * (2 + x_sum @ xtx_inv @ x_sum))  # forecast error, incl. parameter uncertainty
    half = stats.t.ppf(0.975, df_resid) * se
    return {"car": car, "se_car": se, "ci95_low": car - half, "ci95_high": car + half,
            "p_two_sided": 2 * stats.t.sf(abs(car / se), df_resid)}


def main() -> None:
    print("1. Protocol lock codes")
    for rel, code in LOCKS.items():
        check(hashlib.sha256((ROOT / rel).read_bytes()).hexdigest() == code, rel)

    print("2. Headline numbers against the results files")
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    memo = (ROOT / "Case_Comparison" / "Three_Case_Comparison_Memo.md").read_text(encoding="utf-8")
    for (case, model), (car, p) in HEADLINES.items():
        row = primary_results(case).loc[model]
        same = f"{row['car'] * 100:+.2f}%" == car and f"{row['p_two_sided']:.3f}" == p
        check(same and all(v in text for v in (car, p) for text in (readme, memo)), f"{case} {model}: {car}, p {p}")

    print("3. Refit from downloaded prices")
    for case in CASES:
        if not (ROOT / f"{case}_Case_Study" / "data" / CASES[case][1]).exists():
            print(f"  skip  {case}: price data not downloaded")
            continue
        for model, factor in MODELS.items():
            new, old = refit(case, factor), primary_results(case).loc[model]
            gap = max(abs(new[k] - old[k]) for k in new)
            check(gap < 1e-6, f"{case} {model}: largest gap {gap:.1e}")

    print("4. Rerun output against the published copies")
    for case, (name, _) in CASES.items():
        out = ROOT / f"{case}_Case_Study" / "outputs"
        if not (out / f"{name}.csv").exists():
            print(f"  skip  {case}: analysis not rerun")
            continue
        pub = pd.read_csv(out / f"{name}_public.csv")
        full = pd.read_csv(out / f"{name}.csv")[pub.columns]
        try:
            pd.testing.assert_frame_equal(full, pub, check_exact=False, rtol=0, atol=1e-6)
            check(True, f"{case}: {len(pub)} rows match")
        except AssertionError as err:
            check(False, f"{case}: {str(err).splitlines()[0]}")

    if failures:
        raise SystemExit(f"\n{len(failures)} check(s) failed")
    print("\nAll checks passed")


if __name__ == "__main__":
    main()

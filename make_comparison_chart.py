"""Draw comparison_chart.png from the published results files."""

from __future__ import annotations

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from verify_results import ROOT, primary_results

INK, MUTED, GRID = "#191919", "#666666", "#e4e4e4"
MODELS = [("a_main_mkt", "Compared with the U.S. market", "#257de0", "o", 0.17),
          ("b1_food_1f", "Compared with food stocks", "#f47230", "s", -0.17)]
CASES = [("FDP", "Fresh Del Monte", "May 25–26, 2022"),
         ("DOLE", "Dole", "Feb 9 and 12, 2024"),
         ("SJM", "J.M. Smucker (Jif)", "May 23–24, 2022")]


def main() -> None:
    plt.rcParams["font.family"] = ["DejaVu Sans"]
    fig, ax = plt.subplots(figsize=(9, 5), dpi=200)
    fig.subplots_adjust(left=0.215, right=0.955, top=0.735, bottom=0.17)
    ax.set_xlim(-8, 14)
    ax.set_ylim(-0.55, 2.55)
    ax.axvline(0, color=MUTED, lw=1.2, zorder=1)
    for i, (case, name, dates) in enumerate(CASES):
        y = 2 - i
        res = primary_results(case) * 100
        ax.text(-0.025, y + 0.09, name, transform=ax.get_yaxis_transform(), ha="right", va="center",
                fontsize=10.5, color=INK, weight="bold")
        ax.text(-0.025, y - 0.13, dates, transform=ax.get_yaxis_transform(), ha="right", va="center",
                fontsize=8.5, color=MUTED)
        for model, label, color, marker, dy in MODELS:
            r = res.loc[model]
            ax.plot([r["ci95_low"], r["ci95_high"]], [y + dy] * 2, color=color, lw=2, solid_capstyle="round", zorder=2)
            ax.plot(r["car"], y + dy, marker=marker, ms=9, color=color, mec="white", mew=1.5, ls="none", zorder=3,
                    label=label if i == 0 else None)
            ax.text(r["ci95_high"] + 0.35, y + dy, f"{r['car']:+.2f}%", va="center", fontsize=9.5, color=INK)
    ax.set_yticks([])
    ax.set_xticks([-5, 0, 5, 10], ["-5%", "0", "+5%", "+10%"])
    ax.tick_params(axis="x", length=0, labelsize=9, colors=MUTED)
    ax.grid(axis="x", color=GRID, lw=0.8)
    ax.set_axisbelow(True)
    for side in ax.spines.values():
        side.set_visible(False)
    ax.set_xlabel("Two-day return, minus what the model predicted", fontsize=9, color=MUTED, labelpad=8)
    fig.text(0.03, 0.945, "Three food recalls: the answer depends on the comparison", fontsize=14, weight="bold",
             color=INK, va="center")
    fig.text(0.03, 0.888, "Bars are 95% confidence intervals. A bar that crosses zero means no statistically "
             "detectable move.", fontsize=9.5, color=MUTED, va="center")
    fig.legend(loc="upper left", bbox_to_anchor=(0.022, 0.86), ncol=2, frameon=False, fontsize=9.5,
               labelcolor=INK, handletextpad=0.3, columnspacing=1.8)
    fig.text(0.03, 0.03, "Kinley Tenzin. Returns computed from Yahoo Finance prices and Kenneth French "
             "market and food-industry returns.", fontsize=7.5, color=MUTED)
    fig.savefig(ROOT / "comparison_chart.png", facecolor="white")
    print("wrote comparison_chart.png")


if __name__ == "__main__":
    main()

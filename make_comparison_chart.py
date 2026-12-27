"""Draw comparison_chart.svg from the published results files.

Each dot is what the stock did over two trading days, minus what the model expected.
The grey zone is the range the test cannot tell apart from normal ups and downs
(the 5% significance cutoff, plus or minus). All drawings are original.
"""

from __future__ import annotations

from verify_results import ROOT, primary_results

INK, MUTED, LINE, ZONE = "#141a17", "#5c665f", "#e2e5df", "#dfe4dd"
BETTER, WORSE, SAME = "#00866f", "#c2431a", "#6d776f"
FONT = "Inter, 'Segoe UI', system-ui, -apple-system, 'Helvetica Neue', Arial, sans-serif"
SPAN = 8.0  # the scale runs from -8% to +8%

# Original flat drawings on a 120 x 96 canvas.
SNACK = """<rect x="4" y="16" width="112" height="70" rx="15" fill="#a9cdbf"/><rect x="9" y="21" width="102" height="60" rx="11" fill="#fff"/>
<g transform="translate(37 41) rotate(-16)"><path d="M-21 -9A22 22 0 0 0 21 -9Z" fill="#dc4a2e"/><path d="M-17.500 -9A18.500 18.500 0 0 0 17.500 -9Z" fill="#fff1cf"/><ellipse cx="-3.500" cy="-3.500" rx="1.600" ry="3" fill="#7a4a22" transform="rotate(18 -3.500 -3.500)"/><ellipse cx="3.500" cy="-3.500" rx="1.600" ry="3" fill="#7a4a22" transform="rotate(-18 3.500 -3.500)"/></g>
<g transform="translate(41 64) rotate(6)"><path d="M-21 -9A22 22 0 0 0 21 -9Z" fill="#c93d24"/><path d="M-17.500 -9A18.500 18.500 0 0 0 17.500 -9Z" fill="#ffecc2"/><ellipse cx="-3.500" cy="-3.500" rx="1.600" ry="3" fill="#7a4a22" transform="rotate(18 -3.500 -3.500)"/><ellipse cx="3.500" cy="-3.500" rx="1.600" ry="3" fill="#7a4a22" transform="rotate(-18 3.500 -3.500)"/></g>
<circle cx="87" cy="51" r="20" fill="#dfe8e3"/><circle cx="87" cy="51" r="16.500" fill="#c4833f"/><path d="M76 53q5 -10 12 -4t10 -3" fill="none" stroke="#e6b780" stroke-width="3.500" stroke-linecap="round"/><path d="M80 60q5 3 11 0" fill="none" stroke="#a96a2c" stroke-width="2.500" stroke-linecap="round"/>"""
SALAD = """<path d="M30 50q-8 -20 10 -24q4 -14 20 -8q14 -10 24 4q16 2 8 28z" fill="#5da653"/><path d="M36 50q-2 -16 12 -18q8 -12 20 -2q14 -2 14 20z" fill="#7cc06a"/>
<path d="M50 48q2 -12 8 -18M70 48q0 -10 -4 -16" fill="none" stroke="#4d9146" stroke-width="2" stroke-linecap="round"/>
<circle cx="82" cy="41" r="8" fill="#e2553d"/><circle cx="79.500" cy="38.500" r="2" fill="#f59a86"/><circle cx="37" cy="44" r="6.500" fill="#e2553d"/>
<rect x="50" y="37" width="9" height="7" rx="2" fill="#fffaf0" transform="rotate(-14 54 40)"/><rect x="66" y="32" width="8" height="7" rx="2" fill="#fffaf0" transform="rotate(18 70 35)"/><rect x="62" y="43" width="8" height="6" rx="2" fill="#fff4dc"/>
<path d="M20 49H100Q98 82 60 84Q22 82 20 49Z" fill="#fff"/><path d="M20 49H100Q99.500 56 97 62H23Q20.500 56 20 49Z" fill="#dfeae4"/><rect x="16" y="46" width="88" height="6" rx="3" fill="#fff"/>"""
JAR = """<rect x="32" y="26" width="56" height="60" rx="11" fill="#b9763a"/><rect x="32" y="26" width="56" height="60" rx="11" fill="#fff" opacity=".08"/><path d="M38 34v44" stroke="#dba068" stroke-width="4" stroke-linecap="round" opacity=".8"/>
<rect x="29" y="12" width="62" height="16" rx="5" fill="#2f4a5a"/><path d="M39 16v8M49 16v8M59 16v8M69 16v8M79 16v8" stroke="#4d6b7c" stroke-width="2.500" stroke-linecap="round"/>
<rect x="32" y="42" width="56" height="30" fill="#fff8ea"/><g transform="rotate(-28 60 57)"><circle cx="53" cy="57" r="7.500" fill="#d9a566"/><circle cx="66" cy="57" r="8.500" fill="#d9a566"/><rect x="54" y="51.500" width="11" height="11" fill="#d9a566"/><path d="M50 55q2 -2 4 0M50 59.500q2 -2 4 0M64 54q2.500 -2 5 0M64 59.500q2.500 -2 5 0" fill="none" stroke="#a87433" stroke-width="1.500" stroke-linecap="round"/></g>"""

CASES = [
    ("FDP", "Fresh Del Monte", "Supplier’s peanut butter in snack packs", "May 2022", SNACK, "#e3f0ea"),
    ("DOLE", "Dole", "Supplier’s cheese in salad kits", "February 2024", SALAD, "#e8f0dc"),
    ("SJM", "J.M. Smucker", "Jif peanut butter, from its own plant", "May 2022", JAR, "#f8ead6"),
]
MODELS = [("a_main_mkt", "vs the U.S. market"), ("b1_food_1f", "vs food stocks")]


def reading(case: str, model: str) -> tuple[float, float]:
    """(what the stock did minus what was expected, edge of the normal zone), in percent."""
    r = primary_results(case).loc[model] * 100
    return r["car"], (r["ci95_high"] - r["ci95_low"]) / 2


def verdict(car: float, zone: float) -> tuple[str, str, str]:
    if abs(car) <= zone:
        return "Within normal range", SAME, "="
    return ("Better than expected", BETTER, "▲") if car > 0 else ("Worse than expected", WORSE, "▼")


def pct(v: float) -> str:
    return f"{v:+.2f}%".replace("-", "−")


def meter(x: float, y: float, w: float, label: str, car: float, zone: float) -> str:
    at = lambda v: x + (v + SPAN) / (2 * SPAN) * w
    text, color, mark = verdict(car, zone)
    ty = y + 40
    lo, hi = sorted((at(0), at(car)))
    return f"""<text x="{x}" y="{y + 4}" font-size="17" font-weight="600" fill="{MUTED}">{label}</text>
<text x="{x + w}" y="{y + 8}" font-size="27" font-weight="800" fill="{color if mark != '=' else INK}" text-anchor="end">{pct(car)}</text>
<line x1="{x}" x2="{x + w}" y1="{ty}" y2="{ty}" stroke="{LINE}" stroke-width="2" stroke-linecap="round"/>
<rect x="{at(-zone):.1f}" y="{ty - 14}" width="{at(zone) - at(-zone):.1f}" height="28" rx="14" fill="{ZONE}"/>
<line x1="{at(0):.1f}" x2="{at(0):.1f}" y1="{ty - 14}" y2="{ty + 14}" stroke="#fff" stroke-width="3"/>
<rect x="{lo:.1f}" y="{ty - 2.5}" width="{hi - lo:.1f}" height="5" fill="{color}"/>
<circle cx="{at(car):.1f}" cy="{ty}" r="10" fill="{color}" stroke="#fff" stroke-width="3"/>
<text x="{x}" y="{ty + 41}" font-size="18" font-weight="700" fill="{color}">{mark}&#160; {text}</text>"""


def main() -> None:
    width, height, card, gap, left = 1200, 744, 360, 24, 36
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" height="{height}" '
           f'font-family="{FONT}" role="img" aria-label="Two-day stock moves after three food recalls. Compared with the '
           'whole U.S. market, all three are within the normal range. Compared with food stocks, Fresh Del Monte did '
           'better than expected, Dole was within the normal range, and J.M. Smucker did worse.">',
           f'<rect width="{width}" height="{height}" rx="20" fill="#f4f4f1"/>',
           f'<text x="{left}" y="62" font-size="33" font-weight="800" fill="{INK}" letter-spacing="-.6">'
           'Same three recalls. Two comparisons. Different answers.</text>',
           f'<rect x="{left}" y="84" width="46" height="20" rx="10" fill="{ZONE}"/>',
           f'<text x="{left + 58}" y="100" font-size="19" fill="{MUTED}">Normal ups and downs. A dot inside this zone '
           'could be an ordinary two days for the stock.</text>']
    for i, (case, name, what, when, art, tint) in enumerate(CASES):
        x, y = left + i * (card + gap), 128
        out.append(f'<rect x="{x}" y="{y}" width="{card}" height="546" rx="18" fill="#fff"/>'
                   f'<path d="M{x} {y + 138}V{y + 18}a18 18 0 0 1 18 -18h{card - 36}a18 18 0 0 1 18 18v120z" fill="{tint}"/>'
                   f'<svg x="{x + 102}" y="{y + 6}" width="156" height="125" viewBox="0 0 120 96">{art}</svg>'
                   f'<text x="{x + 26}" y="{y + 180}" font-size="27" font-weight="800" fill="{INK}" letter-spacing="-.3">{name}</text>'
                   f'<text x="{x + 26}" y="{y + 205}" font-size="16" fill="{MUTED}">{what}</text>'
                   f'<text x="{x + 26}" y="{y + 227}" font-size="16" fill="{MUTED}">{when}</text>')
        for j, (model, label) in enumerate(MODELS):
            out.append(meter(x + 26, y + 270 + j * 132, card - 52, label, *reading(case, model)))
        out.append(f'<line x1="{x + 26}" x2="{x + card - 26}" y1="{y + 370}" y2="{y + 370}" stroke="{LINE}"/>'
                   f'<text x="{x + 26}" y="{y + 522}" font-size="15" fill="{MUTED}">← worse</text>'
                   f'<text x="{x + card - 26}" y="{y + 522}" font-size="15" fill="{MUTED}" text-anchor="end">better →</text>')
    for y, line in ((704, "Each number is the two-day return minus what the model expected. The zone is the 5% significance cutoff;"),
                    (725, "being inside it does not prove the recall had no effect. Data: Yahoo Finance, Kenneth French. Kinley Tenzin, 2026.")):
        out.append(f'<text x="{left}" y="{y}" font-size="15" fill="{MUTED}">{line}</text>')
    out.append("</svg>")
    (ROOT / "comparison_chart.svg").write_text("\n".join(out) + "\n", encoding="utf-8", newline="\n")
    print("wrote comparison_chart.svg")


if __name__ == "__main__":
    main()

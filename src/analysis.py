"""Global CO2 emissions: who emits, how it changed, and who has decoupled growth from emissions.

Run:  python -m src.analysis   (downloads the data first if missing)
Outputs go to reports/: figures, decoupling.csv, summary.md
"""
from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from src.download_data import DATA_PATH, main as download

ROOT = Path(__file__).resolve().parents[1]
REPORTS = ROOT / "reports"
FIG = REPORTS / "figures"

INK, INK_2, GRID = "#191919", "#666666", "#e6e6e6"
# Validated categorical palette in fixed order
SERIES = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17", "#6a4ce2", "#ec4647"]
SOURCE = "Source: Our World in Data / Global Carbon Project"

MAJOR = ["China", "United States", "European Union (27)", "India", "Russia", "Japan"]


def style(ax, grid_axis="y") -> None:
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    for s in ("left", "bottom"):
        ax.spines[s].set_color(INK_2)
    ax.tick_params(colors=INK_2)
    ax.title.set_color(INK)
    ax.xaxis.label.set_color(INK_2)
    ax.yaxis.label.set_color(INK_2)
    if grid_axis:
        ax.grid(axis=grid_axis, color=GRID, lw=0.8)
        ax.set_axisbelow(True)


def save(fig, name: str) -> None:
    fig.text(0.01, 0.01, SOURCE, fontsize=7, color=INK_2)
    fig.tight_layout(rect=(0, 0.03, 1, 1))
    fig.savefig(FIG / name, dpi=150)
    plt.close(fig)


def label_line_ends(ax, series: dict[str, pd.Series], min_gap: float) -> None:
    """Direct-label line ends, nudging labels upwards so they never overlap."""
    ends = sorted((s.dropna().iloc[-1], name, s.dropna().index[-1]) for name, s in series.items())
    last_y = -np.inf
    for y, name, x in ends:
        y_lab = max(y, last_y + min_gap)
        last_y = y_lab
        ax.annotate(name, (x, y_lab), xytext=(6, 0), textcoords="offset points",
                    fontsize=8, color=INK, va="center", annotation_clip=False)


def load() -> tuple[pd.DataFrame, pd.DataFrame, int]:
    if not DATA_PATH.exists():
        download()
    df = pd.read_csv(DATA_PATH)
    world = df[df.country == "World"].set_index("year")
    latest = int(world.co2.dropna().index.max())
    # Real countries have a 3-letter ISO code; aggregates have none or start with OWID_
    countries = df[df.iso_code.notna() & ~df.iso_code.fillna("").str.startswith("OWID")]
    return df, countries, latest


def main() -> None:
    FIG.mkdir(parents=True, exist_ok=True)
    df, countries, latest = load()
    world = df[df.country == "World"].set_index("year")

    # ---- 1. World emissions by source ------------------------------------
    fuels = [("coal_co2", "Coal"), ("oil_co2", "Oil"), ("gas_co2", "Gas"),
             ("cement_co2", "Cement"), ("flaring_co2", "Flaring"), ("other_industry_co2", "Other industry")]
    w = world.loc[1900:latest, [c for c, _ in fuels]].fillna(0) / 1000  # Gt
    fig, ax = plt.subplots(figsize=(9, 4.5))
    ax.stackplot(w.index, w.T.values, labels=[n for _, n in fuels], colors=SERIES[:6],
                 edgecolor="white", linewidth=0.3)
    ax.set_title(f"World fossil CO2 emissions by source, 1900-{latest} (billion tonnes)")
    ax.set_xlim(1900, latest)
    ax.legend(loc="upper left", frameon=False, ncol=2, labelcolor=INK, fontsize=8)
    for yr, txt in [(1945, "WWII ends"), (2009, "Financial crisis"), (2020, "COVID-19")]:
        ax.annotate(txt, (yr, w.loc[yr].sum()), xytext=(-18, 22), textcoords="offset points",
                    ha="center", fontsize=7, color=INK_2, arrowprops=dict(arrowstyle="-", color=INK_2, lw=0.6))
    style(ax)
    save(fig, "world_by_source.png")

    # ---- 2. Major emitters over time -------------------------------------
    piv = df[df.country.isin(MAJOR)].pivot(index="year", columns="country", values="co2").loc[1990:latest] / 1000
    fig, ax = plt.subplots(figsize=(9, 4.6))
    for i, c in enumerate(MAJOR):
        ax.plot(piv.index, piv[c], color=SERIES[i], lw=2)
    label_line_ends(ax, {("EU-27" if c.startswith("European") else c): piv[c] for c in MAJOR}, min_gap=0.35)
    ax.set_xlim(1990, latest + 6)
    ax.set_xticks(range(1990, latest + 1, 5))
    ax.set_ylim(bottom=0)
    ax.set_title(f"Annual fossil CO2 emissions of the largest emitters, 1990-{latest} (billion tonnes)")
    style(ax)
    save(fig, "major_emitters.png")

    # ---- 3. Total vs per-capita (latest year) ----------------------------
    cur = countries[countries.year == latest].dropna(subset=["co2"])
    top10 = cur.nlargest(10, "co2").set_index("country")
    world_pc = world.loc[latest, "co2_per_capita"]
    pc = top10.co2_per_capita.sort_values()
    fig, ax = plt.subplots(figsize=(8, 4.4))
    bars = ax.barh(pc.index, pc.values, color=SERIES[0], height=0.6)
    ax.bar_label(bars, fmt="%.1f", fontsize=8, color=INK, padding=2)
    ax.axvline(world_pc, color=INK_2, ls="--", lw=1)
    ax.text(world_pc, len(pc) - 0.4, f" world average {world_pc:.1f} t", color=INK_2, fontsize=8)
    ax.set_xlabel("Tonnes of CO2 per person")
    ax.set_title(f"Per-person emissions of the 10 largest emitters, {latest}")
    style(ax, grid_axis="x")
    save(fig, "per_capita_top10.png")

    # ---- 4. Historical responsibility -------------------------------------
    cum = cur.set_index("country").cumulative_co2.dropna()
    world_cum = world.loc[latest, "cumulative_co2"]
    share_cum = (cum / world_cum * 100).nlargest(10).sort_values()
    share_now = (cur.set_index("country").co2 / world.loc[latest, "co2"] * 100).reindex(share_cum.index)
    fig, ax = plt.subplots(figsize=(8, 4.6))
    y = np.arange(len(share_cum))
    h = 0.38
    b1 = ax.barh(y + h / 2 + 0.01, share_cum.values, h, color=SERIES[0], label="Share of all CO2 since 1750")
    b2 = ax.barh(y - h / 2 - 0.01, share_now.values, h, color=SERIES[1], label=f"Share of {latest} emissions")
    for b in (b1, b2):
        ax.bar_label(b, fmt="%.1f%%", fontsize=7, color=INK, padding=2)
    ax.set_yticks(y, share_cum.index)
    ax.set_xlabel("% of world total")
    ax.set_title("Historical vs current share of global CO2")
    ax.legend(frameon=False, loc="lower right", labelcolor=INK, fontsize=8)
    style(ax, grid_axis="x")
    save(fig, "historical_vs_current.png")

    # ---- 5. Decoupling: GDP up, CO2 down ---------------------------------
    gdp_last = int(countries.dropna(subset=["gdp"]).year.max())
    base = 2005
    sub = countries[countries.year.isin([base, gdp_last])].pivot(
        index="country", columns="year", values=["co2", "gdp", "population"])
    big = sub[("population", gdp_last)] > 10e6
    dec = pd.DataFrame({
        "co2_change_pct": (sub[("co2", gdp_last)] / sub[("co2", base)] - 1) * 100,
        "gdp_change_pct": (sub[("gdp", gdp_last)] / sub[("gdp", base)] - 1) * 100,
    })[big].dropna()
    dec["decoupled"] = (dec.co2_change_pct < 0) & (dec.gdp_change_pct > 0)
    dec.sort_values("co2_change_pct").round(1).to_csv(REPORTS / "decoupling.csv")
    n_dec, n_all = int(dec.decoupled.sum()), len(dec)

    show = ["United Kingdom", "Germany", "United States", "France", "China", "India"]
    idx = countries[countries.country.isin(show) & countries.year.between(base, gdp_last)]
    fig, axes = plt.subplots(2, 3, figsize=(10, 5.6), sharey=True)
    for ax, c in zip(axes.flat, show):
        d = idx[idx.country == c].set_index("year")
        ax.plot(d.index, d.gdp / d.loc[base, "gdp"] * 100, color=SERIES[0], lw=2, label="GDP")
        ax.plot(d.index, d.co2 / d.loc[base, "co2"] * 100, color=SERIES[1], lw=2, label="CO2")
        ax.axhline(100, color=INK_2, lw=0.6)
        ax.set_title(c, fontsize=10)
        style(ax)
    axes.flat[0].legend(frameon=False, labelcolor=INK, fontsize=8)
    fig.suptitle(f"GDP and CO2 indexed to {base} = 100: rich economies cut CO2 while growing; "
                 "China and India still raise CO2, but more slowly than GDP",
                 color=INK, fontsize=11)
    save(fig, "decoupling.png")

    # ---- Summary --------------------------------------------------------
    wc = world.co2
    growth_90 = (wc[latest] / wc[1990] - 1) * 100
    china, us, india = (cur.set_index("country").loc[c] for c in ("China", "United States", "India"))
    record = "a record high" if wc[latest] >= wc.max() else f"below the {int(wc.idxmax())} peak"
    eu = df[(df.country == "European Union (27)") & (df.year == latest)].iloc[0]
    vs = ("more than the US and EU-27 combined" if china.co2 > us.co2 + eu.co2
          else "the largest of any country")
    lines = [
        "# Results summary (auto-generated by src/analysis.py)",
        "",
        f"- World fossil CO2 in {latest}: **{wc[latest]/1000:.1f} billion tonnes**, "
        f"{growth_90:+.0f}% since 1990 and {record}. (The latest year is the Global Carbon Project's preliminary estimate.)",
        f"- Coal remains the largest source ({world.loc[latest, 'coal_co2']/wc[latest]*100:.0f}% of {latest} emissions), "
        f"followed by oil ({world.loc[latest, 'oil_co2']/wc[latest]*100:.0f}%) and gas ({world.loc[latest, 'gas_co2']/wc[latest]*100:.0f}%).",
        f"- China emits {china.share_global_co2:.0f}% of the world total, {vs} "
        f"(US {us.share_global_co2:.0f}%, EU-27 {eu.share_global_co2:.0f}%), but per person ({china.co2_per_capita:.1f} t) it is still below the US ({us.co2_per_capita:.1f} t).",
        f"- India is the third-largest emitter ({india.share_global_co2:.0f}%) yet emits {india.co2_per_capita:.1f} t per person, "
        f"under half the world average of {world_pc:.1f} t.",
        f"- The US is responsible for {cum['United States']/world_cum*100:.0f}% of all CO2 emitted since 1750, "
        f"the largest historical share of any country.",
        f"- Between {base} and {gdp_last}, **{n_dec} of {n_all}** countries with over 10 million people "
        f"grew their economy while cutting CO2 emissions.",
    ]
    (REPORTS / "summary.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()

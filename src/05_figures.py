# 05_figures.py  (all members: the graphs for the report)
#
# Reads the result tables that 02, 03 and 04 wrote and saves one PNG per graph in reports/figures/.
# It does not compute any new results: every number comes from a table in output/tables/.
#
# Run from the repo's top folder, AFTER 02, 03 and 04:   python src/05_figures.py
#
#   Part 1 - the data:     funds per year, fund returns minus SPY
#   Part 2 - the market:   tech vs SPY, tech's share of the market's return
#            (Richard's 4 charts from 02 stay in reports/figures/market/)
#   Part 3 - the results:  beating SPY, alpha by year, boom vs bust, tech factor,
#                          winners next year, luck, dot-com vs AI alpha
import os

import matplotlib
matplotlib.use("Agg")                     # save files only, no pop-up windows
import matplotlib.pyplot as plt           # noqa: E402
from matplotlib.patches import Patch      # noqa: E402  (colored boxes for legends)
import pandas as pd                       # noqa: E402

TABLES = "output/tables/"
FIGURES = "reports/figures/"
os.makedirs(FIGURES, exist_ok=True)

need = [TABLES + "m5_luck.csv", TABLES + "market/benchmark_annual.csv"]
if not os.path.exists(need[0]) or not os.path.exists(need[1]):
    raise SystemExit("Run 02_market.py, 03_regressions.py and 04_persistence.py first.")

# Colors. The same thing always gets the same color in every graph.
DOTCOM = "#257de0"     # blue   = dot-com era
AI = "#f47230"         # orange = AI era
GRAY = "#8c8c8c"       # gray   = the yardstick (SPY, or what luck alone would give)
BOOM = "#00b894"       # aqua
BUST = "#6a4ce2"       # violet
TURNING = "#f2a600"    # yellow (2000, the turning year)
CAPM = "#6a4ce2"
FF3 = "#00b894"
FF3TECH = "#f2a600"
TECH = "#008a17"       # green  = tech stocks

# quiet grid and axes, so the data stands out
plt.rcParams["axes.spines.top"] = False
plt.rcParams["axes.spines.right"] = False
plt.rcParams["axes.grid"] = True
plt.rcParams["axes.axisbelow"] = True
plt.rcParams["grid.color"] = "#e6e6e6"
plt.rcParams["axes.edgecolor"] = "#999999"
plt.rcParams["font.size"] = 10


def save(fig, name, caption):
    # one line under the graph that says what it shows, then save it
    fig.text(0.5, 0.015, caption, ha="center", fontsize=9, color="#555555", wrap=True)
    fig.tight_layout(rect=[0, 0.07, 1, 1])
    fig.savefig(FIGURES + name, dpi=150)
    plt.close(fig)
    print("saved", FIGURES + name)


# ======================= Part 1: the data =======================

# ---------- 1a: how many funds we have each year ----------
beat = pd.read_csv(TABLES + "m1_share_beating.csv")
colors = [DOTCOM if era == "dotcom" else AI for era in beat["era"]]

fig, ax = plt.subplots(figsize=(9, 4.5))
bars = ax.bar(beat["year"].astype(str), beat["n_funds"], color=colors)
ax.bar_label(bars, fontsize=8)
ax.set_title("Part 1a. Number of funds with a full year of returns")
ax.set_xlabel("Year")
ax.set_ylabel("Funds")
ax.legend(handles=[Patch(color=DOTCOM, label="Dot-com era"), Patch(color=AI, label="AI era")],
          frameon=False)
save(fig, "part1_funds_per_year.png",
     "Funds with all 12 monthly returns in the year. The dot-com era has fewer funds because only "
     "funds still alive today are in the data (survivorship).")

# ---------- 1b: fund return minus SPY, every fund-year ----------
fy = pd.read_csv(TABLES + "m1_fund_year_excess.csv")
fy["excess_pct"] = (fy["excess"] * 100).clip(-50, 60)    # very big values go in the end bins
bins = range(-50, 65, 5)

fig, ax = plt.subplots(figsize=(9, 4.5))
dot = fy[fy["era"] == "dotcom"]["excess_pct"]
ai = fy[fy["era"] == "ai"]["excess_pct"]
ax.hist(dot, bins=bins, weights=[100 / len(dot)] * len(dot),   # weights: bars show % of fund-years
        histtype="step", linewidth=2, color=DOTCOM,
        label="Dot-com (" + str(len(dot)) + " fund-years)")
ax.hist(ai, bins=bins, weights=[100 / len(ai)] * len(ai),
        histtype="step", linewidth=2, color=AI,
        label="AI (" + str(len(ai)) + " fund-years)")
ax.axvline(0, color="#333333", linewidth=1)
ax.set_title("Part 1b. Fund return minus SPY return, one value per fund per year")
ax.set_xlabel("Fund return minus SPY (%)")
ax.set_ylabel("Fund-years in each 5-point bin (%)")
ax.legend(frameon=False)
save(fig, "part1_excess_return_distribution.png",
     "Left of the black line = the fund lost to SPY that year. Values below -50% or above +60% "
     "are counted in the end bins.")


# ======================= Part 2: the market =======================
annual = pd.read_csv(TABLES + "market/benchmark_annual.csv")
annual = annual.sort_values("year")
labels = annual["year"].astype(str).tolist()
labels[-1] = labels[-1] + "*"                       # 2026 is a partial year
x = list(range(len(annual)))
gap = (annual["year"] <= 2002).sum() - 0.5          # where the dot-com era ends

# ---------- 2a: tech vs SPY each year ----------
fig, ax = plt.subplots(figsize=(10, 4.5))
ax.bar([i - 0.2 for i in x], annual["benchmark_return"] * 100, width=0.38, color=GRAY, label="SPY")
ax.bar([i + 0.2 for i in x], annual["tech_return"] * 100, width=0.38, color=TECH,
       label="Tech stocks (French Business Equipment)")
ax.axhline(0, color="#333333", linewidth=1)
ax.axvline(gap, color="#999999", linestyle="--", linewidth=1)
ax.set_xticks(x)
ax.set_xticklabels(labels)
ax.set_title("Part 2a. Tech stocks vs SPY: yearly return")
ax.set_xlabel("Year  (* 2026 = January to September)")
ax.set_ylabel("Return (%)")
ax.legend(frameon=False)
save(fig, "part2_tech_vs_spy.png",
     "Each year: SPY (gray) next to tech stocks (green). Bars below 0 are losing years.")

# ---------- 2b: how much of the market's return came from tech ----------
colors = [DOTCOM if era == "dotcom" else AI for era in annual["era"]]
fig, ax = plt.subplots(figsize=(10, 4.5))
bars = ax.bar(x, annual["tech_share_of_market_return"] * 100, color=colors)
ax.bar_label(bars, fmt="%.0f%%", fontsize=8)
ax.axvline(gap, color="#999999", linestyle="--", linewidth=1)
ax.set_xticks(x)
ax.set_xticklabels(labels)
ax.set_title("Part 2b. Share of the whole US market's return that came from tech stocks")
ax.set_xlabel("Year  (* 2026 = January to September)")
ax.set_ylabel("Tech's share (%)")
ax.legend(handles=[Patch(color=DOTCOM, label="Dot-com era"), Patch(color=AI, label="AI era")],
          frameon=False)
save(fig, "part2_tech_share_of_market.png",
     "Tech's weight x tech's return, divided by the market's return. In down years (2000-02, 2022) "
     "it is tech's share of the LOSS.")


# ======================= Part 3: the results =======================

# ---------- 3a: share of funds beating SPY each year (Method 1) ----------
phase_colors = {"boom": BOOM, "bust": BUST, "turning": TURNING}
colors = [phase_colors[p] for p in beat["phase"]]
fig, ax = plt.subplots(figsize=(9, 4.5))
bars = ax.bar(beat["year"].astype(str), beat["share_beating"] * 100, color=colors)
ax.bar_label(bars, fmt="%.0f%%", fontsize=8)
ax.axhline(50, color="#333333", linestyle="--", linewidth=1)
ax.set_title("Part 3a. Share of funds that beat SPY (after fees)")
ax.set_xlabel("Year")
ax.set_ylabel("Funds beating SPY (%)")
ax.set_ylim(0, 100)
ax.legend(handles=[Patch(color=BOOM, label="Boom year"),
                   Patch(color=TURNING, label="Turning year (2000)"),
                   Patch(color=BUST, label="Bust year")], frameon=False, loc="upper right")
save(fig, "part3_share_beating_spy.png",
     "Dashed line = half the funds. Above it, most funds beat SPY that year; below it, most lost.")

# ---------- 3b: average alpha each year, three models (Method 2) ----------
alpha = pd.read_csv(TABLES + "m2_mean_alpha_by_year.csv")
x = list(range(len(alpha)))
fig, ax = plt.subplots(figsize=(10, 4.5))
ax.bar([i - 0.27 for i in x], alpha["mean_alpha_capm"] * 100, width=0.25, color=CAPM, label="CAPM")
ax.bar(x, alpha["mean_alpha_ff3"] * 100, width=0.25, color=FF3, label="Fama-French 3")
ax.bar([i + 0.27 for i in x], alpha["mean_alpha_ff3tech"] * 100, width=0.25, color=FF3TECH,
       label="Fama-French 3 + tech")
ax.axhline(0, color="#333333", linewidth=1)
ax.set_xticks(x)
ax.set_xticklabels(alpha["year"].astype(str))
ax.set_title("Part 3b. Average fund alpha each year, by model")
ax.set_xlabel("Year")
ax.set_ylabel("Average alpha (% per year)")
ax.legend(frameon=False)
save(fig, "part3_mean_alpha_by_year.png",
     "Alpha = return the model cannot explain by market, size, value (and tech) exposure. "
     "Below 0 = funds did worse than their risk predicts.")

# ---------- 3c: boom vs bust (Method 3) ----------
bb = pd.read_csv(TABLES + "m3_boom_bust.csv")
models = ["capm", "ff3", "ff3tech"]
model_names = ["CAPM", "Fama-French 3", "FF3 + tech"]
samples = [("both_eras", "Both eras", "#555555"), ("dotcom", "Dot-com", DOTCOM), ("ai", "AI", AI)]
fig, ax = plt.subplots(figsize=(9, 4.5))
for k, (sample, name, color) in enumerate(samples):
    rows = bb[bb["sample"] == sample].set_index("model").loc[models]
    xs = [i + (k - 1) * 0.27 for i in range(len(models))]
    ax.bar(xs, rows["gamma_bust_minus_boom"] * 100, width=0.25, color=color, label=name)
    ax.errorbar(xs, rows["gamma_bust_minus_boom"] * 100, yerr=rows["gamma_se"] * 2 * 100,
                fmt="none", ecolor="#333333", capsize=3, linewidth=1)
ax.axhline(0, color="#333333", linewidth=1)
ax.set_xticks(range(len(models)))
ax.set_xticklabels(model_names)
ax.set_title("Part 3c. Alpha in bust years minus alpha in boom years")
ax.set_ylabel("Bust minus boom (% per year)")
ax.legend(frameon=False)
save(fig, "part3_boom_bust_gamma.png",
     "Above 0 = funds did better in busts. Black lines = +/- 2 standard errors; "
     "if a line crosses 0, "
     "the difference is not significant. (2000 left out.)")

# ---------- 3d: does the tech factor explain boom alpha? (Method 4, H4) ----------
h4 = pd.read_csv(TABLES + "m4_h4_test.csv").set_index("sample").loc[["both_eras", "dotcom", "ai"]]
x = [0, 1, 2]
fig, ax = plt.subplots(figsize=(8, 4.5))
b1 = ax.bar([i - 0.2 for i in x], h4["mean_alpha_ff3"] * 100, width=0.38, color=FF3,
            label="Fama-French 3 (no tech)")
b2 = ax.bar([i + 0.2 for i in x], h4["mean_alpha_ff3tech"] * 100, width=0.38, color=FF3TECH,
            label="Fama-French 3 + tech")
ax.bar_label(b1, fmt="%.1f%%", fontsize=8)
ax.bar_label(b2, fmt="%.1f%%", fontsize=8)
ax.set_xticks(x)
ax.set_xticklabels(["Both eras", "Dot-com", "AI"])
ax.set_title("Part 3d. Boom-year alpha before and after adding a tech factor")
ax.set_ylabel("Average alpha (% per year)")
ax.legend(frameon=False)
explained = h4.loc["both_eras", "share_of_alpha_explained_by_tech"] * 100
save(fig, "part3_ff3_vs_ff3tech.png",
     "Only boom fund-years with positive alpha. Adding the tech factor removes about "
     + str(round(explained)) + "% of that alpha (both eras together).")

# ---------- 3e: do winners stay winners? (Method 5) ----------
wl = pd.read_csv(TABLES + "m5_winner_loser.csv")
wl = wl[wl["transition"] == "pooled"].set_index("era")
fig, ax = plt.subplots(figsize=(8, 4.5))
for k, (era, name, color) in enumerate([("dotcom", "Dot-com", DOTCOM), ("ai", "AI", AI)]):
    values = [wl.loc[era, "p_win_next_if_winner"] * 100, wl.loc[era, "p_win_next_if_loser"] * 100]
    xs = [0 + (k - 0.5) * 0.4, 1 + (k - 0.5) * 0.4]
    bars = ax.bar(xs, values, width=0.38, color=color, label=name)
    ax.bar_label(bars, fmt="%.0f%%", fontsize=8)
ax.set_xticks([0, 1])
ax.set_xticklabels(["Beat SPY this year", "Lost to SPY this year"])
ax.set_title("Part 3e. Chance of beating SPY NEXT year")
ax.set_ylabel("Beat SPY next year (%)")
ax.set_ylim(0, 100)
ax.legend(frameon=False)
save(fig, "part3_winner_loser.png",
     "If the left bar is taller than the right one, winners tend to stay winners. "
     "All years in each era pooled together.")

# ---------- 3f: more significant alphas than luck would give? (Method 5) ----------
luck = pd.read_csv(TABLES + "m5_luck.csv")
luck = luck[luck["year"] == "all_years"].set_index("era")
groups = []
actual = []
expected = []
colors = []
for era, name, color in [("dotcom", "Dot-com", DOTCOM), ("ai", "AI", AI)]:
    n = luck.loc[era, "n_tests"]
    groups = groups + [name + "\nsignificantly +", name + "\nsignificantly -"]
    actual = actual + [luck.loc[era, "n_sig_positive"], luck.loc[era, "n_sig_negative"]]
    expected = expected + [0.025 * n, 0.025 * n]       # 2.5% each side by chance at the 5% level
    colors = colors + [color, color]
x = [0, 1, 2, 3]
fig, ax = plt.subplots(figsize=(9, 4.5))
bars = ax.bar([i - 0.2 for i in x], actual, width=0.38, color=colors)
ax.bar_label(bars, fontsize=8)
ax.bar([i + 0.2 for i in x], expected, width=0.38, color=GRAY)
ax.set_xticks(x)
ax.set_xticklabels(groups)
ax.set_title("Part 3f. Fund-years with a significant Fama-French alpha: actual vs luck")
ax.set_ylabel("Fund-years")
ax.legend(handles=[Patch(color=DOTCOM, label="Actual, dot-com"),
                   Patch(color=AI, label="Actual, AI"),
                   Patch(color=GRAY, label="Expected by luck alone")], frameon=False)
save(fig, "part3_luck.png",
     "Gray = how many would look significant by pure chance (2.5% each side). "
     "A colored bar far above its gray bar is more than luck.")

# ---------- 3g: were dot-com stars also AI stars? (Method 5) ----------
cross = pd.read_csv(TABLES + "m5_cross_era.csv")
rho = cross["alpha_dotcom"].corr(cross["alpha_ai"], method="spearman")
fig, ax = plt.subplots(figsize=(7, 5.5))
ax.scatter(cross["alpha_dotcom"] * 100, cross["alpha_ai"] * 100, s=25, color="#4d4d4d", alpha=0.5,
           edgecolors="white", linewidths=0.5)
ax.axhline(0, color="#333333", linewidth=1)
ax.axvline(0, color="#333333", linewidth=1)
ax.set_title("Part 3g. Same fund, two eras: average Fama-French alpha\n"
             + str(len(cross)) + " funds, rank correlation = " + str(round(rho, 2)))
ax.set_xlabel("Average alpha in the dot-com era (% per year)")
ax.set_ylabel("Average alpha in the AI era (% per year)")
save(fig, "part3_cross_era_scatter.png",
     "Each dot is one fund alive in both eras. An upward pattern would mean dot-com stars "
     "were also AI stars.")

print("All graphs saved in", FIGURES)

import pandas as pd
import matplotlib
matplotlib.use("Agg")  # non-interactive backend so the script runs without a display
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import seaborn as sns

# load historical uk supermarket market share data
df = pd.read_csv("data/market_share.csv")

# column names for the big four incumbents and the two main discounters
BIG_FOUR = ["tesco", "sainsburys", "asda", "morrisons"]
DISCOUNTERS = ["aldi", "lidl"]
ALL_RETAILERS = BIG_FOUR + DISCOUNTERS + ["coop", "waitrose", "iceland", "other"]


# economic metrics 

def cr4(row):
    # concentration ratio of top four firms by market share
    # gives the combined share held by the four largest players
    shares = sorted([row[r] for r in ALL_RETAILERS if r != "other"], reverse=True)
    return sum(shares[:4])


def hhi(row):
    # herfindahl-hirschman index: sum of squared market shares
    # range 0-10000. below 1500 = competitive, 1500-2500 = moderate, above 2500 = concentrated
    # used by the cma when assessing mergers
    return sum((row[r] ** 2) for r in ALL_RETAILERS if r != "other")


df["cr4"] = df.apply(cr4, axis=1)
df["hhi"] = df.apply(hhi, axis=1)

# combined discounter share gives a measure of how much the challengers have grown
df["discounter_share"] = df["aldi"] + df["lidl"]

print("year-by-year metrics")
print("=" * 50)
print(df[["year", "cr4", "hhi", "discounter_share"]].to_string(index=False))
print()


# plot setup 

# use a clean seaborn theme with a neutral background
sns.set_theme(style="whitegrid", palette="tab10")
YEARS = df["year"].tolist()

fig, axes = plt.subplots(2, 2, figsize=(14, 10))
fig.suptitle("uk grocery market: concentration analysis (2015-2024)", fontsize=15, fontweight="bold", y=1.01)


# panel 1: market share over time by retailer

ax1 = axes[0, 0]
# plot each retailer except the catch-all 'other' bucket
retailers_to_plot = BIG_FOUR + DISCOUNTERS + ["coop", "waitrose", "iceland"]
colors = sns.color_palette("tab10", len(retailers_to_plot))

for retailer, color in zip(retailers_to_plot, colors):
    label = retailer.capitalize() if retailer != "sainsburys" else "Sainsbury's"
    ax1.plot(YEARS, df[retailer], marker="o", markersize=4, label=label, color=color)

ax1.set_title("market share by retailer (%)")
ax1.set_xlabel("year")
ax1.set_ylabel("market share (%)")
ax1.yaxis.set_major_formatter(mticker.FormatStrFormatter("%.1f%%"))
ax1.legend(fontsize=7, ncol=2)
ax1.set_xticks(YEARS)


# panel 2: cr4 trend 

ax2 = axes[0, 1]
ax2.plot(YEARS, df["cr4"], color="#e05c5c", marker="o", linewidth=2.5, markersize=6)
ax2.fill_between(YEARS, df["cr4"], alpha=0.12, color="#e05c5c")
ax2.set_title("cr4: four-firm concentration ratio (%)")
ax2.set_xlabel("year")
ax2.set_ylabel("combined share (%)")
ax2.yaxis.set_major_formatter(mticker.FormatStrFormatter("%.1f%%"))
ax2.set_xticks(YEARS)

# annotate start and end values so the trend is immediately legible
ax2.annotate(f"{df['cr4'].iloc[0]:.1f}%", xy=(YEARS[0], df["cr4"].iloc[0]),
             xytext=(8, -14), textcoords="offset points", fontsize=9, color="#e05c5c")
ax2.annotate(f"{df['cr4'].iloc[-1]:.1f}%", xy=(YEARS[-1], df["cr4"].iloc[-1]),
             xytext=(-28, 8), textcoords="offset points", fontsize=9, color="#e05c5c")


# panel 3: hhi trend 

ax3 = axes[1, 0]
ax3.plot(YEARS, df["hhi"], color="#5b8dd9", marker="o", linewidth=2.5, markersize=6)
ax3.fill_between(YEARS, df["hhi"], alpha=0.12, color="#5b8dd9")

# draw reference lines used by regulators to classify market structure
ax3.axhline(2500, linestyle="--", linewidth=1, color="red", label="concentrated (hhi > 2500)")
ax3.axhline(1500, linestyle="--", linewidth=1, color="orange", label="moderate (hhi > 1500)")

ax3.set_title("hhi: herfindahl-hirschman index")
ax3.set_xlabel("year")
ax3.set_ylabel("hhi")
ax3.legend(fontsize=8)
ax3.set_xticks(YEARS)

ax3.annotate(f"{df['hhi'].iloc[0]:.0f}", xy=(YEARS[0], df["hhi"].iloc[0]),
             xytext=(8, -14), textcoords="offset points", fontsize=9, color="#5b8dd9")
ax3.annotate(f"{df['hhi'].iloc[-1]:.0f}", xy=(YEARS[-1], df["hhi"].iloc[-1]),
             xytext=(-30, 8), textcoords="offset points", fontsize=9, color="#5b8dd9")


# panel 4: discounter rise vs big four decline 
ax4 = axes[1, 1]

# stacked area chart comparing big four combined share against discounters
big_four_total = df[BIG_FOUR].sum(axis=1)

ax4.stackplot(
    YEARS,
    [df["discounter_share"], big_four_total],
    labels=["aldi + lidl", "big four combined"],
    colors=["#4caf50", "#ff7043"],
    alpha=0.75,
)
ax4.set_title("big four vs discounters: combined share (%)")
ax4.set_xlabel("year")
ax4.set_ylabel("combined market share (%)")
ax4.yaxis.set_major_formatter(mticker.FormatStrFormatter("%.0f%%"))
ax4.legend(loc="upper left", fontsize=9)
ax4.set_xticks(YEARS)


# save and display

plt.tight_layout()
plt.savefig("output/concentration_analysis.png", dpi=150, bbox_inches="tight")
print("chart saved to output/concentration_analysis.png")


# summary statistics 

cr4_drop = df["cr4"].iloc[0] - df["cr4"].iloc[-1]
hhi_drop = df["hhi"].iloc[0] - df["hhi"].iloc[-1]
disc_gain = df["discounter_share"].iloc[-1] - df["discounter_share"].iloc[0]

print()
print("key findings (2015 vs 2024)")
print("=" * 50)
print(f"cr4 fell by {cr4_drop:.1f} percentage points")
print(f"hhi fell by {hhi_drop:.0f} points")
print(f"discounter combined share rose by {disc_gain:.1f} percentage points")

# contextualise hhi against the cma threshold so the output is self-explanatory
latest_hhi = df["hhi"].iloc[-1]
if latest_hhi > 2500:
    classification = "highly concentrated"
elif latest_hhi > 1500:
    classification = "moderately concentrated"
else:
    classification = "competitive"
print(f"current market classification (by hhi): {classification} ({latest_hhi:.0f})")

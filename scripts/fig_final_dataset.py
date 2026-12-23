"""Figure for Section 4.6: the final dataset of Hai Ba Trung district.

Usage: python scripts/fig_final_dataset.py ../Dining_Assistant/data
"""
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.colors import LinearSegmentedColormap

DATA = Path(sys.argv[1]) / "final_data_features" / "restaurants.csv"
OUT = Path(__file__).resolve().parent.parent / "assets" / "figures" / "final_dataset.pdf"
BLUE, INK, MUTED, GRID = "#257de0", "#191919", "#666666", "#e4e4e4"
RAMP = LinearSegmentedColormap.from_list("blue", ["#e3effc", "#8fbdf0", "#257de0", "#0b3566"])
PLACES = {  # label: (latitude, longitude, text offset in points)
    "HUST": (21.0055, 105.8436, (-4, 9)),
    "Vincom Bà Triệu": (21.0112, 105.8495, (10, 14)),
    "Times City": (20.9939, 105.8680, (-14, -13)),
}

data = pd.read_csv(DATA, encoding="utf-8-sig", dtype=str, keep_default_na=False)
lat = pd.to_numeric(data["latitude"], errors="coerce")
lon = pd.to_numeric(data["longitude"], errors="coerce")
price = pd.to_numeric(data["median_dish_price_vnd"], errors="coerce").dropna() / 1000
print("price n", len(price), "median", price.median(), "share <=60", (price <= 60).mean(), "above 200", (price > 200).sum())

plt.rcParams.update({"font.size": 8, "text.color": INK, "axes.labelcolor": MUTED,
                     "xtick.color": MUTED, "ytick.color": MUTED, "pdf.fonttype": 42})
fig, (left, right) = plt.subplots(1, 2, figsize=(6.3, 2.8), gridspec_kw={"width_ratios": [1.15, 1]})
hexes = left.hexbin(lon, lat, gridsize=(26, 15), mincnt=1, cmap=RAMP, linewidths=0.2, edgecolors="white")
left.set_aspect(1 / 0.9336)  # cos(21 degrees)
left.set_title("(a) Restaurants per cell", fontsize=8.5, loc="left")
left.set_xlim(lon.quantile(0.002) - 0.0015, lon.quantile(0.998) + 0.0015)
left.set_ylim(lat.quantile(0.002) - 0.0015, lat.quantile(0.998) + 0.0015)
left.set_xticks([])
left.set_yticks([])
for label, (y, x, offset) in PLACES.items():
    left.plot(x, y, "o", color=INK, markersize=4, markeredgecolor="white", markeredgewidth=1)
    left.annotate(label, (x, y), xytext=offset, textcoords="offset points", fontsize=7.5,
                  bbox={"facecolor": "white", "edgecolor": "none", "alpha": 0.85, "pad": 1.2})
bar = fig.colorbar(hexes, ax=left, shrink=0.75, pad=0.02)
bar.outline.set_visible(False)
bar.ax.tick_params(length=0)
counts = pd.DataFrame(hexes.get_offsets(), columns=["lon", "lat"]).assign(n=hexes.get_array())
print(counts.nlargest(8, "n").to_string(index=False))

right.hist(price.clip(upper=199.9), bins=range(0, 201, 10), color=BLUE, edgecolor="white", linewidth=1)
right.axvline(price.median(), color=INK, linewidth=1, linestyle="--")
right.annotate(f"median {price.median():.0f}", (price.median(), right.get_ylim()[1]), xytext=(4, -8),
               textcoords="offset points", fontsize=7.5)
right.set_title("(b) Median dish price", fontsize=8.5, loc="left")
right.set_xlabel("Thousand VND")
right.set_ylabel("Restaurants")
right.set_xticks([0, 50, 100, 150, 200], ["0", "50", "100", "150", "200+"])
right.grid(axis="y", color=GRID, linewidth=0.6)
right.set_axisbelow(True)
right.tick_params(length=0)
for axis in (left, right):
    for side in ("top", "right", "left", "bottom"):
        axis.spines[side].set_visible(False)
fig.tight_layout(w_pad=1.5)
fig.savefig(OUT)

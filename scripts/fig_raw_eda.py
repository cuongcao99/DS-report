"""Figure for Section 4.2: raw data of Hai Ba Trung district.

Usage: python scripts/fig_raw_eda.py ../Dining_Assistant/data
"""
import re
import sys
import unicodedata
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

BASE = Path(sys.argv[1]) / "final_data" / "foody"
AREA = "quan-hai-ba-trung"
OUT = Path(__file__).resolve().parent.parent / "assets" / "figures" / "raw_eda.pdf"
BLUE, ORANGE, INK, MUTED, GRID = "#257de0", "#f47230", "#191919", "#666666", "#e4e4e4"
DISHES = ["trà sữa", "cà phê", "bánh mì", "lẩu", "xôi", "cháo", "ốc", "cơm rang", "gà rán", "bún chả"]


def read(path):
    return pd.read_csv(BASE / path, encoding="utf-8-sig", dtype=str, keep_default_na=False)


def norm(series):
    return series.map(lambda s: unicodedata.normalize("NFC", s.lower()))


def ids_with(frame, column, phrase):
    pattern = r"(?<!\w)" + re.escape(phrase) + r"(?!\w)"
    return set(frame.loc[frame[column].str.contains(pattern, regex=True), "foody_id"])


places = read(f"base/{AREA}/foody_base.csv")
menu = read(f"menu/hanoi_by_district/{AREA}/menu_items.csv")
reviews = read(f"details/hanoi_by_district/{AREA}/reviews.csv")
places["n"], menu["n"] = norm(places["name"]), norm(menu["item_name"])

rows = []
for dish in DISHES:
    in_name, in_menu = ids_with(places, "n", dish), ids_with(menu, "n", dish)
    rows.append((dish, len(in_name), len(in_menu - in_name)))
dishes = pd.DataFrame(rows, columns=["dish", "name", "menu_only"])
dishes["total"] = dishes["name"] + dishes["menu_only"]
dishes = dishes.sort_values("total")
latest = reviews.groupby("foody_id")["reviewed_at"].max().str[:4].astype(int).value_counts().sort_index()
latest = latest.reindex(range(latest.index.min(), latest.index.max() + 1), fill_value=0)
counts = pd.to_numeric(places["rating_count"], errors="coerce").fillna(0)
rated = counts[counts > 0]
print(dishes.iloc[::-1].to_string(index=False))
print("all ten: menu only", dishes.menu_only.sum(), "of", dishes.total.sum())
print(latest.to_dict(), latest.sum())
print("rated", len(rated), "median count", rated.median(), "<=3", (rated <= 3).mean().round(3))

plt.rcParams.update({"font.size": 8, "text.color": INK, "axes.labelcolor": MUTED,
                     "xtick.color": MUTED, "ytick.color": MUTED, "pdf.fonttype": 42})
fig, (left, right) = plt.subplots(1, 2, figsize=(6.3, 2.7), gridspec_kw={"width_ratios": [1.15, 1]})
gap = {"edgecolor": "white", "linewidth": 1.0, "height": 0.66}
left.barh(dishes.dish, dishes["name"], color=BLUE, label="In the restaurant name", **gap)
left.barh(dishes.dish, dishes.menu_only, left=dishes["name"], color=ORANGE, label="Only in the menu", **gap)
left.set_xlabel("Restaurants")
left.set_title("(a) Where a dish is mentioned", fontsize=8.5, loc="left")
left.legend(frameon=False, fontsize=7.5, loc="lower right", handlelength=1, handleheight=1)
left.tick_params(axis="y", labelcolor=INK)
left.grid(axis="x", color=GRID, linewidth=0.6)
right.bar(latest.index, latest.values, color=BLUE, width=0.72)
right.set_xlabel("Year of the latest review")
right.set_ylabel("Restaurants")
right.set_title("(b) Age of the latest review", fontsize=8.5, loc="left")
right.set_xticks(range(2012, 2027, 4))
right.grid(axis="y", color=GRID, linewidth=0.6)
for axis in (left, right):
    axis.set_axisbelow(True)
    axis.tick_params(length=0)
    for side in ("top", "right", "left", "bottom"):
        axis.spines[side].set_visible(False)
fig.tight_layout(w_pad=2)
fig.savefig(OUT)

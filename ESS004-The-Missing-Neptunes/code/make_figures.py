"""
The Missing Neptunes: where are the Neptune sized planets on short orbits?
Data: Open Exoplanet Catalogue tables.  Run from the project folder:  python code/make_figures.py
"""
import json, hashlib, urllib.request
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

URL = ("https://raw.githubusercontent.com/OpenExoplanetCatalogue/oec_tables/"
       "master/comma_separated/open_exoplanet_catalogue.txt")
DATA = Path("data/open_exoplanet_catalogue.csv")
Path("figures").mkdir(exist_ok=True); Path("results").mkdir(exist_ok=True)
if not DATA.exists():
    DATA.parent.mkdir(exist_ok=True); urllib.request.urlretrieve(URL, DATA)
sha = hashlib.sha256(DATA.read_bytes()).hexdigest()

JUP_IN_EARTH = 11.209   # Jupiter radius in Earth radii (the catalogue stores Jupiter radii)
NEPTUNE_RE, EARTH_RE = 3.88, 1.0

raw = pd.read_csv(DATA)
conf = raw[raw["list"].str.contains("Confirmed planets", na=False)].copy()
t = conf[conf["radius"].notna() & conf["period"].notna() & (conf["period"] > 0)].copy()
t["rE"] = t["radius"] * JUP_IN_EARTH

BANDS = [("up to 3 days", 0, 3), ("3 to 10 days", 3, 10), ("10 to 100 days", 10, 100), ("over 100 days", 100, 1e9)]
CLASSES = [("under 2 Earth radii", 0, 2), ("2 to 6 Earth radii", 2, 6), ("6 Earth radii and up", 6, 1e9)]

table = {}
for bname, lo, hi in BANDS:
    s = t[(t["period"] > lo) & (t["period"] <= hi)]
    row = {"n": int(len(s))}
    for cname, a, b in CLASSES:
        row[cname] = int(((s["rE"] >= a) & (s["rE"] < b)).sum())
    row["neptune_zone_pct"] = round(100 * row["2 to 6 Earth radii"] / row["n"], 1)
    table[bname] = row

stats = {
    "data_sha256": sha,
    "rows_in_file": int(len(raw)),
    "confirmed_planets": int(len(conf)),
    "planets_with_radius_and_period": int(len(t)),
    "found_by_transit_pct": round(100 * float((t["discoverymethod"] == "transit").mean()), 1),
    "newest_discovery_year": int(raw["discoveryyear"].max()),
    "shortest_period_days": round(float(t["period"].min()), 3),
    "by_period_band": table,
    "neptune_zone_under_1_day": int(((t["period"] <= 1) & (t["rE"].between(2, 6, inclusive="left"))).sum()),
    "all_planets_under_1_day": int((t["period"] <= 1).sum()),
}
Path("results/summary.json").write_text(json.dumps(stats, indent=2))
pd.DataFrame(table).T.to_csv("results/counts_by_period_and_size.csv")
print(json.dumps({k: v for k, v in stats.items() if k != "data_sha256"}, indent=1))

THEMES = {
    "dark":  dict(bg="#0b1026", fg="#e8ecf8", c1="#f4a259", c2="#8ecae6", grey="#7a84a8", suffix=""),
    "light": dict(bg="white",   fg="#111111", c1="#e8890c", c2="#1f6fb4", grey="#9aa1b5", suffix="_light"),
}
for th in THEMES.values():
    plt.rcParams.update({"figure.facecolor": th["bg"], "axes.facecolor": th["bg"], "savefig.facecolor": th["bg"],
        "text.color": th["fg"], "axes.labelcolor": th["fg"], "xtick.color": th["fg"], "ytick.color": th["fg"],
        "axes.edgecolor": th["grey"], "font.size": 11})
    # Figure 1: radius against orbital period
    fig, ax = plt.subplots(figsize=(9, 5.2))
    ax.scatter(t["period"], t["rE"], s=5, c=th["grey"], alpha=0.5, rasterized=True)
    inz = t[(t["period"] <= 3) & t["rE"].between(2, 6, inclusive="left")]
    ax.scatter(inz["period"], inz["rE"], s=9, c=th["c1"], alpha=0.9)
    ax.add_patch(plt.Rectangle((0.15, 2), 3 - 0.15, 4, fill=False, ec=th["c1"], lw=1.5, ls="--"))
    ax.text(0.17, 6.4, "Neptune zone, up to 3 days", color=th["c1"], fontsize=9)
    for y, lab in [(EARTH_RE, "Earth"), (NEPTUNE_RE, "Neptune"), (JUP_IN_EARTH, "Jupiter")]:
        ax.axhline(y, color=th["c2"], lw=0.8, ls=":")
        ax.text(1.4e4, y * 1.05, lab, color=th["c2"], fontsize=9, ha="right")
    ax.set_xscale("log"); ax.set_yscale("log")
    ax.set_xlim(0.15, 2e4); ax.set_ylim(0.25, 30)
    ax.set_yticks([0.5, 1, 2, 4, 8, 16]); ax.set_yticklabels(["0.5", "1", "2", "4", "8", "16"])
    ax.set_xlabel("Orbital period (days, log scale)"); ax.set_ylabel("Planet radius (Earth radii, log scale)")
    ax.set_title("Planet size against orbital period", pad=12)
    fig.tight_layout(); fig.savefig(f"figures/fig1_radius_vs_period{th['suffix']}.png", dpi=200); plt.close(fig)

    # Figure 2: size mix per period band
    fig, ax = plt.subplots(figsize=(9, 4.2))
    names = [b[0] for b in BANDS]
    cols = [th["grey"], th["c1"], th["c2"]]
    left = np.zeros(len(names))
    for (cname, _, _), c in zip(CLASSES, cols):
        vals = np.array([100 * table[b][cname] / table[b]["n"] for b in names])
        ax.barh(names, vals, left=left, color=c, label=cname)
        for i, v in enumerate(vals):
            if v > 6: ax.text(left[i] + v / 2, i, f"{v:.0f}%", ha="center", va="center", color="white" if th["bg"] != "white" or c != th["grey"] else "black", fontsize=10)
        left += vals
    ax.invert_yaxis(); ax.set_xlim(0, 100)
    ax.set_xlabel("Share of planets in the period band (%)")
    ax.set_title("The Neptune sized share grows with orbital period", pad=12)
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.2), ncol=3, frameon=False)
    fig.tight_layout(); fig.savefig(f"figures/fig2_size_mix_by_period{th['suffix']}.png", dpi=200, bbox_inches="tight"); plt.close(fig)
print("Done.")

"""
The Dim Majority: naked eye stars versus our real stellar neighbours.
Data: HYG star database v4.1 (Hipparcos, Yale Bright Star, Gliese catalogs).
Run from the project folder:  python code/make_figures.py
"""
import json
import hashlib
import urllib.request
from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

URL = ("https://raw.githubusercontent.com/astronexus/HYG-Database/"
       "main/hyg/CURRENT/hygdata_v41.csv")
DATA = Path("data/hygdata_v41.csv")
NAKED_EYE_LIMIT = 6.0      # apparent magnitude of the faintest star seen under dark skies
NEARBY_PC = 10.0           # "next door" radius in parsecs (about 32.6 light years)
SUN_ABSMAG = 4.85
PC_TO_LY = 3.26156
UNKNOWN_DIST = 99999       # HYG stores 100000 when the distance is unknown

Path("figures").mkdir(exist_ok=True)
Path("results").mkdir(exist_ok=True)

# 1. Get the data -------------------------------------------------------------
if not DATA.exists():
    DATA.parent.mkdir(exist_ok=True)
    print("Downloading HYG v4.1 ...")
    urllib.request.urlretrieve(URL, DATA)
sha = hashlib.sha256(DATA.read_bytes()).hexdigest()

df = pd.read_csv(DATA, low_memory=False)
df = df[df["id"] != 0]                                  # drop the Sun
all_visible = int((df["mag"] <= NAKED_EYE_LIMIT).sum())  # visible, with or without distance
df = df[df["dist"].notna() & (df["dist"] < UNKNOWN_DIST)].copy()

# 2. Tidy spectral classes ----------------------------------------------------
def spectral_group(s):
    s = str(s).strip()
    if not s or s == "nan":
        return "Other"
    if s[0] == "D":
        return "White dwarf"
    if s.startswith("esd"):
        s = s[3:]
    elif s.startswith("sd"):
        s = s[2:]
    elif s[0] == "d":
        s = s[1:]
    c = s[:1].upper()
    return c if c in "OBAFGKM" and c != "" else "Other"

df["group"] = df["spect"].apply(spectral_group)
ORDER = ["O", "B", "A", "F", "G", "K", "M", "White dwarf"]

visible = df[df["mag"] <= NAKED_EYE_LIMIT]
nearby = df[df["dist"] <= NEARBY_PC]
nearby_visible = nearby[nearby["mag"] <= NAKED_EYE_LIMIT]
brightest100 = df.sort_values("mag").head(100)

def lum_from_absmag(m):
    return 10 ** (-0.4 * (m - SUN_ABSMAG))

stats = {
    "data_sha256": sha,
    "naked_eye_limit_mag": NAKED_EYE_LIMIT,
    "nearby_radius_pc": NEARBY_PC,
    "stars_in_catalog_with_distance": int(len(df)),
    "naked_eye_stars_total": all_visible,
    "naked_eye_stars_with_distance": int(len(visible)),
    "naked_eye_median_distance_ly": round(float(visible["dist"].median() * PC_TO_LY), 1),
    "naked_eye_share_brighter_than_sun_pct": round(100 * float((visible["absmag"] < SUN_ABSMAG).mean()), 1),
    "nearby_count": int(len(nearby)),
    "nearby_naked_eye_count": int(len(nearby_visible)),
    "nearby_naked_eye_pct": round(100 * len(nearby_visible) / len(nearby), 1),
    "nearby_invisible_pct": round(100 * (1 - len(nearby_visible) / len(nearby)), 1),
    "within_5pc_count": int((df["dist"] <= 5).sum()),
    "within_5pc_naked_eye_count": int(((df["dist"] <= 5) & (df["mag"] <= NAKED_EYE_LIMIT)).sum()),
    "naked_eye_M_median_absmag": round(float(visible[visible["group"] == "M"]["absmag"].median()), 2),
    "nearby_M_median_absmag": round(float(nearby[nearby["group"] == "M"]["absmag"].median()), 2),
    "nearby_brighter_than_sun_count": int((nearby["absmag"] < SUN_ABSMAG).sum()),
    "nearby_brighter_than_sun_pct": round(100 * float((nearby["absmag"] < SUN_ABSMAG).mean()), 1),
    "nearby_median_absmag": round(float(nearby["absmag"].median()), 2),
    "nearby_median_luminosity_solar": round(float(lum_from_absmag(nearby["absmag"].median())), 5),
    "nearby_median_times_dimmer_than_sun": round(float(1 / lum_from_absmag(nearby["absmag"].median()))),
    "brightest100_median_distance_ly": round(float(brightest100["dist"].median() * PC_TO_LY), 1),
    "brightest100_within_nearby_radius": int((brightest100["dist"] <= NEARBY_PC).sum()),
    "nearby_share_pct_by_group": {g: round(100 * float((nearby["group"] == g).mean()), 1) for g in ORDER + ["Other"]},
    "visible_share_pct_by_group": {g: round(100 * float((visible["group"] == g).mean()), 1) for g in ORDER + ["Other"]},
    "nearby_visible_names": sorted(
        nearby_visible["proper"].dropna().astype(str).tolist()
        + nearby_visible[nearby_visible["proper"].isna()]["gl"].astype(str).tolist()
    ),
    "naked_eye_stars_farther_than_100ly_pct": round(100 * float((visible["dist"] * PC_TO_LY > 100).mean()), 1),
    "naked_eye_stars_farther_than_1000ly_pct": round(100 * float((visible["dist"] * PC_TO_LY > 1000).mean()), 1),
}
Path("results/summary.json").write_text(json.dumps(stats, indent=2))
for k, v in stats.items():
    print(f"{k}: {v}")

# 3. Plot style ---------------------------------------------------------------
BG, FG = "#0b1026", "#e8ecf8"
GOLD, CYAN, GREY = "#f4a259", "#8ecae6", "#5b6485"
plt.rcParams.update({
    "figure.facecolor": BG, "axes.facecolor": BG, "savefig.facecolor": BG,
    "text.color": FG, "axes.labelcolor": FG, "xtick.color": FG, "ytick.color": FG,
    "axes.edgecolor": GREY, "font.size": 11,
})

# Figure 1: Hertzsprung Russell diagram --------------------------------------
hr = df[df["ci"].notna() & df["absmag"].notna() & (df["ci"].between(-0.5, 2.5))]
fig, ax = plt.subplots(figsize=(9, 6.5))
ax.scatter(hr["ci"], hr["absmag"], s=1, c=GREY, alpha=0.25, label="All catalogued stars", rasterized=True)
nv = hr[hr["mag"] <= NAKED_EYE_LIMIT]
nb = hr[hr["dist"] <= NEARBY_PC]
ax.scatter(nv["ci"], nv["absmag"], s=6, c=GOLD, alpha=0.7, label="Visible to the naked eye")
ax.scatter(nb["ci"], nb["absmag"], s=14, c=CYAN, alpha=0.9, label=f"Within {NEARBY_PC:.0f} parsecs (about 33 light years)")
ax.scatter([0.656], [SUN_ABSMAG], s=160, marker="*", c="white", zorder=5, label="The Sun")
ax.invert_yaxis()
ax.set_xlabel("Color index B minus V (blue to red)")
ax.set_ylabel("Absolute magnitude (brighter at the top)")
ax.set_title("Who you can see, and who lives next door", color=FG, pad=12)
ax.legend(loc="lower left", frameon=False)
fig.tight_layout()
fig.savefig("figures/fig1_hr_diagram.png", dpi=200)
plt.close(fig)

# Figure 2: spectral type shares --------------------------------------------
x = np.arange(len(ORDER))
w = 0.38
vis_pct = [stats["visible_share_pct_by_group"][g] for g in ORDER]
near_pct = [stats["nearby_share_pct_by_group"][g] for g in ORDER]
fig, ax = plt.subplots(figsize=(9, 5))
ax.bar(x - w / 2, vis_pct, w, color=GOLD, label="Naked eye stars")
ax.bar(x + w / 2, near_pct, w, color=CYAN, label=f"Stars within {NEARBY_PC:.0f} parsecs")
ax.set_xticks(x)
ax.set_xticklabels(ORDER)
ax.set_ylabel("Share of the group (%)")
ax.set_xlabel("Spectral type (hot and blue on the left, cool and red on the right)")
ax.set_title("The sky shows you the rare and the loud", color=FG, pad=12)
ax.legend(frameon=False)
fig.tight_layout()
fig.savefig("figures/fig2_spectral_shares.png", dpi=200)
plt.close(fig)
print("Done. Figures saved in figures/ and numbers in results/summary.json")

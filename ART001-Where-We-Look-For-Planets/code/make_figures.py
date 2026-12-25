"""
Where We Look for Planets: which stars host the planets we have found, and which stars are actually out there?
Data: Open Exoplanet Catalogue tables + HYG star database v4.1.
Run from the project folder:  python code/make_figures.py
"""
import json, hashlib, urllib.request
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

SRC = {
    "data/open_exoplanet_catalogue.csv": "https://raw.githubusercontent.com/OpenExoplanetCatalogue/oec_tables/master/comma_separated/open_exoplanet_catalogue.txt",
    "data/hygdata_v41.csv": "https://raw.githubusercontent.com/astronexus/HYG-Database/main/hyg/CURRENT/hygdata_v41.csv",
}
Path("data").mkdir(exist_ok=True); Path("figures").mkdir(exist_ok=True); Path("results").mkdir(exist_ok=True)
sha = {}
for f, u in SRC.items():
    if not Path(f).exists():
        urllib.request.urlretrieve(u, f)
    sha[Path(f).name] = hashlib.sha256(Path(f).read_bytes()).hexdigest()

PC_TO_LY = 3.26156
JUP_IN_EARTH = 11.209

# ---- Planets and their host stars (Open Exoplanet Catalogue) --------------------------
oec = pd.read_csv("data/open_exoplanet_catalogue.csv")
pl = oec[oec["list"].str.contains("Confirmed planets", na=False)].copy()
pl["host"] = pl["system_rightascension"].astype(str) + pl["system_declination"].astype(str)
pl["dist_ly"] = pl["system_distance"] * PC_TO_LY
hosts = pl.drop_duplicates("host").copy()

def temp_class(T):
    if pd.isna(T): return None
    return "M" if T < 3900 else "K" if T < 5200 else "G" if T < 6000 else "F" if T < 7500 else "A and hotter"
hosts["cls"] = hosts["hoststar_temperature"].apply(temp_class)
hc = hosts["cls"].dropna()
CLS = ["M", "K", "G", "F", "A and hotter"]
host_share = {c: round(100 * float((hc == c).mean()), 1) for c in CLS}

# ---- Stars within 25 parsecs (HYG) ---------------------------------------------------
hyg = pd.read_csv("data/hygdata_v41.csv", low_memory=False)
hyg = hyg[(hyg["id"] != 0) & hyg["dist"].notna() & (hyg["dist"] < 99999)]
near = hyg[hyg["dist"] <= 25].copy()
def spec_class(s):
    s = str(s).strip()
    if not s or s == "nan" or s[0] == "D": return None
    s = s[3:] if s.startswith("esd") else s[2:] if s.startswith("sd") else s[1:] if s[0] == "d" else s
    c = s[:1].upper()
    if c in "MKGF": return c
    if c in "OBA": return "A and hotter"
    return None
near["cls"] = near["spect"].apply(spec_class)
nc = near["cls"].dropna()
near_share = {c: round(100 * float((nc == c).mean()), 1) for c in CLS}

# ---- Distance by discovery method and era ---------------------------------------------
dm = hosts.dropna(subset=["dist_ly"]).groupby("discoverymethod")["dist_ly"].agg(["count", "median"])
dm = dm[dm["count"] >= 8].sort_values("median")
era = hosts.dropna(subset=["dist_ly"]).copy()
era["era"] = pd.cut(era["discoveryyear"], [1980, 2009, 2015, 2030], labels=["up to 2009", "2010 to 2015", "2016 on"])
era_med = era.groupby("era", observed=True)["dist_ly"].median().round(0).to_dict()

# ---- Metallicity of giant and small planet hosts --------------------------------------
pl["rE"] = pl["radius"] * JUP_IN_EARTH
pl["mJ"] = pl["mass"]
giant = pl[(pl["mJ"] >= 0.3) | (pl["rE"] >= 8)].dropna(subset=["hoststar_metallicity"]).drop_duplicates("host")
small = pl[((pl["rE"] < 4) | (pl["mJ"] < 0.05)) & ~((pl["mJ"] >= 0.3) | (pl["rE"] >= 8))].dropna(subset=["hoststar_metallicity"]).drop_duplicates("host")
small = small[~small["host"].isin(giant["host"])]

stats = {
    "data_sha256": sha,
    "confirmed_planets": int(len(pl)),
    "host_systems": int(len(hosts)),
    "hosts_with_temperature": int(len(hc)),
    "multi_planet_systems": int((pl.groupby("host").size() > 1).sum()),
    "host_share_pct": host_share,
    "nearby_stars_25pc_classified": int(len(nc)),
    "nearby_share_pct": near_share,
    "median_host_distance_ly": round(float(hosts["dist_ly"].median()), 0),
    "hosts_within_100ly": int((hosts["dist_ly"] <= 100).sum()),
    "hosts_with_distance": int(hosts["dist_ly"].notna().sum()),
    "median_distance_ly_by_method": {k: {"hosts": int(v["count"]), "median_ly": round(float(v["median"]), 0)} for k, v in dm.iterrows()},
    "median_distance_ly_by_era": {str(k): v for k, v in era_med.items()},
    "giant_hosts": int(len(giant)), "giant_median_feh": round(float(giant["hoststar_metallicity"].median()), 2),
    "giant_share_feh_above0_pct": round(100 * float((giant["hoststar_metallicity"] > 0).mean()), 1),
    "small_hosts": int(len(small)), "small_median_feh": round(float(small["hoststar_metallicity"].median()), 2),
    "small_share_feh_above0_pct": round(100 * float((small["hoststar_metallicity"] > 0).mean()), 1),
}
Path("results/summary.json").write_text(json.dumps(stats, indent=2))
pd.DataFrame({"hosts_pct": host_share, "nearby_25pc_pct": near_share}).to_csv("results/host_vs_nearby_shares.csv")
dm.to_csv("results/distance_by_method.csv")
print(json.dumps({k: v for k, v in stats.items() if k != "data_sha256"}, indent=1))

THEMES = {
    "dark":  dict(bg="#0b1026", fg="#e8ecf8", c1="#f4a259", c2="#8ecae6", grey="#7a84a8", suffix=""),
    "light": dict(bg="white",   fg="#111111", c1="#e8890c", c2="#1f6fb4", grey="#9aa1b5", suffix="_light"),
}
for th in THEMES.values():
    plt.rcParams.update({"figure.facecolor": th["bg"], "axes.facecolor": th["bg"], "savefig.facecolor": th["bg"],
        "text.color": th["fg"], "axes.labelcolor": th["fg"], "xtick.color": th["fg"], "ytick.color": th["fg"],
        "axes.edgecolor": th["grey"], "font.size": 11})
    sfx = th["suffix"]
    # Figure 1: who hosts planets vs who lives nearby
    fig, ax = plt.subplots(figsize=(9, 4.2)); x = np.arange(len(CLS)); w = 0.38
    ax.bar(x - w / 2, [near_share[c] for c in CLS], w, color=th["c2"], label="Stars within 25 parsecs (what is out there)")
    ax.bar(x + w / 2, [host_share[c] for c in CLS], w, color=th["c1"], label="Stars with confirmed planets (where we found them)")
    ax.set_xticks(x); ax.set_xticklabels(["M (coolest)", "K", "G (Sun)", "F", "A and hotter"])
    ax.set_ylabel("Share of stars (%)"); ax.set_title("The stars we search are not the stars that exist", pad=12)
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.14), frameon=False)
    fig.tight_layout(); fig.savefig(f"figures/fig1_hosts_vs_nearby{sfx}.png", dpi=200, bbox_inches="tight"); plt.close(fig)
    # Figure 2: median distance by method
    fig, ax = plt.subplots(figsize=(9, 3.8)); names = list(dm.index); vals = dm["median"].values
    ax.barh(names, vals, color=th["c1"]); ax.set_xscale("log")
    for i, (v, c) in enumerate(zip(vals, dm["count"].values)):
        ax.text(v * 1.08, i, f"{v:,.0f} ly  (n={int(c)})", va="center", fontsize=9)
    ax.set_xlim(10, vals.max() * 6); ax.invert_yaxis()
    ax.set_xlabel("Median distance of host stars (light years, log scale)"); ax.set_title("Each method looks at a different distance", pad=12)
    fig.tight_layout(); fig.savefig(f"figures/fig2_distance_by_method{sfx}.png", dpi=200); plt.close(fig)
    # Figure 3: metallicity
    fig, ax = plt.subplots(figsize=(9, 3.9)); bins = np.linspace(-0.8, 0.6, 29)
    ax.hist(small["hoststar_metallicity"], bins=bins, density=True, alpha=0.75, color=th["c2"], label=f"Hosts of small planets (n={len(small)})")
    ax.hist(giant["hoststar_metallicity"], bins=bins, density=True, alpha=0.75, color=th["c1"], label=f"Hosts of giant planets (n={len(giant)})")
    ax.axvline(0, color=th["grey"], lw=1, ls=":")
    ax.set_xlabel("Host star metallicity [Fe/H] (0 = same as the Sun)"); ax.set_ylabel("Density")
    ax.set_title("Giant planets prefer metal rich stars", pad=12); ax.legend(frameon=False)
    fig.tight_layout(); fig.savefig(f"figures/fig3_metallicity{sfx}.png", dpi=200); plt.close(fig)
print("Done.")

"""
Alpha Is Not Always First: is the star named Alpha really the brightest in its constellation?
Data: HYG star database v4.1.  Run from the project folder:  python code/make_figures.py
"""
import json, hashlib, urllib.request
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

URL = ("https://raw.githubusercontent.com/astronexus/HYG-Database/"
       "main/hyg/CURRENT/hygdata_v41.csv")
DATA = Path("data/hygdata_v41.csv")
Path("figures").mkdir(exist_ok=True); Path("results").mkdir(exist_ok=True)
if not DATA.exists():
    DATA.parent.mkdir(exist_ok=True); urllib.request.urlretrieve(URL, DATA)
sha = hashlib.sha256(DATA.read_bytes()).hexdigest()

GREEK = ["Alp","Bet","Gam","Del","Eps","Zet","Eta","The","Iot","Kap","Lam","Mu",
         "Nu","Xi","Omi","Pi","Rho","Sig","Tau","Ups","Phi","Chi","Psi","Ome"]
NAMES = dict(zip(GREEK, ["Alpha","Beta","Gamma","Delta","Epsilon","Zeta","Eta","Theta","Iota","Kappa","Lambda","Mu",
                         "Nu","Xi","Omicron","Pi","Rho","Sigma","Tau","Upsilon","Phi","Chi","Psi","Omega"]))

df = pd.read_csv(DATA, low_memory=False)
df = df[(df["id"] != 0) & df["bayer"].notna() & df["con"].notna() & df["mag"].notna()].copy()
df["letter"] = df["bayer"].str.split("-").str[0]       # Kap-1 and Kap-2 both count as Kappa
df = df[df["letter"].isin(GREEK)]

rows = []
for con, g in df.groupby("con"):
    best = g.loc[g["mag"].idxmin()]
    best_by_letter = g.groupby("letter")["mag"].min()
    has_alpha = "Alp" in best_by_letter.index
    alpha_mag = best_by_letter.get("Alp", np.nan)
    rank = int((best_by_letter < alpha_mag).sum() + 1) if has_alpha else np.nan
    alpha_row = g[g["letter"] == "Alp"].sort_values("mag").head(1)
    rows.append(dict(
        con=con, n_lettered=len(g), has_alpha=has_alpha,
        brightest_letter=best["letter"], brightest_name=best["proper"], brightest_mag=best["mag"],
        alpha_name=(alpha_row["proper"].iloc[0] if has_alpha else None), alpha_mag=alpha_mag,
        gap=(alpha_mag - best["mag"]) if has_alpha else np.nan, alpha_rank=rank))
res = pd.DataFrame(rows)
res.to_csv("results/per_constellation.csv", index=False)

a = res[res["has_alpha"]]
wrong = a[a["gap"] > 0].sort_values("gap", ascending=False)
stats = {
    "data_sha256": sha,
    "lettered_stars": int(len(df)),
    "constellations": int(len(res)),
    "constellations_with_alpha": int(len(a)),
    "constellations_without_alpha": int((~res["has_alpha"]).sum()),
    "alpha_is_brightest": int((a["gap"] <= 0).sum()),
    "alpha_is_brightest_pct": round(100 * float((a["gap"] <= 0).mean()), 1),
    "alpha_not_brightest": int((a["gap"] > 0).sum()),
    "alpha_within_half_mag_of_brightest": int((a["gap"] <= 0.5).sum()),
    "alpha_within_half_mag_pct": round(100 * float((a["gap"] <= 0.5).mean()), 1),
    "alpha_more_than_one_mag_fainter": int((a["gap"] > 1).sum()),
    "median_alpha_rank": float(a["alpha_rank"].median()),
    "worst_alpha_rank": int(a["alpha_rank"].max()),
    "brightest_letter_counts": {NAMES[k]: int(v) for k, v in res["brightest_letter"].value_counts().reindex(GREEK).dropna().items()},
    "top_offenders": [
        dict(constellation=r.con, alpha=r.alpha_name, alpha_mag=round(r.alpha_mag, 2),
             brighter=r.brightest_name, letter=NAMES[r.brightest_letter], brighter_mag=round(r.brightest_mag, 2), gap=round(r.gap, 2))
        for r in wrong.head(10).itertuples()],
}
Path("results/summary.json").write_text(json.dumps(stats, indent=2, default=str))
print(json.dumps({k: v for k, v in stats.items() if k != "data_sha256"}, indent=1, default=str))

THEMES = {
    "dark":  dict(bg="#0b1026", fg="#e8ecf8", c1="#f4a259", c2="#8ecae6", grey="#5b6485", suffix=""),
    "light": dict(bg="white",   fg="#111111", c1="#e8890c", c2="#1f6fb4", grey="#aab0c0", suffix="_light"),
}
bins = [-0.001, 0.0, 0.25, 0.5, 1.0, 2.0, 99]
labels = ["Alpha is\nthe brightest", "up to 0.25\nfainter", "0.25 to 0.5", "0.5 to 1", "1 to 2", "more than 2\nmagnitudes"]
counts = pd.cut(a["gap"], bins=bins, labels=labels).value_counts().reindex(labels)
letters = [NAMES[k] for k in GREEK]
lc = res["brightest_letter"].value_counts().reindex(GREEK).fillna(0).astype(int)
keep = [i for i, k in enumerate(GREEK) if lc[k] > 0]

for t in THEMES.values():
    plt.rcParams.update({"figure.facecolor": t["bg"], "axes.facecolor": t["bg"], "savefig.facecolor": t["bg"],
        "text.color": t["fg"], "axes.labelcolor": t["fg"], "xtick.color": t["fg"], "ytick.color": t["fg"],
        "axes.edgecolor": t["grey"], "font.size": 11})
    fig, ax = plt.subplots(figsize=(9, 4.4))
    cols = [t["c2"]] + [t["c1"]] * (len(labels) - 1)
    ax.bar(range(len(labels)), counts.values, color=cols)
    for i, v in enumerate(counts.values): ax.text(i, v + 0.6, str(int(v)), ha="center")
    ax.set_xticks(range(len(labels))); ax.set_xticklabels(labels, fontsize=9)
    ax.set_ylabel("Constellations"); ax.set_xlabel("How much fainter Alpha is than the brightest lettered star (magnitudes)")
    ax.set_title("Alpha is the brightest in about seven constellations out of ten", pad=12)
    fig.tight_layout(); fig.savefig(f"figures/fig1_alpha_gap{t['suffix']}.png", dpi=200); plt.close(fig)

    fig, ax = plt.subplots(figsize=(9, 4.0))
    ax.bar([letters[i] for i in keep], [lc[GREEK[i]] for i in keep], color=t["c1"])
    ax.set_ylabel("Constellations"); ax.set_xlabel("Greek letter held by the brightest star in the constellation")
    ax.set_title("Which letter really owns the brightest star", pad=12)
    plt.setp(ax.get_xticklabels(), rotation=30, ha="right")
    fig.tight_layout(); fig.savefig(f"figures/fig2_brightest_letter{t['suffix']}.png", dpi=200); plt.close(fig)
print("Done.")

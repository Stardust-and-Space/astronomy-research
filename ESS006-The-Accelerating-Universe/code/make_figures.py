"""
The Accelerating Universe in One File: fit three simple universes to the Pantheon+ supernova distances.
Data: Pantheon+SH0ES distances (Type Ia supernovae), public data release on GitHub.
Run from the project folder:  python code/make_figures.py
Method: least squares with the diagonal errors only (the full covariance matrix is ignored), so
uncertainties are rough. The point is the shape of the result, not a precision measurement.
"""
import json, hashlib, urllib.request
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from scipy.integrate import quad
from scipy.optimize import curve_fit

URL = ("https://raw.githubusercontent.com/PantheonPlusSH0ES/DataRelease/main/"
       "Pantheon%2B_Data/4_DISTANCES_AND_COVAR/Pantheon%2BSH0ES.dat")
DATA = Path("data/pantheon_plus_sh0es.dat")
Path("figures").mkdir(exist_ok=True); Path("results").mkdir(exist_ok=True)
if not DATA.exists():
    DATA.parent.mkdir(exist_ok=True); urllib.request.urlretrieve(URL, DATA)
sha = hashlib.sha256(DATA.read_bytes()).hexdigest()

C = 299_792.458                     # speed of light, km/s
raw = pd.read_sep = pd.read_csv(DATA, sep=r"\s+")
sn = raw[(raw["IS_CALIBRATOR"] == 0) & (raw["zHD"] > 0.01)].copy()   # Hubble flow supernovae only
sn = sn.sort_values("zHD").reset_index(drop=True)
z, mu, err = sn["zHD"].values, sn["MU_SH0ES"].values, sn["MU_SH0ES_ERR_DIAG"].values

def E(zz, om, ol):
    ok = 1 - om - ol
    return np.sqrt(om * (1 + zz) ** 3 + ok * (1 + zz) ** 2 + ol)

def dl_mpc(zz, h0, om, ol):
    """Luminosity distance in Mpc for a (possibly curved) universe."""
    ok = 1 - om - ol
    out = []
    for zi in np.atleast_1d(zz):
        dc = quad(lambda x: 1 / E(x, om, ol), 0, zi)[0] * C / h0
        if ok > 1e-9:
            r = C / h0 / np.sqrt(ok); dm = r * np.sinh(dc / r)
        elif ok < -1e-9:
            r = C / h0 / np.sqrt(-ok); dm = r * np.sin(dc / r)
        else:
            dm = dc
        out.append((1 + zi) * dm)
    return np.array(out)

def mu_model(zz, h0, om, ol):
    return 5 * np.log10(dl_mpc(zz, h0, om, ol)) + 25

def fit(model, p0, bounds):
    popt, pcov = curve_fit(model, z, mu, p0=p0, sigma=err, absolute_sigma=True, bounds=bounds, maxfev=20000)
    chi2 = float((((mu - model(z, *popt)) / err) ** 2).sum())
    return popt, pcov, chi2

lcdm = lambda zz, h0, om: mu_model(zz, h0, om, 1 - om)       # flat LCDM
eds = lambda zz, h0: mu_model(zz, h0, 1.0, 0.0)              # flat, matter only (Einstein de Sitter)
milne = lambda zz, h0: mu_model(zz, h0, 0.0, 0.0)            # empty universe

p_l, cov_l, chi_l = fit(lcdm, [70, 0.3], ([50, 0.0], [90, 1.0]))
p_e, cov_e, chi_e = fit(eds, [70], ([50], [90]))
p_m, cov_m, chi_m = fit(milne, [70], ([50], [90]))
n = len(z)
h0, om = p_l; sh0, som = np.sqrt(np.diag(cov_l))
ol = 1 - om
q0 = 1.5 * om - 1
zt = (2 * ol / om) ** (1 / 3) - 1
# lookback time to the moment acceleration began, in Gyr
Mpc_km = 3.0856775814913673e19
lb = quad(lambda x: 1 / ((1 + x) * E(x, om, ol)), 0, zt)[0] * (Mpc_km / h0) / (3.15576e7 * 1e9)

# binned residuals against the matter only model
edges = [0.01, 0.03, 0.06, 0.1, 0.2, 0.3, 0.5, 0.8, 1.2, 2.4]
res_e = mu - eds(z, *p_e)
rows = []
for lo, hi in zip(edges[:-1], edges[1:]):
    m = (z >= lo) & (z < hi)
    if m.sum() < 3: continue
    w = 1 / err[m] ** 2
    rows.append(dict(z_lo=lo, z_hi=hi, n=int(m.sum()), z_mid=float(np.average(z[m], weights=w)),
                     resid=float(np.average(res_e[m], weights=w)), resid_err=float(1 / np.sqrt(w.sum()))))
binned = pd.DataFrame(rows)
binned.to_csv("results/binned_residuals_vs_matter_only.csv", index=False)
hi_bin = binned[(binned["z_lo"] >= 0.5)]
stats = {
    "data_sha256": sha,
    "rows_in_file": int(len(raw)), "supernovae_used": int(n),
    "redshift_min": round(float(z.min()), 3), "redshift_max": round(float(z.max()), 2),
    "lcdm": {"H0": round(float(h0), 1), "H0_err": round(float(sh0), 1), "Omega_m": round(float(om), 2), "Omega_m_err": round(float(som), 2),
             "Omega_lambda": round(float(ol), 2), "chi2": round(chi_l, 1)},
    "matter_only": {"H0": round(float(p_e[0]), 1), "chi2": round(chi_e, 1)},
    "empty_universe": {"H0": round(float(p_m[0]), 1), "chi2": round(chi_m, 1)},
    "chi2_difference_matter_only_minus_lcdm": round(chi_e - chi_l, 0),
    "chi2_difference_empty_minus_lcdm": round(chi_m - chi_l, 0),
    "chi2_per_dof_lcdm": round(chi_l / (n - 2), 2),
    "deceleration_parameter_q0": round(float(q0), 2),
    "acceleration_began_redshift": round(float(zt), 2),
    "acceleration_began_gyr_ago": round(float(lb), 1),
    "residual_vs_matter_only_mag_z_above_0p5": [dict(z_range=f"{r.z_lo} to {r.z_hi}", n=r.n, mag=round(r.resid, 2)) for r in hi_bin.itertuples()],
}
Path("results/summary.json").write_text(json.dumps(stats, indent=2))
print(json.dumps({k: v for k, v in stats.items() if k != "data_sha256"}, indent=1))

THEMES = {
    "dark":  dict(bg="#0b1026", fg="#e8ecf8", c1="#f4a259", c2="#8ecae6", grey="#7a84a8", suffix=""),
    "light": dict(bg="white",   fg="#111111", c1="#e8890c", c2="#1f6fb4", grey="#aab0c0", suffix="_light"),
}
zz = np.logspace(np.log10(0.01), np.log10(2.4), 80)
for th in THEMES.values():
    plt.rcParams.update({"figure.facecolor": th["bg"], "axes.facecolor": th["bg"], "savefig.facecolor": th["bg"],
        "text.color": th["fg"], "axes.labelcolor": th["fg"], "xtick.color": th["fg"], "ytick.color": th["fg"],
        "axes.edgecolor": th["grey"], "font.size": 10})
    sfx = th["suffix"]
    fig, ax = plt.subplots(figsize=(9, 3.7))
    ax.scatter(z, mu, s=3, c=th["grey"], alpha=0.5, label=f"{n:,} Type Ia supernovae", rasterized=True)
    ax.plot(zz, lcdm(zz, *p_l), color=th["c1"], lw=2, label=f"Dark energy universe ($\\Omega_m$ = {om:.2f})")
    ax.plot(zz, eds(zz, *p_e), color=th["c2"], lw=1.6, ls="--", label="Matter only universe")
    ax.plot(zz, milne(zz, *p_m), color=th["fg"], lw=1.2, ls=":", label="Empty universe")
    ax.set_xscale("log"); ax.set_xlabel("Redshift z (log scale)"); ax.set_ylabel("Distance modulus (fainter is higher)")
    ax.set_title("The Hubble diagram", pad=10); ax.legend(frameon=False, fontsize=8, loc="lower right")
    fig.tight_layout(); fig.savefig(f"figures/fig1_hubble_diagram{sfx}.png", dpi=200); plt.close(fig)

    fig, ax = plt.subplots(figsize=(9, 3.4))
    ax.axhline(0, color=th["c2"], lw=1.4, ls="--", label="Matter only universe")
    ax.plot(zz, lcdm(zz, *p_l) - eds(zz, *p_e), color=th["c1"], lw=2, label="Dark energy universe")
    ax.errorbar(binned["z_mid"], binned["resid"], yerr=binned["resid_err"], fmt="o", color=th["fg"], ms=4, capsize=2, label="Supernovae (binned)")
    ax.set_xscale("log"); ax.set_xlabel("Redshift z (log scale)")
    ax.set_ylabel("Fainter than matter only (mag)")
    ax.set_title("Distant supernovae are fainter than a matter only universe allows", pad=10)
    ax.legend(frameon=False, fontsize=8, loc="upper left")
    fig.tight_layout(); fig.savefig(f"figures/fig2_residuals{sfx}.png", dpi=200); plt.close(fig)
print("Done.")

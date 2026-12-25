# ART001: Where We Look for Planets

**Question:** Do the stars that host known exoplanets look like the stars that actually surround us?

We compare 4,003 planet host systems (Open Exoplanet Catalogue) with 2,686 stars within 25 parsecs (HYG database), then look at host distance by detection method and at host metallicity.

* **Article (PDF):** `ART001-Where-We-Look-For-Planets.pdf`
* **Data:** see `data/README.md` (two datasets)
* **Results:** `results/summary.json`, `results/host_vs_nearby_shares.csv`, `results/distance_by_method.csv`
* **Status:** published article, not peer reviewed
* **License:** code MIT. Figures and results derived from HYG are CC BY-SA 4.0.

## Reproduce it

```bash
cd ART001-Where-We-Look-For-Planets
conda env create -f environment.yml
conda activate where-we-look
python code/make_figures.py
```

## Limits

* Hosts are grouped by sky position, so close binaries can merge into one system.
* Host classes come from temperature, nearby stars from spectral type. The match is rough.
* The 25 parsec cut is a choice. Nearby M dwarfs are still undercounted in HYG.
* Metallicity is measured more easily for bright stars, which adds its own bias.
* This is a snapshot (newest planet from 2023) and the percentages are not occurrence rates.

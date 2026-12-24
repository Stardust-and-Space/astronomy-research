# ESS004: The Missing Neptunes

**Question:** Where are the Neptune sized planets on very short orbits?

We split confirmed planets by orbital period and planet size, and look at how the Neptune sized share changes.

* **Paper (PDF):** `ESS004-The-Missing-Neptunes.pdf`
* **Data:** Open Exoplanet Catalogue snapshot, accessed 2026-12-24 (see `data/README.md`)
* **Results:** `results/summary.json` and `results/counts_by_period_and_size.csv`
* **Status:** published essay, not peer reviewed
* **License:** code MIT. Text, figures and results CC BY 4.0. Data keeps its own MIT license.

## Reproduce it

```bash
cd ESS004-The-Missing-Neptunes
conda env create -f environment.yml
conda activate missing-neptunes
python code/make_figures.py
```

## Limits

* The catalogue is a snapshot. Its newest planet dates from 2023, so counts are lower than the NASA Exoplanet Archive.
* Radii exist mostly for transiting planets (96.6% here), and transit surveys favour some sizes and periods over others. The percentages are not occurrence rates.
* The size classes (under 2, 2 to 6, 6 and up Earth radii) and the 3 day cut are simple choices, not official boundaries.

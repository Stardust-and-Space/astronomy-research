# ESS003: Alpha Is Not Always First

**Question:** Is the star named Alpha really the brightest star in its constellation?

For every constellation in the HYG star database, we compare the Alpha star with the brightest star carrying any Greek letter.

* **Paper (PDF):** `ESS003-Alpha-Is-Not-Always-First.pdf`
* **Data:** HYG v4.1, accessed 2026-12-23 (see `data/README.md`)
* **Results:** `results/summary.json` and `results/per_constellation.csv`
* **Status:** published essay, not peer reviewed
* **License:** code MIT. Figures and results derived from HYG are CC BY-SA 4.0.

## Reproduce it

```bash
cd ESS003-Alpha-Is-Not-Always-First
conda env create -f environment.yml
conda activate alpha-order
python code/make_figures.py
```

## Limits

* HYG lists one fixed magnitude per star. Variable stars such as Betelgeuse change over time.
* Components of double stars (for example Kappa 1 and Kappa 2) count under one letter, using the brighter one.
* Ties count as Alpha being the brightest. Two of the 58 are ties.
* Four constellations have no Alpha star in the data and are left out of the main count.

# The Dim Majority

**Question:** How different is the sky you can see from the neighbourhood you actually live in?

We compare the stars visible to the naked eye (apparent magnitude 6.0 or brighter) with every catalogued star within 10 parsecs (about 33 light years) of the Sun, using the HYG star database.

* **Read the essay:** [Check Release!](https://github.com/Stardust-and-Space/astronomy-research/releases/tag/ESS002)
* **Data:** HYG v4.1, downloaded 2026-12-23 (see `data/README.md`)
* **Reproduce:** see below
* **Status:** published essay, not peer reviewed
* **License:** code MIT. Figures and results derived from HYG are CC BY-SA 4.0, matching the data license.

## Reproduce it

```bash
cd articles/2026-12-the-dim-majority
conda env create -f environment.yml
conda activate dim-majority
python code/make_figures.py
```

The script downloads the data on its first run, prints every number used in the essay, writes them to `results/summary.json`, and redraws both figures. If your numbers differ, check the checksum in `data/hygdata_v41.sha256` first.

## Limits

* The catalog is incomplete for the faintest nearby stars, so the share of dim stars is a minimum.
* Distances are the catalog's own values. Newer Gaia measurements can differ.
* Stars in multiple systems are counted as separate stars.
* The naked eye limit of magnitude 6.0 is a convention. City skies show far fewer stars.

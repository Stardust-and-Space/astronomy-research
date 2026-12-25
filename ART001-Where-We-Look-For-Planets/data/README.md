# Data

Two public datasets, both fetched by `code/make_figures.py` if missing.

## 1. Open Exoplanet Catalogue (committed snapshot, about 0.8 MB)

* **File:** `open_exoplanet_catalogue.csv`
* **Source:** https://github.com/OpenExoplanetCatalogue/oec_tables
* **License:** MIT. **Accessed:** 2026-12-24
* **Columns used:** `list`, `radius` (Jupiter radii), `mass` (Jupiter masses), `discoverymethod`, `discoveryyear`, `system_rightascension`, `system_declination`, `system_distance` (parsecs), `hoststar_temperature`, `hoststar_metallicity`
* **Note:** the newest planet in this snapshot was discovered in 2023. Hosts are identified by sky position, so close binaries can merge.

## 2. HYG star database v4.1 (not committed, 34 MB)

* **File:** `hygdata_v41.csv`
* **Source:** https://raw.githubusercontent.com/astronexus/HYG-Database/main/hyg/CURRENT/hygdata_v41.csv (updates at https://codeberg.org/astronexus/hyg)
* **License:** CC BY-SA 4.0. **Accessed:** 2026-12-24
* **Columns used:** `dist` (parsecs, 100000 means unknown), `spect`

Checksums for both files are in the `.sha256` files next to this one.

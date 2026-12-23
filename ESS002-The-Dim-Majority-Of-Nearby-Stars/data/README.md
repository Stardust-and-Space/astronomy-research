# Data

**Dataset:** HYG star database, version 4.1 (file `hygdata_v41.csv`, about 34 MB, not committed)

HYG merges three catalogs: Hipparcos, the Yale Bright Star Catalog and the Gliese Catalog of Nearby Stars.

* **Used copy:** https://raw.githubusercontent.com/astronexus/HYG-Database/main/hyg/CURRENT/hygdata_v41.csv (the archived GitHub copy)
* **Current home:** https://codeberg.org/astronexus/hyg, where future updates are posted
* **Accessed:** 2026-12-23
* **License:** CC BY-SA 4.0. Anything derived from it must be shared under the same license, with credit.
* **Checksum (SHA 256):** see `hygdata_v41.sha256`

## Columns used

* `dist`: distance in parsecs (a value of 100000 means unknown)
* `mag`: apparent magnitude
* `absmag`: absolute magnitude
* `spect`: spectral type
* `ci`: B minus V color index
* `proper`, `gl`: star names

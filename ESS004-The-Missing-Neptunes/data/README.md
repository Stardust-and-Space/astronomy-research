# Data

**Dataset:** Open Exoplanet Catalogue, comma separated tables (`open_exoplanet_catalogue.csv`, about 0.8 MB, committed as the snapshot used)

* **Source:** https://github.com/OpenExoplanetCatalogue/oec_tables (file `comma_separated/open_exoplanet_catalogue.txt`)
* **Accessed:** 2026-12-24
* **License:** MIT
* **Checksum (SHA 256):** see `open_exoplanet_catalogue.sha256`
* **Note:** the catalogue changes over time and its newest planet in this snapshot was discovered in 2023. Keep the committed snapshot if you want to reproduce our exact numbers.

## Columns used

* `radius`: planet radius in Jupiter radii (we convert to Earth radii, 1 Jupiter radius = 11.209 Earth radii)
* `period`: orbital period in days
* `discoverymethod`, `discoveryyear`
* `list`: we keep rows whose list includes "Confirmed planets"

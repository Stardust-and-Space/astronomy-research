# Data

**Dataset:** Pantheon+SH0ES distances for Type Ia supernovae (`pantheon_plus_sh0es.dat`, about 0.6 MB, not committed)

* **Source:** https://github.com/PantheonPlusSH0ES/DataRelease, file `Pantheon+_Data/4_DISTANCES_AND_COVAR/Pantheon+SH0ES.dat`
* **Accessed:** 2026-12-29
* **Terms:** a public data release. Check the repository for its terms and cite the papers in `references.bib`.
* **Checksum (SHA 256):** see `pantheon_plus_sh0es.sha256`

## Columns used

* `zHD`: redshift used for the Hubble diagram
* `MU_SH0ES`, `MU_SH0ES_ERR_DIAG`: distance modulus and its diagonal error (Cepheid calibrated by the SH0ES team)
* `IS_CALIBRATOR`: we keep only rows with 0 (Hubble flow supernovae)

## Cuts

Redshift above 0.01 and not a calibrator, leaving 1,580 of 1,701 rows. Run `python code/make_figures.py` to download the file into this folder if it is missing.

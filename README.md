# Stat 420 Final Project

Code for our Stat 420 final project, built on MIMIC-IV. This repository holds only
code and knitted PDFs. **No MIMIC-IV data is included**, and none may be committed:
the data is covered by the PhysioNet credentialed data use agreement.

## 1. Get the data

1. Get credentialed access to **MIMIC-IV v3.1** on PhysioNet:
   <https://physionet.org/content/mimiciv/3.1/>
2. Add these lines to your user `.Renviron` (in R, `usethis::edit_r_environ()` opens it):

   ```
   RICU_PHYSIONET_USER=<your PhysioNet username>
   RICU_PHYSIONET_PASS=<your PhysioNet password>
   RICU_DATA_PATH=<absolute path to this repo>/Data
   ```

3. Download the data, either with Python (`pip install physionet`, then
   `python Code/download_mimic.py`; use `Code/download_mimic_parallel.py` to resume a
   large download faster) or with `Code/00_download_mimic.Rmd` (ricu). The Python script
   finds `.Renviron` on its own; set `R_ENVIRON_USER` to its path if it is somewhere unusual.

## 2. Where the data goes

The scripts expect this layout (all of `Data/` is ignored by git):

```
Data/
  miiv/mimiciv-3.1/hosp/...        raw MIMIC-IV download (.csv.gz)
  miiv/mimiciv-3.1/icu/...
  Project-specific data/           uncompressed .csv copies of these tables:
      admissions, patients, diagnoses_icd, labevents, emar, emar_detail,
      prescriptions, pharmacy (from hosp/) and chartevents, inputevents (from icu/)
  cache/                           created by the scripts (Parquet extracts)
  Sepsis/                          created by 03_sepsis_cohort.Rmd
```

## 3. R packages

R 4.x with:

```r
install.packages(c("DBI", "duckdb", "dplyr", "tidyr", "data.table",
                   "ggplot2", "knitr", "xgboost", "ricu", "rmarkdown"))
```

DuckDB is set to an 8 GB memory limit in `01_setup_duckdb.Rmd`; lower it if your
machine has less than 16 GB of RAM.

## 4. Run order

All paths are relative, so each file can be knit from the repo root or from `Code/`.

| Step | File | Notes |
|---|---|---|
| 0 | `Code/00_download_mimic.Rmd` | One time only (or use the Python scripts above) |
| 1 | `Code/01_setup_duckdb.Rmd` | Registers the data with DuckDB; run automatically by later files |
| 2 | `Code/02_build_icu_dataset.Rmd` | Builds the stay-level dataset in `Data/cache/` |
| 3 | `Code/03_sepsis_cohort.Rmd` | Builds the sepsis cohort in `Data/Sepsis/` |
| 4 | `Code/modeling.Rmd` | Modeling data; needs steps 2 and 3 |
| 4A / 4B | `Code/modeling_A.Rmd`, `Code/modeling_B.Rmd` | Model versions; each runs `modeling.Rmd` first |

`Code/run_all.Rmd` runs steps 1 to 3 in one go. The first run scans the full tables and
can take a while; later runs reuse the Parquet cache (delete a file in `Data/cache/` to
rebuild it).

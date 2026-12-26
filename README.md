# LakeMetabolizer OLS Time-Series Workflow

**Stephens Lake, Franklin, Tennessee, USA | Four 48-hour campaigns, 2024–2025**

This repository provides the modified ordinary least squares (OLS) workflow
used to estimate time-resolved lake ecosystem metabolism from hourly
dissolved-oxygen observations and environmental forcing at Stephens Lake.
Rather than averaging fitted metabolic contributions across a day, the
adapted workflow retains one estimate for each observation interval. It
produces gross primary production (GPP), ecosystem respiration (ER; stored as
`R` in the original files), net ecosystem production (NEP), and oxygen gas
transfer velocity (KO2).

**Status:** historical-workflow reproducibility package, prepared for manuscript
revision. Original numerical outputs are preserved. Before using the results
in the publication or downstream carbon model, confirm the rate-unit
convention and physical interpretation of the inferred mixing depth described
below. No manuscript or carbon-model results have been silently changed.

## Contents

| Location | Purpose |
|---|---|
| `R/ols_timeseries.R` | Portable interval-specific OLS implementation |
| `run_model.R` | Single-command runner for all four campaigns |
| `notebooks/` | Four recovered historical R Markdown notebooks, with local file paths removed and provenance notes |
| `data/inputs/` | Four original seasonal input workbooks |
| `data/reference_outputs/` | Four original numerical output CSVs |
| `tests/` | Independent Python verification and R numerical comparison |
| `docs/` | Data dictionary and validation report |
| `CITATION.cff`, `NOTICE.md`, `LICENSE` | Attribution, citation and license |

## Reproduce the analyses

From the repository root, install R and required packages:

```r
install.packages(c("LakeMetabolizer", "readxl"))
```

Then run:

```sh
Rscript run_model.R all 0.5
Rscript tests/verify_reference.R
```

For a single campaign, replace `all` with `fall`, `winter`, `spring` or
`summer`. The last argument is the effective mixing depth in metres.
The default is 0.5 m because independent numerical reconstruction shows that
this value reproduces all supplied reference CSVs. This is an inferred
historical model setting, not an assertion that the lake's physical mixing
depth was 0.5 m throughout all campaigns. Other values are scenario analyses
and will not necessarily reproduce the reference outputs.

The runner writes new files into `outputs/`, not the original data:
- `daily_normalized_<season>.csv`: original numerical scaling, labeled
  mg O2 L^-1 d^-1.
- `hourly_rates_<season>.csv`: corresponding rates in mg O2 L^-1 h^-1,
  calculated by dividing the metabolic rates by 24; KO2 remains m/day.
- `sessionInfo.txt`: R and package versions in the executing environment.

The exact historical R/package versions were not recorded in the supplied
notebooks; the independent verification uses the corresponding upstream
formulae. The R driver is supplied with automated tests, but direct R
execution was not available in the preparation environment. The Python
verification **was executed for all four campaigns**.

## Independent verification

With Python 3, use:

```sh
python -m pip install -r requirements-test.txt
python tests/verify_reference.py
```

The check derives gas-transfer velocity, oxygen saturation and OLS
coefficients from the original input workbooks, and reconstructs all 192
interval outputs without fitting to the reference CSVs. It asserts alignment
of the timestamps and numerical agreement with every reference output to
within 1e-6. See `docs/VALIDATION.md` for achieved discrepancies.

## Method

The workflow retains the original LakeMetabolizer OLS formulation, including
wind-speed scaling, Cole gas exchange, Schmidt-number correction, and
oxygen saturation. At each hourly interval, the oxygen
mass balance is fitted without an intercept as a linear function of the
preceding PAR and log-transformed water temperature after subtracting the
oxygen gas-exchange contribution. The historical notebook assigns the
resulting interval estimate to the **end** of that interval.

For an interval length of 1/24 day and gas transfer velocity in m/day, the
regression response is the interval change in dissolved oxygen (mg/L).
The original notebook multiplies the predicted component by the number
of observations per day (24), yielding a **day-normalized rate evaluated
at hourly timestamps**. Hourly time resolution and per-hour units are
distinct: the corresponding per-hour rate is the day-normalized number
divided by 24. The supplied reference CSVs have not been rescaled.
Do not pass these historical day-normalized values to an hourly carbon
balance without an appropriate unit conversion.

Forcing data and clock labels are kept as supplied; the code treats the
input wind column as 2 m height as in the original notebook, and the
oxygen-saturation calculation uses the original package defaults
(altitude 0 m, salinity 0). The manuscript describes ERA5-Land wind at 10 m, whereas the original code
interprets the input column as 2 m. This discrepancy, the unit convention,
and the physical interpretation of the inferred depth are documented in
`docs/VALIDATION.md`. The historical numbers are not changed.

## Citation and related research

Please cite the repository's author (Mahir Tajwar) and the original
LakeMetabolizer publication when using this adapted software:

Winslow LA, Zwart JA, Batt RD, Dugan HA, Woolway RI, Corman JR, Hanson PC,
Read JS (2016). LakeMetabolizer: an R package for estimating lake metabolism
from free-water oxygen using diverse statistical models. *Inland Waters*
6(4), 622–636. https://doi.org/10.1080/IW-6.4.883.

- Original package: https://github.com/GLEON/LakeMetabolizer
- Separate diel carbon-cycle Python–PHREEQC model:
  https://github.com/johncayers/DielLakeCarbon

See `NOTICE.md` and `LICENSE` for software attribution and licensing.
The manuscript-specific data repository is separate and will be linked once
finalized.

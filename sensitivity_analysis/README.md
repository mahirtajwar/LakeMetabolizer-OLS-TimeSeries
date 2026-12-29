# Respiratory quotient sensitivity at Stephens Lake

This supplementary post-processing analysis evaluates the sensitivity of the
modeled dissolved inorganic carbon isotope composition (δ¹³C-DIC) to a
respiratory quotient (RQ, mol CO₂ produced per mol O₂ consumed) of 1.2,
compared with the original value of 1.0.

## Files

- `RQ_input.csv`: 196 hourly model timestamps (49 per campaign) and 12
  required columns, extracted without numerical modification from the
  research team's `Diel_v9_results_allseasons.xlsx` workbook, supplied as
  part of the Stephens Lake manuscript dataset. Timestamps and original
  column names are preserved. This is a subset of numerical data only,
  not a copy of the original modeling software.
- `RQ_sensitivity.py`: standalone Python post-processing script.

## Reproduce the comparison

From the repository root, with Python 3.10 or later:

```sh
python -m pip install numpy pandas
python sensitivity_analysis/RQ_sensitivity.py sensitivity_analysis/RQ_input.csv
```

To save the numerical comparison as a CSV, add
`--output rq_sensitivity_results.csv` to the second command.
The script also accepts the original XLSX workbook (requires openpyxl).

## Input variables and provenance

The input is the archived hourly V9 output: season, timestamp, temperature,
DIC, fitted oxygen-based GPP and ER, the reference modeled δ¹³C-DIC,
hourly-aligned δ¹³C-DIC observations, aqueous CO₂ and bicarbonate
concentrations, and their equilibrium carbon isotope compositions.
The observations in the hourly output include interpolation of 13 discrete
samples per campaign; they are not 49 independent measurements.

The original diel carbon-cycle model was developed by John C. Ayers.
See [DielLakeCarbon](https://github.com/johncayers/DielLakeCarbon) and the
[reference V9 notebook revision](https://github.com/johncayers/DielLakeCarbon/blob/10c296f9a808fb47d52360ab7af5a22417e614db/Diel_C_Isotope_Model_v9.ipynb).
Credit the original model and associated manuscript when using this analysis.
No original model notebook, PHREEQC database, or full carbon model code is
bundled here.

## Method and scope

The published model's isotope-balance recurrence is reconstructed from the
archived V9 outputs. Three fitted isotope parameters (respired-carbon
isotope composition, photosynthetic fractionation, and gas-exchange isotope
scaling) are recovered by least squares from the reference simulation, not
refitted to independent observations. The RQ = 1.0 reconstruction is checked
against the archived baseline before the respiratory carbon conversion
alone is multiplied by 1.2. The photosynthetic conversion remains unchanged.

The baseline was reproduced to a maximum absolute discrepancy below
0.000001‰ in each campaign. The following RMSE values (‰) are computed
against the archived hourly-aligned δ¹³C-DIC comparison series:

| Campaign | RQ 1.0 | RQ 1.2 |
|---|---:|---:|
| Fall 2024 | 0.0993 | 0.1773 |
| Winter 2025 | 0.1285 | 0.1290 |
| Spring 2025 | 0.3418 | 0.4454 |
| Summer 2025 | 0.4971 | 1.1339 |

This is a fixed-parameter sensitivity comparison, not a reoptimization of
the original model or independent validation of its structure. The
separately calculated diagnostic air–water CO₂ flux and pCO₂ are not
recomputed; the internal carbon-balance residual changes. Photochemical
DOC mineralization is not explicitly simulated. The archived metabolic
rate scaling is retained to reproduce the baseline; this comparison does
not resolve the rate-unit interpretation discussed in the main repository
documentation. The results should be considered conditional on the archived
V9 model formulation.

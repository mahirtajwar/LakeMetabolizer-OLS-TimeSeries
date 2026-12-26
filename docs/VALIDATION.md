# Numerical validation

The independent Python check was executed against the four supplied original
input workbooks and four supplied original reference CSV files. Each input
has 49 hourly observations and each output has 48 interval-end timestamps.
The input clocks and output clocks match exactly after interpreting the
original date-only midnight labels.

## Observed absolute differences

| Campaign | Intervals | GPP | ER | NEP | KO2 |
|---|---:|---:|---:|---:|---:|
| Fall 2024 | 48 | 3.1191e-9 | 4.9940e-10 | 4.9707e-10 | 4.8567e-10 |
| Winter 2025 | 48 | 6.2172e-15 | 7.1054e-15 | 8.8818e-15 | 4.6629e-15 |
| Spring 2025 | 48 | 3.5817e-9 | 4.9059e-10 | 4.9059e-10 | 4.9321e-10 |
| Summer 2025 | 48 | 4.9738e-14 | 5.3291e-14 | 5.3291e-14 | 3.3307e-15 |

Values are maximum absolute differences in the original output's native
numerical units. The tolerance is 1e-6. All four checks pass.

The historical effective mixing depth of 0.5 m was determined by
reconstruction, not by independent field measurement or a documented
historical R session. Keeping a 0.5 m setting reproduces the original
model outputs. It does not establish that this was the physical depth
of mixing. The original notebook's wind scaling uses the 2 m column
suffix, although the submitted manuscript describes ERA5-Land wind speed
at 10 m. Both choices are preserved in the historical reconstruction;
the actual source-height interpretation should be reconciled before
publication. The manuscript describes conversion of all times to UTC
and PAR in W/m²; the input workbooks do not themselves encode a timezone
offset.

The rate-unit convention is independently apparent in the original
notebook's formula: the per-interval oxygen mass balance is multiplied
by the number of observations per day (24). The CSVs contain daily-normalized
rates evaluated hourly. The submitted manuscript labels them per hour.
The separate new per-hour columns in the portable runner document the
unit conversion, without modifying the archived reference output or the
downstream carbon model. This discrepancy requires scientific review before
the repository is cited as the final published workflow.

The Python check passed locally. An R runtime was not available locally,
so the R runner has not been directly executed in the preparation
environment. The GitHub Actions workflow includes the direct R comparison.
Numerical reproduction does not constitute independent validation of the
model assumptions or field measurements.

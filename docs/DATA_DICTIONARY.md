# Data dictionary

Four campaigns: fall (18–20 October 2024), winter (7–9 February 2025),
spring (18–20 April 2025), summer (18–20 July 2025).
Each workbook contains 49 hourly timestamps; each reference output has 48
interval-end timestamps. The XLSX and CSV files are byte-identical to those
provided by the researcher. No values have been manually changed.

## Input workbooks (data/inputs/)

| Column | Meaning | Unit / notes |
|---|---|---|
| datetime | Input clock label | Hourly; workbook has no explicit time-zone offset |
| doobs_0.5 | Dissolved oxygen used by the fit | mg O2/L |
| wtr_0.5 | Temperature used by the fit | degrees Celsius |
| wnd_2.0 | Wind-speed forcing | m/s; historical code interprets suffix as 2 m and scales to 10 m |
| par | Light forcing used by the fit | W/m² according to submitted manuscript; theoretical clear-sky PAR |

The filenames refer to ERA5 and the workbooks also include oxygen, temperature
and PAR. The filenames alone do not establish the provenance of every column.
Clock labels are preserved without conversion in the reference outputs. The submitted manuscript states that inputs were harmonized to UTC. Its description of 10 m ERA5-Land winds differs from the historical code interpretation of the input column as 2 m. See the validation report.

## Reference CSV files (data/reference_outputs/)

| Column | Meaning | Unit |
|---|---|---|
| datetime | End of the preceding hourly interval | chronological label |
| GPP | Gross primary production, original numerical output | mg O2 L^-1 d^-1, day-normalized at hourly timestamps |
| R | Respiration (negative denotes consumption) | mg O2 L^-1 d^-1, day-normalized at hourly timestamps |
| NEP | GPP + R | mg O2 L^-1 d^-1, day-normalized at hourly timestamps |
| KO2 | Oxygen gas transfer velocity | m d^-1 |

The R runner writes separately labeled daily-normalized and hourly-rate files.
The latter divide GPP, ER and NEP by 24; KO2 is unchanged.
Reference CSVs preserve historical values and column labels; manuscript
and downstream carbon-model unit conventions require author confirmation.

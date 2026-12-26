#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-or-later
"""Independent reproduction of the historical OLS reference outputs.
Formulas follow the upstream LakeMetabolizer utilities and the original notebooks.
This check doesn't require R and does not edit the original CSVs.
"""
from pathlib import Path
from datetime import datetime
import csv
import numpy as np
from openpyxl import load_workbook

ROOT = Path(__file__).resolve().parents[1]
SEASONS = {"Fall24": "Oct2024", "Winter25": "Feb2025", "Spring25": "Apr2025", "Summer25": "Jul2025"}


def reproduce(month, depth=0.5):
    path = ROOT / "data" / "inputs" / f"ERA5_StephensLake_Weather_{month}_WithUnits.xlsx"
    wb = load_workbook(path, read_only=True, data_only=True)
    rows = list(wb.active.values)
    wb.close()
    hdr = list(rows.pop(0))
    rows = [row for row in rows if row[hdr.index("datetime")] is not None]
    clock = [row[hdr.index("datetime")] for row in rows]
    assert len(clock) == 49 and all((b-a).total_seconds()==3600 for a,b in zip(clock, clock[1:]))
    def a(col):
        return np.asarray([row[hdr.index(col)] for row in rows], dtype=float)
    t, do, wind, par = a("wtr_0.5"), a("doobs_0.5"), a("wnd_2.0"), a("par")
    assert np.all(np.isfinite(np.column_stack((t, do, wind, par))))
    assert np.all(t > 0) and depth > 0
    u10 = wind * (10.0 / 2.0)**0.15
    k600 = (2.07 + .215 * u10**1.7) * 24 / 100
    sc = 1568 - 86.04*t + 2.142*t**2 - .0216*t**3
    ko2 = k600 * (sc/600)**(-.5)
    ts = np.log((298.15-t)/(273.15+t))
    ln_c = 2.00907 + 3.22014*ts + 4.05010*ts**2 + 4.94457*ts**3 - .256847*ts**4 + 3.88767*ts**5
    vapour = 10**(8.10765 - 1750.286/(235+t))
    pressure = (25.3970886*29.92126 - vapour)/(760-vapour)
    sat = np.exp(ln_c)*1.42905*pressure
    # One-hour DO differences; gas transfer is m/day.
    x = np.column_stack([par[:-1], np.log(t[:-1])])
    y = np.diff(do) - ko2[:-1]/24*(sat[:-1]-do[:-1])/depth
    beta = np.linalg.lstsq(x, y, rcond=None)[0]
    gpp, er = (x*beta*24).T
    return clock[1:], np.column_stack((gpp, er, gpp+er, ko2[:-1]))


def parse_time(text):
    for fmt in ("%Y-%m-%d %H:%M:%S", "%m/%d/%Y %H:%M", "%m/%d/%Y", "%Y-%m-%d"):
        try:
            return datetime.strptime(text, fmt)
        except ValueError:
            pass
    raise ValueError(text)


def main():
    print("season,rows,max_abs_GPP_error,max_abs_ER_error,max_abs_NEP_error,max_abs_KO2_error")
    for season, month in SEASONS.items():
        clock, predicted = reproduce(month)
        with (ROOT/"data"/"reference_outputs"/f"GPP_ER_NEP_{season}.csv").open(newline="") as f:
            ref = list(csv.DictReader(f))
        assert len(ref) == len(clock) == 48
        assert [parse_time(r["datetime"]) for r in ref] == clock
        expected = np.array([[float(row[k]) for k in ("GPP","R","NEP","KO2")] for row in ref])
        err = np.max(np.abs(predicted-expected), axis=0)
        assert np.all(err < 1e-6), (season, err)
        assert np.allclose(expected[:,0]+expected[:,1], expected[:,2], atol=1e-7)
        print(f"{season},{len(ref)}," + ",".join(f"{e:.10g}" for e in err))


if __name__ == "__main__":
    main()

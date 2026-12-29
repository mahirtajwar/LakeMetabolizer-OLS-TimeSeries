"""Fixed-parameter RQ sensitivity analysis for Stephens Lake.

Usage: python RQ_sensitivity.py RQ_input.csv
Requires numpy and pandas (openpyxl is optional for XLSX input).

Reconstructs the V9 isotope recurrence from the archived hourly output and the
source notebook Diel_C_Isotope_Model_v9.ipynb (John C. Ayers, GitHub:
johncayers/DielLakeCarbon, commit 10c296f9a808fb47d52360ab7af5a22417e614db).
The three fitted isotope parameters are recovered from the archived baseline
recurrence by least squares, not fitted to observations. The reconstruction
must reproduce the baseline before changing only the respiratory molar
CO2/O2 ratio to 1.2. The photosynthetic conversion remains at 1.0.
The diagnostic gas flux and pCO2 are not recalculated; the isotope-budget
closure residual changes. This is not a reoptimization of the original model.
RMSE uses all archived hourly (interpolated) isotope comparison values.
"""
import argparse
from pathlib import Path
import numpy as np
import pandas as pd

def analyze(path):
    results = []
    path = Path(path)
    if path.suffix.lower() == ".csv":
        m = pd.read_csv(path, float_precision="round_trip", parse_dates=["DateTime"])
    elif path.suffix.lower() == ".xlsx":
        m = pd.read_excel(path)
    else:
        raise ValueError("Use a CSV or XLSX input file.")
    for season, x in m.groupby("Season", sort=False):
        x = x.sort_values("DateTime")
        dic = x.DIC_mgL.to_numpy()
        g = x.GPP_modeled_mgO2Lh.to_numpy()*12.011/32.0
        e = -x.ER_modeled_mgO2Lh.to_numpy()*12.011/32.0
        obs = x.d13C_DIC_measured.to_numpy()
        base = x.d13C_DIC_modeled.to_numpy()
        a = x.d13C_CO2aq_eq.to_numpy()
        b = x.d13C_HCO3_eq.to_numpy()
        tk = x.Temperature_C.to_numpy()+273.15
        t12 = dic/12.011/(1+0.011237*(1+obs/1000))/1000
        f = x.CO2aq_mgL.to_numpy()/44010/t12
        h = x.HCO3_mgL.to_numpy()/61017/t12

        gas = e[1:]-g[1:]-np.diff(dic)
        shift = base[:-1]-obs[:-1]
        co, hc = a[:-1]+shift, b[:-1]+shift
        iso_gas = gas*np.where(gas>0, co-0.8, -8.5-(-373/tk[:-1]+0.19))
        y = dic[1:]*base[1:]-dic[:-1]*base[:-1]+g[1:]*(f[:-1]*co+h[:-1]*hc)
        A = np.column_stack((e[1:], -g[1:]*(f[:-1]+h[:-1]), -iso_gas))
        org, pf, k_iso = np.linalg.lstsq(A, y, rcond=None)[0]

        def simulate(rq):
            out = np.empty(len(dic))
            out[0] = obs[0]
            for i in range(1, len(dic)):
                er = e[i]*rq
                gp = g[i]
                gas_c = er-gp-(dic[i]-dic[i-1])
                shift = out[i-1]-obs[i-1]
                co = a[i-1]+shift
                hc = b[i-1]+shift
                iso_er = er*org
                iso_gpp = gp*(f[i-1]*(co+pf)+h[i-1]*(hc+pf))
                iso_gas = gas_c*(co-0.8 if gas_c>0 else -8.5-(-373/tk[i-1]+0.19))*k_iso
                out[i] = (dic[i-1]*out[i-1]+iso_er-iso_gpp-iso_gas)/dic[i]
            return out
        ref, alternative = simulate(1.0), simulate(1.2)
        max_error = np.max(np.abs(ref-base))
        if max_error > 1e-4:
            raise ValueError(f"{season}: baseline reconstruction failed ({max_error})")
        rmse = lambda v: np.sqrt(np.mean((v-obs)**2))
        results.append({"season":season,"n_hourly":len(x),
                        "baseline_reconstruction_max_error_permil":max_error,
                        "RMSE_RQ1_permil":rmse(ref),
                        "RMSE_RQ1.2_permil":rmse(alternative),
                        "max_abs_change_permil":np.max(np.abs(alternative-ref)),
                        "RQ1_min_permil":ref.min(),"RQ1_max_permil":ref.max(),
                        "RQ1.2_min_permil":alternative.min(),"RQ1.2_max_permil":alternative.max(),
                        "recovered_delta13Corg":org,"recovered_epsilon_p":pf,
                        "recovered_k_gas_iso":k_iso})
    return pd.DataFrame(results)

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", help="RQ_input.csv or the original V9 results workbook")
    parser.add_argument("--output", help="Optional path for a CSV result table")
    args = parser.parse_args()
    result = analyze(args.input)
    print(result.to_string(index=False))
    if args.output:
        result.to_csv(args.output, index=False)

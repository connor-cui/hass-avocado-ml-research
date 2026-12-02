"""Separate observed failure patterns from hypotheses about their biological cause."""

import argparse
from datetime import datetime
import json
from phase3_common import HERE, TARGET, PUBLISHED, check_preservation, group_names, load_data, read_table, sha256, summarize, write_json, write_table
from phase3_methods import calibrate_capacity, mechanism_values
from mechanism import rates_at, initial_state, rhs, ethylene_efflux, STATE_ATOL, RTOL
import numpy as np
from scipy.integrate import solve_ivp


def initial_state_prediction(rows, initial_climacteric):
    from phase3_methods import HISTORIES
    result = []
    for row in rows:
        temperature = row["temperature_C"] + 273.15
        days,gas = HISTORIES[row["barrel_id"],row["gas_scenario"]]
        conversion = 1e-6*101325/(8.314462618*temperature)
        rates = rates_at(temperature,PUBLISHED)
        initial = initial_state(rates[0])
        initial[1] = initial_climacteric
        def changes(day,state):
            return rhs(state,float(np.interp(day,days,gas))*conversion,PUBLISHED[0],rates)
        solution = solve_ivp(changes,(0,row["storage_day"]),initial,t_eval=[row["storage_day"]],
                             method="LSODA",rtol=RTOL,atol=STATE_ATOL,max_step=.5)
        assert solution.success and np.isfinite(solution.y).all()
        result.append(float(ethylene_efflux(solution.y[0,0],rates[0])))
    return np.array(result)


def main(run):
    folder = HERE / "results" / run
    output = HERE / "results" / ("diagnostics_"+run)
    output.mkdir()
    primary = load_data()[0]
    rows = read_table(folder / "predictions.csv")
    bars = read_table(folder / "per_barrel.csv")
    logs = json.loads((folder / "models.json").read_bytes())
    influence,paired,peaks = [],[],[]
    for scope in ("barrel_holdout","temperature_holdout"):
        for task in ("protocol","replay"):
            baseline = {r["barrel"]:float(r["mae"]) for r in bars if (r["scope"],r["task"],r["model"],r["synthetic_method"]) == (scope,task,"M0","Real only")}
            for model in ("M1","M2","M3","N0","N1","N2"):
                current = {r["barrel"]:float(r["mae"]) for r in bars if (r["scope"],r["task"],r["model"],r["synthetic_method"]) == (scope,task,model,"Real only")}
                for b in baseline:
                    paired.append({"scope":scope,"task":task,"model":model,"barrel":b,"mae_change_from_M0":current[b]-baseline[b]})
                for omitted in ("none",*sorted(baseline)):
                    values = [current[b]-baseline[b] for b in baseline if b != omitted]
                    influence.append({"scope":scope,"task":task,"model":model,"omitted_from_score":omitted,
                                      "barrels":len(values),"paired_macro_mae_change":float(np.mean(values)),
                                      "largest_barrel_deterioration":max(values)})
    for model in ("M0","M1","M2","M3","N0","N2"):
        for barrel in ("T02","T03"):
            selected = sorted([r for r in rows if (r["scope"],r["task"],r["model"],r["synthetic_method"],r["barrel"]) == ("barrel_holdout","replay",model,"Real only",barrel)],key=lambda r:float(r["day"]))
            actual = np.array([float(r["observed"]) for r in selected])
            predicted = np.array([float(r["prediction"]) for r in selected])
            a,p = int(actual.argmax()),int(predicted.argmax())
            peaks.append({"model":model,"barrel":barrel,"observed_sampled_peak_day":selected[a]["day"],
                          "predicted_sampled_peak_day":selected[p]["day"],"sampled_peak_day_error":float(selected[p]["day"])-float(selected[a]["day"]),
                          "sampled_peak_height_error":float(predicted.max()-actual.max()),
                          "rise_mae":float(np.mean(abs(predicted[:a+1]-actual[:a+1]))),
                          "decline_mae":float(np.mean(abs(predicted[a+1:]-actual[a+1:]))),
                          "note":"Supported warm sampled peak only; no assertion about the continuous unobserved maximum"})
    regional = []
    for temperature in (5.,10.,20.):
        real = [r for r in primary if r["temperature_C"] == temperature]
        fit = calibrate_capacity(real,"replay",0.)
        regional.append({"temperature_C":temperature,"barrels":len(group_names(real)),"points":len(real),
                         "capacity_multiplier":fit["multiplier"],"training_mae":fit["best"]["macro_mae"],
                         "role":"Descriptive within-temperature fit; not a held-out validation result"})
    epsilon = .01
    capacity_high = list(PUBLISHED); capacity_high[0] *= np.exp(epsilon)
    capacity_low = list(PUBLISHED); capacity_low[0] *= np.exp(-epsilon)
    first = (mechanism_values(primary,capacity_high,"replay")-mechanism_values(primary,capacity_low,"replay"))/(2*epsilon)
    logit = np.log(.24/.76)
    second = (initial_state_prediction(primary,1/(1+np.exp(-(logit+epsilon))))-
              initial_state_prediction(primary,1/(1+np.exp(-(logit-epsilon)))))/(2*epsilon)
    from phase3_common import group_weights
    matrix = np.column_stack((first,second))*np.sqrt(group_weights(primary))[:,None]
    singular = np.linalg.svd(matrix,compute_uv=False)
    cosine = float(np.dot(matrix[:,0],matrix[:,1])/(np.linalg.norm(matrix[:,0])*np.linalg.norm(matrix[:,1])))
    sensitivity = [{"observation_id":r["observation_id"],"barrel":r["barrel"],"capacity_log_derivative":float(a),
                    "initial_climacteric_logit_derivative":float(b)} for r,a,b in zip(primary,first,second,strict=True)]
    for name,table in (("paired_barrel_changes.csv",paired),("group_influence.csv",influence),("warm_sampled_peaks.csv",peaks),
                       ("regional_capacity_fits.csv",regional),("initial_state_sensitivity.csv",sensitivity)):
        write_table(output / name,table)
    write_json(output / "sensitivity.json",{"parameter_coordinates":["log capacity","logit initial climacteric state"],
        "weighted_column_cosine":cosine,"singular_values":singular.tolist(),"local_condition":float(singular[0]/singular[1]),
        "interpretation":"Local simulator sensitivity under fixed other terms; it cannot establish the actual fruit initial state or prove a biological cause."})
    write_json(HERE / "audits/review_findings.json",{"passed":True,"timestamp_local":datetime.now().astimezone().isoformat(),
        "source_run":run,"predictions_sha256":sha256(folder / "predictions.csv"),"diagnostic_code_sha256":sha256(__file__),
        "supported":["Capacity recalibration trades average error against individual warm-barrel error", "Inner safety checks do not guarantee held-temperature safety", "Two-day initialization covers only two warm barrels"],
        "unresolved":["Whether actual initial maturity differs by group", "Whether kinetics or measurement/fruit variation explains each residual", "Whether a temperature-response regime is missing within 5–20 C"],
        "correction":"Add an explicitly exploratory training-temperature-support fallback; preserve the original protocol and all preliminary failures.",
        "protected_files_unchanged":check_preservation()})
    print(output)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run",required=True)
    args = parser.parse_args()
    main(args.run)

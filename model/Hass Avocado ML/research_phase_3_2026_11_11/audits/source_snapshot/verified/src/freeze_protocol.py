"""Freeze the task and tuning rules after baseline reproduction, before model fitting."""

from datetime import datetime, timezone
import json
from phase3_common import HERE, TARGET, check_preservation, load_data, sha256, write_json


def main():
    path = HERE / "audits/protocol.json"
    if path.exists(): raise ValueError("The protocol is frozen; use a new experiment folder for changes.")
    reproduced = json.loads((HERE / "audits/baseline_reproduction.json").read_bytes())
    assert reproduced["passed"]
    rows, _, _, _, inputs, _ = load_data()
    protocol = {
        "frozen_local": datetime.now().astimezone().isoformat(), "frozen_utc": datetime.now(timezone.utc).isoformat(),
        "research_question": "Can a small anchored correction improve temperature transfer without a material group deterioration?",
        "data": {"observation_ids":[r["observation_id"] for r in rows], "barrels":sorted({r["barrel"] for r in rows}),
                 "harvests":sorted({r["harvest"] for r in rows}), "unit":"nmol/kg/s", "targets":"original unaugmented means"},
        "tasks": {
            "protocol": "Known constant storage temperature, nominal inlet and day. The mechanism treats nominal inlet as a declared exposure proxy; measured outlet history is ignored.",
            "replay": "Full verified measured chamber forcing, linearly interpolated as in the original study. This is retrospective replay, not forecasting. Compact ML uses the last available measured-outlet scalar from the same permitted history.",
            "initialized": "Task-A training fits; estimate one positive multiplicative gain using only the held barrel's allowed prefix. Score only its later original observations. No future gas is used."
        },
        "prefix": {"windows_days":[2.,4.], "primary_window_days":2., "minimum_observations":1,
                   "reason":"Only a single regularized scale is estimated, not multiple internal states. A two-day window covers two warm barrels; four days covers all five by sampling schedule.",
                   "gain_bounds":[.5,2.], "gain_shrinkage":1., "zero_baseline_fallback":"gain=1 with explicit unidentifiable-initialization flag",
                   "comparison":"Protocol baselines are restricted to the identical post-window rows."},
        "models": {
            "N0":"Absolute quadratic Ridge", "N1":"Same Ridge with one reversible training-only global scale",
            "N2":"Training-window-max shape Ridge with protocol-predicted positive log-Ridge amplitude, penalty 10",
            "M0":"Published eight-state mechanism", "M1":"One training-fitted capacity multiplier",
            "M2":"Shrink capacity toward M0; an inner group-safety rule can retain identity",
            "M3":"Ridge residual from M0 using baseline, log-time, temperature and log-dose; constrain correction to +/-25 percent of M0"
        },
        "tuning": {"ridge_alphas":[10.,1.,.1], "capacity_bounds":[.5,2.], "capacity_penalties":[.1,1.,10.],
                   "residual_alphas":[10.,100.,1000.], "identity_candidate":True,
                   "mechanism_loss":"Equal-barrel MAE / training-only mean emission + penalty * log(multiplier)^2",
                   "guard":"Accept a correction only if no inner held barrel worsens by more than its mean audited trace tolerance, and macro MAE improves by more than the equal-barrel mean trace tolerance. Otherwise use M0.",
                   "trace_tolerance_role":"A predeclared practical reading-resolution guard, not laboratory variance or a significance test."},
        "splits": {"primary":"Leave one of five whole barrels out", "stress":"Hold out all barrels at each of 5, 10 and 20 degrees Celsius",
                   "inner":"Leave one real training barrel out; redo calibration, scaling and augmentation inside each inner split"},
        "synthetic": {"order":["Real only","Repeat x8","Gaussian 5% x8"], "share":.5,
                      "method":"Existing Hass adapter reusing the WT multiplicative Gaussian arithmetic", "seed":"2026 + barrel number",
                      "mechanistic_calibration":"Real outcomes only; synthetic copies do not recalibrate M1/M2",
                      "S3":"Deferred: no new simulation design is justified by the earlier teacher-blending result. No neural model."},
        "reporting": {"primary":"equal-barrel MAE", "secondary":["RMSE","bias","worst group","temperature","rise","supported sampled peaks"],
                      "missing":"Retain missing/failed predictions in the denominator and report them; never silently select a model-specific subset",
                      "independence":"All Gwanpua outcomes and candidate Eaks curves were previously viewed. No untouched confirmation set is available."},
        "external": {"Eaks1978":"Source audit and exploratory compatibility only until numerical/assay eligibility is verified",
                     "freeze_before_blind_targets": "No genuinely unopened targets have been acquired. Save an exact model/interface freeze for future confirmation."},
        "input_hashes":inputs,
        "source_hashes_at_gate1":{str(p):sha256(p) for p in HERE.joinpath("src").glob("*.py")},
    }
    write_json(path, protocol)
    write_json(HERE / "audits/gate_1.json", {"passed":True,"protocol_sha256":sha256(path),
        "baseline_reproduction_sha256":sha256(HERE / "audits/baseline_reproduction.json"),
        "protected_files_unchanged":check_preservation(), "critique":"Published parameters are source-informed by the same harvest. Prior causal and full-history tasks must remain distinct. Early initialization has one-point support in several groups."})
    print("Gate 1 passed. Protocol frozen.")


if __name__ == "__main__": main()

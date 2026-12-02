"""Freeze the finite comparison before looking at new Phase 4 outer scores."""

import json
from phase4_common import HERE,write_json,sha256,timestamp,check_sources


def main():
    path=HERE/"audits/protocol.json"
    if path.exists():raise FileExistsError("Preserve the frozen protocol")
    assert json.loads((HERE/"audits/cycle_1.json").read_bytes())["passed"]
    write_json(path,dict(frozen_utc=timestamp(),primary="30 original Figure 3 means / five barrels / one harvest",
        models={"M0":"Published mechanism","M1":"Training-only capacity refit","M2":"Absolute quadratic Ridge","M3":"Training-only global-scale quadratic Ridge","M4":"Shape with independently predicted amplitude"},
        mapping_warning="Phase 4 M2/M3/M4 correspond to Phase 3 N0/N1/N2; Phase 3 guarded corrections retain their original historical names",
        tasks={"A":"Protocol nominal inlet as declared proxy; no future gas/emission", "B":"Full verified measured-gas replay; compact Ridge gets last available concentration marker", "C":"Protocol model with bounded regularized scale from first 2 days; separately declared 4-day sensitivity; paired suffix rows"},
        domain="Constant storage=assay temperature; 5/10/20 C and original observed windows. Variable schedules require another verified adapter.",
        outer_splits="Five leave-one-barrel-out and three whole-temperature holdouts",
        ridge_alphas=[10.,1.,.1],synthetic_shares=[.1,.5,.8],gaussian_relative_sd=[.02,.05],copies_per_parent=8,
        selection="Nested real-group validation selects alpha for fixed arms and alpha/noise/share jointly for S2_inner_selected. Outer scores only compare this finite preregistered set; no outer-selected winner refit.",
        weights="Conserve each real parent's group-normalized total mass; synthetic share splits that mass, never adds mass by row count",
        mechanistic_scenarios="Replay-only; calibrate capacity on current real training groups, then four fixed +/-10% capacity/climacteric scenarios through unchanged eight-state solver and allowed measured forcing. All calibration ancestors are recorded.",
        inheritance_limit="Original published V0 parameters were source-informed by this harvest. Fixed transferred constants are assumptions; this remains exploratory development rather than independent validation.",
        noise_limit="Gaussian target perturbation is an assumed response-noise sensitivity experiment, not measured assay variation or a literal validation of the guide's feature-augmentation claim",
        primary_metric="Equal-barrel MAE in nmol/kg/s",secondary=["pooled MAE","equal-barrel and pooled RMSE","bias","worst barrel","temperature-specific","early <=4-day error","sampled interior peaks","coverage and missing predictions"],
        intervals="No predictive interval model is fitted; no invented coverage intervals or timestamp-level significance",
        retired_optional="No new neural networks, XGBoost search, GP augmentation or arbitrary time warps",
        source_integrity=check_sources(),cycle_1_sha256=sha256(HERE/"audits/cycle_1.json")))
    print(sha256(path))


if __name__=="__main__":main()

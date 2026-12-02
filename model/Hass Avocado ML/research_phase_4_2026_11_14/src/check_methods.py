"""Adversarial leakage and real-estimator influence checks before the training campaign."""

import json
from unittest.mock import patch
from phase4_common import HERE,TARGET,load_data,split,group_names,write_json,sha256,check_sources,timestamp
import phase4_common
import methods
from run_phase3 import folds
import joblib
import numpy as np


def main():
    assert json.loads((HERE/"audits/cycle_1.json").read_bytes())["passed"]
    primary=load_data()[0];checks=[];prefix_checks=0
    for scope,fold,held in folds(primary):
        real,test=split(primary,held)
        poisoned=[dict(r,**{TARGET:12345+i}) if r["barrel"] in held else dict(r) for i,r in enumerate(primary)]
        repeated,_=split(poisoned,held)
        assert real==repeated
        for task in ("protocol","replay"):
            configurations=[(m,dict(name="S0",method="Real only",share=0.)) for m in ("M0","M1")]
            configurations += [(m,next(a for a in methods.options(task) if a["name"]=="S2_inner_selected")) for m in ("M2","M3","M4")]
            if task=="replay":configurations += [(m,next(a for a in methods.options(task) if a["name"]=="S3_share_0.5")) for m in ("M2","M3","M4")]
            for model_name,arm in configurations:
                first,log,copies,_,inner=methods.fit(real,task,model_name,arm)
                second,other,_,_,_=methods.fit(repeated,task,model_name,arm)
                assert joblib.hash(first)==joblib.hash(second)
                assert log==other
                forbidden={r["observation_id"] for r in test}
                for manifest in inner:
                    assert not forbidden & set(manifest["training_ids"])
                    assert not forbidden & set(manifest["generator_calibration_ids"])
                assert not forbidden & {r["parent_observation_id"] for r in copies}
                blind=[{k:v for k,v in r.items() if k!=TARGET} for r in test]
                np.testing.assert_array_equal(first.predict(test),second.predict(blind))
                if task=="protocol":
                    future_gas=[dict(r,outlet_last_uL_L=1e9,chamber_days=[0,100],chamber_ethylene_uL_L=[1e9,1e9]) for r in blind]
                    np.testing.assert_array_equal(first.predict(blind),first.predict(future_gas))
                    for barrel in group_names(test):
                        own=[r for r in test if r["barrel"]==barrel]
                        for window in (2.,4.):
                            _,before,record=methods.initialized_prediction(first,own,window)
                            altered=[dict(r,**{TARGET:9999}) if r["storage_day"]>window else r for r in own]
                            _,after,again=methods.initialized_prediction(first,altered,window)
                            assert record==again
                            np.testing.assert_array_equal(before,after);prefix_checks+=1
                checks.append(dict(scope=scope,fold=fold,task=task,model=model_name,arm=arm["name"],passed=True))
        print("Leakage checks passed:",scope,fold,flush=True)
    real,_=split(primary,["T02"])
    absolute,_,_,_=methods.fit_once(real,"protocol","M2","Real only",0.,10.)
    global_scaled,_,_,_=methods.fit_once(real,"protocol","M3","Real only",0.,10.)
    np.testing.assert_allclose(absolute.predict(real),global_scaled.predict(real),rtol=1e-12,atol=1e-12)
    normal,evidence,copies,weights=methods.fit_once(real,"protocol","M2","Gaussian 5% x8",.5,10.)
    modified=[dict(r,**{TARGET:r[TARGET]+1.}) for r in copies]
    with patch.object(methods,"generate",return_value=(modified,weights,[])):
        changed,_,_,_=methods.fit_once(real,"protocol","M2","Gaussian 5% x8",.5,10.)
    assert not np.allclose(normal.predict(real),changed.predict(real),atol=1e-6)
    original_sha=phase4_common.sha256
    def unexplained_change(path):
        return "0"*64 if str(path).endswith("WT_synthetic_data\\Gaussian_Noise_WT.ipynb") else original_sha(path)
    with patch.object(phase4_common,"sha256",side_effect=unexplained_change):
        try:check_sources()
        except AssertionError:pass
        else:raise AssertionError("An unexplained future source change passed")
    write_json(HERE/"audits/cycle_2.json",dict(passed=True,finished_utc=timestamp(),outer_configuration_checks=len(checks),checks=checks,
        initialized_suffix_checks=prefix_checks,synthetic_rows_reached_estimator=evidence["actual_estimator_fit_calls"][-1]["rows"],
        synthetic_target_influence_demonstrated=True,global_scale_control_passed=True,future_unexplained_source_change_rejected=True,
        protocol_sha256=sha256(HERE/"audits/protocol.json"),method_hashes={str(HERE/"src"/f):sha256(HERE/"src"/f) for f in ("methods.py","metrics.py","phase4_common.py")},
        source_integrity=check_sources()))
    print("PASS cycle 2",len(checks),prefix_checks)


if __name__=="__main__":main()

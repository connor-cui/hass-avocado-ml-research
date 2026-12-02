"""Gate 2: execute leakage, unit reconstruction and copy-control checks before the full study."""

from datetime import datetime
import json
from phase3_common import HERE, TARGET, check_preservation, load_data, sha256, split, write_json
from phase3_methods import fit_model, initialized_prediction, mechanism_values, PUBLISHED
import joblib
import numpy as np
from threadpoolctl import threadpool_limits


def main():
    gate1 = json.loads((HERE / "audits/gate_1.json").read_bytes())
    assert gate1["passed"] and gate1["protocol_sha256"] == sha256(HERE / "audits/protocol.json")
    primary = load_data()[0]
    checked, initialized, duplicate_checks = [],[],0
    with threadpool_limits(limits=1):
        for held in ("T02","T08"):
            real,test = split(primary,(held,))
            poisoned_all = [dict(r,**{TARGET:999+i}) if r["barrel"] == held else r for i,r in enumerate(primary)]
            changed_real,changed_test = split(poisoned_all,(held,))
            assert changed_real == real
            for task in ("protocol","replay"):
                normalizations = {}
                for name in ("M0","M1","M2","M3","N0","N1","N2"):
                    model,log = fit_model(real,task,name,"Real only")
                    predicted = model.predict(test)
                    assert np.isfinite(predicted).all() and np.all(predicted >= 0)
                    blind = [{k:v for k,v in r.items() if k != TARGET} for r in test]
                    np.testing.assert_array_equal(predicted,model.predict(blind))
                    again,changed_log = fit_model(changed_real,task,name,"Real only")
                    assert changed_log == log and joblib.hash(model) == joblib.hash(again)
                    np.testing.assert_array_equal(predicted,again.predict(changed_test))
                    duplicate,duplicate_log = fit_model(real,task,name,"Repeat x8")
                    np.testing.assert_allclose(predicted,duplicate.predict(test),atol=1e-10,rtol=1e-10)
                    assert duplicate_log["selected"] == log["selected"]
                    duplicate_checks += 1
                    # Numerical integration may use a different final step for a one-row request.
                    individual = [float(model.predict([r])[0]) for r in test]
                    np.testing.assert_allclose(predicted,individual,atol=2e-6,rtol=2e-5)
                    if name.startswith("N"):
                        shape,scale = model.fitted.components(test)
                        np.testing.assert_array_equal(predicted,np.maximum(0,shape*scale))
                        assert held not in model.fitted.training_scales
                        normalizations[name] = predicted
                    if task == "protocol":
                        altered = [dict(r,outlet_last_uL_L=1e9,chamber_days=[0,30],chamber_ethylene_uL_L=[1e9,1e9]) for r in test]
                        np.testing.assert_array_equal(predicted,model.predict(altered))
                        for window in (2.,4.):
                            suffix,values,record = initialized_prediction(model,test,window)
                            if record["eligible"]:
                                changed = [dict(r,**{TARGET:1e9}) if r["storage_day"] > window else r for r in test]
                                after,second,log2 = initialized_prediction(model,changed,window)
                                np.testing.assert_array_equal(values,second)
                                assert record == log2
                                assert all(r["storage_day"] > window for r in suffix)
                                initialized.append({"held":held,"model":name,"window":window,"prefix_ids":record["prefix_ids"],"suffix_ids":record["suffix_ids"]})
                    checked.append({"held":held,"task":task,"model":name,"selected":log["selected"]})
                np.testing.assert_allclose(normalizations["N0"],normalizations["N1"],atol=1e-10,rtol=1e-10)
    result = {"passed":True,"finished_local":datetime.now().astimezone().isoformat(),
              "protocol_sha256":sha256(HERE / "audits/protocol.json"), "fit_and_hidden_target_checks":len(checked),
              "unchanged_copy_checks":duplicate_checks,"initialized_suffix_checks":len(initialized),
              "checks":checked,"initialization":initialized,
              "source_hashes":{str(p):sha256(p) for p in HERE.joinpath("src").glob("*.py")},
              "protected_files_unchanged":check_preservation(),
              "critique":"One prefix point identifies only a regularized scale under fixed model assumptions. Guards use reading tolerance, not biological confidence. Full replay remains retrospective."}
    write_json(HERE / "audits/gate_2.json",result)
    print(json.dumps({k:v for k,v in result.items() if k not in ("checks","initialization","source_hashes")},indent=2))


if __name__ == "__main__": main()

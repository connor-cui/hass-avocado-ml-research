"""Test all frozen interfaces, including initialization boundaries and future-input rejection."""

from datetime import datetime
import json

from phase3_common import HERE, TARGET, check_preservation, group_names, load_data, read_table, sha256, write_json
from phase3_methods import HISTORIES, initialized_prediction
from predict_frozen import predict
from external_contract_v3 import review, self_test
import joblib
import numpy as np


def input_row(row, replay=False):
    result = {k:row[k] for k in ("barrel","observation_id","storage_day","temperature_C","assay_temperature_C","inlet_numeric_uL_L","time_origin")}
    if replay:
        days,gas = HISTORIES[row["barrel_id"],row["gas_scenario"]]
        result.update(chamber_days=days.tolist(),chamber_ethylene_uL_L=gas.tolist(),chamber_unit="uL/L")
    return result


def main():
    primary = load_data()[0]
    folder = HERE / "frozen"
    manifest = json.loads((folder / "manifest.json").read_bytes())
    checked = initialized = rejections = 0
    for identifier,record in manifest["models"].items():
        task,name = identifier.split("_",1)
        fitted = joblib.load(record["path"])
        payload = {"task":task,"model":name,"rows":[input_row(r,task == "replay") for r in primary]}
        result = predict(payload)
        np.testing.assert_allclose([r["prediction"] for r in result["predictions"]],fitted.predict(primary),atol=2e-7,rtol=2e-6)
        assert [r["observation_id"] for r in result["predictions"]] == [r["observation_id"] for r in primary]
        if task == "protocol":
            changed = dict(payload,rows=[dict(r,outlet_last_uL_L=1e10,chamber_days=[0,30],chamber_ethylene_uL_L=[1e10,1e10]) for r in payload["rows"]])
            assert predict(changed) == result
            for window in (2.,4.):
                groups = [b for b in group_names(primary) if any(r["barrel"] == b and r["storage_day"] <= window for r in primary)]
                future = [r for r in primary if r["barrel"] in groups and r["storage_day"] > window]
                prefix = [dict(input_row(r),emission_nmol_kg_s=r[TARGET]) for r in primary if r["barrel"] in groups and r["storage_day"] <= window]
                packet = {"task":"initialized","model":name,"window_days":window,"rows":[input_row(r) for r in future],"prefix":prefix}
                answer = predict(packet)
                expected = {}
                for b in groups:
                    suffix,values,_ = initialized_prediction(fitted,[r for r in primary if r["barrel"] == b],window)
                    expected.update({r["observation_id"]:float(v) for r,v in zip(suffix,values,strict=True)})
                np.testing.assert_allclose([r["prediction"] for r in answer["predictions"]],[expected[r["observation_id"]] for r in future],atol=2e-7)
                initialized += 1
        checked += 1
    sample = input_row(primary[0])
    invalid = [
        {"task":"protocol","rows":[dict(sample,observed=.1)]},
        {"task":"protocol","rows":[dict(sample,temperature_C=30,assay_temperature_C=30)]},
        {"task":"protocol","rows":[dict(sample,storage_day=100)]},
        {"task":"protocol","rows":[dict(sample,time_origin="harvest") ]},
        {"task":"protocol","rows":[dict(sample,assay_temperature_C=25)]},
        {"task":"replay","rows":[sample]},
        {"task":"initialized","rows":[dict(sample,storage_day=3)],"window_days":2,"prefix":[]},
        {"task":"initialized","rows":[dict(sample,storage_day=3)],"window_days":2,
         "prefix":[dict(sample,storage_day=2.5,emission_nmol_kg_s=.1)]},
    ]
    for payload in invalid:
        try: predict(payload)
        except (ValueError,AssertionError,KeyError): rejections += 1
        else: raise AssertionError("Invalid prediction input was accepted")
    tests = self_test()
    inventory = read_table(HERE / "data/source_inventory_v1.csv")
    assert not review(inventory,{"role":"training"})["eligible_for_manual_adapter_review"]
    result = {"passed":True,"timestamp_local":datetime.now().astimezone().isoformat(),
              "frozen_interfaces_checked":checked,"initialized_interfaces_checked":initialized,"invalid_prediction_inputs_rejected":rejections,
              "external_contract":tests,"candidate_inventory_rejected_as_numerical_data":True,
              "model_manifest_sha256":sha256(folder / "manifest.json"),"protected_files_unchanged":check_preservation(),
              "limit":"These are software/reproduction checks on development inputs, not independent biological validation."}
    write_json(HERE / "audits/frozen_interface_verification.json",result)
    print(json.dumps(result,indent=2))


if __name__ == "__main__": main()

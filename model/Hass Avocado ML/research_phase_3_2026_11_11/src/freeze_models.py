"""Fit the shortlisted research interfaces on all thirty development means, then freeze hashes."""

import argparse
from datetime import datetime,timezone
from importlib.metadata import version
import json
import sys

from phase3_common import HERE, TARGET, check_preservation, load_data, sha256, write_json
from phase3_methods import fit_model
from support_policy import SupportedCorrection
from run_phase3 import model_hashes
import joblib
import numpy as np
from threadpoolctl import threadpool_limits


def main(name):
    if "/" in name or "\\" in name or name in (".",".."): raise ValueError("Use a new local folder name.")
    gate = json.loads((HERE / "audits/gate_3.json").read_bytes())
    assert gate["passed"] and gate["method_hashes"] == model_hashes()
    final = json.loads((HERE / "results/final/verification.json").read_bytes())
    assert final["passed"]
    primary,_,_,_,inputs,_ = load_data()
    folder = HERE / name
    folder.mkdir()
    entries = {}
    with threadpool_limits(limits=1):
        for task in ("protocol","replay"):
            for model_name in ("M0","M1","M2","M3","N0","N1","N2"):
                model,fit = fit_model(primary,task,model_name,"Real only")
                candidates = [(task+"_"+model_name,model)]
                if model_name in ("M2","M3"):
                    candidates.append((task+"_"+model_name+"_supported",SupportedCorrection(model,task,tuple(sorted({r["temperature_C"] for r in primary})))))
                for identifier,fitted in candidates:
                    path = folder / (identifier+".joblib")
                    joblib.dump(fitted,path)
                    blind = [{k:v for k,v in r.items() if k != TARGET} for r in primary]
                    np.testing.assert_array_equal(fitted.predict(primary),joblib.load(path).predict(blind))
                    entries[identifier] = {"path":str(path),"sha256":sha256(path),"fit":fit,
                                           "training_ids":[r["observation_id"] for r in primary],"task":task}
    source = {**model_hashes(),**{str(p):sha256(p) for p in HERE.joinpath("src").glob("*.py")}}
    manifest = {"created_local":datetime.now().astimezone().isoformat(),"created_utc":datetime.now(timezone.utc).isoformat(),
        "command":[sys.executable,*sys.argv],"models":entries,"source_hashes":source,"input_hashes":inputs,
        "protocol_sha256":sha256(HERE / "audits/protocol.json"),"amendment_sha256":sha256(HERE / "audits/amendment_1.json"),
        "training_ids":[r["observation_id"] for r in primary],"training_harvests":sorted({r["harvest"] for r in primary}),
        "temperature_domain_C":[5,20],"training_synthetic_method":"Real only",
        "default_research_reference":"M0","new_external_targets_acquired":0,"independent_confirmation_complete":False,
        "initialization":"One bounded regularized scale from the declared prefix; not a reconstruction of multiple biological states",
        "forcing_convention":"Protocol uses known nominal inlet as an exposure proxy. Full measured replay requires its verified history. Inherited chamber conversion uses 101325 Pa.",
        "package_versions":{p:version(p) for p in ("numpy","scipy","scikit-learn","joblib")},
        "protected_files_unchanged":check_preservation()}
    write_json(folder / "manifest.json",manifest)
    print(folder)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--name",default="frozen")
    args = parser.parse_args()
    main(args.name)

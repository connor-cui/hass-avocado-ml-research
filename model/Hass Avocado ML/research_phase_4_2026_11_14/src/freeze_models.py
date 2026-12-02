"""Create new full-development research interfaces; retain M0 as the default reference."""

import json
from importlib.metadata import version
from pathlib import Path
from phase4_common import HERE,TARGET,load_data,write_json,sha256,check_sources,timestamp
from methods import fit,options
import joblib
import numpy as np
from threadpoolctl import threadpool_limits


def run(name):
    if Path(name).name!=name or name in (".",".."):raise ValueError("Choose a new freeze folder name")
    assert json.loads((HERE/"audits/cycle_3.json").read_bytes())["passed"]
    assert json.loads((HERE/"results/final/verification.json").read_bytes())["passed"]
    check_sources();folder=HERE/name;folder.mkdir();real=load_data()[0];models={}
    with threadpool_limits(limits=1):
        for task in ("protocol","replay"):
            for model_name in ("M0","M1","M2","M3","M4"):
                arms=[dict(name="S0",method="Real only",share=0.)]
                if model_name in ("M2","M3","M4"):arms.append(next(a for a in options(task) if a["name"]=="S2_inner_selected"))
                for arm in arms:
                    fitted,evidence,_,_,_=fit(real,task,model_name,arm)
                    identifier=task+"_"+model_name+("_S2" if arm["name"]!="S0" else "")
                    path=folder/(identifier+".joblib");joblib.dump(fitted,path)
                    blind=[{k:v for k,v in r.items() if k!=TARGET} for r in real]
                    np.testing.assert_array_equal(fitted.predict(blind),joblib.load(path).predict(blind))
                    models[identifier]=dict(path=str(path),sha256=sha256(path),fit=evidence,arm=arm["name"],task=task)
    source_files=[HERE/"src"/name for name in ("methods.py","phase4_common.py","external.py")]
    old=json.loads((HERE/"results/final/execution.json").read_bytes())
    manifest=dict(created_utc=timestamp(),models=models,training_ids=[r["observation_id"] for r in real],
        training_groups=sorted({r["barrel"] for r in real}),training_harvests=sorted({r["harvest"] for r in real}),
        training_studies=sorted({r["source"] for r in real}),unit="nmol/kg/s",default_reference="protocol_M0",
        comparison_role="Research shortlist, not outer-selected deployable winners",independent_confirmation_complete=False,
        source_hashes={str(p):sha256(p) for p in source_files},historical_input_hashes=load_data()[4],
        package_versions={p:version(p) for p in ("numpy","scipy","scikit-learn","joblib")},
        protocol_sha256=sha256(HERE/"audits/protocol.json"),accepted_sources_sha256=sha256(HERE/"audits/accepted_sources_v1.json"),
        final_execution_sha256=sha256(HERE/"results/final/execution.json"),source_integrity=check_sources())
    write_json(folder/"manifest.json",manifest)
    print(folder)


if __name__=="__main__":
    import argparse
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument("--name",default="frozen")
    run(parser.parse_args().name)

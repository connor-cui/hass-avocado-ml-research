"""Expose the current experiment through the preserved main Hass launcher."""

import argparse
import json
from phase4_common import HERE,check_sources,read_rows


def main(argv=None):
    parser=argparse.ArgumentParser(description=__doc__)
    actions=parser.add_subparsers(dest="action",required=True)
    for name in ("status","datasets","audit-data","models-current"):actions.add_parser(name)
    for name in ("evaluate-current","train-synthetic","reproduce-baselines","results-current","verify-current"):
        p=actions.add_parser(name);p.add_argument("--run",default="final")
    p=actions.add_parser("freeze-current");p.add_argument("--name",default="frozen")
    p=actions.add_parser("external-predict")
    for flag in ("features","manifest","output"):p.add_argument("--"+flag,required=True)
    p.add_argument("--freeze",default="frozen");p.add_argument("--model",default="M0")
    p=actions.add_parser("external-score")
    for flag in ("predictions","targets","manifest","output"):p.add_argument("--"+flag,required=True)
    args=parser.parse_args(argv)
    if args.action=="status":
        result={"phase":str(HERE),"source_integrity":check_sources(),"external_confirmation":"No accepted untouched harvest",
                "runs":[p.name for p in (HERE/"results").iterdir() if p.is_dir()]}
        print(json.dumps(result,indent=2))
    elif args.action=="datasets":print((HERE/"data/inventory_summary_v2.json").read_text(encoding="utf-8"))
    elif args.action=="audit-data":
        from review_data import run
        print(json.dumps(run(),indent=2))
    elif args.action=="models-current":
        path=HERE/"frozen/manifest.json"
        print(json.dumps(json.loads(path.read_bytes())["models"] if path.exists() else {"status":"No Phase 4 full-development freeze yet"},indent=2))
    elif args.action in ("evaluate-current","train-synthetic"):
        from experiment import run
        run(args.run)
    elif args.action=="reproduce-baselines":
        from reproduce_phase3 import run
        run(args.run)
    elif args.action=="results-current":
        path=HERE/"results"/args.run/"metrics.csv"
        print(json.dumps({"metrics":str(path),"rows":read_rows(path)},indent=2))
    elif args.action=="verify-current":
        from verify_experiment import run
        print(json.dumps(run(args.run),indent=2))
    elif args.action=="freeze-current":
        from freeze_models import run
        run(args.name)
    elif args.action=="external-predict":
        from external import predict_external
        predict_external(args.features,args.manifest,args.output,args.freeze,args.model)
    elif args.action=="external-score":
        from external import score_external
        score_external(args.predictions,args.targets,args.manifest,args.output)


if __name__=="__main__":main()

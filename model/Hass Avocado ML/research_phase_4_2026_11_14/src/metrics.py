"""Physical-unit scores on real observations; time points never count as new barrels."""

from collections import defaultdict
import numpy as np


def calculate(rows):
    grouped=defaultdict(list)
    for row in rows:grouped[row["scope"],row["task"],row["model"],row["arm"]].append(row)
    macro=[];per_group=[]
    for keys,records in grouped.items():
        info=dict(zip(("scope","task","model","arm"),keys));scores=[];all_errors=[]
        for barrel in sorted({r["barrel"] for r in records}):
            own=sorted([r for r in records if r["barrel"]==barrel],key=lambda r:float(r["day"]))
            valid=[r for r in own if r["prediction"] is not None and np.isfinite(float(r["prediction"]))]
            complete=len(valid)==len(own)
            actual=np.array([float(r["observed"]) for r in valid]);predicted=np.array([float(r["prediction"]) for r in valid]);errors=predicted-actual
            summary=dict(info,barrel=barrel,temperature_C=float(own[0]["temperature_C"]),attempted=len(own),valid=len(valid),missing=len(own)-len(valid),
                coverage=len(valid)/len(own),mae=float(np.mean(abs(errors))) if complete else None,
                rmse=float(np.sqrt(np.mean(errors**2))) if complete else None,bias=float(np.mean(errors)) if complete else None,
                early_mae=None,sampled_peak_magnitude_error=None,sampled_peak_day_error=None)
            if complete:
                early=[i for i,r in enumerate(own) if float(r["day"])<=4]
                if early:summary["early_mae"]=float(np.mean(abs(errors[early])))
                peak=int(actual.argmax())
                if 0<peak<len(own)-1:
                    estimated=int(predicted.argmax())
                    summary.update(sampled_peak_magnitude_error=float(predicted[estimated]-actual[peak]),
                        sampled_peak_day_error=float(own[estimated]["day"])-float(own[peak]["day"]))
                all_errors.extend(errors)
            per_group.append(summary);scores.append(summary)
        complete=all(s["missing"]==0 for s in scores)
        macro.append(dict(info,barrels=len(scores),points=len(records),missing=sum(s["missing"] for s in scores),coverage=sum(s["valid"] for s in scores)/len(records),
            macro_mae=float(np.mean([s["mae"] for s in scores])) if complete else None,
            pooled_mae=float(np.mean(abs(np.array(all_errors)))) if complete else None,
            macro_rmse=float(np.mean([s["rmse"] for s in scores])) if complete else None,
            pooled_rmse=float(np.sqrt(np.mean(np.array(all_errors)**2))) if complete else None,
            macro_bias=float(np.mean([s["bias"] for s in scores])) if complete else None,
            pooled_bias=float(np.mean(all_errors)) if complete else None,
            worst_barrel_mae=max(s["mae"] for s in scores) if complete else None))
    return macro,per_group

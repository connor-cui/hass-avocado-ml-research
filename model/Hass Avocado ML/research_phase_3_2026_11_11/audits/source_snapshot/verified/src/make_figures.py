"""Create a small set of readable figures and post-fit diagnostics from saved results."""

import argparse
import json
import os
from tempfile import TemporaryDirectory

from phase3_common import HERE, TARGET, PUBLISHED, load_data, read_table, write_table, write_json
from phase3_methods import NormalizedModel, ResidualModel, mechanism_values, residual_inputs
import joblib
import numpy as np


def main(run):
    folder = HERE / "results" / run
    rows,macro,bars = [read_table(folder / name) for name in ("predictions.csv","macro.csv","per_barrel.csv")]
    models = json.loads((folder / "models.json").read_bytes())
    primary = load_data()[0]
    destination = HERE / "figures" / run
    destination.mkdir()
    diagnostic = []
    for log in models:
        if log["synthetic_method"] != "Real only": continue
        model = joblib.load(log["path"])
        test = [r for r in primary if (r["barrel"] == log["fold"] if log["scope"] == "barrel_holdout" else r["temperature_C"] == float(log["fold"].split("_")[-1]))]
        for barrel in sorted({r["barrel"] for r in test}):
            own = [r for r in test if r["barrel"] == barrel]
            item = {"scope":log["scope"],"fold":log["fold"],"task":log["task"],"model":log["model"],"barrel":barrel}
            if isinstance(model,NormalizedModel):
                raw = model.fitted.predict(own)[3]
                item["raw_negative_points"] = int(np.sum(raw < 0))
                if log["model"] == "N2":
                    shape,scale = model.fitted.components(own)
                    actual = np.array([r[TARGET] for r in own])
                    # Actual scale appears only in this post-fit score; it never enters prediction.
                    observed_scale = float(actual.max())
                    item.update(predicted_scale=float(scale[0]),observed_window_maximum=observed_scale,
                        scale_ratio=float(scale[0]/observed_scale),
                        retrospective_window_normalized_shape_mae=float(np.mean(abs(np.maximum(0,shape)-actual/observed_scale))),
                        diagnostic_role="Retrospective shape score only; never used in model selection or reconstruction")
            elif isinstance(model,ResidualModel):
                baseline = mechanism_values(own,PUBLISHED,log["task"])
                delta = model.estimator.predict(model.scaler.transform(residual_inputs(own,baseline)))
                item["active_residual_bounds"] = int(np.sum(abs(delta) > .25*baseline))
            diagnostic.append(item)
    write_table(folder / "postfit_diagnostics.csv",diagnostic)
    with TemporaryDirectory(dir=destination) as scratch:
        os.environ["MPLCONFIGDIR"] = scratch
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        colors = {"M0":"#b5652d","M1":"#087d65","M2":"#8051a3","M3":"#355c9c"}
        names = {"M0":"Published mechanism","M1":"Capacity refit","M2":"Guarded capacity","M3":"Bounded residual"}
        fig,axes = plt.subplots(2,3,figsize=(11.5,7),layout="constrained")
        for ax,barrel in zip(axes.flat,("T02","T03","T05","T06","T08")):
            selected = sorted([r for r in rows if (r["scope"],r["task"],r["model"],r["synthetic_method"],r["barrel"]) == ("barrel_holdout","replay","M0","Real only",barrel)],key=lambda r:float(r["day"]))
            days = [float(r["day"]) for r in selected]
            ax.scatter(days,[float(r["observed"]) for r in selected],color="black",s=22,label="Measured means",zorder=5)
            for model,style in (("M0","--"),("M1","-"),("M2",":")):
                curve = sorted([r for r in rows if (r["scope"],r["task"],r["model"],r["synthetic_method"],r["barrel"]) == ("barrel_holdout","replay",model,"Real only",barrel)],key=lambda r:float(r["day"]))
                ax.plot(days,[float(r["prediction"]) for r in curve],style,color=colors[model],label=names[model])
            ax.set(title=f"{barrel} · {selected[0]['temperature_C']} °C",xlabel="Storage day",ylabel="Efflux (nmol/kg/s)",ylim=(0,None))
        axes.flat[-1].axis("off")
        axes.flat[-1].legend(*axes.flat[0].get_legend_handles_labels(),loc="center",frameon=False)
        fig.suptitle("Real held-out barrels · full measured-input replay\nCurves connect predictions at the original assay days")
        fig.savefig(destination / "replay_curves.png",dpi=150); plt.close(fig)

        labels=("M0","M1","M2","M3","N0","N1","N2")
        fig,axes = plt.subplots(1,2,figsize=(11,4.8),layout="constrained",sharey=True)
        for ax,task in zip(axes,("protocol","replay"),strict=True):
            values=[float(next(r for r in macro if (r["scope"],r["task"],r["model"],r["synthetic_method"]) == ("barrel_holdout",task,m,"Real only"))["macro_mae"]) for m in labels]
            ax.bar(labels,values,color=[colors.get(m,"#749ba5") for m in labels])
            for i,v in enumerate(values): ax.text(i,v+.004,f"{v:.3f}",ha="center",fontsize=9)
            ax.set(title=task,xlabel="Frozen model comparison",ylabel="Equal-barrel MAE (nmol/kg/s)",ylim=(0,max(values)+.04))
        fig.suptitle("Same 30 real observations · five barrels · one harvest\nLower error is better; mean error alone does not establish reliable transfer")
        fig.savefig(destination / "model_comparison.png",dpi=150); plt.close(fig)

        fig,axes = plt.subplots(1,2,figsize=(10.8,4.9),layout="constrained")
        for ax,task in zip(axes,("protocol","replay"),strict=True):
            for model in ("M0","M1","M2","M3"):
                values=[]
                for temperature in (5.,10.,20.):
                    group=[float(r["mae"]) for r in bars if (r["scope"],r["task"],r["model"],r["synthetic_method"]) == ("temperature_holdout",task,model,"Real only") and float(r["temperature_C"]) == temperature]
                    values.append(float(np.mean(group)))
                ax.plot((5,10,20),values,"o-",color=colors[model],label=names[model])
            ax.set(title=task,xlabel="Held-out temperature (°C)",ylabel="Equal-barrel MAE (nmol/kg/s)",xticks=(5,10,20))
            ax.legend(fontsize=8,frameon=False)
        fig.suptitle("An entire temperature is absent from correction fitting\nThe support-aware policy retains M0 outside the correction's training range")
        fig.savefig(destination / "temperature_transfer.png",dpi=150); plt.close(fig)

        fig,axes = plt.subplots(1,2,figsize=(11,4.9),layout="constrained")
        compared=("M0","M1","M2","M3","N0","N2")
        for ax,window,count,groups in zip(axes,(2,4),(10,21),(2,5),strict=True):
            for task,color,offset,label in ((f"protocol_after_{window}d","#b5b9bd",-.18,"Protocol on matched later rows"),
                                            (f"initialized_{window}d","#087d65",.18,"Allowed early scale update")):
                values=[float(next(r for r in macro if (r["scope"],r["task"],r["model"],r["synthetic_method"]) == ("barrel_holdout",task,m,"Real only"))["macro_mae"]) for m in compared]
                ax.bar(np.arange(len(compared))+offset,values,width=.36,color=color,label=label)
            ax.set(title=f"First {window} days · {count} later means / {groups} barrels",xticks=range(len(compared)),xticklabels=compared,
                   xlabel="Model",ylabel="Equal-barrel MAE (nmol/kg/s)")
            ax.legend(fontsize=8,frameon=False)
        fig.suptitle("Early observations can change amplitude, not solve every curve error\nCompare the paired bars within each window; the two panels have different cohorts")
        fig.savefig(destination / "early_initialization.png",dpi=150); plt.close(fig)

        fig,ax = plt.subplots(figsize=(10.6,4.9),layout="constrained")
        cases=[(task,m) for task in ("protocol","replay") for m in ("N0","N2","M3")]
        for method,color,offset,label in (("Repeat x8","#b5b9bd",-.18,"Unchanged copies"),("Gaussian 5% x8","#087d65",.18,"Gaussian copies")):
            changes=[]
            for task,m in cases:
                def score(method_name):
                    return float(next(r for r in macro if (r["scope"],r["task"],r["model"],r["synthetic_method"]) == ("barrel_holdout",task,m,method_name))["macro_mae"])
                changes.append(score(method)-score("Real only"))
            ax.bar(np.arange(len(cases))+offset,changes,width=.36,color=color,label=label)
        ax.axhline(0,color="black",linewidth=.8)
        ax.set(xticks=range(len(cases)),xticklabels=[t+"\n"+m for t,m in cases],ylabel="MAE change from real-only training (nmol/kg/s)")
        ax.ticklabel_format(axis="y",style="plain",useOffset=False)
        ax.legend(frameon=False)
        fig.suptitle("Training-only augmentation · the original test measurements never change\nBelow zero helps; copy counts do not add independent fruit experiments")
        fig.savefig(destination / "augmentation_control.png",dpi=150); plt.close(fig)
    write_json(destination / "figure_registry.json",{"run":run,"figures":[p.name for p in destination.glob("*.png")],
        "data_source":str(folder / "predictions.csv"),"count":5})
    print(destination)


if __name__ == "__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run",required=True)
    args=parser.parse_args()
    main(args.run)

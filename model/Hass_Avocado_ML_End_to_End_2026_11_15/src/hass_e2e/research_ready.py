"""Research-ready phase for the cold-storage hybrid (declaration: results/ml_benchmark/RESEARCH_READY_DECLARATION.md).

Rows are dicts: id, group, day (days at the ripening temperature), storage_t, weeks, ripen_t (default 20), y (uL/kg/h).
The protected Gwanpua functions are reused unchanged; the storage-aware mechanism only wraps their inputs.
"""

from __future__ import annotations

import itertools
import math
import warnings
from concurrent.futures import ProcessPoolExecutor

from . import ml_benchmark as mb  # imports model_adapters first (.deps path)
import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import minimize

import mechanism as mech

from .common import write_json, write_rows

PUBLISHED = tuple(mb.legacy.PUBLISHED)
EA_CLIM = 59000.0
TREF = mech.REFERENCE_K
UL = mb.UL_PER_NMOL_20C
TC_PRIMARY = 7.0
FROZEN_XGB = dict(n_estimators=300, max_depth=3, learning_rate=0.05, subsample=0.8, reg_lambda=1.0)
BOUND = 1.5
FEATURES = ("day", "storage_t", "weeks", "chilled", "thermal", "chill_weeks", "mech_log_efflux", "mech_log_gas", "mech_frac")


# ------------------------------------------------------------------ data

def prepare(rows):
    out = []
    for r in rows:
        r = dict(r)
        r.setdefault("ripen_t", 20.0)
        if r["weeks"] == 0:
            r["storage_t"] = r["ripen_t"]
        r["chilled"] = 1.0 if r["storage_t"] <= 0.5 else 0.0
        r["thermal"] = mb.thermal_days([(r["storage_t"], 7 * r["weeks"]), (r["ripen_t"], r["day"])])
        r["chill_weeks"] = r["weeks"] if (r["storage_t"] <= 5.0 and r["weeks"] > 0) else 0.0
        out.append(r)
    return out


def eaks_training():
    return prepare([dict(id=r["id"], group=r["group"], day=r["day"], storage_t=r["storage_t"], weeks=r["weeks"],
                         y=r["y"], study="Eaks1983") for r in mb.build_e69()])


def eaks_5c():
    from . import eaks_5c_test as t5
    return prepare([dict(r, study="Eaks1983-Fig5") for r in t5.load_5c()])


# ------------------------------------------------------------------ storage-aware mechanism

def _groups(rows):
    by = {}
    for r in rows:
        by.setdefault(r["group"], []).append(r)
    return by


def simulate(rows, theta=None, tc=TC_PRIMARY):
    """theta = dict(params=5-tuple, ea=J/mol, a=damage rate per degree-week, scale). Returns id -> (y, log gas, frac)."""
    theta = theta or dict(params=PUBLISHED, ea=EA_CLIM, a=0.0, scale=1.0)
    params, ea, a, scale = theta["params"], theta["ea"], theta["a"], theta["scale"]
    out = {}
    for _, own in _groups(rows).items():
        f = own[0]
        dose = f["weeks"] * max(0.0, tc - f["storage_t"])
        segs = ([(f["storage_t"], 7 * f["weeks"], 1.0)] if f["weeks"] > 0 else [])
        segs.append((f["ripen_t"], max(r["day"] for r in own), math.exp(-a * dose)))
        days = sorted({r["day"] for r in own if r["day"] > 0})
        state = None
        for k, (temp_c, duration, cap_mult) in enumerate(segs):
            kelvin = temp_c + 273.15
            rates = list(mech.rates_at(kelvin, params))
            rates[1] *= math.exp((ea - EA_CLIM) * (1 / TREF - 1 / kelvin) / mech.GAS_CONSTANT)
            conversion = 1e-6 * 101325 / (8.314462618 * kelvin)
            if state is None:
                state = mech.initial_state(rates[0])
            capacity = params[0] * cap_mult
            last = k == len(segs) - 1

            def rhs(t, s, rates=tuple(rates), capacity=capacity):
                return mech.rhs(s, 0.0 * conversion, capacity, rates)

            t_eval = days if last else [duration]
            sol = solve_ivp(rhs, (0, max(t_eval)), state, method="LSODA", t_eval=t_eval, rtol=mech.RTOL,
                            atol=mech.STATE_ATOL, max_step=0.5)
            if not sol.success:
                raise RuntimeError(sol.message)
            if not last:
                state = sol.y[:, -1]
                continue
            eff = mech.ethylene_efflux(sol.y[0], rates[0]) * UL * scale
            for r in own:
                if r["day"] <= 0:
                    out[r["id"]] = (mech.INITIAL_EFFLUX * UL * scale, -12.0, 0.24)
                else:
                    i = days.index(r["day"])
                    out[r["id"]] = (float(eff[i]), float(math.log(max(sol.y[0][i], 1e-9))), float(sol.y[1][i]))
    return out


def _weights(rows):
    return mb._group_weights(rows)


def fit_mechanism(train, kind="storage", tc=TC_PRIMARY):
    """'pub': scale only; 'refit': kclim, kdiff, scale; 'storage': + Ea_clim and chilling capacity loss."""
    y = np.array([r["y"] for r in train])
    w = _weights(train)

    def unpack(x):
        p = list(PUBLISHED)
        if kind in ("refit", "storage"):
            p[1], p[2] = PUBLISHED[1] * math.exp(x[1]), PUBLISHED[2] * math.exp(x[2])
        ea = EA_CLIM + (1e4 * x[3] if kind == "storage" else 0.0)
        a = math.exp(x[4]) if kind == "storage" else 0.0
        return dict(params=tuple(p), ea=ea, a=a, scale=math.exp(x[0]))

    def loss(x):
        try:
            sim = simulate(train, unpack(x), tc)
        except Exception:  # noqa: BLE001
            return 1e6
        m = np.array([sim[r["id"]][0] for r in train])
        penalty = 0.05 * (x[1] ** 2 + x[2] ** 2) + (0.05 * x[3] ** 2 if kind == "storage" else 0.0)
        return float(np.sum(w * (np.log(m + 1) - np.log(y + 1)) ** 2) + penalty)

    base = simulate(train)
    m0 = np.array([base[r["id"]][0] for r in train])
    s0 = math.log(max(0.05, float(m0 @ y / max(m0 @ m0, 1e-12))))
    if kind == "pub":
        return unpack([s0])
    x0 = [s0, 0.0, 0.0] + ([0.0, math.log(0.05)] if kind == "storage" else [])
    if kind == "refit":
        x0 += [0.0, 0.0]
    best = None
    for start in ([0.0, 0.0], [0.4, -0.4], [-0.4, 0.4]) if kind == "storage" else ([0.0, 0.0],):
        xs = list(x0)
        xs[1], xs[2] = start
        res = minimize(loss, xs, method="Nelder-Mead", options=dict(maxfev=700, xatol=1e-3, fatol=1e-6))
        if best is None or res.fun < best.fun:
            best = res
    theta = unpack(best.x)
    theta["loss"] = float(best.fun)
    return theta


# ------------------------------------------------------------------ hybrid

def _matrix(rows, sim):
    cols = []
    for r in rows:
        e, g, f = sim[r["id"]]
        cols.append([r["day"], r["storage_t"], r["weeks"], r["chilled"], r["thermal"], r["chill_weeks"],
                     math.log(e + 1.0), g, f])
    return np.array(cols, float)


def hybrid_predict(train, test, version="v0", tc=TC_PRIMARY, theta=None):
    """Train the hybrid on `train` and predict `test`. All mechanism fitting uses `train` only."""
    from xgboost import XGBRegressor
    storage = version in ("v3", "v4")
    if storage:
        theta = theta or fit_mechanism(train, "storage", tc)
        sim_tr, sim_te = simulate(train, theta, tc), simulate(test, theta, tc)
    else:
        sim_tr, sim_te = simulate(train), simulate(test)
    y = np.array([r["y"] for r in train])
    seeds = range(20) if version in ("v1", "v2", "v4") else (0,)
    jitter = version in ("v2", "v4")
    x_tr = _matrix(train, sim_tr)
    if jitter:
        rng = np.random.default_rng(7)
        variants = [test]
        for _ in range(24):
            dt, dw = rng.uniform(-1.5, 1.5), rng.uniform(-0.5, 0.5)
            variants.append(prepare([dict(r, storage_t=(r["storage_t"] + dt) if r["weeks"] > 0 else r["storage_t"],
                                          weeks=max(0.0, r["weeks"] + dw) if r["weeks"] > 0 else 0.0,
                                          id=f"{r['id']}~{_}") for r in test]))
        x_tes = [_matrix(v, simulate(v, theta, tc) if storage else simulate(v)) for v in variants]
    else:
        x_tes = [_matrix(test, sim_te)]
    preds = []
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        for s in seeds:
            est = XGBRegressor(**FROZEN_XGB, random_state=s, verbosity=0)
            est.fit(x_tr, np.log(y + 1.0), sample_weight=_weights(train))
            preds += [est.predict(x) for x in x_tes]
    pred = np.exp(np.mean(preds, axis=0)) - 1.0
    return np.clip(pred, 0.0, BOUND * float(y.max()))


def mechanism_predict(train, test, kind="storage", tc=TC_PRIMARY):
    theta = fit_mechanism(train, kind, tc)
    sim = simulate(test, theta, tc)
    return np.array([sim[r["id"]][0] for r in test])


def predictor(name, tc=TC_PRIMARY):
    if name.startswith("M-"):
        kind = name[2:]
        return lambda tr, te: mechanism_predict(tr, te, kind, tc)
    return lambda tr, te: hybrid_predict(tr, te, name.split("-")[1], tc)


# ------------------------------------------------------------------ evaluation

def mae_series(rows, pred):
    by = {}
    for r, p in zip(rows, pred):
        by.setdefault(r["group"], []).append(abs(p - r["y"]))
    per = {g: float(np.mean(v)) for g, v in by.items()}
    return float(np.mean(list(per.values()))), per


def _logo_job(args):
    name, held, tc = args
    data = eaks_training()
    tr = [r for r in data if r["group"] != held]
    te = [r for r in data if r["group"] == held]
    return name, held, [r["id"] for r in te], list(map(float, predictor(name, tc)(tr, te)))


def logo_all(names, tc=TC_PRIMARY, workers=11):
    data = eaks_training()
    groups = sorted({r["group"] for r in data})
    preds = {n: {} for n in names}
    with ProcessPoolExecutor(max_workers=workers) as pool:
        for name, held, ids, p in pool.map(_logo_job, [(n, g, tc) for n in names for g in groups]):
            preds[name].update(dict(zip(ids, p)))
    return {n: mae_series(data, [preds[n][r["id"]] for r in data]) + ([preds[n][r["id"]] for r in data],) for n in names}


def sanity(predict_fn, train):
    """Peaks over a 0-10 C x 0-6 week grid: Eaks relations (a)-(c) and peak-vs-temperature roughness."""
    temps = (0.0, 1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0, 8.0, 9.0, 10.0)
    grid_rows = []
    for t, w in itertools.product(temps, (0, 1, 2, 3, 4, 5, 6)):
        if w == 0 and t > 0:
            continue
        for d in range(1, 13):
            grid_rows.append(dict(id=f"S{t}_{w}_{d}", group=f"S{t}_{w}", day=float(d), storage_t=t, weeks=float(w), y=0.0))
    grid_rows = prepare(grid_rows)
    pred = predict_fn(train, grid_rows)
    peaks, days = {}, {}
    by = {}
    for r, p in zip(grid_rows, pred):
        by.setdefault((r["storage_t"] if r["weeks"] > 0 else None, r["weeks"]), []).append((r["day"], p))
    for k, v in by.items():
        v.sort()
        peaks[k] = max(p for _, p in v)
        days[k] = max(v, key=lambda x: x[1])[0]
    control = peaks[(None, 0.0)]
    violations = []
    for w in (4.0, 5.0, 6.0):
        if peaks[(5.0, w)] < peaks[(0.0, w)] - 1e-9:
            violations.append(f"(a) {w:g} wk: 5C peak {peaks[(5.0, w)]:.0f} < 0C {peaks[(0.0, w)]:.0f}")
    for w0, w1 in zip((1.0, 2.0, 3.0, 4.0, 5.0), (2.0, 3.0, 4.0, 5.0, 6.0)):
        if days[(10.0, w1)] > days[(10.0, w0)]:
            violations.append(f"(b) 10C peak day {days[(10.0, w1)]:g} at {w1:g} wk > {days[(10.0, w0)]:g} at {w0:g} wk")
    for t in (0.0, 2.0, 5.0, 7.0, 10.0):
        ratio = peaks[(t, 2.0)] / max(control, 1e-9)
        if not 0.5 <= ratio <= 1.5:
            violations.append(f"(c) 2 wk at {t:g}C: peak {peaks[(t, 2.0)]:.0f} = {ratio:.2f} x control {control:.0f}")
    rough = 0.0
    for w in (2.0, 4.0, 6.0):
        seq = [peaks[(t, w)] for t in temps]
        rough += sum(abs(seq[i + 1] - seq[i]) for i in range(len(seq) - 1)) / max(max(seq) - min(seq), 1e-9)
    return dict(violations=violations, n_violations=len(violations), roughness=rough / 3,
                peaks={f"{k[0]}|{k[1]}": v for k, v in peaks.items()}, peak_days={f"{k[0]}|{k[1]}": v for k, v in days.items()})


def _sanity_job(args):
    name, tc = args
    return name, sanity(predictor(name, tc), eaks_training())


def intervals(logo_pred, data, levels=(0.8, 0.9)):
    """Group-level jackknife residual quantiles in log(y+1), each series weighted equally."""
    res, wts = [], []
    w = _weights(data)
    for r, p, wi in zip(data, logo_pred, w):
        res.append(math.log(r["y"] + 1) - math.log(p + 1))
        wts.append(wi)
    order = np.argsort(res)
    res, wts = np.array(res)[order], np.array(wts)[order] / np.sum(wts)
    cdf = np.cumsum(wts)
    out = {}
    for lv in levels:
        lo = float(res[np.searchsorted(cdf, (1 - lv) / 2)])
        hi = float(res[min(np.searchsorted(cdf, 1 - (1 - lv) / 2), len(res) - 1)])
        out[lv] = (lo, hi)
    return out


def coverage(rows, pred, bands):
    out = {}
    for lv, (lo, hi) in bands.items():
        inside = [(math.log(p + 1) + lo) <= math.log(r["y"] + 1) <= (math.log(p + 1) + hi) for r, p in zip(rows, pred)]
        width = float(np.median([(math.exp(math.log(p + 1) + hi) - math.exp(math.log(p + 1) + lo)) for p in pred]))
        out[str(lv)] = dict(coverage=float(np.mean(inside)), median_width=width)
    return out


def run_development(out_dir, workers=11, tc=TC_PRIMARY):
    names = ["M-pub", "M-refit", "M-storage", "H-v0", "H-v1", "H-v2", "H-v3", "H-v4"]
    data, dev = eaks_training(), eaks_5c()
    logo = logo_all(names, tc, workers)
    with ProcessPoolExecutor(max_workers=workers) as pool:
        san = dict(pool.map(_sanity_job, [(n, tc) for n in names]))
    rows = []
    for n in names:
        dev_pred = predictor(n, tc)(data, dev)
        rows.append(dict(version=n, logo_E69=logo[n][0], dev_5C=mae_series(dev, dev_pred)[0],
                         sanity_violations=san[n]["n_violations"], roughness=san[n]["roughness"],
                         **{f"logo_{g}": v for g, v in logo[n][1].items()}))
    write_rows(out_dir / "development_versions.csv", rows)
    by = {r["version"]: r for r in rows}
    ref = by["H-v0"]
    admissible = [r for r in rows if r["version"].startswith("H-") and r["sanity_violations"] <= ref["sanity_violations"]
                  and r["roughness"] <= ref["roughness"] + 1e-9]
    chosen = None
    if admissible:
        best = min(admissible, key=lambda r: r["logo_E69"])
        for r in sorted(admissible, key=lambda r: r["version"]):
            if r["logo_E69"] <= 1.05 * best["logo_E69"]:
                chosen = r["version"]
                break
    mech_best = min(("M-storage", "M-refit"), key=lambda n: by[n]["logo_E69"])
    bands = intervals(logo[chosen][2], data) if chosen else {}
    cov = coverage(dev, predictor(chosen, tc)(data, dev), bands) if chosen else {}
    summary = dict(versions=rows, sanity=san, admissible=[r["version"] for r in admissible], chosen_hybrid=chosen,
                   chosen_mechanism=mech_best, interval_log_offsets={str(k): v for k, v in bands.items()},
                   dev_5C_interval_coverage=cov, tc=tc)
    write_json(out_dir / "development_summary.json", summary)
    return summary


def run_tc_sensitivity(out_dir, workers=11):
    rows = []
    for tc in (5.0, 10.0, 12.0):
        logo = logo_all(["M-storage", "H-v3"], tc, workers)
        data, dev = eaks_training(), eaks_5c()
        for n in ("M-storage", "H-v3"):
            rows.append(dict(tc=tc, version=n, logo_E69=logo[n][0], dev_5C=mae_series(dev, predictor(n, tc)(data, dev))[0]))
    write_rows(out_dir / "tc_sensitivity.csv", rows)
    return rows


# ------------------------------------------------------------------ external test (protocol declared separately)

def ross_factors(obs, pred):
    """Ross (1996) bias and accuracy factors on positive summaries (peak height or area under the curve)."""
    lr = np.log10(np.asarray(pred, float) / np.asarray(obs, float))
    return float(10 ** lr.mean()), float(10 ** np.abs(lr).mean())


def curve_summaries(rows, pred):
    out = {}
    for g in dict.fromkeys(r["group"] for r in rows):
        idx = [i for i, r in enumerate(rows) if r["group"] == g]
        d = np.array([rows[i]["day"] for i in idx])
        o = np.array([rows[i]["y"] for i in idx])
        p = np.asarray(pred, float)[idx]
        order = np.argsort(d)
        d, o, p = d[order], o[order], p[order]
        out[g] = dict(obs_peak=float(o.max()), pred_peak=float(p.max()), obs_peak_day=float(d[o.argmax()]),
                      pred_peak_day=float(d[p.argmax()]), obs_auc=float(np.trapezoid(o, d)) if len(d) > 1 else float(o[0]),
                      pred_auc=float(np.trapezoid(p, d)) if len(d) > 1 else float(p[0]))
    return out


def external_test(out_dir, rows, label, train=None):
    """Frozen candidates trained on all of E69, scored on external rows (targets used only for scoring)."""
    train = train or eaks_training()
    rows = prepare(rows)
    preds = {"M-pub": mechanism_predict(train, rows, "pub"), "M-storage": mechanism_predict(train, rows, "storage"),
             "H-v0": hybrid_predict(train, rows, "v0")}
    preds["avg(H-v0,M-storage) exploratory"] = (preds["H-v0"] + preds["M-storage"]) / 2
    logo = logo_all(["H-v0"], workers=7)["H-v0"]
    bands = intervals(logo[2], train)
    table, curves = [], {}
    for name, p in preds.items():
        mae, per = mae_series(rows, p)
        summ = curve_summaries(rows, p)
        pos = [s for s in summ.values() if s["obs_peak"] > 0 and s["pred_peak"] > 0]
        bf_p, af_p = ross_factors([s["obs_peak"] for s in pos], [s["pred_peak"] for s in pos])
        posa = [s for s in summ.values() if s["obs_auc"] > 0 and s["pred_auc"] > 0]
        bf_a, af_a = ross_factors([s["obs_auc"] for s in posa], [s["pred_auc"] for s in posa])
        table.append(dict(candidate=name, equal_series_mae=mae, bias_factor_peak=bf_p, accuracy_factor_peak=af_p,
                          bias_factor_auc=bf_a, accuracy_factor_auc=af_a,
                          mean_abs_peak_day_error=float(np.mean([abs(s["pred_peak_day"] - s["obs_peak_day"]) for s in summ.values()])),
                          **{f"mae[{g}]": v for g, v in per.items()}))
        curves[name] = [float(x) for x in p]
    ref = {g: v for g, v in [(k[4:-1], v) for k, v in table[1].items() if k.startswith("mae[")]}
    for t in table:
        t["series_better_than_M-storage"] = sum(t[f"mae[{g}]"] < ref[g] for g in ref)
    cov = coverage(rows, preds["H-v0"], bands)
    write_rows(out_dir / f"external_{label}.csv", table)
    write_json(out_dir / f"external_{label}.json", dict(table=table, interval_coverage_H_v0=cov, curves=curves,
                                                       rows=[{k: r[k] for k in ("id", "group", "day", "storage_t", "weeks", "ripen_t", "y")} for r in rows]))
    return table, cov


# ------------------------------------------------------------------ declared external test (EXTERNAL_TEST_DECLARATION.md)

def _external_csv():
    import csv
    from .common import PROJECT
    with (PROJECT / "data" / "reviewed" / "external_hass_storage_digitized.csv").open(encoding="utf-8") as h:
        return list(csv.DictReader(h))


def _grid(tag, storage_t, storage_days, ripen_t, days=None):
    days = days or [0.5 * k for k in range(1, 29)]
    return prepare([dict(id=f"{tag}|{d}", group=tag, day=float(d), storage_t=float(storage_t),
                         weeks=float(storage_days) / 7, ripen_t=float(ripen_t), y=0.0) for d in days])


NAMES = ["H-v0", "M-storage", "M-pub", "avg(H-v0,M-storage) exploratory"]


def run_external(out_dir):
    train = eaks_training()
    theta = fit_mechanism(train, "storage", TC_PRIMARY)
    pub = fit_mechanism(train, "pub")

    def models(rows):
        sim_s, sim_p = simulate(rows, theta, TC_PRIMARY), simulate(rows, pub)
        h = hybrid_predict(train, rows, "v0")
        s = np.array([sim_s[r["id"]][0] for r in rows])
        return {"H-v0": h, "M-storage": s, "M-pub": np.array([sim_p[r["id"]][0] for r in rows]),
                "avg(H-v0,M-storage) exploratory": (h + s) / 2}

    def peak(rows, pred):
        i = int(np.argmax(pred))
        return float(pred[i]), float(rows[i]["day"])

    data = _external_csv()
    units, curve_scores = [], []

    # primary: Meir 1997 relative peak and time to peak
    meir = [r for r in data if r["study"] == "Meir1997"]
    ctrl_rows = _grid("Meir ctrl", 20, 0, 20)
    ctrl_pred = models(ctrl_rows)
    obs_ctrl = next(float(r["ethylene_uL_kg_h"]) for r in meir if r["series"].startswith("control"))
    for r in meir:
        if r["series"].startswith("control"):
            continue
        g = _grid("Meir " + r["series"], r["storage_temperature_C"], r["storage_days"], r["ripening_temperature_C"])
        pr = models(g)
        obs_r = float(r["ethylene_uL_kg_h"]) / obs_ctrl
        obs_day = float(r["source_object"].split("time to peak ")[1].split(" d")[0])
        for n in NAMES:
            pk, pday = peak(g, pr[n])
            ck, _ = peak(ctrl_rows, ctrl_pred[n])
            lr = math.log10(max(pk, 1e-6) / max(ck, 1e-6)) - math.log10(obs_r)
            units.append(dict(source="Meir1997", unit=r["series"], candidate=n, log10_ratio_error=lr,
                              abs_log10_error=abs(lr), obs_ratio=obs_r, pred_ratio=pk / ck, obs_peak_day=obs_day,
                              pred_peak_day=pday, abs_peak_day_error=abs(pday - obs_day)))

    # Blakey 2011: 5.5 C / 1 C contrast at days 2, 5, 7 (28 d storage, ripening 21 C)
    bl = [r for r in data if r["study"] == "Blakey2011"]
    p1 = models(_grid("Blakey 1C", 1, 28, 21, [2.0, 5.0, 7.0]))
    p5 = models(_grid("Blakey 5.5C", 5.5, 28, 21, [2.0, 5.0, 7.0]))
    for i, d in enumerate((2.0, 5.0, 7.0)):
        o1 = next(float(r["ethylene_uL_kg_h"]) for r in bl if r["series"].startswith("28 d 1C") and float(r["day_at_ripening"]) == d)
        o5 = next(float(r["ethylene_uL_kg_h"]) for r in bl if r["series"].startswith("28 d 5.5C") and float(r["day_at_ripening"]) == d)
        for n in NAMES:
            lr = math.log10(max(p5[n][i], 1e-6) / max(p1[n][i], 1e-6)) - math.log10(o5 / o1)
            units.append(dict(source="Blakey2011", unit=f"5.5C/1C day {d:g}", candidate=n, log10_ratio_error=lr,
                              abs_log10_error=abs(lr), obs_ratio=o5 / o1, pred_ratio=p5[n][i] / p1[n][i]))

    # Zauberman 1973 and Mare 2002: peak relative to the Eaks control peak, and time to peak
    eaks_ctrl_obs = max(r["y"] for r in train if r["weeks"] == 0)
    ectrl = _grid("Eaks ctrl", 20, 0, 20)
    ectrl_pred = models(ectrl)
    for study in ("Zauberman1973", "Mare2002"):
        rr = [r for r in data if r["study"] == study]
        f = rr[0]
        g = _grid(study, f["storage_temperature_C"], f["storage_days"], f["ripening_temperature_C"])
        pr = models(g)
        obs = [(float(r["day_at_ripening"]), float(r["ethylene_uL_kg_h"])) for r in rr]
        obs_pk = max(v for _, v in obs)
        obs_day = max(obs, key=lambda x: x[1])[0]
        ppts = models(_grid(study + " pts", f["storage_temperature_C"], f["storage_days"], f["ripening_temperature_C"],
                            [d for d, _ in obs]))
        for n in NAMES:
            pk, pday = peak(g, pr[n])
            ck, _ = peak(ectrl, ectrl_pred[n])
            lr = math.log10(max(pk, 1e-6) / ck) - math.log10(obs_pk / eaks_ctrl_obs)
            units.append(dict(source=study, unit=f["series"], candidate=n, log10_ratio_error=lr, abs_log10_error=abs(lr),
                              obs_ratio=obs_pk / eaks_ctrl_obs, pred_ratio=pk / ck, obs_peak_day=obs_day,
                              pred_peak_day=pday, abs_peak_day_error=abs(pday - obs_day)))
            curve_scores.append(dict(source=study, candidate=n,
                                     mae_absolute=float(np.mean(np.abs(ppts[n] - np.array([v for _, v in obs]))))))

    # Ruiz-Aracil 2024: day-5 value relative to the unstored 0+5 value
    ru = [r for r in data if r["study"] == "RuizAracil2024"]
    obs0 = next(float(r["ethylene_uL_kg_h"]) for r in ru if r["storage_days"] == "0")
    p0 = models(_grid("Ruiz 0", 20, 0, 20, [5.0]))
    for r in ru:
        if r["storage_days"] == "0":
            continue
        pr = models(_grid("Ruiz " + r["storage_days"], 5, r["storage_days"], 20, [5.0]))
        obs_r = float(r["ethylene_uL_kg_h"]) / obs0
        for n in NAMES:
            lr = math.log10(max(pr[n][0], 1e-6) / max(p0[n][0], 1e-6)) - math.log10(obs_r)
            units.append(dict(source="RuizAracil2024", unit=f"{r['storage_days']} d at 5C", candidate=n,
                              log10_ratio_error=lr, abs_log10_error=abs(lr), obs_ratio=obs_r, pred_ratio=pr[n][0] / p0[n][0]))

    write_rows(out_dir / "external_units.csv", units)
    write_rows(out_dir / "external_curve_scores.csv", curve_scores)
    return summarize_external(out_dir, units, theta)


def make_figures(results_dir):
    """Figures for the research write-up from saved CSV outputs (no refitting)."""
    import csv
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    ext = results_dir / "research_ready_external"
    dev = results_dir / "research_ready_dev"
    units = list(csv.DictReader((ext / "external_units.csv").open(encoding="utf-8")))
    colors = {"H-v0": "#3b7dd8", "M-storage": "#e08a00", "M-pub": "#c33"}
    labels = {"H-v0": "Hybrid ML (H-v0)", "M-storage": "Storage-aware mechanism", "M-pub": "Published mechanism"}

    # Fig A: Meir relative peaks, observed vs predicted
    fig, ax = plt.subplots(figsize=(5.2, 5))
    for n, c in colors.items():
        us = [u for u in units if u["source"] == "Meir1997" and u["candidate"] == n]
        ax.scatter([float(u["obs_ratio"]) for u in us], [float(u["pred_ratio"]) for u in us], color=c, label=labels[n], s=45)
    lim = (0.04, 2.0)
    ax.plot(lim, lim, "k-", lw=0.8)
    ax.fill_between(lim, [lim[0] * 0.75, lim[1] * 0.75], [lim[0] * 1.25, lim[1] * 1.25], color="0.85", label="±25 %")
    ax.set(xscale="log", yscale="log", xlim=lim, ylim=lim, xlabel="Observed peak / unstored peak (Meir et al. 1997)",
           ylabel="Predicted peak / predicted unstored peak", title="External test: peak after 5–7 °C storage")
    ax.legend(fontsize=8, loc="upper left")
    fig.savefig(results_dir / "research_ready_external" / "fig_meir_relative_peaks.png", dpi=160, bbox_inches="tight")
    plt.close(fig)

    # Fig B: per-unit absolute log10 error, H-v0 vs M-storage
    hv = [u for u in units if u["candidate"] == "H-v0"]
    ms = {(u["source"], u["unit"]): float(u["abs_log10_error"]) for u in units if u["candidate"] == "M-storage"}
    fig, ax = plt.subplots(figsize=(7.5, 5.5))
    for i, u in enumerate(hv):
        a, b = float(u["abs_log10_error"]), ms[(u["source"], u["unit"])]
        ax.plot([b, a], [i, i], color="0.7")
        ax.scatter(b, i, color=colors["M-storage"], zorder=3)
        ax.scatter(a, i, color=colors["H-v0"], zorder=3)
    ax.set_yticks(range(len(hv)), [f"{u['source']}: {u['unit']}" for u in hv], fontsize=7)
    ax.invert_yaxis()
    ax.set_xlabel("|log10(predicted ratio / observed ratio)|  (0 = perfect)")
    ax.scatter([], [], color=colors["H-v0"], label=labels["H-v0"])
    ax.scatter([], [], color=colors["M-storage"], label=labels["M-storage"])
    ax.legend(fontsize=8)
    ax.set_title("All 16 external units (independent studies)")
    fig.savefig(results_dir / "research_ready_external" / "fig_external_units.png", dpi=160, bbox_inches="tight")
    plt.close(fig)

    # Fig C: development comparison
    rows = list(csv.DictReader((dev / "development_versions.csv").open(encoding="utf-8")))
    fig, ax = plt.subplots(figsize=(6.5, 3.6))
    names = [r["version"] for r in rows]
    ax.bar(range(len(rows)), [float(r["logo_E69"]) for r in rows],
           color=["#c33", "#e3a35a", "#e08a00"] + ["#3b7dd8"] * (len(rows) - 3))
    ax.set_xticks(range(len(rows)), names, rotation=30)
    ax.set_ylabel("Leave-one-series-out MAE (uL/kg/h)")
    ax.set_title("Development: Eaks 1983, 7 storage series")
    fig.savefig(dev / "fig_development_versions.png", dpi=160, bbox_inches="tight")
    plt.close(fig)


def summarize_external(out_dir, units, theta):
    from scipy.stats import binomtest

    def sel(source=None, cand=None):
        return [u for u in units if (source is None or u["source"] == source) and (cand is None or u["candidate"] == cand)]

    out = {}
    for src in ("Meir1997", "Blakey2011", "Zauberman1973", "Mare2002", "RuizAracil2024", None):
        block = {}
        for n in NAMES:
            us = sel(src, n)
            days = [u["abs_peak_day_error"] for u in us if "abs_peak_day_error" in u]
            block[n] = dict(n_units=len(us), accuracy_factor=float(10 ** np.mean([u["abs_log10_error"] for u in us])),
                            bias_factor=float(10 ** np.mean([u["log10_ratio_error"] for u in us])),
                            mean_abs_peak_day_error=float(np.mean(days)) if days else None)
        h, m = sel(src, "H-v0"), sel(src, "M-storage")
        wins = sum(a["abs_log10_error"] < b["abs_log10_error"] for a, b in zip(h, m))
        ties = sum(a["abs_log10_error"] == b["abs_log10_error"] for a, b in zip(h, m))
        block["H-v0 wins vs M-storage"] = f"{wins}/{len(h) - ties}"
        if src is None and len(h) - ties:
            block["sign_test_p_two_sided"] = float(binomtest(wins, len(h) - ties, 0.5).pvalue)
        out[src or "ALL"] = block
    p = out["Meir1997"]
    win_meir = int(p["H-v0 wins vs M-storage"].split("/")[0])
    out["primary_decision"] = dict(
        H_v0_accuracy_factor=p["H-v0"]["accuracy_factor"], M_storage_accuracy_factor=p["M-storage"]["accuracy_factor"],
        H_v0_arm_wins=win_meir,
        outperforms=bool(p["H-v0"]["accuracy_factor"] < p["M-storage"]["accuracy_factor"] and win_meir >= 4))
    out["M_storage_theta"] = dict(ea=float(theta["ea"]), a=float(theta["a"]), scale=float(theta["scale"]),
                                  kdiff=float(theta["params"][1]), kclim=float(theta["params"][2]))
    write_json(out_dir / "external_summary.json", out)
    return out

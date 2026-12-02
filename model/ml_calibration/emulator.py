"""Neural-network emulator of the unchanged ODE (deep-learning component).

The emulator maps (4 transformed parameters, temperature, log10 starting gas release) to the
whole log-ethylene curve on a fixed day grid. It is trained only on runs of the exact ODE drawn
across the protocol's parameter box: it approximates the simulator, it is never trained on or
scored against fruit readings, and no generated curve is treated as a measurement.

Run `python emulator.py` to (re)build `artifacts/emulator.npz` and its validation report.
"""
from __future__ import annotations

import json
import os
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
from scipy.stats import qmc

import common as C

ART = C.HERE / "artifacts"
CAP = float(np.log(300.0 + C.OFFSET))
E = C.PROTOCOL["emulator"]


def input_box():
    low = np.r_[C.Q_LOW, C.PROTOCOL["parameter_box"]["temperature_C"][0],
                C.PROTOCOL["parameter_box"]["log10_initial_efflux"][0]]
    high = np.r_[C.Q_HIGH, C.PROTOCOL["parameter_box"]["temperature_C"][1],
                 C.PROTOCOL["parameter_box"]["log10_initial_efflux"][1]]
    return low, high


def _simulate_chunk(rows):
    out = np.full((len(rows), len(C.GRID_DAYS)), np.nan)
    for i, x in enumerate(rows):
        curve = C.ode_log_curve(x[:4], x[4], 10.0 ** x[5], cap=CAP)
        if curve is not None:
            out[i] = curve
    return out


def simulate_design(n, seed, workers=None):
    low, high = input_box()
    x = qmc.scale(qmc.LatinHypercube(d=6, seed=seed).random(n), low, high)
    chunks = np.array_split(x, max(1, n // 500))
    workers = workers or max(1, (os.cpu_count() or 2) - 2)
    with ProcessPoolExecutor(max_workers=workers) as pool:
        y = np.vstack(list(pool.map(_simulate_chunk, chunks)))
    return x, y


class MLP:
    """Plain numpy multilayer perceptron with tanh hidden layers."""

    def __init__(self, sizes, seed=0):
        rng = np.random.default_rng(seed)
        self.W = [rng.normal(0, np.sqrt(1.0 / a), (a, b)) for a, b in zip(sizes[:-1], sizes[1:])]
        self.b = [np.zeros(b) for b in sizes[1:]]
        self.x_mean = self.x_sd = self.y_mean = self.y_sd = None

    def _forward(self, z):
        acts = [z]
        for W, b in zip(self.W[:-1], self.b[:-1]):
            z = np.tanh(z @ W + b)
            acts.append(z)
        return z @ self.W[-1] + self.b[-1], acts

    def predict(self, x):
        z = ((np.atleast_2d(x) - self.x_mean) / self.x_sd).astype(self.W[0].dtype)
        out, _ = self._forward(z)
        return np.minimum(out * self.y_sd + self.y_mean, CAP)

    def fit(self, x, y, xv, yv, epochs=400, batch=256, lr=2e-3, seed=0, log=print, keep_scaling=False):
        if not keep_scaling:
            self.x_mean, self.x_sd = x.mean(0), x.std(0)
            self.y_mean, self.y_sd = y.mean(0), y.std(0) + 1e-6
        zx = ((x - self.x_mean) / self.x_sd).astype(np.float32)
        zy = ((y - self.y_mean) / self.y_sd).astype(np.float32)
        self.W = [w.astype(np.float32) for w in self.W]
        self.b = [c.astype(np.float32) for c in self.b]
        params = self.W + self.b
        m = [np.zeros_like(p) for p in params]
        v = [np.zeros_like(p) for p in params]
        rng, step, best = np.random.default_rng(seed), 0, (np.inf, None)
        b1, b2 = 0.9, 0.999
        for epoch in range(epochs):
            rate = lr * 0.5 * (1 + np.cos(np.pi * epoch / epochs))  # cosine decay
            order = rng.permutation(len(zx))
            for start in range(0, len(zx), batch):
                idx = order[start:start + batch]
                out, acts = self._forward(zx[idx])
                grad = 2 * (out - zy[idx]) / out.size
                gW, gb = [None] * len(self.W), [None] * len(self.b)
                for layer in range(len(self.W) - 1, -1, -1):
                    gW[layer] = acts[layer].T @ grad
                    gb[layer] = grad.sum(0)
                    if layer:
                        grad = (grad @ self.W[layer].T) * (1 - acts[layer] ** 2)
                step += 1
                for i, g in enumerate(gW + gb):
                    m[i] = b1 * m[i] + (1 - b1) * g
                    v[i] = b2 * v[i] + (1 - b2) * g * g
                    params[i] -= rate * (m[i] / (1 - b1 ** step)) / (np.sqrt(v[i] / (1 - b2 ** step)) + 1e-8)
            if epoch % 10 == 9 or epoch == epochs - 1:
                rmse = float(np.sqrt(np.mean((self.predict(xv) - yv) ** 2)))
                log(f"epoch {epoch + 1}: validation RMSE {rmse:.4f}")
                if rmse < best[0]:
                    best = (rmse, ([w.copy() for w in self.W], [c.copy() for c in self.b]))
        self.W, self.b = best[1]
        return best[0]

    def save(self, path):
        np.savez(path, n=len(self.W), x_mean=self.x_mean, x_sd=self.x_sd, y_mean=self.y_mean,
                 y_sd=self.y_sd, **{f"W{i}": w for i, w in enumerate(self.W)},
                 **{f"b{i}": c for i, c in enumerate(self.b)})

    @classmethod
    def load(cls, path):
        d = np.load(path)
        self = cls.__new__(cls)
        n = int(d["n"])
        self.W = [d[f"W{i}"] for i in range(n)]
        self.b = [d[f"b{i}"] for i in range(n)]
        self.x_mean, self.x_sd, self.y_mean, self.y_sd = d["x_mean"], d["x_sd"], d["y_mean"], d["y_sd"]
        return self


def load():
    return MLP.load(ART / "emulator.npz")


def build(epochs=400):
    ART.mkdir(exist_ok=True)
    C.check_frozen_model()
    t0 = time.time()
    x, y = simulate_design(E["training_runs"], E["seed"])
    xv, yv = simulate_design(E["validation_runs"], E["seed"] + 1)
    sim_seconds = time.time() - t0
    ok, okv = np.isfinite(y).all(1), np.isfinite(yv).all(1)
    print(f"simulated {len(x) + len(xv)} ODE runs in {sim_seconds:.0f} s; "
          f"failed/nonphysical {np.mean(~ok):.3%} train, {np.mean(~okv):.3%} validation")
    net = MLP([6, 256, 256, 256, len(C.GRID_DAYS)], seed=E["seed"])
    t1 = time.time()
    net.fit(x[ok], y[ok], xv[okv], yv[okv], epochs=epochs, seed=E["seed"])
    train_seconds = time.time() - t1
    net.save(ART / "emulator.npz")
    report = validate(net, xv[okv], yv[okv])
    report.update(dict(training_runs=int(ok.sum()), validation_runs=int(okv.sum()),
                       failed_fraction_train=float(np.mean(~ok)), simulation_seconds=sim_seconds,
                       training_seconds=train_seconds, epochs=epochs, model_core_sha256=C.model_hash()))
    (ART / "emulator_validation.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report, indent=2))
    return net


def validate(net, xv, yv):
    pred = net.predict(xv)
    err = pred - yv
    peak = np.exp(yv.max(1)) - C.OFFSET
    relevant = peak <= 60
    # Timing: exact ODE vs emulator for one full curve.
    t0 = time.time()
    for row in xv[:40]:
        C.ode_log_curve(row[:4], row[4], 10 ** row[5])
    ode_ms = (time.time() - t0) / 40 * 1e3
    t0 = time.time()
    net.predict(np.repeat(xv[:1], 1000, 0))
    emu_us = (time.time() - t0) / 1000 * 1e6
    return dict(
        rmse_all=float(np.sqrt(np.mean(err ** 2))),
        rmse_relevant_peak_le_60=float(np.sqrt(np.mean(err[relevant] ** 2))),
        p95_abs_error_relevant=float(np.quantile(np.abs(err[relevant]), 0.95)),
        max_abs_error_relevant=float(np.abs(err[relevant]).max()),
        relevant_fraction=float(relevant.mean()),
        ode_ms_per_curve=ode_ms,
        emulator_us_per_curve_batched=emu_us,
        speedup=float(ode_ms * 1e3 / emu_us),
        acceptance_rmse_threshold=0.05,
        passes_rmse=bool(np.sqrt(np.mean(err[relevant] ** 2)) < 0.05),
    )


def build_v2(epochs=150, raw_runs=300_000, keep_other=0.15):
    """Protocol amendment 2: refine v1 on runs concentrated in the physiological range.

    Runs whose peak lies in 0.3-100 uL/kg/h (a literature range for tomato ethylene, not tuned to
    any reading) are all kept; 15% of the others are kept so the emulator still knows the rest of
    the box. Starts from the v1 weights (same input/output scaling), float32, 150 epochs.
    """
    C.check_frozen_model()
    t0 = time.time()
    x, y = simulate_design(raw_runs, E["seed"] + 2)
    xv, yv = simulate_design(E["validation_runs"], E["seed"] + 1)    # same validation set as v1
    sim_seconds = time.time() - t0
    ok = np.isfinite(y).all(1)
    peak = np.exp(np.where(ok[:, None], y, -9).max(1)) - C.OFFSET
    focus = (peak >= 0.3) & (peak <= 100)
    keep = ok & (focus | (np.random.default_rng(E["seed"]).random(len(x)) < keep_other))
    okv = np.isfinite(yv).all(1)
    print(f"v2: simulated {raw_runs} runs in {sim_seconds:.0f} s, kept {keep.sum()} "
          f"({focus[ok].mean():.1%} in the physiological range)", flush=True)
    net = MLP.load(ART / "emulator_v1.npz")
    t1 = time.time()
    net.fit(x[keep], y[keep], xv[okv], yv[okv], epochs=epochs, batch=512, lr=1e-3,
            seed=E["seed"] + 2, keep_scaling=True)
    train_seconds = time.time() - t1
    net.save(ART / "emulator.npz")
    report = validate(net, xv[okv], yv[okv])
    report.update(dict(version=2, training_runs=int(keep.sum()), raw_runs=raw_runs,
                       validation_runs=int(okv.sum()), simulation_seconds=sim_seconds,
                       training_seconds=train_seconds, epochs=epochs, warm_start="emulator_v1.npz",
                       model_core_sha256=C.model_hash()))
    (ART / "emulator_validation.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report, indent=2))
    return net


if __name__ == "__main__":
    import sys
    build_v2() if "v2" in sys.argv else build()

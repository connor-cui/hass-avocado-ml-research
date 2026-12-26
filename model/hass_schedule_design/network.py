"""Masked mixture density network: python network.py train | search | test.

Only needs PyTorch and the files written by simulate.py.
"""
from __future__ import annotations

import json
import sys
import time
from itertools import combinations
from pathlib import Path

import numpy as np
import torch

HERE = Path(__file__).resolve().parent
BANK, RESULTS = HERE / "bank", HERE / "results"
N_DAYS, N_COMPONENTS, BOUND, WIDTH = 26, 8, 3.05, 256
SIGMA_LOW, SIGMA_HIGH = 0.1, 0.5
EPOCHS, BATCH, SEED = 60, 1024, 2027


def load(role, k):
    with np.load(BANK / f"{role}_{k}.npz") as f:
        return {name: f[name] for name in f.files}


class Posterior(torch.nn.Module):
    """Readings, day mask and condition in; a Gaussian mixture over the squashed parameters out.

    Each component is described by its mean and by the lower-triangular root of its precision matrix.
    """

    def __init__(self):
        super().__init__()
        layers, size = [], 2 * N_DAYS + 6
        for _ in range(3):
            layers += [torch.nn.Linear(size, WIDTH), torch.nn.GELU()]
            size = WIDTH
        self.body = torch.nn.Sequential(*layers)
        self.logit = torch.nn.Linear(WIDTH, N_COMPONENTS)
        self.mean = torch.nn.Linear(WIDTH, N_COMPONENTS * 4)
        self.log_diagonal = torch.nn.Linear(WIDTH, N_COMPONENTS * 4)
        self.below = torch.nn.Linear(WIDTH, N_COMPONENTS * 6)
        self.register_buffer("tril", torch.tril_indices(4, 4, -1))

    def forward(self, x):
        h = self.body(x)
        log_diagonal = 7 * torch.tanh(self.log_diagonal(h) / 7).view(-1, N_COMPONENTS, 4)
        root = torch.diag_embed(torch.exp(log_diagonal))
        root[:, :, self.tril[0], self.tril[1]] = self.below(h).view(-1, N_COMPONENTS, 6)
        return torch.log_softmax(self.logit(h), 1), self.mean(h).view(-1, N_COMPONENTS, 4), root, log_diagonal.sum(2)

    def log_prob(self, x, delta):
        """Log density of the parameter offsets themselves, including the change of variables."""
        log_weight, mean, root, log_det = self(x)
        r = torch.clamp(delta / BOUND, -0.999999, 0.999999)
        z = torch.matmul(root, (torch.atanh(r)[:, None] - mean)[..., None])[..., 0]
        density = torch.logsumexp(log_weight + log_det - 0.5 * (z ** 2).sum(2), 1) - 2 * np.log(2 * np.pi)
        return density - torch.log(BOUND * (1 - r ** 2)).sum(1)

    def sample(self, x, n):
        """n draws of the parameter offsets for each row of x, shape (n, rows, 4)."""
        log_weight, mean, root, _ = self(x)
        pick = torch.multinomial(log_weight.exp(), n, replacement=True)
        rows = torch.arange(len(x))[:, None]
        z = torch.linalg.solve_triangular(root[rows, pick], torch.randn(len(x), n, 4, 1), upper=False)[..., 0]
        return (BOUND * torch.tanh(mean[rows, pick] + z)).transpose(0, 1)


def inputs(readings, mask, condition):
    """Network input; `condition` counts through 5, 10, 20 C with supplies 0, 1, 10 within each."""
    c = torch.as_tensor(condition).long().expand(len(readings))
    hot = torch.nn.functional.one_hot
    return torch.cat([readings * mask, mask, hot(c // 3, 3).float(), hot(c % 3, 3).float()], 1)


class Adam:
    """Adam (Kingma and Ba 2015) with a cosine-decayed step and gradient clipping."""

    def __init__(self, parameters, steps, rate=1e-3, clip=5.0):
        self.parameters, self.steps, self.rate, self.clip = list(parameters), steps, rate, clip
        self.first = [torch.zeros_like(p) for p in self.parameters]
        self.second = [torch.zeros_like(p) for p in self.parameters]
        self.step_count = 0

    @torch.no_grad()
    def update(self, loss):
        gradients = torch.autograd.grad(loss, self.parameters)
        norm = torch.sqrt(sum((g ** 2).sum() for g in gradients))
        shrink = torch.clamp(self.clip / (norm + 1e-6), max=1.0)
        rate = self.rate * (1 + np.cos(np.pi * self.step_count / self.steps)) / 2
        self.step_count += 1
        a, b = 1 - 0.9 ** self.step_count, 1 - 0.999 ** self.step_count
        for p, g, m, v in zip(self.parameters, gradients, self.first, self.second):
            m.mul_(0.9).add_(g * shrink, alpha=0.1)
            v.mul_(0.999).add_((g * shrink) ** 2, alpha=0.001)
            p.sub_(rate * (m / a) / (torch.sqrt(v / b) + 1e-8))


def random_masks(n, generator):
    u = torch.rand(n, generator=generator)
    v = torch.rand(n, generator=generator)
    count = torch.where(u < 0.40, 1 + (v * 3).long(), torch.where(u < 0.85, 4 + (v * 5).long(), 9 + (v * 18).long()))
    rank = torch.rand(n, N_DAYS, generator=generator).argsort(1).argsort(1)
    return (rank < count[:, None]).float()


def train():
    torch.manual_seed(SEED)
    generator = torch.Generator().manual_seed(SEED + 1)
    sets = [load("train", k) for k in range(9)]
    published = torch.as_tensor(sets[0]["published"], dtype=torch.float32)
    delta = torch.cat([torch.as_tensor(s["theta"], dtype=torch.float32) for s in sets]) - published
    clean = torch.cat([torch.as_tensor(s["clean"]) for s in sets])
    condition = torch.arange(9).repeat_interleave(len(sets[0]["theta"]))
    shuffled = torch.randperm(len(delta), generator=generator)
    held, used = shuffled[:20_000], shuffled[20_000:]

    def batch(rows, g):
        sd = SIGMA_LOW + (SIGMA_HIGH - SIGMA_LOW) * torch.rand(len(rows), 1, generator=g)
        noisy = clean[rows] + sd * torch.randn(len(rows), N_DAYS, generator=g)
        return inputs(noisy, random_masks(len(rows), g), condition[rows]), delta[rows]

    net = Posterior()
    optimiser = Adam(net.parameters(), EPOCHS * (len(used) // BATCH))
    check = batch(held, torch.Generator().manual_seed(SEED + 2))
    state = RESULTS / "training_state.pt"
    first, history = 0, []
    if state.exists():
        saved = torch.load(state)
        net.load_state_dict(saved["net"])
        optimiser.first, optimiser.second, optimiser.step_count = saved["optimiser"]
        generator.set_state(saved["generator"])
        first, history = saved["epoch"] + 1, saved["history"]
    for epoch in range(first, EPOCHS):
        started = time.time()
        for rows in used[torch.randperm(len(used), generator=generator)].split(BATCH)[:len(used) // BATCH]:
            optimiser.update(-net.log_prob(*batch(rows, generator)).mean())
        with torch.no_grad():
            history.append(-float(net.log_prob(*check).mean()))
        torch.save(dict(net=net.state_dict(), optimiser=(optimiser.first, optimiser.second, optimiser.step_count),
                        generator=generator.get_state(), epoch=epoch, history=history), state)
        print(f"epoch {epoch + 1} held-out loss {history[-1]:.4f} ({time.time() - started:.0f} s)", flush=True)
    torch.save(net.state_dict(), RESULTS / "net.pt")
    (RESULTS / "training.json").write_text(json.dumps(dict(held_out_loss=history), indent=1))


def trained():
    net = Posterior()
    net.load_state_dict(torch.load(RESULTS / "net.pt"))
    return net.eval()


def prior_log_density(delta):
    """Independent standard normals cut off at 3."""
    inside = torch.erf(torch.tensor(3 / 2 ** 0.5))
    return (-0.5 * delta ** 2 - 0.5 * np.log(2 * np.pi) - torch.log(inside)).sum(1)


def search():
    """Score every three-day schedule by the network's own estimate of the information gain."""
    net, triples = trained(), torch.tensor(list(combinations(range(N_DAYS), 3)))
    masks = torch.zeros(len(triples), N_DAYS).scatter_(1, triples, 1.0)
    out = {}
    for k in range(9):
        data = load("search", k)
        delta = torch.as_tensor(data["theta"] - data["published"], dtype=torch.float32)
        readings = torch.as_tensor(data["readings"], dtype=torch.float32)
        total, started = torch.zeros(len(triples)), time.time()
        with torch.no_grad():
            for y, d in zip(readings, delta):
                x = inputs(y.expand(len(masks), -1), masks, k)
                total += net.log_prob(x, d.expand(len(masks), -1)) - prior_log_density(d[None])
        gain = total / len(readings)
        best = gain.argsort(descending=True)[:20]
        out[k] = dict(best=triples[best[0]].tolist(), gain=float(gain[best[0]]), top20=triples[best].tolist(),
                      seconds=time.time() - started)
        np.save(RESULTS / f"network_gain_{k}.npy", gain.numpy())
        print(k, out[k]["best"], round(out[k]["gain"], 3), f"{out[k]['seconds']:.0f} s", flush=True)
    (RESULTS / "network_search.json").write_text(json.dumps(out, indent=1))


def sample(net, x, n, seed):
    torch.manual_seed(seed)
    with torch.no_grad():
        return net.sample(x, n).numpy()


def test():
    """Calibration on new batches with random schedules, and quantiles for the comparison with the exact method."""
    net = trained()
    sets = [load("network_test", k) for k in range(9)]
    published = sets[0]["published"]
    n_each = len(sets[0]["theta"])
    condition = np.repeat(np.arange(9), n_each)[:1000]
    delta = np.concatenate([s["theta"] for s in sets])[:1000] - published
    readings = torch.as_tensor(np.concatenate([s["readings"] for s in sets])[:1000], dtype=torch.float32)
    masks = random_masks(1000, torch.Generator().manual_seed(SEED + 3))
    draws = sample(net, inputs(readings, masks, condition), 1999, SEED + 4)
    ranks = (draws < delta).sum(0)
    coverage = {str(level): (np.abs(ranks / 1999 - 0.5) <= level / 2).mean(0).tolist() for level in (0.5, 0.8, 0.9, 0.95)}
    chi2 = [float(((np.bincount(ranks[:, p] // 200, minlength=10) - 100) ** 2 / 100).sum()) for p in range(4)]

    rng = np.random.default_rng(SEED + 5)
    rows = np.sort(rng.choice(1000, 300, replace=False))
    days = [np.sort(rng.choice(np.arange(1, N_DAYS), rng.integers(3, 8), replace=False)).tolist() for _ in rows]
    chosen = torch.zeros(300, N_DAYS)
    for i, d in enumerate(days):
        chosen[i, d] = 1.0
    x = inputs(readings[rows], chosen, condition[rows])
    q = np.quantile(sample(net, x, 4000, SEED + 6), [0.05, 0.5, 0.95], axis=0) + published
    started = time.time()
    for i in range(50):
        sample(net, x[i:i + 1], 4000, i)
    (RESULTS / "network_test.json").write_text(json.dumps(dict(
        coverage=coverage, rank_chi2_10bins=chi2, chi2_95pct=16.92, ms_per_posterior=(time.time() - started) / 50 * 1000,
        comparison=dict(condition=condition[rows].tolist(), row=(rows % n_each).tolist(), days=days,
                        quantiles=q.transpose(1, 2, 0).tolist())), indent=1))
    print(json.dumps(dict(coverage=coverage, chi2=chi2), indent=1))


if __name__ == "__main__":
    torch.set_num_threads(2)
    RESULTS.mkdir(exist_ok=True)
    {"train": train, "search": search, "test": test}[sys.argv[1]]()

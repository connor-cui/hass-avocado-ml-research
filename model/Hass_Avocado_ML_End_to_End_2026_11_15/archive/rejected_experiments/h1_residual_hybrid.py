"""Rejected 2026-11-16: hard-shrunk residual hybrid (H1); no gain over the fold-refit mechanism.
Moved verbatim out of src/hass_e2e/robustness.py; not imported by the pipeline."""

# ------------------------------------------------------------------ 2. residual hybrid

def _residual_features(rows):
    day = np.array([float(r["storage_day"]) for r in rows])
    temp = np.array([float(r["temperature_C"]) for r in rows])
    inlet = np.log1p([float(r["inlet_numeric_uL_L"]) for r in rows])
    base = np.column_stack([day, temp, inlet])
    squares = np.column_stack([base[:, i] * base[:, j] for i, j in itertools.combinations_with_replacement(range(3), 2)])
    return np.column_stack([base, squares])


@dataclass
class ResidualHybrid:
    mechanism: RefitMechanism
    mean: np.ndarray
    scale: np.ndarray
    estimator: object  # None = mechanism only (alpha = infinity)

    def predict(self, rows):
        base = self.mechanism.predict(rows)
        if self.estimator is None:
            return base
        x = (_residual_features(rows) - self.mean) / self.scale
        return np.maximum(0.0, base + self.estimator.predict(x))


ALPHAS = (float("inf"), 1000.0, 100.0, 10.0, 1.0)


def fit_residual_hybrid(real, task, alpha, mechanism=None):
    from sklearn.linear_model import Ridge
    mechanism = mechanism or refit_mechanism(real, task, prior="wide", starts=4)[0]
    x = _residual_features(real)
    mean, scale = x.mean(axis=0), x.std(axis=0) + 1e-12
    if math.isinf(alpha):
        return ResidualHybrid(mechanism, mean, scale, None)
    weights = np.asarray(legacy.group_weights(real))
    residual = np.array([r[TARGET] for r in real]) - mechanism.predict(real)
    estimator = Ridge(alpha=alpha).fit((x - mean) / scale, residual, sample_weight=weights)
    return ResidualHybrid(mechanism, mean, scale, estimator)


def select_residual_hybrid(real, task):
    """Inner leave-one-barrel-out; the mechanism is refitted on inner-training barrels only."""
    trials = {a: [] for a in ALPHAS}
    for held in legacy.group_names(real):
        inner_train, inner_val = legacy.split(real, [held])
        mechanism = refit_mechanism(inner_train, task, prior="wide", starts=4)[0]
        observed = np.array([r[TARGET] for r in inner_val])
        for alpha in ALPHAS:
            model = fit_residual_hybrid(inner_train, task, alpha, mechanism)
            trials[alpha].append(float(np.mean(abs(model.predict(legacy.blind(inner_val)) - observed))))
    scores = {a: float(np.mean(v)) for a, v in trials.items()}
    best = min(ALPHAS, key=lambda a: (round(scores[a], 12), -a if not math.isinf(a) else -1e18))
    return fit_residual_hybrid(real, task, best), dict(selected_alpha=best, inner_scores=scores)



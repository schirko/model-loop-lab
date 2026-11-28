"""The model-collapse loop (notebook 04).

Each generation, a *generator* (one Gaussian mixture per cover type) learns
what the previous generation's training plots look like and makes up a new set
of plots. A classifier is trained on those made-up plots and scored on the
same 5,000 **real** held-out plots as every other notebook.

Generation 0 trains on the real training plots. From generation 1 on, the
loop never sees a real plot again (``keep_real=0``): each generator learns only
from the previous generator's output. With ``keep_real=0.5``, half of every
generation's training plots are real ones, drawn fresh from the original
training set: the comparison that shows what keeping real data does.

Measures per generation:

* accuracy on real held-out plots;
* diversity: the spread (standard deviation) of the ten measured features,
  as a share of the real training plots' spread, averaged (1.0 = as varied as
  the real data);
* an elevation histogram, to see the shape of the data change.
"""
from __future__ import annotations

from typing import Callable

import numpy as np
import pandas as pd
from sklearn.mixture import GaussianMixture
from sklearn.preprocessing import StandardScaler

from src.evaluate import SEED, Split

ELEVATION_BINS = list(range(1800, 4000, 100))     # left edges, 100 m wide


def binary_columns(X: pd.DataFrame) -> list[str]:
    """Columns that hold only 0 and 1 in the real data (wilderness area and soil type)."""
    return [c for c in X.columns if set(pd.unique(X[c])) <= {0, 1}]


def measured_columns(X: pd.DataFrame) -> list[str]:
    """The measured (non-yes/no) features, such as elevation and slope."""
    binary = set(binary_columns(X))
    return [c for c in X.columns if c not in binary]


class Generator:
    """One Gaussian mixture per cover type, fitted on standardized features."""

    def __init__(self, max_components: int = 10, seed: int = SEED):
        self.max_components = max_components
        self.seed = seed

    def fit(self, X: pd.DataFrame, y: pd.Series, binary: list[str]) -> "Generator":
        self.columns = list(X.columns)
        self.binary = [c for c in binary if c in self.columns]
        self.scaler = StandardScaler().fit(X)
        Z = self.scaler.transform(X)
        self.mixtures = {}
        for k, cls in enumerate(sorted(y.unique())):
            rows = Z[(y == cls).to_numpy()]
            n = max(1, min(self.max_components, len(rows) // 50))
            self.mixtures[cls] = GaussianMixture(n_components=n, covariance_type="full", reg_covar=1e-3,
                                                 random_state=self.seed + k).fit(rows)
        return self

    def sample(self, counts: dict, seed: int) -> tuple[pd.DataFrame, pd.Series]:
        """Make up `counts[cls]` plots of each cover type. Yes/no columns are
        rounded back to 0 or 1, as a real plot would have."""
        parts, labels = [], []
        for k, (cls, n) in enumerate(sorted(counts.items())):
            if n <= 0:
                continue
            gm = self.mixtures[cls]
            gm.random_state = seed * 100 + k          # different made-up plots each generation
            Z, _ = gm.sample(int(n))
            parts.append(Z)
            labels += [cls] * int(n)
        X = pd.DataFrame(self.scaler.inverse_transform(np.vstack(parts)), columns=self.columns)
        if self.binary:
            X[self.binary] = X[self.binary].clip(0, 1).round()
        return X, pd.Series(labels, name="cover_type")


def diversity(X: pd.DataFrame, reference_std: pd.Series) -> float:
    """Average spread of the measured features, as a share of the real data's spread."""
    cols = list(reference_std.index)
    return float((X[cols].std() / reference_std).mean())


def elevation_hist(X: pd.DataFrame, column: str = "Elevation") -> dict:
    counts, _ = np.histogram(X[column], bins=ELEVATION_BINS + [ELEVATION_BINS[-1] + 100])
    return {"bins": ELEVATION_BINS, "counts": [int(c) for c in counts]}


def collapse_loop(split: Split, make_classifier: Callable, generations: int = 10, keep_real: float = 0.0,
                  seed: int = SEED, max_components: int = 10,
                  on_generation: Callable[[dict], None] | None = None) -> pd.DataFrame:
    """Run the loop and return one row per generation (0 = real data):
    gen, accuracy, diversity, elevation_mean, elevation_std, elevation_hist,
    and the per-cover-type recall."""
    Xr, yr = split.X_train.reset_index(drop=True), split.y_train.reset_index(drop=True)
    binary = binary_columns(Xr)
    ref_std = Xr[measured_columns(Xr)].std()
    counts = yr.value_counts().to_dict()
    n_real = int(round(keep_real * len(Xr)))
    rng = np.random.default_rng(seed)

    rows = []
    X, y = Xr, yr
    for gen in range(generations + 1):
        if gen > 0:
            gen_model = Generator(max_components, seed).fit(X, y, binary)
            n_fake = {c: n - int(round(n * keep_real)) for c, n in counts.items()}
            X, y = gen_model.sample(n_fake, seed + gen)
            if n_real:
                take = rng.choice(len(Xr), size=n_real, replace=False)
                X = pd.concat([X, Xr.iloc[take]], ignore_index=True)
                y = pd.concat([y, yr.iloc[take]], ignore_index=True)
        clf = make_classifier().fit(X, y)
        pred = clf.predict(split.X_test)
        truth = split.y_test.to_numpy()
        row = {"gen": gen,
               "accuracy": float((pred == truth).mean()),
               "diversity": diversity(X, ref_std),
               "elevation_mean": float(X["Elevation"].mean()),
               "elevation_std": float(X["Elevation"].std()),
               "elevation_hist": elevation_hist(X)}
        for cls in sorted(counts):
            row[f"recall_{cls}"] = float((pred[truth == cls] == cls).mean())
        rows.append(row)
        if on_generation:
            on_generation(row)
    return pd.DataFrame(rows)


def to_web(log: pd.DataFrame, classifier: str, log_with_real: pd.DataFrame | None = None) -> dict:
    """collapse.json for the site."""
    gens = []
    for _, r in log.iterrows():
        g = {"gen": int(r["gen"]), "real_test_accuracy": round(float(r["accuracy"]), 4),
             "diversity": round(float(r["diversity"]), 4), "elevation_hist": r["elevation_hist"]}
        if log_with_real is not None:
            g["with_real_accuracy"] = round(float(log_with_real.loc[log_with_real["gen"] == r["gen"], "accuracy"].iloc[0]), 4)
        gens.append(g)
    return {"dataset": "Forest Covertype (UCI), 20,000-plot stratified sample",
            "generative_model": "Gaussian mixture, one per cover type",
            "classifier": classifier,
            "generations": gens}

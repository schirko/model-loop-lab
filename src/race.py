"""The search race (notebook 03).

Three ways to search the same five settings (src.evolve.SEARCH_SPACE) for a good
forest-cover model, each given the same budget of models to train:

* random guessing: draw settings at random;
* the evolution loop: src.evolve.evolve, as in notebook 02;
* Optuna: a widely used tuning library (its default TPE sampler), which learns
  from every score so far which settings look promising.

Fair-play rules:

* The budget counts distinct models a method asks for. Asking again for
  settings it already tried costs nothing and gets the same score back.
* Every model is built with the same random_state (SEED), so the same settings
  always get the same score, whichever method asks. That lets all runs share one
  cache of scores, which keeps the race fast without changing any result.
* Each method is run with several search seeds, because notebook 02 showed how
  much one lucky first draw can matter.
"""
from __future__ import annotations

import random
from dataclasses import dataclass, field
from typing import Callable

import pandas as pd

from src.evaluate import SEED, Split, evaluate
from src.evolve import SEARCH_SPACE, Settings, evolve, make_model, random_settings

METHODS = ["random", "evolution", "optuna"]
METHOD_NAMES = {"random": "Random guessing", "evolution": "Evolution loop", "optuna": "Optuna"}


class BudgetSpent(Exception):
    """Raised when a method asks for one model more than its budget allows."""


@dataclass
class Tracker:
    """Scores settings for one run of one method, counting against its budget.

    `cache` is shared by every run, so a model is trained at most once in the
    whole race; `seen` is this run's own memory of what it has tried.
    """
    budget: int
    score_fn: Callable[[Settings], float]
    cache: dict = field(default_factory=dict)
    seen: dict = field(default_factory=dict)
    history: list = field(default_factory=list)

    def score(self, s: Settings) -> float:
        if s in self.seen:
            return self.seen[s]
        if len(self.history) >= self.budget:
            raise BudgetSpent
        if s not in self.cache:
            self.cache[s] = float(self.score_fn(s))
        self.seen[s] = self.cache[s]
        self.history.append((s, self.cache[s]))
        return self.cache[s]

    @property
    def tried(self) -> int:
        return len(self.history)


def run_random(tracker: Tracker, seed: int, max_draws: int | None = None) -> None:
    rng = random.Random(seed)
    for _ in range(max_draws or tracker.budget * 20):
        try:
            tracker.score(random_settings(rng))
        except BudgetSpent:
            return


def run_evolution(tracker: Tracker, seed: int, generations: int = 100, split: Split | None = None) -> None:
    """The notebook 02 loop (population 10, keep 3), run until the budget is
    spent or `generations` have passed. A loop that stops finding new settings
    ends with part of its budget unused."""
    try:
        evolve(split, population=10, keep=3, generations=generations, seed=seed,
               settings_scorer=tracker.score)
    except BudgetSpent:
        return


def run_optuna(tracker: Tracker, seed: int, max_trials: int | None = None) -> None:
    import optuna
    optuna.logging.set_verbosity(optuna.logging.WARNING)
    study = optuna.create_study(direction="maximize", sampler=optuna.samplers.TPESampler(seed=seed))

    def objective(trial):
        s = Settings(**{k: trial.suggest_categorical(k, v) for k, v in SEARCH_SPACE.items()})
        try:
            return tracker.score(s)
        except BudgetSpent:
            trial.study.stop()
            raise optuna.TrialPruned()

    study.optimize(objective, n_trials=max_trials or tracker.budget * 20)


RUNNERS = {"random": run_random, "evolution": run_evolution, "optuna": run_optuna}


def race(split: Split, budget: int = 50, seeds=(42, 1, 2, 3, 4), methods=METHODS,
         score_fn: Callable[[Settings], float] | None = None, generations: int = 100,
         on_run: Callable[[str, int, Tracker], None] | None = None) -> pd.DataFrame:
    """Run every method with every seed. Returns one row per model tried:
    method, seed, tried (1, 2, ...), score, best (best so far), label."""
    if score_fn is None:
        def score_fn(s: Settings) -> float:
            return evaluate(make_model(s, SEED), split)
    cache: dict = {}
    rows = []
    for method in methods:
        for seed in seeds:
            t = Tracker(budget, score_fn, cache)
            if method == "evolution":
                run_evolution(t, seed, generations, split)
            else:
                RUNNERS[method](t, seed)
            best = 0.0
            for i, (s, sc) in enumerate(t.history, 1):
                best = max(best, sc)
                rows.append({"method": method, "seed": seed, "tried": i, "score": sc, "best": best, "label": s.label()})
            if on_run:
                on_run(method, seed, t)
    return pd.DataFrame(rows)


def best_curves(results: pd.DataFrame, budget: int) -> pd.DataFrame:
    """Best score so far after 1..budget models, one column per (method, seed).
    A run that stopped early keeps its final best: it had nothing more to add."""
    out = {}
    for (m, s), g in results.groupby(["method", "seed"]):
        out[(m, s)] = g.set_index("tried")["best"].reindex(range(1, budget + 1)).ffill()
    df = pd.DataFrame(out)
    df.index.name = "tried"
    return df


def summarize(results: pd.DataFrame, target: float) -> pd.DataFrame:
    """Per method: final best (median, lowest, highest across seeds), models
    tried, and models needed to first reach `target` (median; runs that never
    got there are counted as not reaching it)."""
    per_run = results.groupby(["method", "seed"]).agg(final=("best", "max"), tried=("tried", "max"))
    reach = (results[results["best"] >= target].groupby(["method", "seed"])["tried"].min())
    per_run["to_target"] = reach
    rows = []
    for m, g in per_run.groupby(level="method"):
        rows.append({"method": METHOD_NAMES.get(m, m), "median best": g["final"].median(),
                     "lowest best": g["final"].min(), "highest best": g["final"].max(),
                     "models tried (median)": g["tried"].median(),
                     "runs reaching target": f"{g['to_target'].notna().sum()} of {len(g)}",
                     "models to target (median)": g["to_target"].median()})
    order = {METHOD_NAMES[m]: i for i, m in enumerate(METHODS)}
    return pd.DataFrame(rows).sort_values("method", key=lambda c: c.map(order)).set_index("method")


def to_web(results: pd.DataFrame, budget: int, baseline: dict) -> dict:
    """search_compare.json for the site: median best-so-far curve per method
    (length = budget), plus each seed's final best and models tried."""
    curves = best_curves(results, budget)
    out = {"dataset": "Forest Covertype (UCI), 20,000-plot stratified sample",
           "metric": "accuracy on 5,000 held-out plots",
           "baseline": round(float(baseline["score"]), 4),
           "trials": budget,
           "seeds": sorted(int(s) for s in results["seed"].unique())}
    for m in METHODS:
        cols = [c for c in curves.columns if c[0] == m]
        if not cols:
            continue
        out[m] = [round(float(v), 4) for v in curves[cols].median(axis=1)]
        g = results[results["method"] == m].groupby("seed")
        out[m + "_runs"] = [{"seed": int(s), "best": round(float(x["best"].max()), 4), "tried": int(x["tried"].max())}
                            for s, x in g]
    return out

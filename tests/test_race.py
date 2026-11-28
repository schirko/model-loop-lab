import random

import pandas as pd
import pytest

import src.race as race
from src.evolve import SEARCH_SPACE, Settings, random_settings


def fake_score(s: Settings) -> float:
    """Deterministic made-up score: deeper, bigger, extra-trees models score higher."""
    depth = 50 if s.max_depth is None else s.max_depth
    bonus = {"decision_tree": 0.0, "random_forest": 0.03, "extra_trees": 0.05}[s.model]
    return round(0.6 + bonus + depth / 1000 + s.n_estimators / 10000 - s.min_samples_leaf / 500, 4)


def test_tracker_counts_only_new_settings():
    t = race.Tracker(budget=3, score_fn=fake_score)
    s = random_settings(random.Random(0))
    assert t.score(s) == t.score(s)
    assert t.tried == 1


def test_tracker_stops_at_budget():
    t = race.Tracker(budget=2, score_fn=fake_score)
    rng = random.Random(1)
    t.score(random_settings(rng)); t.score(random_settings(rng))
    with pytest.raises(race.BudgetSpent):
        while True:
            t.score(random_settings(rng))
    assert t.tried == 2


def test_shared_cache_scores_each_model_once():
    calls = []
    def counting(s):
        calls.append(s); return fake_score(s)
    cache = {}
    s = random_settings(random.Random(2))
    race.Tracker(5, counting, cache).score(s)
    race.Tracker(5, counting, cache).score(s)
    assert len(calls) == 1


@pytest.fixture(scope="module")
def results():
    return race.race(split=None, budget=12, seeds=(0, 1), score_fn=fake_score, generations=30)


def test_race_runs_every_method_and_seed(results):
    assert set(results["method"]) == set(race.METHODS)
    assert set(results["seed"]) == {0, 1}
    assert results.groupby(["method", "seed"])["tried"].max().max() <= 12


def test_random_and_optuna_spend_the_whole_budget(results):
    spent = results.groupby(["method", "seed"])["tried"].max()
    for m in ("random", "optuna"):
        assert (spent.loc[m] == 12).all()


def test_best_so_far_never_goes_down(results):
    for _, g in results.groupby(["method", "seed"]):
        assert g["best"].is_monotonic_increasing
        assert len(set(g["label"])) == len(g)


def test_best_curves_fill_to_budget(results):
    curves = race.best_curves(results, 12)
    assert len(curves) == 12 and not curves.isna().any().any()


def test_summary_and_web(results):
    summary = race.summarize(results, target=0.7)
    assert list(summary.index) == ["Random guessing", "Evolution loop", "Optuna"]
    web = race.to_web(results, 12, {"score": 0.77})
    assert web["trials"] == 12 and web["seeds"] == [0, 1]
    for m in race.METHODS:
        assert len(web[m]) == 12
        assert all(a <= b for a, b in zip(web[m], web[m][1:]))
        assert len(web[m + "_runs"]) == 2

import numpy as np
import pandas as pd
import pytest
from sklearn.tree import DecisionTreeClassifier

import src.collapse as col
from src.evaluate import Split


@pytest.fixture(scope="module")
def split():
    rng = np.random.default_rng(0)
    n = 1200
    y = pd.Series(rng.choice([1, 2, 3], size=n, p=[0.5, 0.3, 0.2]), name="cover_type")
    X = pd.DataFrame({
        "Elevation": 2500 + y * 300 + rng.normal(0, 150, n),
        "Slope": rng.normal(15, 5, n) + y,
        "Soil_Type_1": (rng.random(n) < 0.3).astype(int),
        "Soil_Type_2": (y == 2).astype(int),
    })
    cut = 900
    return Split(X.iloc[:cut], X.iloc[cut:], y.iloc[:cut], y.iloc[cut:])


def tree():
    return DecisionTreeClassifier(max_depth=5, random_state=0)


def test_binary_and_measured_columns(split):
    assert col.binary_columns(split.X_train) == ["Soil_Type_1", "Soil_Type_2"]
    assert col.measured_columns(split.X_train) == ["Elevation", "Slope"]


def test_generator_makes_plots_like_the_real_ones(split):
    g = col.Generator(max_components=3).fit(split.X_train, split.y_train, ["Soil_Type_1", "Soil_Type_2"])
    X, y = g.sample({1: 50, 2: 30, 3: 20}, seed=1)
    assert len(X) == 100 and y.value_counts().to_dict() == {1: 50, 2: 30, 3: 20}
    assert list(X.columns) == list(split.X_train.columns)
    assert set(np.unique(X[["Soil_Type_1", "Soil_Type_2"]])) <= {0, 1}
    assert abs(X["Elevation"].mean() - split.X_train["Elevation"].mean()) < 300


def test_generator_samples_differ_by_seed(split):
    g = col.Generator(max_components=2).fit(split.X_train, split.y_train, [])
    a, _ = g.sample({1: 20}, seed=1)
    b, _ = g.sample({1: 20}, seed=2)
    assert not a.equals(b)


def test_diversity_is_one_on_real_data(split):
    ref = split.X_train[["Elevation", "Slope"]].std()
    assert col.diversity(split.X_train, ref) == pytest.approx(1.0)


def test_elevation_hist_counts_every_plot(split):
    h = col.elevation_hist(split.X_train)
    assert len(h["bins"]) == len(h["counts"]) and sum(h["counts"]) == len(split.X_train)


@pytest.fixture(scope="module")
def logs(split):
    return (col.collapse_loop(split, tree, generations=3, max_components=3),
            col.collapse_loop(split, tree, generations=3, keep_real=0.5, max_components=3))


def test_loop_logs_every_generation(logs):
    log, _ = logs
    assert list(log["gen"]) == [0, 1, 2, 3]
    assert log["diversity"].iloc[0] == pytest.approx(1.0)
    assert log["accuracy"].between(0, 1).all()
    assert {"recall_1", "recall_2", "recall_3"} <= set(log.columns)


def test_generation_zero_is_the_same_with_or_without_real_data(logs):
    a, b = logs
    assert a["accuracy"].iloc[0] == b["accuracy"].iloc[0]


def test_to_web_matches_the_site_shape(logs):
    log, with_real = logs
    d = col.to_web(log, "Decision tree", with_real)
    assert d["generations"][0]["gen"] == 0
    for g in d["generations"]:
        assert 0 <= g["real_test_accuracy"] <= 1 and 0 <= g["with_real_accuracy"] <= 1
        assert len(g["elevation_hist"]["bins"]) == len(g["elevation_hist"]["counts"])

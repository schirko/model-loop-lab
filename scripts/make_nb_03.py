"""Builds notebooks/03_search_race.ipynb (kept so the notebook can be regenerated).

E-011 adds Steps 1 to 7: setup, the rules of the race, the race itself, final
scores, best-so-far curves, how fast each method got there, and the site's
search_compare.json. E-012 writes the "What it means" notes from the real run.
"""

from pathlib import Path

import nbformat as nbf

md = nbf.v4.new_markdown_cell
code = nbf.v4.new_code_cell

cells = [
    md("""# 03. The search race

**Notebook:** 03 of 4 · **Milestone:** M3 · **Code:** `src/race.py` · **Enhancements:** E-011 (Steps 1–7), E-012 (notes)

Notebook 02 ended with an uncomfortable finding: the evolution loop beat the plain tree by 10 points, but ten **random** models in its first generation had already found almost all of that, and the loop then stopped exploring. So is the loop worth having at all?

This notebook races three ways of searching the same five settings, each given the **same budget of 50 models**:

| Searcher | How it picks the next model |
|---|---|
| **Random guessing** | Draws settings at random. No memory, no learning. |
| **Evolution loop** | Notebook 02's loop: keep the best 3 of 10, change each a little, repeat. |
| **Optuna** | A widely used tuning library. It builds a model of which settings scored well so far and picks the next settings where it expects a high score. |

Each searcher runs **five times with different random seeds**, because notebook 02 showed how much one lucky first draw can matter.

**To run in PyCharm:** open this file, choose the project's `.venv` as the kernel, then click **Run All**. Or from the terminal: `.venv\\Scripts\\python -m nbconvert --to notebook --execute --inplace notebooks/03_search_race.ipynb`. Step 3 takes about 20 minutes."""),

    md("""## Step 1. Setup

### What we're looking for
The same data, sample and split as notebooks 01 and 02, plus the two numbers this race is judged against: the 77.2% baseline and notebook 02's 87.26%."""),
    code("""import json
import sys
import time
from pathlib import Path

PROJECT_ROOT = Path.cwd().parent if Path.cwd().name == "notebooks" else Path.cwd()
sys.path.insert(0, str(PROJECT_ROOT))

import pandas as pd
import matplotlib.pyplot as plt

from src.evaluate import SEED, evaluate, load_covertype, make_split
from src.evolve import SEARCH_SPACE, make_model
from src.race import METHOD_NAMES, METHODS, Tracker, best_curves, race, summarize, to_web
from src.web_results import GRAY, save_web_chart, save_web_result

COLORS = {"evolution": "#2a78d6", "optuna": "#eb6834", "random": "#1baf7a"}  # same as the site's chart
plt.rcParams.update({"axes.spines.top": False, "axes.spines.right": False, "font.size": 11})

X, y = load_covertype()
split = make_split(X, y)
web = PROJECT_ROOT / "results" / "web"
baseline = json.loads((web / "baseline.json").read_text(encoding="utf-8"))
evolution = json.loads((web / "evolution.json").read_text(encoding="utf-8"))
nb02_best = evolution["generations"][-1]["best"]

print(f"Training plots: {len(split.X_train):,}   Held-out plots: {len(split.X_test):,}")
print(f"Baseline (notebook 01):     {baseline['score']:.2%}")
print(f"Loop's best (notebook 02):  {nb02_best:.2%}")"""),
    md("""### How to read it
The plot counts should again be 15,000 and 5,000. The two scores come from the files notebooks 01 and 02 saved, so nothing is retyped by hand.

### What it means
Every model in this race is scored on the same 5,000 held-out plots, so any difference between the searchers is a difference in how they search, not in what they are tested on.

### What's next and why
A race is only fair if the rules are the same for everyone. Step 2 sets them out and checks the one that matters most: what counts against the budget."""),

    md("""## Step 2. The rules of the race

### What we're looking for
Three rules, and a quick check that the budget works as intended:

1. **Same choices.** All three pick from the same five settings and the same 5,670 combinations as notebook 02.
2. **Same budget.** Each run may train **50 distinct models**. Asking again for settings it already tried costs nothing and returns the same score. (Notebook 02's loop trained 38.)
3. **Same scoring.** Every model is built with the same internal random seed, so the same settings always get the same score, whichever searcher asks. That lets all fifteen runs share one memory of scores: a model is trained once in the whole race, which keeps it to about 20 minutes without changing any result.

One design choice makes the comparison sharper. With the same seed, **random guessing and the evolution loop start from the same ten random models** (the loop's generation 1). Up to model 10 their lines are identical by design; any difference after that is the value of the loop's keep-and-change step over simply drawing more at random. Optuna uses its own sampler, so its first models differ."""),
    code("""BUDGET = 50
SEEDS = (42, 1, 2, 3, 4)

rules = pd.DataFrame({
    "searcher": [METHOD_NAMES[m] for m in METHODS],
    "budget (models)": BUDGET,
    "runs (seeds)": len(SEEDS),
})
print(rules.to_string(index=False))
print()
combos = 1
for values in SEARCH_SPACE.values():
    combos *= len(values)
print(f"Settings to choose from: {len(SEARCH_SPACE)}, combinations: {combos:,}")
print(f"Seeds: {SEEDS} (seed 42 is the one notebook 02 used)")
print()

# The budget check, with a made-up score so it runs instantly
from src.evolve import random_settings
import random
demo = Tracker(budget=2, score_fn=lambda s: 0.5)
first = random_settings(random.Random(0))
demo.score(first); demo.score(first)
print(f"Same settings asked for twice -> models counted: {demo.tried}")
demo.score(random_settings(random.Random(1)))
try:
    demo.score(random_settings(random.Random(2)))
except Exception as e:
    print(f"A third new model with a budget of 2 -> stopped ({type(e).__name__})")"""),
    md("""### How to read it
The table is the race card: three searchers, the same budget, five runs each. Below it, the budget check: asking for the same settings twice counts once, and a run that has spent its budget is stopped.

### What it means
No searcher can win by trying more models than another, and the evolution loop is not charged for re-scoring its survivors, exactly as in notebook 02. One consequence to watch: a loop that keeps landing on settings it has already tried may **stop before spending its budget**, as notebook 02's loop did after 38 models. It is allowed up to 100 generations to spend it.

### What's next and why
With the rules set, the race can run."""),

    md("""## Step 3. Run the race

### What we're looking for
Fifteen runs (three searchers × five seeds), each line reporting the run's best score and how many models it trained. The full log of every model tried is saved to `results/race_log.csv`."""),
    code("""start = time.time()

def report(method, seed, tracker):
    best = max(score for _, score in tracker.history)
    print(f"{METHOD_NAMES[method]:16s} seed {seed:>2}: best {best:.2%} after {tracker.tried:>2} models"
          f"   ({(time.time() - start) / 60:.1f} min so far)")

results = race(split, budget=BUDGET, seeds=SEEDS, on_run=report)
results.to_csv(PROJECT_ROOT / "results" / "race_log.csv", index=False)
print(f"Done in {(time.time() - start) / 60:.1f} minutes. Rows logged: {len(results):,}")"""),
    md("""### How to read it
One line per run. "Models" is how many distinct models that run trained (at most 50). The minutes climb fastest during the first searcher's runs; later runs reuse scores already in memory.

### What it means
* **The race took 15.7 minutes on Scott's PC** and logged 738 models across the 15 runs. Shared scores meant many were trained only once.
* **A built-in check passed.** The loop with seed 42 is exactly notebook 02's run: it stopped after 38 models, as notebook 02's loop did, with the same best score, 87.26%. The other four loop runs found new settings until they had spent all 50 models.
* **Every run, of every searcher, beat the 77.2% baseline by at least 7.6 points.** Searching itself is what pays; the question is only how reliably each searcher finds the top.

### What's next and why
The lines are easier to compare side by side. Step 4 puts every run's final score on one chart."""),

    md("""## Step 4. Who found the best model?

### What we're looking for
Each run's final best score, grouped by searcher. A good searcher finds a high score **every** time, not just on a lucky seed, so the spread matters as much as the top."""),
    code("""summary = summarize(results, target=nb02_best)
fmt = {c: "{:.2%}".format for c in ["median best", "lowest best", "highest best"]}
print(summary.drop(columns=["runs reaching target", "models to target (median)"]).to_string(formatters=fmt))
print()
per_run = results.groupby(["method", "seed"])["best"].max().unstack("seed")
per_run.index = per_run.index.map(METHOD_NAMES)
print("Final best by seed")
print(per_run.loc[[METHOD_NAMES[m] for m in METHODS]].to_string(float_format="{:.2%}".format))"""),
    code("""fig, ax = plt.subplots(figsize=(8, 3.6))
order = METHODS[::-1]
for i, m in enumerate(order):
    finals = results[results["method"] == m].groupby("seed")["best"].max()
    ax.scatter(finals, [i] * len(finals), s=70, color=COLORS[m], alpha=0.85, edgecolor="white", linewidth=1, zorder=3)
    med = finals.median()
    ax.plot([med, med], [i - 0.25, i + 0.25], color=COLORS[m], linewidth=2.5)
ax.axvline(nb02_best, color=GRAY, linestyle=":", linewidth=1.5, label=f"Notebook 02's best, {nb02_best:.2%}")
ax.legend(frameon=False, loc="upper left", bbox_to_anchor=(0, -0.28), fontsize=10)
ax.set_yticks(range(len(order)), [METHOD_NAMES[m] for m in order])
ax.set_ylim(-0.6, len(order) - 0.1)
ax.xaxis.set_major_formatter(lambda x, _: f"{x:.1%}")
ax.set_xlabel("Best accuracy on held-out plots, per run")
ax.set_title("Final best score of each run, five runs per searcher", loc="left")
save_web_chart(fig, "race_finals")
plt.show()"""),
    md("""### How to read it
The first table gives each searcher's median, lowest and highest final score over its five runs; the second gives every run. In the chart each dot is one run, the short vertical bar is the searcher's median, and the dotted line is notebook 02's 87.26%. Saved as `race_finals.png`.

### What it means
* **The loop was the most reliable searcher.** All five of its runs finished between 86.94% and 87.26% (median 87.20%). Optuna's runs spread from 86.44% to 87.22% (median 87.04%), random guessing's from 84.78% to 87.20% (median 86.32%).
* **The loop's worst run beat random guessing's typical run.** Random guessing's best run (87.20%, seed 42) is the lucky draw notebook 02 started from: the same ten random models.
* **The gaps at the top are small.** The loop's median beats Optuna's by 0.16 of a point, about 8 plots out of 5,000; with five runs each, that is too close to call a clear win over Optuna. Against random guessing the loop is clearly better: about 0.9 of a point higher in a typical run, and far less dependent on luck.
* **No searcher beat 87.26%.** Notebook 02's winner is still the best model found anywhere in the race, which suggests it sits near the ceiling of what these five settings can do on this data.

### What's next and why
The final score is only half the story. A searcher that gets there in 10 models is better than one that needs 45, because every model costs time. Step 5 follows each run model by model."""),

    md("""## Step 5. How the best score grew, model by model

### What we're looking for
For each searcher, the best score found so far after each model tried. Lines that rise early found good settings fast; lines that end high found the best settings overall."""),
    code("""curves = best_curves(results, BUDGET)
fig, ax = plt.subplots(figsize=(8, 4.2))
for m in METHODS:
    cols = [c for c in curves.columns if c[0] == m]
    for c in cols:
        ax.step(curves.index, curves[c], where="post", color=COLORS[m], alpha=0.18, linewidth=1)
    # random guessing is drawn wider underneath, so where it matches the loop both stay visible
    ax.step(curves.index, curves[cols].median(axis=1), where="post", color=COLORS[m],
            linewidth=5 if m == "random" else 2.5, label=METHOD_NAMES[m], zorder=2 if m == "random" else 3)
low = curves.iloc[min(4, len(curves) - 1):].min().min()    # from model 5 on; early single runs may sit below
ax.set_ylim(max(low - 0.01, 0.70), curves.max().max() + 0.006)
ax.set_xlim(0, BUDGET + 1)
ax.yaxis.set_major_formatter(lambda v, _: f"{v:.0%}")
ax.set_xlabel("Models tried")
ax.set_ylabel("Best accuracy so far")
ax.set_title("Best score so far: median of five runs (thick) and each run (thin)", loc="left")
ax.legend(loc="lower right", frameon=False)
save_web_chart(fig, "race_curves")
plt.show()

checkpoints = [5, 10, 20, 30, 50]
table = pd.DataFrame({METHOD_NAMES[m]: curves[[c for c in curves.columns if c[0] == m]].median(axis=1).loc[checkpoints]
                      for m in METHODS}).T
table.columns = [f"after {k}" for k in checkpoints]
print("Median best so far")
print(table.to_string(float_format="{:.2%}".format))"""),
    md("""### How to read it
Up to model 10, the blue and green lines match: the loop and random guessing share their first ten models. Thin lines are single runs; the thick line is the median of a searcher's five runs at each point. Lines only go up or stay flat, because each shows the best found so far. A run that stopped early (the loop, if it runs out of new settings) stays flat at its final best. The table reads the thick lines at 5, 10, 20, 30 and 50 models. Saved as `race_curves.png`.

### What it means
* **Up to model 10 everyone is level** (about 84.3% to 84.5%); the loop and random guessing are identical there by design.
* **Random guessing got lucky early, then stopped.** Its median run jumped at model 17 and was ahead at model 20 (86.32%, against 85.86% for the loop and 84.88% for Optuna), but never improved after that.
* **The loop kept climbing.** It passed random guessing by model 30 (86.40%) and reached 87.20% by model 50. Keeping the best and changing them a little pays off later, once it is refining a good region rather than searching blind.
* **Optuna started slowest and finished strong.** Its first ten models are random by design while it gathers evidence; it then climbed steadily to 87.04%.

### What's next and why
One number makes "faster" concrete: how many models each searcher needed to match what notebook 02's loop finally found."""),

    md("""## Step 6. How many models to match notebook 02?

### What we're looking for
For each run, the number of models it needed to reach notebook 02's best of 87.26%, and how many runs got there at all within 50 models."""),
    code("""speed = summary[["runs reaching target", "models to target (median)", "models tried (median)"]]
print(f"Target: notebook 02's best, {nb02_best:.2%}")
print(speed.to_string(float_format="{:.0f}".format))
print()
reach = (results[results["best"] >= nb02_best].groupby(["method", "seed"])["tried"].min()
         .unstack("seed"))
reach.index = reach.index.map(METHOD_NAMES)
print("Models needed, by seed (blank = never reached it)")
if reach.empty:
    print("No run reached it.")
else:
    print(reach.reindex([METHOD_NAMES[m] for m in METHODS]).to_string(float_format="{:.0f}".format, na_rep=""))
print()
top = results.sort_values(["best", "tried"], ascending=[False, True]).iloc[0]
print(f"Best model in the whole race: {top['label']} at {top['best']:.2%} "
      f"({METHOD_NAMES[top['method']]}, seed {top['seed']}, model {top['tried']})")"""),
    md("""### How to read it
"Runs reaching target" counts runs that matched 87.26% within their budget; "models to target" is the median number of models those runs needed. The by-seed table shows each run, blank where it never got there. The last line names the single best model any searcher found.

### What it means
* **Only 1 of the 15 runs matched notebook 02's 87.26%:** the loop with seed 42, at its 22nd model. That is notebook 02's own run, so no other run got there within 50 models.
* **Most came close.** Every loop run, three of Optuna's and one of random guessing's finished within 0.32 of a point of it; random guessing's worst run finished 2.5 points short.
* **The best model in the whole race** is notebook 02's winner: extra trees, 300 trees, depth limit 40, leaf size 1, feature share 1.0.

### What's next and why
The race's results go to the website, replacing the sample race chart on The loop works page."""),

    md("""## Step 7. Save the race for the website

### What we're looking for
`results/web/search_compare.json` with each searcher's median best-so-far line over 50 models, every run's final best, and `"sample": false`. The build copies it to the site and the "Sample data" tag disappears from the race chart."""),
    code("""payload = to_web(results, BUDGET, baseline)
path = save_web_result("search_compare", payload)
print(f"Saved {path.relative_to(PROJECT_ROOT)}")
for m in METHODS:
    print(f"{METHOD_NAMES[m]:16s} median line ends at {payload[m][-1]:.2%}; runs: "
          + ", ".join(f"{r['best']:.2%} ({r['tried']})" for r in payload[m + '_runs']))"""),
    md("""### How to read it
Each line gives where the searcher's median line ends after 50 models, then every run's final best with the number of models it trained in brackets.

### What it means
The site's race chart now draws these medians instead of sample data, and the page can say how each searcher did over five runs, not one.

### What's next and why
Run the build (`.venv\\\\Scripts\\\\python scripts/build_site.py`); it should list `search_compare.json` under "Real results used." Then notebook 04 turns from "can a loop improve models?" to "where does a loop break?\""""),

    md("""## Notebook 03 in short

| Question | Answer |
|---|---|
| Did any searcher beat notebook 02's 87.26%? | No. It is still the best model found, from any searcher (Steps 4 and 6) |
| Which searcher was most reliable? | The evolution loop: five runs between 86.94% and 87.26%, median 87.20% (Step 4) |
| How did Optuna do? | Close behind: median 87.04%, a slower start and a strong finish (Steps 4 and 5) |
| How did random guessing do? | Median 86.32% with a wide spread (84.78% to 87.20%): good draws are luck (Step 4) |
| When did the loop pull ahead? | After about 30 models; random guessing was ahead at 20 (Step 5) |

**The honest answer to "is the loop worth having?"** Yes, modestly. On the same budget, the loop gave the most dependable result: its typical run beat random guessing's by about 0.9 of a point and matched Optuna's. But the differences between searchers (under 1 point) are small next to what any search gained over the plain tree (about 10 points), and a lucky random draw can come within a whisker of the best. A program can find better models on its own; how it searches matters less than searching at all.

Notebook 04 turns to the other side of the question: what happens when models learn from data other models made up."""),
]

nb = nbf.v4.new_notebook(cells=cells, metadata={
    "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
    "language_info": {"name": "python"},
})
out = Path(__file__).resolve().parent.parent / "notebooks" / "03_search_race.ipynb"
nbf.write(nb, out)
print(f"Wrote {out}")

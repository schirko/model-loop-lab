"""Builds notebooks/02_evolution_loop.ipynb (kept so the notebook can be regenerated).

E-009 adds Steps 1 to 4: setup, the settings the loop can change, how a child is
made, and generation 1 scored against the baseline. E-010 adds the full run.
E-025 adds Steps 8 to 10: which settings won, the winner by cover type, and the
training versus held-out gap.
"""

from pathlib import Path

import nbformat as nbf

md = nbf.v4.new_markdown_cell
code = nbf.v4.new_code_cell

cells = [
    md("""# 02. The evolution loop

**Notebook:** 02 of 4 · **Milestone:** M2 · **Code:** `src/evolve.py` · **Enhancements:** E-009 (Steps 1–4), E-010 (Steps 5–7), E-025 (Steps 8–10)

Notebook 01 ended with a brief: a plain decision tree gets **77.2%** of held-out plots right, it memorizes its training plots (100% on those), and it confuses neighboring cover types. This notebook asks whether a program can do better **on its own**, with no person choosing the settings.

The loop works like evolution in miniature:

| Stage | What happens |
|---|---|
| **Build** | A population of 10 models, each with its own settings |
| **Score** | Every model on the same 5,000 held-out plots as notebook 01 |
| **Keep** | The best 3 survive unchanged |
| **Change** | The other 7 places go to copies of the survivors with one small random change each |

Then back to Build, for 20 generations. The only thing guiding the loop is the score.

**To run in PyCharm:** open this file, choose the project's `.venv` as the kernel, then click **Run All**. Or from the terminal: `.venv\\Scripts\\python -m nbconvert --to notebook --execute --inplace notebooks/02_evolution_loop.ipynb`."""),

    md("""## Step 1. Setup

### What we're looking for
The same data, sample and split as notebook 01, so every score here is directly comparable with the 77.2% baseline, which is read from the file notebook 01 saved."""),
    code("""import json
import random
import sys
from pathlib import Path

PROJECT_ROOT = Path.cwd().parent if Path.cwd().name == "notebooks" else Path.cwd()
sys.path.insert(0, str(PROJECT_ROOT))

import pandas as pd
import matplotlib.pyplot as plt

from src.evaluate import SEED, load_covertype, make_split
from src.evolve import (MODEL_NAMES, SEARCH_SPACE, SETTING_MEANINGS, evolve, generation_summary,
                        mutate, random_settings)
from src.web_results import AMBER, GRAY, SPRUCE, save_web_chart

plt.rcParams.update({"axes.spines.top": False, "axes.spines.right": False, "font.size": 11})
pd.set_option("display.max_colwidth", 90)

X, y = load_covertype()
split = make_split(X, y)
baseline = json.loads((PROJECT_ROOT / "results" / "web" / "baseline.json").read_text(encoding="utf-8"))

print(f"Training plots: {len(split.X_train):,}   Held-out plots: {len(split.X_test):,}")
print(f"Baseline to beat: {baseline['label']}, {baseline['score']:.2%}")"""),
    md("""### How to read it
The plot counts should match notebook 01 exactly (15,000 and 5,000), and the baseline should read 77.18%.

### What it means
Same plots, same split, same scoring function. Any model in this notebook that scores above 77.2% is genuinely better than the plain tree, not luckier.

### What's next and why
Before running the loop, it helps to see exactly which settings it is allowed to change."""),

    md("""## Step 2. The settings the loop can change

### What we're looking for
The "genes" of each model: the five settings the loop chooses, and the values each one can take. Two of them speak directly to notebook 01's main weakness, memorizing."""),
    code("""space = pd.DataFrame({
    "setting": list(SEARCH_SPACE),
    "values it can take": [", ".join("no limit" if v is None else MODEL_NAMES.get(v, str(v)) for v in vals)
                           for vals in SEARCH_SPACE.values()],
    "what it means": [SETTING_MEANINGS[k] for k in SEARCH_SPACE],
}).set_index("setting")
combos = 1
for vals in SEARCH_SPACE.values():
    combos *= len(vals)
print(f"Possible combinations of settings: {combos:,}")
space"""),
    md("""### How to read it
One row per setting. The middle column lists every value the loop can choose, in order from smallest to largest; the right column says what the setting does. The line above the table counts every possible combination.

### What it means
* **`max_depth`** and **`min_samples_leaf`** limit memorizing. Notebook 01's plain tree had no depth limit and a leaf size of 1, which is how it built 2,341 final answers and scored 100% on its own training plots.
* **`model`** can swap the single tree for a **random forest** or **extra trees**, which average many trees. Averaging smooths out the quirks any one tree memorizes.
* **`max_features`** makes trees look at different features, so the trees in a forest disagree in useful ways.

There are 5,670 combinations. The loop will try around 150 of them, so it has to search, not test everything. That is the point of the experiment: can a simple rule (keep the best, change them a little) find good settings in a space too large to try exhaustively?

### What's next and why
The "change them a little" part is the heart of the loop, so the next step shows exactly what a change looks like."""),

    md("""## Step 3. How a child is made

### What we're looking for
What one **mutation** does: a survivor is copied, and exactly one of its settings moves one step to a neighboring value (or, for the model type, switches to a different type)."""),
    code("""rng = random.Random(SEED)
parent = random_settings(rng)
children = []
while len(children) < 6:            # six different children of the same parent
    c = mutate(parent, rng)
    if c not in children:
        children.append(c)

def changed(child):
    keys = [k for k in SEARCH_SPACE if getattr(child, k) != getattr(parent, k)]
    return ", ".join(f"{k}: {getattr(parent, k)} \\u2192 {getattr(child, k)}" for k in keys)

family = pd.DataFrame(
    [{"who": "Parent", "settings": parent.label(), "change": ""}] +
    [{"who": f"Child {i}", "settings": c.label(), "change": changed(c)} for i, c in enumerate(children, 1)]
).set_index("who")
family"""),
    md("""### How to read it
The first row is a parent with random settings. Each child below it is one possible copy with a single change, and the last column names which setting moved and from what to what.

### What it means
Children look like their parents. Because each step is small, a good model's children are usually good too, and the loop refines what works instead of starting over. Occasionally a change switches the model type, which lets the loop jump to a different kind of model when that pays off.

### What's next and why
With the rules clear, the next step builds and scores generation 1: ten models with completely random settings."""),

    md("""## Step 4. Generation 1: ten random models

### What we're looking for
Where the loop starts. Generation 1 has no history, so its ten models have random settings. How do they compare with the 77.2% baseline, and how far apart are the best and the worst?

This is exactly generation 1 of the full run in the next steps: same seed, same ten models."""),
    code("""gen1 = evolve(split, population=10, keep=3, generations=1)
show = gen1[["rank", "kept", "score", "label"]].copy()
show["vs baseline"] = ((show["score"] - baseline["score"]) * 100).map("{:+.1f} pts".format)
show["score"] = show["score"].map("{:.1%}".format)
show.set_index("rank")"""),
    code("""fig, ax = plt.subplots(figsize=(8, 4.2))
s = gen1.sort_values("score").reset_index(drop=True)
colors = [SPRUCE if k else GRAY for k in s["kept"]]
ax.axvline(baseline["score"], color=AMBER, linestyle="--", linewidth=2, zorder=1)
ax.scatter(s["score"], range(len(s)), s=90, color=colors, zorder=3)
for i, v in enumerate(s["score"]):
    left = v < baseline["score"]          # labels stay on the dot's side of the baseline line
    ax.text(v - 0.004 if left else v + 0.004, i, f"{v:.1%}", va="center", ha="right" if left else "left")
ax.set_yticks(range(len(s)), [f"Model {r}" for r in s["rank"]])
ax.set_ylim(-1.2, len(s) - 0.4)
ax.text(baseline["score"] + 0.003, -0.95, f"baseline {baseline['score']:.1%}", color=AMBER, va="center")
lo = min(s["score"].min(), baseline["score"]) - 0.035
ax.set_xlim(lo, max(s["score"].max(), baseline["score"]) + 0.03)
ax.xaxis.set_major_formatter(lambda x, _: f"{x:.0%}")
ax.grid(axis="y", color="#e6e9e5", linewidth=0.8)
ax.set_axisbelow(True)
ax.set_xlabel("Accuracy on the 5,000 held-out plots")
ax.set_title("Generation 1: ten random models against the baseline", loc="left")
save_web_chart(fig, "generation_1")
plt.show()"""),
    md("""### How to read it
The table lists generation 1's ten models from best (rank 1) to worst, with each one's full settings and how many percentage points above or below the baseline it scored. In the chart, each dot is one model: green dots are the three survivors that become parents of generation 2, gray dots are dropped, and the dashed amber line is the baseline. Dots to the right of the line beat the plain tree. The chart is saved as `generation_1.png`.

### What it means
Random settings are mostly worse than the plain tree: **only 3 of the 10 beat 77.2%**, and the worst lands 8 points below it. The spread is wide, from 69.1% to 87.2%, so settings matter a great deal.

The table already hints at what works:

* **All three survivors average many trees.** The best, at **87.2% (+10.0 points)**, is extra trees with 300 trees. Five of the seven dropped models are a single decision tree or a forest of only 25 shallow trees.
* **Memorizing isn't the problem on its own.** The winner has *no depth limit and a leaf size of 1*, the same settings that made notebook 01's single tree memorize. Averaging 300 such trees cancels out each tree's quirks, so the forest keeps the detail without the overfitting.
* **Shallow models lose.** Every model limited to 6 questions deep is below the baseline: too simple to separate the neighboring cover types.

### What's next and why
Generation 1 is pure chance, and chance already found +10 points. The real question is whether keeping the best and changing them a little keeps climbing from there, so the next step runs all 20 generations."""),

    md("""## Step 5. Run all 20 generations

### What we're looking for
Whether the loop keeps improving on generation 1's best (87.2%), how fast, and when it levels off. The loop prints one line per generation as it goes. At most 143 models can be trained (10 in generation 1, then up to 7 new ones in each of the other 19), some of them forests of 300 trees, but a child that repeats a setting already scored is never retrained. On Scott's PC the run took 1.3 minutes.

The run starts from the same seed as Step 4, so its generation 1 is the same ten models."""),
    code("""import time

started = time.time()
def progress(gen, df):
    print(f"Generation {gen:2d}: best {df['score'].max():.2%}, median {df['score'].median():.2%}, "
          f"{int(df['new'].sum())} new models, {time.time() - started:5.0f} s")

log = evolve(split, population=10, keep=3, generations=20, on_generation=progress)
log.to_csv(PROJECT_ROOT / "results" / "evolution_log.csv", index=False)
print()
print(f"Models trained: {int(log['new'].sum())}   Total time: {(time.time() - started) / 60:.1f} minutes")
print("Every model tried is saved in results/evolution_log.csv")"""),
    md("""### How to read it
One line per generation: the best and the median (middle) score of its ten models, how many of the ten were new (never scored before), and the seconds since the run started. Survivors carry over, so a generation can have at most 7 new models. It has fewer when a child repeats a setting already tried: that model's score is looked up, not retrained.

### What it means
* **The loop beat generation 1, but only just.** The best score went from 87.20% (generation 1) to 87.22% (generation 2) to **87.26% in generation 3**, then never moved again. Over 17 more generations it found nothing better.
* **Almost all of the gain came from chance.** Generation 1's ten random models had already found +10 points over the 77.2% baseline. The keep-and-change loop added 0.06 of a point: three more correct plots out of 5,000.
* **Only 38 models were trained, not 143.** New models per generation went 10, 7, 7, 3, 5, 3, 0, 1, 0, 1, 1, then 0 from generation 12 on. Once the three survivors were near-identical extra trees, a one-step change kept landing on settings the loop had already scored. The loop had stopped exploring, which is why the run took 1.3 minutes instead of half an hour.
* **The winner:** extra trees, 300 trees, depth limit 40, leaf size 1, feature share 1.0, at **87.26%, +10.1 points** over the single tree.

### What's next and why
A list of numbers is hard to read at a glance, so the next step puts the whole run on one chart."""),

    md("""## Step 6. Generation by generation

### What we're looking for
The shape of the climb: does the best score rise steadily, jump early and then flatten, or stall? And does the typical model (the median) rise too, which would mean the whole population is getting better, not just one lucky model?"""),
    code("""summary = generation_summary(log)
table = summary.copy()
for col in ["best", "median", "worst"]:
    table[col] = table[col].map("{:.1%}".format)
table["new_models"] = table["new_models"].astype(int)
table"""),
    code("""fig, ax = plt.subplots(figsize=(8, 4.2))
gens = summary.index
ax.fill_between(gens, summary["worst"], summary["best"], color=SPRUCE, alpha=0.12, linewidth=0, label="Range, worst to best")
ax.plot(gens, summary["best"], color=SPRUCE, linewidth=2.5, marker="o", markersize=5, label="Best model")
ax.plot(gens, summary["median"], color=GRAY, linewidth=2, marker="o", markersize=4, label="Median model")
ax.hlines(baseline["score"], 0.5, gens.max() + 0.2, color=AMBER, linestyle="--", linewidth=2)
ax.text(gens.max() + 0.3, baseline["score"], f"baseline {baseline['score']:.1%}", color=AMBER, va="center")
ax.text(gens.max() + 0.3, summary["best"].iloc[-1], f"best {summary['best'].iloc[-1]:.1%}", color=SPRUCE, va="center")
ax.set_xlim(0.5, gens.max() + 4)
ax.set_xticks(range(1, gens.max() + 1, 2))
from matplotlib.ticker import MultipleLocator
ax.yaxis.set_major_locator(MultipleLocator(0.02))
ax.yaxis.set_major_formatter(lambda x, _: f"{x:.0%}")
ax.set_xlabel("Generation")
ax.set_ylabel("Accuracy on held-out plots")
ax.set_title("Best and median model, generation by generation", loc="left")
ax.legend(loc="lower right", frameon=False)
save_web_chart(fig, "evolution_generations")
plt.show()"""),
    md("""### How to read it
The table gives each generation's best, median and worst score and how many models were new. In the chart, the green line is the best model each generation, the gray line the median, and the pale green band spans best to worst. The dashed amber line is the 77.2% baseline. The best line can never go down, because survivors are kept. Saved as `evolution_generations.png`.

### What it means
* **Jump early, then flat.** The best line is flat from generation 3: 87.26% for 18 generations. The loop does not climb steadily; it levels off almost at once.
* **The whole population caught up.** The median rose from 74.3% to 81.2% to 86.7% in three generations and has sat near 87.0% since generation 4. By then nearly every model was an extra-trees forest with deep trees and a small leaf size: the loop converged on one family of settings.
* **The worst model kept dipping.** The pale band drops back to about 76% in many generations. These are children that changed one setting the wrong way (a shallow depth, a big leaf size). They are scored, dropped, and never kept.
* **An honest finding.** On this data, the loop's value was keeping the best and confirming it, not discovering something better than a good random draw. Whether a different search would do better on the same budget is exactly what notebook 03 tests: the loop races random guessing and Optuna.

### What's next and why
The run's results go to the website next, so the site's "The loop works" page shows real numbers instead of sample data."""),

    md("""## Step 7. Save the run for the website

### What we're looking for
A small file, `results/web/evolution.json`, with each generation's best, median and worst scores and its three survivors' settings. The build copies it over the site's sample file, and the "Sample data" tags on the loop's charts disappear."""),
    code("""from src.evolve import to_web
from src.web_results import save_web_result

web = to_web(log, baseline, keep=3, sample_size=len(X))
path = save_web_result("evolution", web)
best = web["generations"][-1]["top"][0]
print(f"Saved {path.relative_to(PROJECT_ROOT)}: {len(web['generations'])} generations, {web['models_trained']} models trained")
print(f"Best model after generation {web['generations'][-1]['gen']}: {best['model']}, {best['params']}, {best['score']:.2%}")"""),
    md("""### How to read it
The path of the saved file, how many generations and models it covers, and the best model's settings and score.

### What it means
The website now shows this run. Rerunning the notebook and the build updates the site, so the two can never disagree.

### What's next and why
The score says the loop's winner is better. The next three steps look inside it: which settings won, whether it fixed notebook 01's weak cover types, and whether it still memorizes."""),

    md("""## Step 8. Which settings won?

### What we're looking for
Every distinct model the loop trained, grouped by model type, against the baseline. If one type sits clearly to the right, the loop's choice wasn't luck: that type of model suits this data."""),
    code("""from src.evolve import best_settings, models_tried

tried = models_tried(log)
winner = best_settings(log)
by_type = tried.groupby("model_name")["score"].agg(models="count", best="max", median="median")
by_type = by_type.sort_values("best", ascending=False)
print(f"Distinct models trained: {len(tried)}")
print(f"Winner: {winner.label()}")
print()
print(by_type.to_string(formatters={"best": "{:.1%}".format, "median": "{:.1%}".format}))"""),
    code("""order = list(by_type.index)[::-1]
fig, ax = plt.subplots(figsize=(8, 3.2))
for i, name in enumerate(order):
    pts = tried[tried["model_name"] == name]
    jitter = [(k % 5 - 2) * 0.06 for k in range(len(pts))]
    ax.scatter(pts["score"], [i + j for j in jitter], s=36, color=GRAY, alpha=0.8, edgecolor="white", linewidth=0.8)
top = tried.iloc[0]
ax.scatter([top["score"]], [order.index(top["model_name"])], s=90, color=SPRUCE, edgecolor="white", linewidth=1.5, zorder=3)
ax.annotate(f"winner {top['score']:.1%}", (top["score"], order.index(top["model_name"])),
            xytext=(9, 0), textcoords="offset points", ha="left", va="center", color=SPRUCE)
ax.set_xlim(right=top["score"] + 0.07)
ax.axvline(baseline["score"], color=AMBER, linestyle="--", linewidth=2)
ax.text(baseline["score"], len(order) - 0.45, f" baseline {baseline['score']:.1%}", color=AMBER, va="bottom")
ax.set_yticks(range(len(order)), order)
ax.set_ylim(-0.6, len(order) - 0.1)
ax.xaxis.set_major_formatter(lambda x, _: f"{x:.0%}")
ax.set_xlabel("Accuracy on held-out plots")
ax.set_title("Every model the loop trained, by model type", loc="left")
save_web_chart(fig, "winning_settings")
plt.show()"""),
    md("""### How to read it
The table counts the distinct models of each type the loop trained, with the best and median score of each. In the chart every gray dot is one model (dots are spread up and down a little so they don't hide each other); the green dot is the winner; the dashed amber line is the 77.2% baseline. Saved as `winning_settings.png`.

### What it means
* **Extra trees won clearly, not by luck.** The 19 extra-trees models had a median of 87.0%; the best random forest reached 84.9%; the best single decision tree reached 77.2%, the baseline itself. 26 of the 37 distinct models beat the baseline, and every one of them was a forest.
* **Settings still matter inside a type.** The worst model of all was also extra trees (69.1%): only 25 trees, a depth limit of 6 and a leaf size of 8. The winning type only wins with the "ask many questions" settings: deep trees and small leaves.
* **38 trained, 37 distinct.** Two decision trees differed only in the number of trees, which a single tree ignores, so they were the same model scored twice.

### What's next and why
A higher overall score could hide a model that is better at the common trees and worse at the rare ones. The next step checks the winner cover type by cover type."""),

    md("""## Step 9. Did the winner fix the weak cover types?

### What we're looking for
Notebook 01's plain tree found only 44% of Aspen and 52% of Douglas-fir plots, and confused Spruce/fir with Lodgepole pine. Here the plain tree and the loop's winner are trained on the same plots and compared cover type by cover type."""),
    code("""from sklearn.tree import DecisionTreeClassifier
from src.evaluate import cover_type_report, fit_predict
from src.evolve import make_model

_, base_pred = fit_predict(DecisionTreeClassifier(random_state=SEED), split)
_, win_pred = fit_predict(make_model(winner), split)
base_rep = cover_type_report(split.y_test, base_pred)
win_rep = cover_type_report(split.y_test, win_pred)

compare = pd.DataFrame({
    "plots": base_rep["plots"],
    "plain tree": base_rep["recall"],
    "winner": win_rep["recall"],
})
compare["change (pts)"] = (compare["winner"] - compare["plain tree"]) * 100
compare = compare.sort_values("winner", ascending=False)
print(compare.to_string(formatters={"plain tree": "{:.1%}".format, "winner": "{:.1%}".format,
                                    "change (pts)": "{:+.1f}".format}))
print()
spruce, lodge = 1, 2
for name, pred in [("Plain tree", base_pred), ("Winner", win_pred)]:
    s2l = ((split.y_test == spruce) & (pred == lodge)).sum() / (split.y_test == spruce).sum()
    l2s = ((split.y_test == lodge) & (pred == spruce)).sum() / (split.y_test == lodge).sum()
    wrong = int((pred != split.y_test).sum())
    print(f"{name:10s}: Spruce/fir called Lodgepole {s2l:.0%}, Lodgepole called Spruce/fir {l2s:.0%}, {wrong:,} wrong in all")"""),
    code("""rows = compare.index[::-1]
fig, ax = plt.subplots(figsize=(8, 4))
for i, name in enumerate(rows):
    a, b = compare.loc[name, "plain tree"], compare.loc[name, "winner"]
    ax.plot([a, b], [i, i], color=GRAY, linewidth=2, alpha=0.6)
ax.scatter(compare.loc[rows, "plain tree"], range(len(rows)), s=60, color=GRAY, label="Plain tree", zorder=3)
ax.scatter(compare.loc[rows, "winner"], range(len(rows)), s=70, color=SPRUCE, label="Loop's winner", zorder=3)
for i, name in enumerate(rows):
    change = compare.loc[name, "change (pts)"]
    right = max(compare.loc[name, "plain tree"], compare.loc[name, "winner"])
    ax.text(right + 0.012, i, f"{change:+.0f} pts", va="center", color=SPRUCE if change >= 0 else AMBER, fontsize=10)
ax.set_yticks(range(len(rows)), rows)
ax.xaxis.set_major_formatter(lambda x, _: f"{x:.0%}")
ax.set_xlim(min(compare["plain tree"].min(), compare["winner"].min()) - 0.05, 1.06)
ax.set_xlabel("Share of that cover type's held-out plots found (recall)")
ax.set_title("Plain tree vs the loop's winner, by cover type", loc="left")
ax.legend(loc="lower right", frameon=False)
save_web_chart(fig, "winner_vs_baseline")
plt.show()"""),
    md("""### How to read it
For each cover type, the share of its held-out plots each model found (recall, as in notebook 01 Step 8), and the change in percentage points. Below the table, how often the two biggest neighbors are mixed up, and the total wrong out of 5,000. In the chart the gray dot is the plain tree, the green dot the winner, and the label the change (amber when the winner did worse). Saved as `winner_vs_baseline.png`.

### What it means
* **The winner is better almost everywhere.** It got 637 plots wrong against the plain tree's 1,141, about 44% fewer mistakes, and found more of six of the seven cover types.
* **Douglas-fir gained most** (52% to 79%, +26 points), and the big Spruce/fir–Lodgepole mix-up shrank: Lodgepole called Spruce/fir fell from 16% to 7%, Spruce/fir called Lodgepole from 21% to 16%.
* **Aspen is still the weak spot.** It rose only from 44% to 51%: nearly half of all Aspen plots are still called something else.
* **Cottonwood/willow got worse** (65% to 48%), but it has only 23 held-out plots, so that is 15 correct falling to 11. A forest takes a vote of its trees, and on rare types the vote tends to go to a common neighbor.
* **Why the rare types lag.** The loop was steered only by overall accuracy, and 85% of held-out plots are Spruce/fir or Lodgepole pine. Nothing in its score asked it to care about Aspen or Cottonwood/willow. A loop optimizes exactly what it is scored on.

### What's next and why
Notebook 01's other weakness was memorizing: 100% on training plots, 77.2% on new ones. The last check is whether the winner closed that gap."""),

    md("""## Step 10. Does the winner still memorize?

### What we're looking for
The gap between each model's score on the plots it learned from and on plots it never saw. A smaller gap would mean the winner learned more general rules; the same gap with a higher held-out score would mean it memorizes just as hard but averages its way to better answers."""),
    code("""from src.evaluate import train_and_test_scores

gap = pd.DataFrame(
    [train_and_test_scores(DecisionTreeClassifier(random_state=SEED), split),
     train_and_test_scores(make_model(winner), split)],
    index=["Plain tree", "Loop's winner"], columns=["training plots", "held-out plots"])
gap["gap (pts)"] = (gap["training plots"] - gap["held-out plots"]) * 100
print(gap.to_string(formatters={"training plots": "{:.1%}".format, "held-out plots": "{:.1%}".format,
                                "gap (pts)": "{:.1f}".format}))"""),
    code("""fig, ax = plt.subplots(figsize=(8, 3))
names = list(gap.index)[::-1]
for i, name in enumerate(names):
    tr, te = gap.loc[name, "training plots"], gap.loc[name, "held-out plots"]
    ax.plot([te, tr], [i, i], color=GRAY, linewidth=2, alpha=0.6)
    ax.text((te + tr) / 2, i + 0.18, f"gap {gap.loc[name, 'gap (pts)']:.1f} pts", ha="center", color=GRAY, fontsize=10)
ax.scatter(gap.loc[names, "held-out plots"], range(len(names)), s=70, color=SPRUCE, label="Held-out plots", zorder=3)
ax.scatter(gap.loc[names, "training plots"], range(len(names)), s=70, color=GRAY, label="Training plots", zorder=3)
ax.set_yticks(range(len(names)), names)
ax.set_ylim(-0.6, len(names) + 0.3)
ax.set_xlim(min(gap["held-out plots"].min() - 0.05, 0.7), 1.03)
ax.xaxis.set_major_formatter(lambda x, _: f"{x:.0%}")
ax.set_xlabel("Accuracy")
ax.set_title("Training plots vs held-out plots", loc="left")
ax.legend(loc="upper left", frameon=False, ncol=2)
save_web_chart(fig, "train_vs_heldout")
plt.show()"""),
    md("""### How to read it
Each model's accuracy on its own 15,000 training plots and on the 5,000 held-out plots, and the gap between them in points. In the chart the gray dot is training, the green dot held-out, and the line between them is the gap. Saved as `train_vs_heldout.png`.

### What it means
* **The winner still memorizes completely:** 100% on its training plots, the same as the plain tree. Deep trees with a leaf size of 1 can always fit every training plot.
* **But the gap halved,** from 22.8 to 12.7 points, because its held-out score rose. The winner memorizes just as hard; the difference is that it averages 300 trees that each memorize differently, so their individual mistakes cancel out on new plots.
* **For notebook 01's brief,** that means the loop solved the main problem (it gets far more new plots right) without curing memorizing itself. A 100% training score is no longer a warning sign for this kind of model; the held-out score is the one to trust.

### What's next and why
That completes the look inside the winner. The summary below collects notebook 02's findings."""),

    md("""## Notebook 02 in short

| Question | Answer |
|---|---|
| Did the loop beat the plain tree? | Yes: **87.26% vs 77.2%**, +10.1 points (Step 5) |
| How did it get there? | Mostly by chance: generation 1's random models already reached 87.20%. The loop added 0.06 of a point by generation 3, then stalled (Steps 4–6) |
| What won? | Extra trees, 300 trees, depth limit 40, leaf size 1, all features: deep trees, averaged (Step 8) |
| Did it fix the weak cover types? | Partly: 44% fewer mistakes overall and Douglas-fir +26 points, but Aspen is still at 51% and Cottonwood/willow fell (Step 9) |
| Does it still memorize? | Yes, 100% on training plots, but the gap to held-out plots halved (Step 10) |

**The honest answer to "can a program find better models on its own?"** Yes, by 10 points on this data. But a simple random search found almost all of it, and the loop then converged and stopped exploring. It also improved only what it was scored on, which left the rare cover types behind. Notebook 03 tests whether the loop is worth having at all, by racing it against random guessing and Optuna on the same budget."""),
]

nb = nbf.v4.new_notebook(cells=cells, metadata={
    "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
    "language_info": {"name": "python"},
})
out = Path(__file__).resolve().parent.parent / "notebooks" / "02_evolution_loop.ipynb"
nbf.write(nb, out)
print(f"Wrote {out}")

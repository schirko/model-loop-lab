"""Builds notebooks/04_model_collapse.ipynb (kept so the notebook can be regenerated).

E-013 adds src/collapse.py and Steps 1 to 8: setup, what a generator makes,
the collapse loop, the same loop with real data kept, accuracy, the shape of the
data, which cover types fade, and the site's collapse.json. E-014 writes the
"What it means" notes from the real run.
"""

from pathlib import Path

import nbformat as nbf

md = nbf.v4.new_markdown_cell
code = nbf.v4.new_code_cell

cells = [
    md("""# 04. Model collapse: where loops break

**Notebook:** 04 of 4 · **Milestone:** M4 · **Code:** `src/collapse.py` · **Enhancements:** E-013 (Steps 1–8), E-014 (notes)

Notebooks 02 and 03 asked whether a loop can make models **better**. This notebook asks the opposite question: what happens when models learn only from data that **other models made up**?

That is a real concern. More and more text, images and data online are written by AI, and the next AI models are trained on it. Researchers call the result **model collapse**: each generation copies the last one a little imperfectly, the rare and unusual cases fade first, and quality drains away.

The experiment, on the same forest plots:

| Generation | Training plots | Scored on |
|---|---|---|
| 0 | The 15,000 real training plots | The 5,000 real held-out plots |
| 1 | 15,000 plots **made up** by a generator that learned from generation 0's plots | The same real held-out plots |
| 2 to 10 | 15,000 plots made up by a generator that learned from the **previous generation's made-up plots** | The same real held-out plots |

The classifier every generation is notebook 02's winner (extra trees, 300 trees). A second run keeps **half real plots** in every generation, to see whether that prevents the damage.

**To run in PyCharm:** open this file, choose the project's `.venv` as the kernel, then click **Run All**. Or from the terminal: `.venv\\Scripts\\python -m nbconvert --to notebook --execute --inplace notebooks/04_model_collapse.ipynb`. It took about 2 minutes on Scott's PC."""),

    md("""## Step 1. Setup

### What we're looking for
The same data and split as every other notebook, the 77.2% baseline, and notebook 02's winning settings, read from the log notebook 02 saved."""),
    code("""import json
import sys
import time
from pathlib import Path

PROJECT_ROOT = Path.cwd().parent if Path.cwd().name == "notebooks" else Path.cwd()
sys.path.insert(0, str(PROJECT_ROOT))

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

from src.collapse import (ELEVATION_BINS, Generator, binary_columns, collapse_loop, elevation_hist,
                          measured_columns, to_web)
from src.evaluate import COVER_TYPES, SEED, load_covertype, make_split
from src.evolve import MODEL_NAMES, best_settings, make_model
from src.web_results import AMBER, GRAY, SPRUCE, save_web_chart, save_web_result

plt.rcParams.update({"axes.spines.top": False, "axes.spines.right": False, "font.size": 11})

X, y = load_covertype()
split = make_split(X, y)
baseline = json.loads((PROJECT_ROOT / "results" / "web" / "baseline.json").read_text(encoding="utf-8"))
winner = best_settings(pd.read_csv(PROJECT_ROOT / "results" / "evolution_log.csv"))

def make_classifier():
    return make_model(winner, SEED)

print(f"Training plots: {len(split.X_train):,}   Held-out plots: {len(split.X_test):,}")
print(f"Baseline (notebook 01): {baseline['score']:.2%}")
print(f"Classifier for every generation (notebook 02's winner): {winner.label()}")"""),
    md("""### How to read it
The plot counts and the baseline should match the earlier notebooks; the classifier line should name notebook 02's winner: extra trees, 300 trees, depth limit 40, leaf size 1, feature share 1.0.

### What it means
Using the winner keeps one thing fixed: the classifier is the same every generation, so any change in accuracy comes from the **training plots**, not from the model.

### What's next and why
Before running ten generations, it is worth seeing what one generator makes, and how it differs from the real thing."""),

    md("""## Step 2. What does a generator make up?

### What we're looking for
The generator is a **Gaussian mixture**, one per cover type: it summarizes each cover type's plots as a handful of overlapping bell curves, then draws new plots from them. Here it learns from the real training plots and makes up the same number of plots. The question is how close the made-up plots are to real ones."""),
    code("""binary = binary_columns(split.X_train)
measured = measured_columns(split.X_train)
print(f"Measured features: {len(measured)} (elevation, slope, distances, ...)   Yes/no features: {len(binary)} (wilderness area, soil type)")

counts = split.y_train.value_counts().to_dict()
gen1 = Generator(seed=SEED).fit(split.X_train, split.y_train, binary)
fake_X, fake_y = gen1.sample(counts, seed=SEED + 1)

cols = ["Elevation", "Slope", "Horizontal_Distance_To_Hydrology", "Horizontal_Distance_To_Roadways"]
compare = pd.DataFrame({
    "real mean": split.X_train[cols].mean(), "made-up mean": fake_X[cols].mean(),
    "real spread": split.X_train[cols].std(), "made-up spread": fake_X[cols].std(),
}).round(0)
print()
print(compare.to_string())
print()
sample_rows = pd.concat([split.X_train[cols].head(3).assign(kind="real"),
                         fake_X[cols].head(3).assign(kind="made up")])
print(sample_rows.round(0).to_string(index=False))"""),
    code("""edges = ELEVATION_BINS + [ELEVATION_BINS[-1] + 100]
fig, ax = plt.subplots(figsize=(8, 3.6))
ax.hist(split.X_train["Elevation"], bins=edges, color=GRAY, alpha=0.55, label="Real plots")
ax.hist(fake_X["Elevation"], bins=edges, histtype="step", color=SPRUCE, linewidth=2.2, label="Made up by generation 1")
ax.set_xlabel("Elevation (meters)")
ax.set_ylabel("Plots")
ax.set_title("Elevation of real plots and of the generator's made-up plots", loc="left")
ax.legend(frameon=False)
save_web_chart(fig, "collapse_generator")
plt.show()"""),
    md("""### How to read it
The table compares the average and the spread (standard deviation) of four measured features in the real plots and in 15,000 made-up plots; below it are three real plots and three made-up ones. The chart overlays their elevations: gray bars are real, the green outline is made up. Saved as `collapse_generator.png`.

### What it means
* **On averages and spread, the made-up plots match the real ones closely.** Average elevation 2,960 m against 2,959 m, spread 279 m for both; the two elevation histograms nearly overlap.
* **But a made-up plot can be impossible.** One of the three shown has a horizontal distance to water of −128 m, and a distance cannot be negative. The generator copies the overall shape of the data, not every rule real plots obey.
* **That is the seed of the problem.** Summary numbers look right while details are wrong, and each generation only ever sees the previous copy.

### What's next and why
One copy is close to the original. The loop makes a copy of a copy of a copy, ten times over."""),

    md("""## Step 3. The collapse loop: ten generations of made-up data

### What we're looking for
Each generation's accuracy on the **real** held-out plots, and its diversity: how varied its training plots are compared with the real ones (1.00 = as varied as real data). Generation 0 trains on real plots; generations 1 to 10 never see a real plot. The log is saved to `results/collapse_log.csv`."""),
    code("""start = time.time()

def report(row):
    print(f"Generation {row['gen']:>2}: accuracy {row['accuracy']:.2%}   diversity {row['diversity']:.2f}   "
          f"elevation spread {row['elevation_std']:.0f} m   ({(time.time() - start) / 60:.1f} min)")

log = collapse_loop(split, make_classifier, generations=10, keep_real=0.0, on_generation=report)
log.drop(columns="elevation_hist").to_csv(PROJECT_ROOT / "results" / "collapse_log.csv", index=False)"""),
    md("""### How to read it
One line per generation. Accuracy is on the same 5,000 real held-out plots as every notebook. Diversity and the elevation spread describe the generation's own training plots.

### What it means
* **The first copy did most of the damage.** Accuracy fell from 87.26% (real plots) to 71.62% in generation 1, a loss of 15.6 points, and below the plain tree's 77.2%.
* **Then a slower slide.** About 68% to 69% through generations 2 to 6, then 64.36% by generation 10: another 7 points lost over nine more copies.
* **The data did not get narrower.** Diversity stayed at 0.99 to 1.00 and the elevation spread at 276 to 279 m every generation. Whatever is being lost, it is not the spread of each feature on its own (Step 6 looks closer).

### What's next and why
Is the damage unavoidable, or does it come from never seeing real data? Step 4 runs the same loop with half of every generation's plots real."""),

    md("""## Step 4. The same loop, keeping half real data

### What we're looking for
The same ten generations, except each generation trains on 7,500 made-up plots plus 7,500 real plots drawn from the original training set. If accuracy holds up here, the problem in Step 3 is the loss of real data, not the made-up data itself."""),
    code("""start = time.time()
log_real = collapse_loop(split, make_classifier, generations=10, keep_real=0.5, on_generation=report)
log_real.drop(columns="elevation_hist").to_csv(PROJECT_ROOT / "results" / "collapse_log_half_real.csv", index=False)"""),
    md("""### How to read it
The same columns as Step 3. Generation 0 is identical (real plots only), so it should match Step 3's first line exactly.

### What it means
* **Keeping half real data stopped the slide.** Accuracy dropped to 81.82% in generation 1 (half the plots are made up, and there are only 7,500 real ones), then held between 81.0% and 82.2% for all ten generations.
* **It still cost about 5 to 6 points** against training on all 15,000 real plots: made-up data diluted the real data even when it did no further harm.
* **Generation 0 matches Step 3 exactly (87.26%),** as it should: both runs start from the same real plots.

### What's next and why
Two columns of numbers are easier to compare as lines. Step 5 puts both runs on one chart."""),

    md("""## Step 5. Accuracy, generation by generation

### What we're looking for
How quickly accuracy falls when models learn only from made-up data, whether it settles or keeps falling, and how the half-real run compares. The 77.2% baseline (a plain tree on real data) is the reference."""),
    code("""fig, ax = plt.subplots(figsize=(8, 4))
ax.plot(log["gen"], log["accuracy"], marker="o", color=AMBER, linewidth=2.2, label="Made-up data only")
ax.plot(log_real["gen"], log_real["accuracy"], marker="o", color=SPRUCE, linewidth=2.2, label="Half real data kept")
ax.hlines(baseline["score"], 0, 10, color=GRAY, linestyle="--", linewidth=1.5)
ax.text(10, baseline["score"], f" baseline {baseline['score']:.1%}", color=GRAY, va="center", fontsize=10)
ax.set_xticks(range(11))
ax.set_xlim(-0.3, 11.6)
ax.yaxis.set_major_formatter(lambda v, _: f"{v:.0%}")
ax.set_xlabel("Generation (0 = trained on real plots)")
ax.set_ylabel("Accuracy on real held-out plots")
ax.set_title("Accuracy when each generation learns from the last one's made-up data", loc="left")
ax.legend(frameon=False, loc="lower left")
save_web_chart(fig, "collapse_accuracy")
plt.show()

table = pd.DataFrame({"made-up only": log.set_index("gen")["accuracy"],
                      "half real": log_real.set_index("gen")["accuracy"]})
table["difference (pts)"] = (table["half real"] - table["made-up only"]) * 100
print(table.loc[[0, 1, 2, 5, 10]].to_string(formatters={"made-up only": "{:.2%}".format,
                                                         "half real": "{:.2%}".format,
                                                         "difference (pts)": "{:+.1f}".format}))"""),
    md("""### How to read it
Amber: every generation after 0 learns only from made-up plots. Green: half of every generation's plots are real. The dashed gray line is the plain tree's 77.2%. The table reads both lines at generations 0, 1, 2, 5 and 10. Saved as `collapse_accuracy.png`.

### What it means
* **Made-up data alone fell below the plain tree at once and kept falling:** 64.36% by generation 10, 22.9 points below where it started. A simple decision tree trained on real data beats the best model trained on copies.
* **Half real data held a flat line** about 5 to 6 points below the start. The gap between the two lines grew from 10.2 points in generation 1 to 16.7 in generation 10.
* **The shape matters:** one big loss on the first copy, then a slow leak with every copy after it. Copies of copies don't recover what the first copy dropped.

### What's next and why
Accuracy says the classifier got worse. The next step looks at **why**: what happened to the training plots themselves."""),

    md("""## Step 6. What happens to the data

### What we're looking for
Model collapse is usually described as the data getting **narrower**: unusual values disappear first, then the spread shrinks. Here the elevation of each generation's training plots, at generations 0, 1, 5 and 10, plus the diversity score for all of them."""),
    code("""fig, ax = plt.subplots(figsize=(8, 3.8))
x = np.array(ELEVATION_BINS) + 50
shades = {0: (GRAY, 2.6, "Generation 0 (real)"), 1: ("#9cc3ae", 1.8, "Generation 1"),
          5: ("#5b9a78", 1.8, "Generation 5"), 10: (SPRUCE, 2.4, "Generation 10")}
for g, (color, width, name) in shades.items():
    counts = log.loc[log["gen"] == g, "elevation_hist"].iloc[0]["counts"]
    ax.plot(x, counts, color=color, linewidth=width, label=name, drawstyle="steps-mid")
ax.set_xlabel("Elevation (meters)")
ax.set_ylabel("Training plots")
ax.set_title("Elevation of each generation's training plots (made-up data only)", loc="left")
ax.legend(frameon=False)
save_web_chart(fig, "collapse_elevation")
plt.show()

shape = pd.DataFrame({
    "diversity (made-up only)": log.set_index("gen")["diversity"],
    "diversity (half real)": log_real.set_index("gen")["diversity"],
    "elevation spread, m": log.set_index("gen")["elevation_std"],
    "elevation average, m": log.set_index("gen")["elevation_mean"],
})
print(shape.to_string(float_format="{:.2f}".format))"""),
    md("""### How to read it
Each line is one generation's elevation histogram (how many training plots fall in each 100-meter band), from gray (real) to dark green (generation 10). The table gives every generation's diversity for both runs, and the made-up-only run's elevation spread and average. Saved as `collapse_elevation.png`.

### What it means
* **The classic sign of model collapse did not appear.** The four elevation histograms (generations 0, 1, 5 and 10) cover the same range with the same spread; the first copy smooths the real data's bumps a little (fewer plots around 3,300 m, more around 3,000 m), and later copies barely change that. Diversity never fell below 0.99: the made-up data stayed as varied as the real data, feature by feature.
* **So what was lost is how features go together.** Which soil types occur at which elevations for Aspen, or how far from water Douglas-fir grows, are relationships between features within a cover type. A generator that roughly copies each cover type's overall shape blurs those links, and each copy blurs them a little more.
* **An honest limit of this notebook's measure.** Diversity looks at one feature at a time, so it could not see this damage. Accuracy on real plots could. The lesson carries over: a loop can look healthy on simple checks while what matters drains away.

### What's next and why
Narrower data hurts some cover types more than others. Step 7 checks which ones fade."""),

    md("""## Step 7. Which cover types fade first?

### What we're looking for
The share of each cover type's real held-out plots the classifier still finds (recall), at generation 0 and generation 10, for both runs. Rare cover types have the fewest plots for a generator to learn from, so they are the ones expected to fade."""),
    code("""recall = pd.DataFrame({
    "plots": [int((split.y_test == c).sum()) for c in sorted(COVER_TYPES)],
    "gen 0": [log.iloc[0][f"recall_{c}"] for c in sorted(COVER_TYPES)],
    "gen 10, made-up only": [log.iloc[-1][f"recall_{c}"] for c in sorted(COVER_TYPES)],
    "gen 10, half real": [log_real.iloc[-1][f"recall_{c}"] for c in sorted(COVER_TYPES)],
}, index=[COVER_TYPES[c] for c in sorted(COVER_TYPES)])
recall["change (pts)"] = (recall["gen 10, made-up only"] - recall["gen 0"]) * 100
recall = recall.sort_values("plots", ascending=False)
print(recall.to_string(formatters={c: "{:.1%}".format for c in ["gen 0", "gen 10, made-up only", "gen 10, half real"]}
                       | {"change (pts)": "{:+.1f}".format}))"""),
    code("""rows = recall.index[::-1]
fig, ax = plt.subplots(figsize=(8, 4.4))
for i, name in enumerate(rows):
    a, b = recall.loc[name, "gen 0"], recall.loc[name, "gen 10, made-up only"]
    ax.plot([a, b], [i, i], color=GRAY, linewidth=2, alpha=0.6)
ax.scatter(recall.loc[rows, "gen 0"], range(len(rows)), s=60, color=GRAY, label="Generation 0 (real)", zorder=3)
ax.scatter(recall.loc[rows, "gen 10, made-up only"], range(len(rows)), s=70, color=AMBER,
           label="Generation 10 (made-up only)", zorder=3)
ax.scatter(recall.loc[rows, "gen 10, half real"], range(len(rows)), s=50, marker="D", color=SPRUCE,
           label="Generation 10 (half real)", zorder=3)
ax.set_yticks(range(len(rows)), [f"{n} ({recall.loc[n, 'plots']:,})" for n in rows])
ax.set_xlim(-0.03, 1.03)
ax.xaxis.set_major_formatter(lambda v, _: f"{v:.0%}")
ax.set_xlabel("Share of that cover type's real held-out plots found (recall)")
ax.set_title("Which cover types fade after ten generations", loc="left")
ax.legend(frameon=False, loc="upper left", bbox_to_anchor=(0, -0.16), ncol=3, fontsize=9)
save_web_chart(fig, "collapse_recall")
plt.show()"""),
    md("""### How to read it
Cover types are listed from most to fewest held-out plots (the count is in brackets). Gray is generation 0; amber is generation 10 with made-up data only; the green diamond is generation 10 with half real data. Saved as `collapse_recall.png`.

### What it means
* **The rarest cover types faded most.** Cottonwood/willow fell from 47.8% to 8.7% (11 of 23 plots found, then 2), Douglas-fir from 78.5% to 43.6%, Aspen from 51.2% to 25.6%.
* **The common types lost about 22 to 25 points** (Lodgepole pine 92.1% to 67.5%, Spruce/fir 83.3% to 60.9%); Ponderosa pine lost 15.6.
* **Krummholz barely changed** (80.8% to 76.8%), probably because it grows only at the highest elevations, a simple pattern that survives copying.
* **Half real data protected most types** (Lodgepole 86.5%, Ponderosa 87.7%, Cottonwood/willow 43.5%), but Douglas-fir (51.7%) and Aspen (34.1%) stayed well down: rare types suffer even when the made-up data is only half.

### What's next and why
The results go to the website, replacing the sample data on the Where loops break page."""),

    md("""## Step 8. Save the collapse results for the website

### What we're looking for
`results/web/collapse.json` with every generation's accuracy, diversity and elevation histogram, the half-real run's accuracy, and `"sample": false`."""),
    code("""payload = to_web(log, f"{MODEL_NAMES[winner.model]} ({winner.label()})", log_real)
path = save_web_result("collapse", payload)
print(f"Saved {path.relative_to(PROJECT_ROOT)}: {len(payload['generations'])} generations")
print(f"Accuracy, generation 0 -> 10: {payload['generations'][0]['real_test_accuracy']:.2%} -> "
      f"{payload['generations'][-1]['real_test_accuracy']:.2%} (made-up only), "
      f"{payload['generations'][-1]['with_real_accuracy']:.2%} (half real)")"""),
    md("""### How to read it
The saved file's path and the two headline numbers it carries.

### What it means
The Where loops break page now draws the real collapse, and the project no longer shows any sample data.

### What's next and why
Run the build (`.venv\\\\Scripts\\\\python scripts/build_site.py`); it should list `collapse.json` under "Real results used." That completes the four notebooks."""),

    md("""## Notebook 04 in short

| Question | Answer |
|---|---|
| Is one made-up copy as good as the real data? | No. It matches averages and spread, but includes impossible plots, and one copy cost 15.6 points (Steps 2 and 3) |
| What happens over ten copies? | A slow further slide: 87.26% to 64.36%, below the plain tree from the first copy on (Steps 3 and 5) |
| Does keeping real data help? | Yes. Half real data held accuracy at about 81% to 82% for all ten generations (Steps 4 and 5) |
| Did the data get narrower? | No. Each feature kept its spread; what was lost is how features go together (Step 6) |
| Who loses most? | The rarest cover types: Cottonwood/willow 47.8% to 8.7%, Aspen 51% to 26% (Step 7) |

**The honest answer to "where do loops break?"** A loop that learns only from earlier models' output breaks quickly and quietly. The first copy lost 15.6 points; every later copy lost a little more; and a simple check of the data's variety saw nothing wrong. The rare cases went first. Keeping real data in every generation was enough to stop the slide here, which is the practical lesson: a loop that improves models needs a steady supply of real data to stay honest."""),
]

nb = nbf.v4.new_notebook(cells=cells, metadata={
    "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
    "language_info": {"name": "python"},
})
out = Path(__file__).resolve().parent.parent / "notebooks" / "04_model_collapse.ipynb"
nbf.write(nb, out)
print(f"Wrote {out}")

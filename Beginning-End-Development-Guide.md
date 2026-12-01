# Model Loop Lab: Beginning-to-End Development Guide

This guide records everything needed to rebuild Model Loop Lab from nothing, and every addition, removal or change made along the way. Claude updates it at the end of every work item.

- **Part 1** lists the accounts, tools and outside services the project depends on.
- **Part 2** points to `Disaster-Recovery.md`, the complete, current rebuild and recovery runbook.
- **Part 3** explains how the pieces fit together.
- **Part 4** is the development log, newest entry first.

---

## Part 1. Accounts, tools and outside services

### Accounts

| Account | Used for | Notes |
|---|---|---|
| GitHub (`schirko`) | The `model-loop-lab` repository | Public repo |
| GitHub, Schirko repo | Publishing the site | The site is copied into `Schirko\scott\model-loop-lab` and deploys with schirko.com |
| VPS with Coolify | Hosting schirko.com | Coolify redeploys after the Schirko repo is pushed |

No database, Render or Neon account is needed. The site is static files only.

### Local tools

| Tool | Version used | Purpose |
|---|---|---|
| Windows PC | | Development machine |
| PyCharm | | Editor, terminal and Jupyter notebooks |
| Python | 3.14.7 (project `.venv`; packages pinned in `requirements.txt` and `requirements-lock.txt`) | Analysis, tests and the build script |
| Git | | Version control |
| Node.js | 22 LTS (packages pinned in `presentation/package.json`) | Presentation deck and portfolio screenshot |
| LibreOffice, Poppler | 24.2, 24.02 | Presentation PDF and slide images |

### Outside services the pages load

| Service | What | Why |
|---|---|---|
| cdnjs | `plotly.js/2.35.3/plotly-basic.min.js` | Draws the charts (line and bar charts only, so the smaller "basic" bundle) |
| Google Fonts | Newsreader (headings), Public Sans (text) | Page typefaces; the pages fall back to system fonts if blocked |

### Data

| Dataset | Where it comes from | Licence |
|---|---|---|
| Forest Covertype | scikit-learn `fetch_covtype()`, originally UCI Machine Learning Repository (Blackard and Dean, U.S. Forest Service and Colorado State University) | CC BY 4.0 |

---

## Part 2. Rebuild from scratch

The full rebuild, from a new PC to a republished site, is in **`Disaster-Recovery.md`** at the project root: what exists and where, every file in the project, tools and pinned versions, step-by-step recovery for each kind of loss, what the VPS must serve, and the numbers that prove a rebuild worked. It is kept current with every work item, and `tests/test_recovery_docs.py` fails if it falls behind (a new file not listed, or a package not pinned).

It replaced the earlier step list here on 2026-11-28 (E-036), which had fallen out of date (it listed only notebooks 01 and 02 and used `copy` instead of PowerShell's `Copy-Item`).

---

## Part 3. How the pieces fit together

**Ownership in the portfolio folder (standing rule).** This project owns only:
- `Schirko\scott\model-loop-lab\` (everything the build writes)
- `Schirko\scott\images\screenshots\model-loop-lab.png` (its card screenshot)

It never writes `scott\index.html` or `scott\styles.css`; the portfolio project owns those. Card changes are sent to Scott as text, and he passes them to the portfolio project. `scripts/build_site.py` writes only inside `SITE_DIR`, refuses any `SITE_DIR` not named `model-loop-lab`, and `tests/test_build_site.py::test_build_never_touches_portfolio_files` checks that the portfolio's files are left untouched.

**What the build does** (`scripts/build_site.py`), in order:
1. Copies `site/` into `SITE_DIR`.
2. Copies `results/web/*.json` over the sample data in `data/`, and `results/web/images/*.png` into `images/`.
3. Publishes every notebook that has been run (`notebooks/NN_*.ipynb` with saved outputs) as `notebooks/NN_*.html`, using nbconvert's "lab" layout, with the portfolio head links and back bar added. Notebooks not yet run are skipped.
4. Publishes `docs/FINDINGS.md` as `docs/FINDINGS.html` (the `markdown` package), with the back bar.
5. Checks every page for the back bar, favicon and noindex tag.

**The overview page** follows the Life Expectancy and Meat Price Explorer pages: a label line, title, lede and buttons; four stat cards; the hero chart; "The project in plain English"; "Key findings so far" as one card per finding with its notebook step; the notebook charts with captions; "Words used on this page"; "How it was done" as numbered steps; "The analysis, step by step" as one numbered card per notebook (linked once published); and "More". It shows real results only. A test checks that it quotes the same baseline as `results/web/baseline.json`, and another that it carries no sample numbers. The two experiment pages keep their tagged sample charts until notebooks 02 to 04 replace them.

**The presentation.** `presentation/build_deck.js` builds the deck as a native PowerPoint (editable text and charts, speaker notes on every slide) following `docs/PRESENTATION_PLAN.md`. `presentation/make_formats.py` turns that one file into everything published in `site/presentation/`: the `.pptx`, a PDF, every slide as a PNG (zipped), a single-file web page with slide controls and speaker notes that works offline, `cover.png`, and `deck.json` (slide count and file sizes). The overview's "The story, as a presentation" section links them, and a test checks its slide count and sizes against `deck.json`. Rebuilding needs Node (packages pinned in `presentation/package.json`), LibreOffice and Poppler; `presentation/theme.js` writes the deck's colors into the PowerPoint theme, so nothing outside the project is needed (Disaster-Recovery.md, Section 8). Claude rebuilds it as each notebook's slides are added; the published files are committed with the site.

**The evolution loop (`src/evolve.py`).** A model's settings are five "genes": model type (decision tree, random forest, extra trees), number of trees, maximum depth, minimum leaf size and feature share, 5,670 combinations in all (`SEARCH_SPACE`). Generation 1 is ten random settings. Each generation every model is scored with `evaluate()`, the best three survive unchanged, and seven children are made by `mutate()`, which moves one setting one step to a neighboring value (or switches the model type). Scores are cached by settings, so survivors are never retrained and the best score can never fall; 20 generations train at most 143 models. `generation_summary()` gives best, median and worst per generation, `best_settings()` returns the top model's settings (also from a saved CSV), `models_tried()` lists each distinct model once, and `to_web()` writes the site's `evolution.json`. One seed (42) makes the whole run repeatable.

**The search race (`src/race.py`).** Three searchers over the same `SEARCH_SPACE`: random guessing (`run_random`), the evolution loop (`run_evolution`, which calls `evolve()` with its `settings_scorer` hook), and Optuna's default TPE sampler (`run_optuna`). A `Tracker` gives each run its budget (default 50 distinct models); asking again for settings already tried is free. Every model uses `random_state=SEED`, so one score cache is shared by all runs and each model is trained once in the whole race. `race()` runs every method with every seed (42, 1, 2, 3, 4) and returns one row per model tried; `best_curves()`, `summarize()` and `to_web()` turn that into the notebook's tables and `search_compare.json`. With the same seed, random guessing and the loop share their first ten models by design.

**The collapse loop (`src/collapse.py`).** `Generator` fits one Gaussian mixture per cover type (up to 10 components, full covariance, on standardized features) and samples made-up plots, rounding the yes/no columns back to 0 or 1. `collapse_loop()` trains notebook 02's winner on generation 0 (real plots), then each generation fits a generator on the previous generation's training plots and trains on 15,000 made-up plots; `keep_real=0.5` replaces half with real plots drawn fresh each generation. It logs accuracy on the real held-out plots, diversity (spread of the ten measured features relative to the real data), elevation statistics and histogram, and recall per cover type. `to_web()` writes `collapse.json`, including `with_real_accuracy`.

**Charts.** Notebooks save charts with `save_web_chart(fig, name)` from `src/web_results.py` (150 dpi PNG, white background, site colors `SPRUCE`, `GRAY`, `AMBER`). The overview, the findings and the presentation all use these same files.

**Pages.** Plain HTML in `site/`. Every page carries, as the portfolio requires: the noindex meta tag, `/scott/backbar.css`, the four favicon links, and the `sx-backbar` block as the first thing in `<body>` with the crumb "Model Loop Lab". All links use absolute `/scott/` paths.

**Charts.** Each chart page loads Plotly, then `assets/charts.js`, then its own short script. The script calls `MLL.load("<name>")` to fetch `/scott/model-loop-lab/data/<name>.json` and `MLL.draw()` to render. Colors come from CSS variables, so light and dark mode both work.

**Sample data and the switch to real data.** Notebooks save results with `save_web_result(name, payload)` from `src/web_results.py`, which only accepts names the site reads (`baseline`, `evolution`, `search_compare`, `collapse`) and always marks the file `"sample": false` with today's date. Every data file has a `"sample"` field. While it is `true`, the page shows a "Sample data" notice next to the chart. Notebooks write real results to `results/web/<name>.json` with `"sample": false`. The build script copies those over the sample files, and the notice disappears. Nothing in the pages needs to change.

**Data file formats.**

| File | Read by | Main fields |
|---|---|---|
| `baseline.json` | overview, The loop works | `label`, `score`, `train_score`, `held_out_plots`, `training_plots`, `tree_depth`, `tree_leaves`, `seed`, `recorded` |
| `evolution.json` | overview, The loop works | `baseline {label, score}`, `generations [{gen, best, median, worst, top [{model, params, score}]}]` |
| `search_compare.json` | The loop works | `trials` (budget), `seeds`, `evolution`, `optuna`, `random` (median best-so-far accuracy after each model tried), `<method>_runs [{seed, best, tried}]` |
| `collapse.json` | overview, Where loops break | `classifier`, `generations [{gen, real_test_accuracy, with_real_accuracy, diversity, elevation_hist {bins, counts}}]` |

`tests/test_site_pages.py` checks these shapes, so a notebook that writes a bad file fails the tests.

**Shared scoring (`src/evaluate.py`).** Every experiment loads and scores data through this one file, so all numbers on the site are comparable:

| Function | What it does |
|---|---|
| `load_covertype()` | Downloads Covertype once into `data/` (about 11 MB), then returns a 20,000-plot sample, stratified so every cover type keeps its share |
| `make_split(X, y)` | 75% training plots, 25% held-out test plots, stratified, seed 42 |
| `evaluate(model, split)` | Trains a fresh copy of the model and returns accuracy on the held-out plots |
| `fit_predict(model, split)` | Same training, but returns the trained copy and its held-out predictions |
| `cover_type_report(y_true, y_pred)` | One row per cover type: plots, correct, recall, precision |
| `COVER_TYPES` | Names for cover types 1 to 7 (Spruce/fir, Lodgepole pine, ...) |

One seed (42) drives every random step, so rerunning a notebook gives the same numbers.

**Notebooks.** The project has four notebooks, one per milestone: `01_data_and_baseline`, `02_evolution_loop`, `03_search_race`, `04_model_collapse`. Many enhancements go into each one. Each notebook has: setup cell, then for every step a "What we're looking for" note, the code, its output, and "How to read it", "What it means", "What's next and why". To run one in PyCharm: open the `.ipynb`, pick the project's `.venv` as the kernel (top right), click **Run All**. To run a notebook from the terminal instead, saving every output into the file and stopping with a clear message at the first error: `.venv\Scripts\python -m nbconvert --to notebook --execute --inplace notebooks/<name>.ipynb`. The setup cell adds the project root to the import path, so `from src.evaluate import ...` works from inside `notebooks/`.

**Tests.** `python -m pytest` runs everything in `tests/`. `pytest.ini` puts the project root and `scripts/` on the import path. Current coverage: the build script, the portfolio rules on every page, the shape of every data file, and `src/evaluate.py` (sampling keeps class shares, splits don't overlap, scoring is repeatable and never changes the model passed in). The evaluate tests use a small made-up dataset, so they never download Covertype.

---

## Part 4. Development log

Newest first. Every addition, removal or change goes here.

### 2026-11-28: E-011 to E-014 finished, E-021 card set to Live

**Real results, notebook 03 (15.7 minutes on Scott's PC, 738 models logged):** final best per run, seeds 1, 2, 3, 4, 42: random guessing 86.52, 84.78, 85.28, 86.32, 87.20%; evolution loop 86.94, 87.20, 87.22, 87.10, 87.26% (seed 42 stopped at 38 models, reproducing notebook 02); Optuna 87.04, 87.20, 86.56, 86.44, 87.22%. Middle-run best after 10/20/30/50 models: random 84.28/86.32/86.32/86.32, loop 84.28/85.86/86.40/87.20, Optuna 84.52/84.88/86.08/87.04. Only the loop's seed-42 run reached 87.26% (model 22).
**Real results, notebook 04 (about 2 minutes):** made-up data only 87.26% (gen 0), 71.62 (1), 68.98 (2), 68.04 (5), 64.36 (10); half real 81.82 (1) then 81.0 to 82.2 through gen 10. Diversity 0.99 to 1.00 throughout. Recall gen 0 → 10 (made-up only): Cottonwood/willow 47.8 → 8.7%, Douglas-fir 78.5 → 43.6, Aspen 51.2 → 25.6, Lodgepole 92.1 → 67.5, Spruce/fir 83.3 → 60.9, Ponderosa 92.9 → 77.3, Krummholz 80.8 → 76.8.
**Changed:** `scripts/make_nb_03.py` and `scripts/make_nb_04.py`: every "What it means" and both summaries written from the runs. The run notebooks on the PC keep their outputs: only their text cells were replaced (code cells checked identical), so no rerun was needed. `site/loop/index.html`: race notes. `site/collapse/index.html`: accuracy notes; the "What is being lost?" section rewritten, because the expected narrowing did not happen (what was lost is how features go together); elevation text no longer says its range narrows. `site/index.html`: stat cards 77.2% / 87.3% / 64.4% / 81.0%, "The race" and "Where the loop breaks" paragraphs, five new key findings, four new figures, notebook 03 and 04 cards linked, three new "How it was done" steps, headings no longer say "so far". `site/notebooks/index.html`: 03 and 04 finished and linked. `docs/FINDINGS.md`: findings 12–17, new words (seed, Optuna, made-up data, Gaussian mixture, model collapse, diversity), status all four finished. `tests/test_site_pages.py`: the overview must quote the saved race and collapse results.
**Portfolio:** new card screenshot (the finished overview). New card text and Live status given to Scott for the portfolio project; recorded in `Disaster-Recovery.md`, Section 10.

### 2026-11-28: E-036 disaster recovery

**Why:** Scott asked whether the project could be completely re-created from scratch. It could not reliably: Part 2's step list had fallen behind (notebooks 03 and 04, `src/race.py`, `src/collapse.py` and the screenshot script were missing), package versions were not pinned, and the presentation build loaded a theme helper from Claude's own workspace, outside the project.
**Added:** `Disaster-Recovery.md` (what exists and where, every project file, rebuilding a PC, republishing the site, re-creating results, what the VPS must serve, rebuilding the presentation and screenshot, the portfolio card text, and the numbers to check). `requirements-lock.txt` (all 74 packages in the working `.venv`, read from the PC) and `requirements-presentation.txt` (`python-pptx==1.0.2`). `presentation/theme.js`, the project's own step that writes the deck's colors into the PowerPoint theme; a rebuilt deck's theme is byte-for-byte the same as before. `presentation/package.json` and `package-lock.json` (pptxgenjs 4.0.1, jszip 3.10.1, playwright 1.63.0, the two fonts, plotly basic 2.35.3). `tests/test_recovery_docs.py` (6 tests: every code, notebook, test, page and deck file is listed; root files listed; Python packages pinned; the lock covers the direct packages; Node packages pinned; the deck loads nothing from outside the project).
**Changed:** `requirements.txt` pinned with `==` to the PC's versions, and `scipy` listed directly. `presentation/build_deck.js` uses `./theme.js` instead of the `PPTX_SKILL` path. `scripts/portfolio_screenshot.js` loads its packages from `presentation/node_modules`. `.gitignore` ignores `presentation/node_modules/`. Part 1 of this guide lists tool versions; Part 2 now points to `Disaster-Recovery.md`. `README.md` lists the new document.
**Standing rule:** every work item updates `Disaster-Recovery.md` in the same change when it adds, removes or changes a file, package, tool or published page.

### 2026-11-27: E-011 and E-013 code, notebooks 03 and 04 written

**Added:** `src/race.py` and `tests/test_race.py` (8 tests: a repeat costs nothing, the budget stops a run, the shared cache trains each model once, every method and seed runs, random and Optuna spend the whole budget, best-so-far never falls, curves fill to the budget, summary and site format). `src/collapse.py` and `tests/test_collapse.py` (8 tests: yes/no and measured columns, the generator's made-up plots have the right shape and 0/1 columns, different seeds give different plots, diversity is 1.0 on real data, the elevation histogram counts every plot, one log row per generation, generation 0 matches with or without real data, the site format). Suite now 76.
**Changed:** `src/evolve.py`: `evolve()` takes an optional `settings_scorer(settings)`, used by the race to count every model against a budget (notebook 02's results are unchanged).
**Added:** `scripts/make_nb_03.py` and `notebooks/03_search_race.ipynb` Steps 1–7 (setup, rules and a budget check, the race with progress lines and `results/race_log.csv`, final scores and `race_finals.png`, best-so-far curves and `race_curves.png`, models needed to match notebook 02, `search_compare.json`). `scripts/make_nb_04.py` and `notebooks/04_model_collapse.ipynb` Steps 1–8 (setup with notebook 02's winner as the classifier, what one generator makes with `collapse_generator.png`, the collapse loop and `results/collapse_log.csv`, the half-real run and `results/collapse_log_half_real.csv`, `collapse_accuracy.png`, `collapse_elevation.png`, `collapse_recall.png`, `collapse.json`).
**Design changes from the original plan:** the race budget is 50 models with five seeds each, not one run of 200 (notebook 02 showed one seed is luck, and 15 runs of 50 take about 20 minutes where 3 runs of 200 would take over an hour). The collapse loop adds a half-real-data comparison run, and uses notebook 02's winner as the classifier.
**Changed site:** The loop works: the race chart caption is written from the data (runs and budget), random guessing is drawn wider underneath the loop's line (they share their first ten models), and the generations chart drops its "Best"/"Median" end labels, which overlapped on the real run (the legend names the lines). Where loops break: the accuracy chart adds a dotted "Half real data kept" line when the data has it; the step text now says generation 0 trains on real plots and each generation makes 15,000 plots.
**Checked:** both notebooks run top to bottom on stand-in data (smaller budget and fewer trees), and the two pages render with the stand-in results.
**Left:** the real runs on the PC, then the notes (E-012, E-014).

### 2026-11-25: E-025 done (notebook 02 finished) and E-035 portfolio screenshot

**Real results (Steps 8–10):** 38 models trained, 37 distinct (two decision trees differed only in tree count). Extra trees: 19 models, median 87.0%; best random forest 84.9%; best decision tree 77.2%. 26 models beat the baseline, all forests. Winner vs plain tree: 637 vs 1,141 wrong; recall Ponderosa 78→93%, Lodgepole 80→92%, Spruce/fir 77→83%, Krummholz 77→81%, Douglas-fir 52→79%, Aspen 44→51%, Cottonwood/willow 65→48% (23 plots). Lodgepole called Spruce/fir 16→7%. Training 100% for both; gap 22.8 → 12.7 points.
**Changed:** `scripts/make_nb_02.py`: "What it means" for Steps 8–10 and a "Notebook 02 in short" table; the cover-type chart puts each label right of both dots and colors a drop amber (the Cottonwood/willow label had overlapped its line). `site/index.html`: stat cards now 77.2% / 87.3% / 0.06 pts / 51%; "Inside the winner" paragraph; findings for Steps 8–10; three new figures; notebook 02 card links to the published notebook. `site/notebooks/index.html`: 02 marked Finished and linked. `docs/FINDINGS.md`: findings 9–11 and table rows 7–11.
**Added:** `scripts/portfolio_screenshot.js` (E-035). The portfolio card's screenshot showed a scrollbar strip on its right edge. It was retaken: build the site into a folder `<root>/scott/model-loop-lab`, then `node scripts/portfolio_screenshot.js <root>` (needs `npm install playwright @fontsource-variable/newsreader @fontsource/public-sans`); it serves the folder, swaps Google Fonts for local copies, hides the scrollbar, and shoots the overview at 1440 × 810 in light mode. The result is resized to 800 × 450 and saved as `Schirko\scott\images\screenshots\model-loop-lab.png`, the one portfolio file this project owns. Claude ran it in its workspace; it does not run as part of the build.

### 2026-11-24: E-025 look inside the winner (code)

**Added:** `best_settings()` and `models_tried()` in `src/evolve.py`; `train_and_test_scores()` in `src/evaluate.py`; 4 tests (suite now 60). Notebook 02 Steps 8–10: every model tried by model type (`winning_settings.png`), plain tree vs winner recall by cover type with the Spruce/fir–Lodgepole mix-up rates (`winner_vs_baseline.png`), training vs held-out accuracy for both (`train_vs_heldout.png`), and a closing "Notebook 02 in short". Step 7's "What's next" now leads into Step 8.
**Left:** the real run on the PC, then the notes.

### 2026-11-24: E-010 done: notebook 02 full run and notes

**Real result:** 20 generations in 1.3 minutes on Scott's PC; 38 models trained (of a possible 143). Best by generation: 87.20%, 87.22%, then 87.26% from generation 3 to 20. Median: 74.3%, 81.2%, 86.7%, then about 87.0% from generation 4. New models per generation: 10, 7, 7, 3, 5, 3, 0, 1, 0, 1, 1, then 0 from generation 12. Winner: extra trees, 300 trees, depth limit 40, leaf size 1, feature share 1.0, 87.26% (+10.1 points).
**Files made by the run (on the PC):** `results/evolution_log.csv`, `results/web/evolution.json`, `results/web/images/evolution_generations.png`.
**Changed:** `scripts/make_nb_02.py` and notebook 02: Step 5 and Step 6 "What it means" written from the run; Step 5's time estimate (was "15 to 30 minutes") now states the real 1.3 minutes and explains why repeats are not retrained; Step 5's "usually 7 new models" corrected; the chart's band now has a legend entry ("Range, worst to best").
**Changed:** `site/loop/index.html` "What it means" under the generations chart written from the run. `site/index.html`: "The loop so far" paragraph, two notebook 02 key findings, the `evolution_generations.png` figure, notebook 02 card status. `docs/FINDINGS.md`: notebook 02 findings 7 and 8.
**Finding to carry forward:** the loop converged by generation 4 and then mostly regenerated settings it had already scored. Notebook 03 (the search race) is where this is tested against random guessing and Optuna on an equal budget.

### 2026-11-20: E-010 notebook 02 full run (code)

**Real result so far:** generation 1 (ten random models): only 3 beat the 77.2% baseline; the best, extra trees with 300 trees, no depth limit and leaf size 1, scored 87.2% (+10.0 points); every model limited to depth 6 scored below the baseline. Written into notebook 02, Step 4.
**Added:** notebook 02 Steps 5–7: the full run with one progress line per generation (best, median, new models, seconds), every model saved to `results/evolution_log.csv`, a generations table and the `evolution_generations.png` chart (best and median per generation, best-to-worst band, baseline line), and `results/web/evolution.json` via `to_web()` and `save_web_result()`.
**Changed:** `site/loop/index.html` shows the feature-share setting in the "Inside a generation" table and step text.
**Fixed before release:** a line break inside one print statement became a real newline in the generated notebook and broke the cell; caught by the test run and replaced with a separate `print()`.

### 2026-11-20: E-009 evolution loop; notebook 02 Steps 1–4

**Added:** `src/evolve.py` (see Part 3), `tests/test_evolve.py` (12 tests: settings stay in range, a mutation changes one setting by one step, each model type builds correctly, one log row per model per generation, the best score never falls, survivors aren't retrained, same seed gives the same run, a real run on a small dataset, the site format), `scripts/make_nb_02.py` and `notebooks/02_evolution_loop.ipynb` Steps 1–4 (setup and baseline, the five settings, how a child is made, generation 1 scored and charted as `generation_1.png`).
**Changed:** notebook 01's recall chart marks amber only for cover types more than 5 points below the overall score (Krummholz 76.8% and Spruce/fir 76.6% sit within half a point of 77.2%, and the deck already showed them green). The overview caption and deck source line match. Notebook 01's elevation note now says Krummholz overlaps *mainly* with Spruce/fir (its range touches Lodgepole pine's upper edge). The presentation plan now says at most 143 models are trained, not about 200.

**Decisions**
- Five settings, including feature share: the four in the plan plus `max_features`, which makes the trees in a forest differ and is one of the settings that matters most for random forests.
- Survivors are never retrained (scores cached by settings): saves time, and guarantees the best score never falls, so any rise in the chart is the loop's doing.
- Generation 1 is shown on its own, as a dot chart: bars on an axis that doesn't start at zero would exaggerate the gaps.

### 2026-11-20: Presentation part 1 published

**Why:** the other portfolio projects let visitors view and download their presentation; this one now does too, from part 1 on, instead of waiting for the end.
**Added:** `presentation/build_deck.js` (13 slides: title, the two loops, word list, the four notebooks, notebook 01 opener, Steps 1 to 10 across seven slides, what's next; every slide with speaker notes), `presentation/make_formats.py`, `presentation/assets/confusion.png` (from notebook 01's real run), `site/presentation/` (pptx, pdf, slides zip, web page, cover, deck.json), the overview's "The story, as a presentation" section and its styles, and a test that the overview matches the deck (suite now 44). `presentation/out/` is git-ignored.
**Design:** Cambria headings and Calibri text (both ship with Office, so the PowerPoint looks the same on any PC), the site's spruce green with amber for "memorized" and weak spots, dark slides for the title and section openers.

### 2026-11-20: Overview rebuilt; notebooks and findings published as web pages

**Why:** the first overview was a placeholder built before any results: short, didn't walk through the notebooks, and showed sample numbers (86.7%, 46.0%) next to the real 77.2%. Rebuilt on the Life Expectancy Predictor and Meat Price Explorer pages.
**Changed:** `site/index.html` rewritten (see Part 3, "The overview page"); `site/assets/site.css` gained the matching styles (stat cards, panels, finding cards, numbered steps and notebook cards, docs pages); `site/notebooks/index.html` links notebook 01.
**Added:** `scripts/build_site.py` now copies chart images, publishes run notebooks (`publish_notebooks()`) and `docs/FINDINGS.md` (`publish_docs()`); `docs/FINDINGS.md`; notebook 01 now draws and saves five charts (`cover_types`, `baseline_scores`, `cover_type_recall`, `elevation_by_type`, `confusion`), including a new elevation-by-cover-type chart in Step 9; `save_web_chart()` in `src/web_results.py`; `markdown` in `requirements.txt`; 7 tests (suite now 41).
**Next run:** notebook 01 must be rerun to save its charts, then the build publishes everything.

### 2026-11-20: Presentation plan

**Added:** `docs/PRESENTATION_PLAN.md`, the slide-by-slide plan for the Milestone 8 deck: 30 slides plus a 4-slide appendix, walking through every notebook and its steps. Each slide has a section label (notebook and step), a one-sentence headline, a visual, up to three callouts, a source line and full speaker notes. Modeled on the Meat Price Explorer deck (`meat-prices/docs/PRESENTATION_PLAN.md`, `scott/meat-prices/presentation/`) and the Life Expectancy Predictor's plain-English findings and word list. Notebook 01's slides use its real numbers; later slides are marked with placeholders to fill from their notebooks.
**Added:** E-030, every notebook saves the charts the deck needs as PNG files.

### 2026-11-19: Projects folder moved to `B:\Development\Python`

**Changed:** the projects folder moved from `B:\_Dev\Python` to `B:\Development\Python`. Updated every path: `.env.example` and `.env` (`SITE_DIR=B:\Development\Python\Schirko\scott\model-loop-lab`), this guide, Site-Milestones.md, and the example path in `tests/test_build_site.py`. The code itself uses no fixed paths, so nothing else needed changing.
**Added:** Milestone 8, a presentation in HTML, PowerPoint and PNG, built after all other milestones (E-026 to E-029).

**PyCharm:** the moved project's `.venv` may still point at the old folder. If `.venv\Scripts\python` fails, rebuild it: delete `.venv`, create a new one in PyCharm, then reinstall with `.venv\Scripts\python -m pip install -r requirements.txt`.

### 2026-11-16: M1 complete (E-024)

**Result:** notebook 01 run on the real data. Baseline 77.2% (default decision tree; 100% on training plots, 33 levels, 2,341 leaves). Guessing the most common type: 48.8%. Weakest cover types: Aspen 44%, Douglas-fir 52%, Cottonwood/willow 65%. Biggest confusions: Spruce/fir and Lodgepole pine with each other, Aspen called Lodgepole pine, Douglas-fir and Cottonwood/willow called Ponderosa pine.
**Changed:** notebook 01's "What it means" notes rewritten from these real numbers.
**Fixed:** B-006, commands now call `.venv\Scripts\python` (plain `python` ran the Life Expectancy environment). B-007, file updates undone by PyCharm were rewritten. Notebooks are now run with `nbconvert` from the terminal, which saves every output into the file.

### 2026-11-16: Run notebooks from the terminal

**Added:** `nbconvert` to `requirements.txt`, so a notebook can be run top to bottom from the terminal with its outputs saved. Added after two PyCharm runs of notebook 01 stopped after Step 4 without recording an error.

### 2026-11-16: Portfolio ownership rule

**Rule:** this project never writes `scott/index.html` or `scott/styles.css`. It owns only `scott/model-loop-lab/` and `scott/images/screenshots/model-loop-lab.png`. Card changes go to Scott as text.
**Checked:** `scripts/build_site.py` had no step writing `index.html` or `styles.css` (it writes only inside `SITE_DIR`), so nothing was removed.
**Added:** test `test_build_never_touches_portfolio_files` (suite now 34).

### 2026-11-16: First real run of notebook 01; B-005 fixed

**Result:** first run on the real Covertype data: baseline 77.18% on held-out plots, 100% on training plots (33 levels, 2,341 leaves); guessing the most common type scores 48.8%.
**Fixed:** B-005, Step 8 used pandas `.style`, which needs the `jinja2` package. The table now formats recall and precision as text, so no extra package is needed.

### 2026-11-16: E-023 baseline saved for the site

**Added:** `src/web_results.py` (`save_web_result()`), `tests/test_web_results.py` (4 tests), `site/data/baseline.json` (sample stand-in), notebook 01 Step 10, a baseline shape test in `tests/test_site_pages.py` (suite now 33).
**Changed:** `site/assets/charts.js` gained `MLL.baseline()`, which loads `baseline.json` and, when it holds real data, replaces the copy inside `evolution.json`. The overview's figures now show one sample tag naming only the figures still on sample data.

**Decisions**
- The baseline gets its own file instead of living inside `evolution.json`: it is produced by notebook 01, long before notebook 02 writes the evolution results, so the site can show it as soon as it exists.
- `save_web_result()` refuses unknown names and forces `"sample": false`, so a typo can't create a file the site ignores and a notebook can never publish sample data by mistake.

### 2026-11-16: E-007 baseline steps in notebook 01

**Added:** notebook 01 Steps 7 to 9: the baseline (default decision tree) scored on held-out and training plots, a per-cover-type table, and a confusion chart (matplotlib). `src/evaluate.py` gained `fit_predict()` and `cover_type_report()`; `tests/test_evaluate.py` gained 2 tests (suite now 28).

**Decisions**
- Show the training score next to the held-out score: the gap shows overfitting, which is what the evolution loop can fix.
- Report recall and precision per cover type: overall accuracy is dominated by the two common types, and the rare types are where the loop has the most room to improve.
- `cover_type_report()` lives in `src/` because notebooks 02 and 03 will compare evolved models against the baseline the same way.

### 2026-11-16: Notebook 01 started (E-022); work reorganized around four notebooks

**Added:** `notebooks/01_data_and_baseline.ipynb`, steps 1 to 6 (setup, full dataset, stratified sample, split, guessing versus a decision tree, repeatability). `scripts/make_nb_01.py` regenerates it.
**Changed:** the project is organized around four notebooks (01 data and baseline, 02 evolution loop, 03 search race, 04 model collapse). Enhancements are the tasks that build each notebook and the site, grouped by notebook in Enhancements-and-Bugs.md. The site's Notebooks page lists the four notebooks.
**Tested:** every cell run top to bottom here on stand-in data (this workspace can't download Covertype); real outputs appear when it is run in PyCharm.

### 2026-11-15: E-008 shared scoring (`src/evaluate.py`)

**Added:** `src/__init__.py`, `src/evaluate.py`, `tests/test_evaluate.py` (10 tests; suite now 26).
**Changed:** `pytest.ini` now puts the project root on the path (`pythonpath = . scripts`) so tests import `src.evaluate`.
**Removed:** `src/.gitkeep` (the folder now has real files).

**Decisions**
- Stratified 20,000-plot sample: Cottonwood/willow is under 0.5% of plots, and a plain random sample could leave it with almost none.
- `evaluate()` trains a clone of the model: scoring the same settings twice gives the same answer, and nothing carries over between runs. The evolution loop depends on this.
- Accuracy as the score: easy to explain on the site ("correct on 86 of every 100 plots"). Per-class results can be added later if the rare cover types turn out to matter.

### 2026-11-15: First publish (sample data)

- Built into `Schirko\scott\model-loop-lab` and pushed with the Schirko repo; Coolify redeployed. Live at https://schirko.com/scott/model-loop-lab/.
- The portfolio session added the card (Data Science Projects, status "In progress") and the screenshot `scott/images/screenshots/model-loop-lab.png`. Neither file belongs to this project; changes to them go through the portfolio session.

### 2026-11-15: M0 project setup and front end

**Added**
- Site pages: `site/index.html`, `site/loop/index.html`, `site/collapse/index.html`, `site/notebooks/index.html`
- `site/assets/site.css`: spruce-green palette for Colorado forest data, Newsreader and Public Sans, light and dark mode, phone layout
- `site/assets/charts.js`: data loading, sample-data notices, theme-aware Plotly layouts, exact-size drawing
- Sample data: `site/data/evolution.json`, `search_compare.json`, `collapse.json` (made up, flagged `"sample": true`)
- `scripts/build_site.py` and tests in `tests/test_build_site.py` and `tests/test_site_pages.py` (16 tests)
- `.gitignore`, `.env.example`, `pytest.ini`, `requirements.txt`, empty `notebooks/`, `src/`, `results/web/`, `data/` folders
- The three project documents

**Decisions**
- Static HTML site under schirko.com/scott instead of a Streamlit app: no extra server, matches Meat Price Explorer, follows the portfolio's "Adding a project" guide.
- Plotly basic bundle 2.35.3 from cdnjs: the full bundle is several times larger and only line and bar charts are needed.
- Charts read JSON files instead of having numbers written into the pages, so notebooks can update the site without anyone editing HTML.

**Committed:** first push to `schirko/model-loop-lab` on the `master` branch. PyCharm's `.idea` folder was untracked (`git rm -r --cached .idea`) and is ignored from then on.

**Fixed during the render check:** B-001 to B-004 (see Enhancements-and-Bugs.md).

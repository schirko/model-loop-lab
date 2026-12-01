# Model Loop Lab: Enhancements and Bugs

The working list for this project, maintained by Claude.

**How the work is organized.** The four notebooks are the heart of the project. Each one takes many enhancements to finish. An enhancement is any single task, large or small: importing data, writing a function, adding a chart, changing a color. Some enhancements belong to a notebook. Others belong to the site or the project as a whole.

**Picking the next item:** the highest-priority open bug first, then the highest-priority open enhancement, favoring the notebook currently in progress.

**Priority:** P1 needed now · P2 needed to finish its notebook or milestone · P3 nice to have
**Status:** Open · In progress · Done · Won't do
**Testing rule:** any Python written for an enhancement gets pytest tests in `tests/`, and `python -m pytest` must pass before it is marked Done.
**Recovery rule:** any item that adds, removes or changes a file, package, tool or published page updates `Disaster-Recovery.md` in the same change; `tests/test_recovery_docs.py` enforces the file list and pinned packages.

## Notebooks

| # | Notebook | What it answers | Milestone | Status |
|---|---|---|---|---|
| 01 | `01_data_and_baseline.ipynb` | What does the data look like, and how good is a plain model? | M1 | Done: baseline 77.2% |
| 02 | `02_evolution_loop.ipynb` | Can a program find better models on its own? | M2 | Done: best 87.3%; forests won; rare types lag |
| 03 | `03_search_race.ipynb` | Does the loop beat Optuna and random guessing? | M3 | Done: loop most reliable (middle run 87.20%); nothing beat 87.26% |
| 04 | `04_model_collapse.ipynb` | What happens when models learn only from other models? | M4 | Done: 87.26% → 64.36% on made-up data; 81.04% with half real |

Every notebook follows the same layout for each step: what we're looking for, the code, its result, then how to read it, what it means, and what's next and why.

## Bugs

### Open

None.

### Closed

| ID | Bug | Found | Fixed | How it was fixed |
|---|---|---|---|---|
| B-008 | E-010's files on the PC (notebook 02, its generator, the loop page and two docs) were back at their E-009 versions a minute after being written, so the run used the old notebook (Steps 1–4 only) and that was committed | 2026-11-20 | 2026-11-20 | Files rewritten and their sizes checked on the PC. Same pattern as B-007: something restored the older copies (an editor saving open files, or a git restore). Claude now checks the PC's sizes after every write |
| B-006 | Commands typed as `python` ran the Life Expectancy project's environment, not this one: packages went to the wrong place and `jupyter` could not find a kernel | 2026-11-16 | 2026-11-16 | Every command now calls `.venv\Scripts\python` directly; the guide says so |
| B-007 | Some of Claude's file updates were undone on the PC (PyCharm saved its older open copies over them) | 2026-11-16 | 2026-11-16 | Files rewritten and sizes checked; when PyCharm reports a file changed on disk, choose Load File System Changes |
| B-005 | Notebook 01 Step 8 stopped with "The '.style' accessor requires jinja2" | 2026-11-16 | 2026-11-16 | Formatted the recall and precision columns as text instead of using pandas `.style`, so no extra package is needed |
| B-001 | Chart x-axis titles drew over the bottom edge of the chart box | 2026-11-15 | 2026-11-15 | Removed padding from `.mll-chart` so Plotly's own margins fit the box |
| B-002 | Charts ran off the right edge on phone screens | 2026-11-15 | 2026-11-15 | `MLL.draw()` passes the box's exact width and height to Plotly |
| B-003 | End-of-line labels were cut off on phones | 2026-11-15 | 2026-11-15 | Labels are hidden below 520 px wide; the legend names the lines instead |
| B-004 | Two end labels overlapped on the search-race chart | 2026-11-15 | 2026-11-15 | Removed those labels; the legend carries the three names |

## Enhancements: open

### Notebook 01: Data and baseline

All done.

### Notebook 02: Evolution loop

All required items done. One optional idea:

| ID | Enhancement | Priority | Status |
|---|---|---|---|
| E-034 | Optional loop variant: when a generation trains no new models, change two settings instead of one (or add fresh random models) so the loop keeps exploring; compare with the plain loop in notebook 03 | P3 | Open |

### Notebook 03: Search race

All done.


### Notebook 04: Model collapse

All done.


### Site and project

| ID | Enhancement | Milestone | Priority | Status |
|---|---|---|---|---|
| E-018 | Live "run more generations" demo on the VPS | M7 | P3 | Open |
| E-026 | Presentation: add each notebook's slides (plan slides 13 to 30) to `presentation/build_deck.js` when it is finished, then rerun `make_formats.py` | M2–M4 | P2 | Open |
| E-030 | Every notebook saves its charts as PNG files for the site and the deck (done for notebook 01; repeat for 02 to 04) | M2–M4 | P2 | Open |
| E-019 | Host the Plotly script and fonts locally instead of from cdnjs and Google Fonts | — | P3 | Open |

## Enhancements: done

| ID | Enhancement | Belongs to | Done |
|---|---|---|---|
| E-001 | Site pages: overview, The loop works, Where loops break, Notebooks | Site | 2026-11-15 |
| E-002 | Portfolio rules on every page: back bar, favicons, noindex, absolute `/scott/` paths | Site | 2026-11-15 |
| E-003 | Plotly charts drawn from `site/data/*.json`, with a "Sample data" notice that turns off when real results arrive | Site | 2026-11-15 |
| E-004 | `scripts/build_site.py` publishes to `SITE_DIR` and overlays `results/web/*.json`, with pytest tests | Site | 2026-11-15 |
| E-005 | Light and dark mode, and phone-width layout | Site | 2026-11-15 |
| E-006 | First commit and push of the project repo (`master` branch, `.idea` untracked) | Project | 2026-11-15 |
| E-016 | Portfolio screenshot `model-loop-lab.png` (made by the portfolio session) | Site | 2026-11-15 |
| E-017 | Portfolio card added, status "In progress" (made by the portfolio session) | Site | 2026-11-15 |
| E-021 | Portfolio card text and status changed to Live (text in Disaster-Recovery.md, Section 10, passed to the portfolio project by Scott); card screenshot retaken with the finished overview | Site | 2026-11-28 |
| E-014 | Notebook 04 notes from the real run (Steps 2–7 and summary); Where loops break notes rewritten: the data did not narrow, what was lost is how features go together; overview, Notebooks page, FINDINGS 15–17 | Notebook 04 | 2026-11-28 |
| E-013 | `src/collapse.py` (Gaussian mixture generator, made-up-only and half-real runs), 8 tests; notebook 04 Steps 1–8 with four charts and `collapse.json` | Notebook 04 | 2026-11-28 |
| E-012 | Notebook 03 notes from the real run (Steps 3–6 and summary); race notes on The loop works; overview, Notebooks page, FINDINGS 12–14; a test that the overview quotes the saved race and collapse results | Notebook 03 | 2026-11-28 |
| E-011 | `src/race.py` (50-model budget, five seeds, shared score cache), 8 tests; notebook 03 Steps 1–7 with two charts and `search_compare.json` | Notebook 03 | 2026-11-28 |
| E-036 | Disaster recovery: `Disaster-Recovery.md`, pinned packages (`requirements.txt`, `requirements-lock.txt`, `requirements-presentation.txt`, `presentation/package.json`), the deck's theme step moved into the project (`presentation/theme.js`), 6 recovery tests | Project | 2026-11-28 |
| E-035 | Portfolio card screenshot retaken from the current overview: 800 × 450, real fonts, no scrollbar strip on the right (`scripts/portfolio_screenshot.js`) | Site | 2026-11-25 |
| E-025 | Notebook 02 Steps 8–10 and "Notebook 02 in short": every model by type (`winning_settings.png`), winner vs plain tree by cover type (`winner_vs_baseline.png`), training vs held-out gap (`train_vs_heldout.png`); `best_settings()`, `models_tried()`, `train_and_test_scores()` with 4 tests; overview, Notebooks page and FINDINGS updated (findings 9–11) | Notebook 02 | 2026-11-25 |
| E-010 | Notebook 02 Steps 5–7: full 20-generation run (1.3 minutes, 38 models), `results/evolution_log.csv`, generations table and chart, `results/web/evolution.json`; notes written from the real run (best 87.26%, +10.1 points, flat from generation 3); loop page, overview and FINDINGS updated | Notebook 02 | 2026-11-24 |
| E-009 | `src/evolve.py`: five settings (model type, trees, depth, leaf size, feature share; 5,670 combinations), mutation by one small step, population 10, keep 3, survivors never retrained, `to_web()` for the site; 12 pytest tests. Notebook 02 Steps 1–4: setup, the settings, how a child is made, generation 1 scored with a dot chart | Notebook 02 | 2026-11-20 |
| E-027 | Presentation part 1 (13 slides: opening and every step of notebook 01) built as native PowerPoint with speaker notes (`presentation/build_deck.js`) | Presentation | 2026-11-20 |
| E-028 | PDF, slide PNGs (zipped), one-file offline web page with speaker notes, and cover, all made from the one PowerPoint (`presentation/make_formats.py`), published in `site/presentation/` | Presentation | 2026-11-20 |
| E-029 | "The story, as a presentation" section on the overview: cover thumbnail with slide count, View button, four downloads with sizes; a test checks they match the deck | Site | 2026-11-20 |
| E-031 | Overview page rebuilt on the Life Expectancy / meat-prices pattern: label line, four stat cards, hero chart, plain English, key-findings cards, five charts with captions, word list, numbered "How it was done", numbered notebook cards, More; no sample numbers on the overview | Site | 2026-11-20 |
| E-015 | Build publishes every run notebook as a web page in `notebooks/`, with the back bar (`publish_notebooks()`), and skips notebooks not yet run | Site | 2026-11-20 |
| E-032 | `docs/FINDINGS.md` (Life Expectancy pattern: start here, word list, short version, one section per finding) published as `docs/FINDINGS.html` | Site | 2026-11-20 |
| E-033 | Notebook 01 draws and saves five charts (cover types, baseline scores, recall by cover type, elevation by cover type, confusion); `save_web_chart()` with 2 tests; build copies them to the site | Notebook 01 | 2026-11-20 |
| E-020 | Sample-data version published to schirko.com/scott/model-loop-lab | Site | 2026-11-15 |
| E-008 | `src/evaluate.py`: shared loading, 20,000-plot stratified sample, train/test split, accuracy scoring; 10 pytest tests | Notebook 01 | 2026-11-15 |
| E-024 | Notebook 01 run on the real data; "What it means" notes written from the actual numbers (baseline 77.2%, weakest Aspen 44%) | Notebook 01 | 2026-11-16 |
| E-023 | Notebook 01 Step 10 saves `results/web/baseline.json`; overview and The loop works read it; sample tag on the overview names only figures still on sample data; `src/web_results.py` with 4 tests | Notebook 01 | 2026-11-16 |
| E-007 | Notebook 01 Steps 7 to 9: baseline score with training-score comparison, per-cover-type table, confusion chart; `fit_predict()` and `cover_type_report()` added to `src/evaluate.py` with 2 tests | Notebook 01 | 2026-11-16 |
| E-022 | Notebook 01 started: setup, full dataset, sample, split, guessing versus a tree, repeatability check | Notebook 01 | 2026-11-16 |

## Change history

| Date | Change |
|---|---|
| 2026-11-28 | E-011 to E-014 done: notebooks 03 and 04 finished and published, notes written from the real runs, no sample data left on the site. E-021: card text for Live given to Scott; new card screenshot. |
| 2026-11-28 | E-036 done: `Disaster-Recovery.md` and the recovery rule. Notebooks 03 and 04 have been run on the PC; their notes (E-012, E-014) are next. |
| 2026-11-27 | E-011 and E-013 written: notebooks 03 and 04, `src/race.py`, `src/collapse.py`, 16 tests (suite 76). The race uses a 50-model budget with five seeds instead of one 200-model run. |
| 2026-11-25 | E-025 done: notebook 02 finished. Winner 637 mistakes vs 1,141; Douglas-fir +26 points; Aspen 51%; Cottonwood/willow down; training gap 22.8 → 12.7 points. E-035: portfolio screenshot retaken. **To reach Live:** E-026 (02 slides), E-011/E-012 (notebook 03), E-013/E-014 (notebook 04), then E-021. |
| 2026-11-24 | E-010 done: notebook 02's full run. Best 87.26% (+10.1 points over the baseline), reached in generation 3 and never beaten; only 38 models trained because the loop kept repeating settings. |
| 2026-11-20 | B-008 found and fixed: E-010's files had reverted on the PC; rewritten and verified. |
| 2026-11-20 | E-010 code written; generation 1's real result (3 of 10 random models beat 77.2%, best 87.2%) written into Step 4. The site's loop table gains a feature-share column. |
| 2026-11-20 | E-009 done: evolution loop code and notebook 02 Steps 1–4. Recall chart now marks amber only for cover types more than 5 points below the overall score, matching the deck. Tests now 56. |
| 2026-11-20 | Presentation part 1 published in all formats and linked from the overview (E-027 to E-029). The deck now grows with each notebook (E-026). Tests now 44. |
| 2026-11-20 | Overview rebuilt (E-031), notebooks and findings published as web pages (E-015, E-032), notebook 01 charts (E-033). E-015 moved forward from M5. Tests now 41. |
| 2026-11-20 | Full presentation plan written (`docs/PRESENTATION_PLAN.md`); added E-030. |
| 2026-11-19 | Added E-026 to E-029 for the M8 presentation. |
| 2026-11-16 | Notebook 01 done (E-024): M1 complete. B-006 and B-007 found and fixed. |
| 2026-11-16 | First real run of notebook 01: baseline 77.18%. B-005 found and fixed. |
| 2026-11-16 | E-023 done. Test suite now 33 tests. |
| 2026-11-16 | E-007 done. Test suite now 28 tests. |
| 2026-11-16 | Reorganized around four notebooks. Enhancements are now the tasks that build each notebook and the site, grouped by notebook. Notebook 01 renamed `01_data_and_baseline.ipynb`; the baseline (E-007) goes into it instead of a separate notebook. Added E-022 to E-025. |
| 2026-11-15 | E-008 done. Test suite now 26 tests. |
| 2026-11-15 | Site published with sample data; portfolio card and screenshot added by the portfolio session (E-016, E-017, E-020). Added E-021. |
| 2026-11-15 | E-006 done (first push). Publishing to the Schirko repo split out as E-020. |
| 2026-11-15 | Created with the M0 front end. B-001 to B-004 found and fixed during the first render check. |

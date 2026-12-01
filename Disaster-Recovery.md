# Model Loop Lab: Disaster Recovery

How to get every part of Model Loop Lab back after a loss: the code, the results, the website, the presentation and the portfolio card. It is written so someone who has never seen the project can follow it.

**Kept current by Claude.** Every work item that adds, removes or changes a file, a package, a tool or a published page updates this document in the same change. `tests/test_recovery_docs.py` fails if a project file is not listed in Section 3, or if a package in `requirements.txt` is not pinned, so the document cannot quietly fall behind.

**Last reviewed:** 2026-11-28 (E-012, E-014, E-021): all four notebooks finished, no sample data left on the site.

**Outside this document, by Scott's decision:** the OVHcloud VPS, Coolify, Neon and GitHub accounts themselves. This document assumes they exist and work; it covers what Model Loop Lab puts into them and needs from them.

---

## 1. What exists, and where

| Part | Lives in | Backed up by | Can it be regenerated? |
|---|---|---|---|
| Source code, notebooks, docs, site source, presentation source | `B:\Development\Python\model-loop-lab` and GitHub `schirko/model-loop-lab` (branch `master`) | Git (GitHub) and Scott's local backups | Yes: it is the source |
| Results (`results/*.csv`, `results/web/*.json`, `results/web/images/*.png`) | Same repo, committed | Git and local backups | Yes, by rerunning notebooks 01 to 04 (Section 6) |
| Run notebooks (with outputs) | `notebooks/*.ipynb`, committed | Git and local backups | Yes, by rerunning them |
| Published presentation (`site/presentation/*`) | Same repo, committed | Git and local backups | Yes, Section 8 |
| `.venv` (Python environment) | Project folder, **not** committed | Not needed | Yes, Section 4 |
| `.env` (one line: `SITE_DIR`) | Project folder, **not** committed | Not needed | Yes, copy `.env.example` |
| `data/` (Covertype download, about 11 MB) | Project folder, **not** committed | Not needed | Yes, downloads itself on first run |
| `presentation/node_modules/`, `presentation/out/` | Project folder, **not** committed | Not needed | Yes, `npm install` and `node presentation/build_deck.js` |
| Published website | `B:\Development\Python\Schirko\scott\model-loop-lab\` in the Schirko (portfolio) repo, served at https://schirko.com/scott/model-loop-lab/ | Schirko repo (Git) | Yes, Section 5 |
| Portfolio card screenshot | `B:\Development\Python\Schirko\scott\images\screenshots\model-loop-lab.png` | Schirko repo | Yes, Section 9 |
| Portfolio card text | `scott/index.html` in the Schirko repo (**owned by the portfolio project, never edited from here**) | Schirko repo | Section 10 records the text |

There are no secrets, passwords, API keys, databases or paid services in this project.

---

## 2. Which recovery do I need?

| What was lost | Do |
|---|---|
| The PC, or the project folder | Section 4, then Section 5 if the site also needs republishing |
| Only `.venv` (or it stopped working, for example after the folder moved) | Section 4, steps 2 and 3 |
| The published site, or the Schirko folder for this project | Section 5 |
| The VPS or the whole schirko.com site | Restore the portfolio as the portfolio project describes, then Section 5. Section 7 lists what this project needs from that server |
| Results, or wanting to prove them from scratch | Section 6 |
| The presentation files | Section 8 |
| The portfolio card or its screenshot | Sections 9 and 10 |

---

## 3. Every file in the project

`tests/test_recovery_docs.py` checks that every file in `src/`, `scripts/`, `tests/`, `notebooks/`, `presentation/` (its own files) and `site/` (pages, styles, scripts) is named here.

### Root
| File | Purpose |
|---|---|
| `README.md` | Short introduction and links to the project documents |
| `Disaster-Recovery.md` | This document |
| `Beginning-End-Development-Guide.md` | How the pieces fit, and the full development log |
| `Site-Milestones.md` | Milestones and their status |
| `Enhancements-and-Bugs.md` | Work list: enhancements and bugs |
| `requirements.txt` | Python packages, pinned |
| `requirements-lock.txt` | Every package in the working `.venv`, pinned, for an exact rebuild |
| `requirements-presentation.txt` | Extra package for the presentation formats (`python-pptx`) |
| `pytest.ini` | Test settings: `testpaths = tests`, `pythonpath = . scripts` |
| `.env.example` | Template for `.env` (`SITE_DIR`) |
| `.gitignore` | Keeps `.venv`, `.env`, `data/`, `.idea/`, `presentation/out/`, `presentation/node_modules/` out of Git |

### `src/` (shared Python code)
| File | Purpose |
|---|---|
| `src/__init__.py` | Makes `src` importable |
| `src/evaluate.py` | Loads Covertype, 20,000-plot stratified sample, 15,000/5,000 split, scoring, per-cover-type report |
| `src/web_results.py` | `save_web_result()` and `save_web_chart()`: how notebooks hand results and charts to the site |
| `src/evolve.py` | The evolution loop (notebook 02) |
| `src/race.py` | The search race (notebook 03) |
| `src/collapse.py` | The model-collapse loop (notebook 04) |

### `scripts/`
| File | Purpose |
|---|---|
| `scripts/build_site.py` | Publishes `site/` plus results, notebooks and findings into `SITE_DIR` |
| `scripts/make_nb_01.py` | Regenerates notebook 01 (cells, text and notes) from code |
| `scripts/make_nb_02.py` | Regenerates notebook 02 |
| `scripts/make_nb_03.py` | Regenerates notebook 03 |
| `scripts/make_nb_04.py` | Regenerates notebook 04 |
| `scripts/portfolio_screenshot.js` | Takes the portfolio card screenshot (Section 9) |

### `notebooks/`
| File | Purpose |
|---|---|
| `notebooks/01_data_and_baseline.ipynb` | Data, sample, split, baseline decision tree (M1) |
| `notebooks/02_evolution_loop.ipynb` | The evolution loop (M2) |
| `notebooks/03_search_race.ipynb` | Loop vs Optuna vs random guessing (M3) |
| `notebooks/04_model_collapse.ipynb` | Model collapse (M4) |

### `tests/`
| File | Purpose |
|---|---|
| `tests/test_build_site.py` | Build script: target folder rules, never touching portfolio files, notebook and findings publishing |
| `tests/test_site_pages.py` | Portfolio rules on every page, data file shapes, overview numbers, presentation sizes |
| `tests/test_evaluate.py` | Data loading, sampling, splitting and scoring |
| `tests/test_web_results.py` | Saving results and charts for the site |
| `tests/test_evolve.py` | The evolution loop |
| `tests/test_race.py` | The search race |
| `tests/test_collapse.py` | The collapse loop |
| `tests/test_recovery_docs.py` | Keeps this document complete |

### `site/` (website source)
| File | Purpose |
|---|---|
| `site/index.html` | Overview page |
| `site/loop/index.html` | The loop works |
| `site/collapse/index.html` | Where loops break |
| `site/notebooks/index.html` | Notebook list |
| `site/assets/site.css` | Page styles (never styles the portfolio's `.sx-` classes) |
| `site/assets/charts.js` | Shared chart helpers (`MLL.*`) |
| `site/data/*.json` | Sample chart data, replaced at build time by `results/web/*.json` |
| `site/presentation/*` | Published deck: `.pptx`, `.pdf`, `.html`, slides `.zip`, `cover.png`, `deck.json` |

### `presentation/` (deck source)
| File | Purpose |
|---|---|
| `presentation/build_deck.js` | Builds the PowerPoint deck with speaker notes |
| `presentation/theme.js` | Writes the deck's colors into the PowerPoint theme |
| `presentation/make_formats.py` | Makes the PDF, slide PNGs, zip, web page, cover and `deck.json` from the PowerPoint |
| `presentation/package.json`, `presentation/package-lock.json` | Node packages, pinned (deck and screenshot) |
| `presentation/assets/` | Images the deck uses |

### `docs/`
| File | Purpose |
|---|---|
| `docs/FINDINGS.md` | Every finding; published as `docs/FINDINGS.html` |
| `docs/PRESENTATION_PLAN.md` | Slide-by-slide plan for the deck |

### `results/` (committed outputs of the notebooks)
`results/evolution_log.csv`, `results/race_log.csv`, `results/collapse_log.csv`, `results/collapse_log_half_real.csv`, `results/web/{baseline,evolution,search_compare,collapse}.json`, `results/web/images/*.png`.

---

## 4. Rebuild the project on a new or restored PC

### Tools to install

| Tool | Version in use | Needed for | Where to get it |
|---|---|---|---|
| Python | 3.14.7 (64-bit, Windows) | Everything | python.org. Installed at `C:\Users\sschi\AppData\Local\Programs\Python\Python314` |
| Git | any recent | Cloning and committing | git-scm.com |
| PyCharm | any recent | Editing and running notebooks | jetbrains.com |
| Node.js | 22 LTS | Presentation and screenshot only | nodejs.org |
| LibreOffice | 24.2 or later | Presentation PDF only | libreoffice.org; add `C:\Program Files\LibreOffice\program` to PATH |
| Poppler (`pdftoppm`) | 24.02 or later | Presentation PNGs only | "Poppler for Windows" release; add its `Library\bin` to PATH |

Only Python, Git and PyCharm are needed to run the notebooks, tests and site build.

### Steps

1. **Get the code.** In PowerShell:
   ```powershell
   cd B:\Development\Python
   git clone https://github.com/schirko/model-loop-lab.git
   cd model-loop-lab
   ```
   Or restore the folder from a local backup.

2. **Create the Python environment** (use the full path to Python 3.14 if several Pythons are installed):
   ```powershell
   cd B:\Development\Python\model-loop-lab
   py -3.14 -m venv .venv
   .venv\Scripts\python -m pip install -r requirements-lock.txt
   ```
   `requirements-lock.txt` gives the exact versions the published results were made with. `requirements.txt` (the direct packages, pinned) also works.
   Always call `.venv\Scripts\python` by its path: on this PC a plain `python` can run another project's environment (bug B-006). If the project folder is ever moved, delete `.venv` and repeat this step; a moved venv keeps its old path inside.

3. **Create `.env`:**
   ```powershell
   cd B:\Development\Python\model-loop-lab; .venv\Scripts\Activate.ps1
   Copy-Item .env.example .env -Force
   ```
   It holds `SITE_DIR=B:\Development\Python\Schirko\scott\model-loop-lab`. Change it if the Schirko folder lives elsewhere; the build refuses any folder not named `model-loop-lab`.

4. **Check everything:**
   ```powershell
   cd B:\Development\Python\model-loop-lab; .venv\Scripts\Activate.ps1
   .venv\Scripts\python -m pytest -q
   ```
   All tests should pass. (A test is skipped, not failed, when a result file it checks has not been made yet.)

5. **In PyCharm:** open the folder as a project, set the interpreter to `.venv\Scripts\python.exe`, and choose the same `.venv` as the kernel when opening a notebook.

The results are committed, so the site can be published straight away (Section 5) without rerunning anything.

---

## 5. Republish the website

The website is static files: HTML, CSS, JavaScript, JSON data and PNG images. There is no server code, database, environment variable or port of its own.

1. Restore or clone the Schirko repo to `B:\Development\Python\Schirko` (the portfolio project's own recovery covers this).
2. Build into it and check the result:
   ```powershell
   cd B:\Development\Python\model-loop-lab; .venv\Scripts\Activate.ps1
   .venv\Scripts\python scripts\build_site.py
   ```
   The build copies `site/`, overlays `results/web/*.json` and images, publishes the run notebooks and `docs/FINDINGS.md` as web pages, and checks every page for the portfolio's back bar, favicons and noindex tag. It should list `baseline.json`, `collapse.json`, `evolution.json` and `search_compare.json` under "Real results used".
3. Preview locally (optional): serve the Schirko folder so `/scott/...` paths resolve, then open http://localhost:8000/scott/model-loop-lab/.
   ```powershell
   cd B:\Development\Python\Schirko
   B:\Development\Python\model-loop-lab\.venv\Scripts\python -m http.server 8000
   ```
4. Commit and push the Schirko repo. Only this project's two paths, never `scott/index.html` or `styles.css`:
   ```powershell
   cd B:\Development\Python\Schirko
   git add scott/model-loop-lab scott/images/screenshots/model-loop-lab.png; git commit -m "Republish Model Loop Lab"; git push
   ```
   The portfolio's deployment (Coolify on the VPS) picks up the push.
5. Check https://schirko.com/scott/model-loop-lab/ (Section 11).

---

## 6. Re-create the results from scratch (optional)

Only needed to prove the results or if `results/` is lost. Run the notebooks **in order**: each reads files the one before saved.

```powershell
cd B:\Development\Python\model-loop-lab; .venv\Scripts\Activate.ps1
.venv\Scripts\python -m nbconvert --to notebook --execute --inplace notebooks\01_data_and_baseline.ipynb; .venv\Scripts\python -m nbconvert --to notebook --execute --inplace notebooks\02_evolution_loop.ipynb
```
```powershell
cd B:\Development\Python\model-loop-lab; .venv\Scripts\Activate.ps1
.venv\Scripts\python -m nbconvert --to notebook --execute --inplace notebooks\03_search_race.ipynb; .venv\Scripts\python -m nbconvert --to notebook --execute --inplace notebooks\04_model_collapse.ipynb
```

| Notebook | Reads | Writes | Time on Scott's PC |
|---|---|---|---|
| 01 | Covertype (downloads about 11 MB into `data/` the first time) | `results/web/baseline.json`, 5 charts | a few minutes |
| 02 | `baseline.json` | `results/evolution_log.csv`, `evolution.json`, 5 charts | about 2 minutes |
| 03 | `baseline.json`, `evolution.json` | `results/race_log.csv`, `search_compare.json`, 2 charts | about 16 minutes |
| 04 | `baseline.json`, `evolution_log.csv` | `results/collapse_log*.csv`, `collapse.json`, 4 charts | about 2 minutes |

Every random step uses seed 42 (and seeds 1 to 4 in the race), so the same package versions give the same numbers. Compare with Section 11. A different scikit-learn version can shift numbers slightly; that is why the packages are pinned.

**If the data download fails.** scikit-learn downloads Covertype from its own mirror. The original is in the UCI Machine Learning Repository ("Covertype", id 31, CC BY 4.0). `load_covertype()` expects scikit-learn's cached copy in `data/`; if the mirror is gone, download from UCI and load it with pandas into the same 54 feature columns and `cover_type` target (581,012 rows).

**Notebook text.** Each notebook can be regenerated, with all its notes, from `scripts/make_nb_0N.py` (`.venv\Scripts\python scripts\make_nb_02.py`); this replaces its outputs, so run it again afterwards.

---

## 7. What the VPS must provide for this project

The VPS, Coolify and the portfolio site's deployment belong to the portfolio project. For this project to work there, the deployed schirko.com must:

- serve the Schirko repo's `scott/` folder as static files at `https://schirko.com/scott/`, including `scott/model-loop-lab/` and all its subfolders, with `index.html` served for folder URLs (`/scott/model-loop-lab/loop/`);
- serve `.json`, `.png`, `.css`, `.js`, `.html`, `.pdf`, `.pptx` and `.zip` with their normal content types (the presentation downloads use the last four);
- serve the portfolio's shared files these pages link to: `/scott/backbar.css` and the favicons in `/scott/`;
- allow the pages to load Plotly from `cdnjs.cloudflare.com` and fonts from Google Fonts (no Content-Security-Policy blocking them).

Nothing else: no environment variables, database, background jobs, server code or extra ports. The optional live demo (M7, E-018) would add a small server process; it is not built, and this section will describe its setup if it ever is.

---

## 8. Rebuild the presentation

Only needed if `site/presentation/` is lost or slides change. Needs Node, LibreOffice and Poppler (Section 4).

```powershell
cd B:\Development\Python\model-loop-lab\presentation
npm ci
node build_deck.js
```
```powershell
cd B:\Development\Python\model-loop-lab; .venv\Scripts\Activate.ps1
.venv\Scripts\python -m pip install -r requirements-presentation.txt; .venv\Scripts\python presentation\make_formats.py
```

`npm ci` installs the exact Node packages in `presentation/package-lock.json` (pptxgenjs 4.0.1 and jszip 3.10.1 for the deck). `build_deck.js` writes `presentation/out/model-loop-lab-story.pptx`; `theme.js` writes the deck's colors into it. `make_formats.py` turns that one file into every published format in `site/presentation/` and records slide count and sizes in `deck.json`, which a test checks against the overview page. Fonts are Cambria and Calibri, which come with Windows and Office.

---

## 9. Re-create the portfolio card screenshot

```powershell
cd B:\Development\Python\model-loop-lab\presentation
npm ci; npx playwright install chromium
```
Build the site into a folder that ends in `scott\model-loop-lab` (the normal build does this), then:
```powershell
cd B:\Development\Python\model-loop-lab; .venv\Scripts\Activate.ps1
node scripts\portfolio_screenshot.js B:\Development\Python\Schirko; .venv\Scripts\python -c "from PIL import Image; Image.open('overview_full.png').convert('RGB').resize((800, 450), Image.LANCZOS).save(r'B:\Development\Python\Schirko\scott\images\screenshots\model-loop-lab.png', optimize=True)"; Remove-Item overview_full.png
```
The script serves the built site locally, uses local copies of the two fonts, hides the scrollbar, and photographs the overview at 1440 × 810 in light mode. The card image is 800 × 450 PNG.

---

## 10. The portfolio card (owned by the portfolio project)

The card lives in `scott/index.html`, which this project never edits. To re-create it, give the portfolio project this text:

| Field | Value |
|---|---|
| Title | Model Loop Lab |
| Status | Live |
| Link | https://schirko.com/scott/model-loop-lab/ ("Open the project") |
| Code | https://github.com/schirko/model-loop-lab ("View code on GitHub") |
| Screenshot | `images/screenshots/model-loop-lab.png` |
| Text | Can AI build better AI? A program builds models on Colorado forest data, keeps the best and improves them, lifting accuracy from 77% to 87%, and proves the most reliable way to search in a fair race against Optuna and random guessing. A second loop trains each generation only on data the last one made up: accuracy slides to 64%, the rarest trees vanish first, and keeping real data stops it. |
| Tags | Python, scikit-learn, Optuna, Evolutionary search, Experiment design |

---

## 11. Check that the recovery worked

**Tests:** `.venv\Scripts\python -m pytest -q` passes.

**Pages:** each of these opens, shows the dark "Portfolio" back bar, and has no "Sample data" tag:
`/scott/model-loop-lab/`, `/loop/`, `/collapse/`, `/notebooks/`, the four `notebooks/0N_*.html` pages, `docs/FINDINGS.html`, and `presentation/model-loop-lab-story.html`.

**Numbers** (if the notebooks were rerun, they should match exactly):

| Where | Number |
|---|---|
| Notebook 01 | Baseline decision tree 77.18% on held-out plots; 100% on training plots; 33 levels, 2,341 leaves; 1,141 wrong |
| Notebook 02 | Best 87.26% (extra trees, 300 trees, depth limit 40, leaf size 1, feature share 1.0) from generation 3; 38 models trained |
| Notebook 03 | Final best per seed (1, 2, 3, 4, 42): random guessing 86.52, 84.78, 85.28, 86.32, 87.20%; evolution loop 86.94, 87.20, 87.22, 87.10, 87.26% (seed 42 stopped at 38 models); Optuna 87.04, 87.20, 86.56, 86.44, 87.22% |
| Notebook 04 | Accuracy generation 0 → 10: 87.26% → 64.36% (made-up data only), 81.04% (half real data kept) |

---

## Change history

| Date | Change |
|---|---|
| 2026-11-28 | Card text and status updated to Live (E-021); notebooks 03 and 04 finished. |
| 2026-11-28 | Created (E-036). Packages pinned (`requirements.txt`, `requirements-lock.txt`, `requirements-presentation.txt`, `presentation/package.json`); the deck's theme step moved into the project (`presentation/theme.js`) so the presentation no longer depends on files outside it; recovery check test added. |

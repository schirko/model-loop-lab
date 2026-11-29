# Model Loop Lab

Can AI build better AI? This project runs a model-search loop on Colorado forest data (Forest Covertype), measures how much each generation improves, races it against Optuna and random guessing, and then shows a loop that breaks: models trained only on earlier models' synthetic data.

The findings are published as a static site at https://schirko.com/scott/model-loop-lab/.

## Run it

```powershell
py -3.14 -m venv .venv
.venv\Scripts\python -m pip install -r requirements-lock.txt
Copy-Item .env.example .env
.venv\Scripts\python -m pytest
.venv\Scripts\python scripts\build_site.py
```

## Project documents

- `Site-Milestones.md`: the plan and where each milestone stands
- `Enhancements-and-Bugs.md`: the working list of what to do next
- `Disaster-Recovery.md`: how to re-create every part of the project from scratch, from a new PC to the published site
- `Beginning-End-Development-Guide.md`: how the pieces fit together, plus the full change log

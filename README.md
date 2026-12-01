# Premier League tactical match analysis

**Question:** How did chance creation and passing patterns differ in Arsenal's 2–1 win over Leicester City on 14 February 2016, and how does the dismissal change the interpretation?

Arsenal produced 25 shots and 2.75 expected goals (xG), compared with Leicester's 7 shots and 1.10 xG. Before Danny Simpson's second-yellow dismissal, Leicester led 1.06–0.64 on xG. Afterwards, Arsenal generated 2.10 xG to Leicester's 0.04. Those phases show why the full-match totals alone are insufficient to describe tactical performance.

![Shot map](reports/shot_map.png)

## Explore the work

- Download and open `reports/dashboard.html` in a browser for team and match-phase filters. GitHub displays HTML as source; download the file first.
- Read [the analysis](reports/ANALYSIS.md) for findings and limitations.
- Work through [the learning notebook](notebooks/01_tactical_analysis.ipynb).
- Use [the Power BI build guide](powerbi/BUILD_GUIDE.md) for the next implementation step. It includes M and DAX. A `.pbix` has not been built or verified; the working interactive dashboard is HTML.

## Reproduce

Python 3.10+ and an internet connection are required for the initial download. From this repository's root:

```bash
python -m venv .venv
# macOS/Linux
source .venv/bin/activate
# Windows PowerShell: .venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python src/build.py
python src/present.py
python -m unittest discover -s tests -v
```

`build.py` downloads one match and its match-list metadata at a pinned source commit, normalises the events, and writes charts and CSVs. `present.py` regenerates the self-contained HTML dashboard and analytical summary CSVs. Re-running uses the local cache; file hashes are written to `data/source_manifest.json`. The notebook can be viewed on GitHub; to run interactively, install Jupyter separately and choose the same environment.

## Methods

- xG is supplied by StatsBomb, summed by team; no xG model is fitted here.
- Shot maps preserve the provider's 120 × 80 coordinates. Both teams attack left to right; this is not a shared stadium orientation.
- Passing links are completed passes between starters before the first substitution. Nodes are mean pass-origin positions, not tracking positions; a player without an outgoing pass has no node. Links below three passes are hidden in the visual. The database-style edge CSV remains directed; drawn lines do not show direction.
- Pressure counts describe recorded pressure events. Opposition passes in the opponent's own 60% divided by pressures in the attacking 60% is a custom pressure proxy, **not standard PPDA**. It is affected by possession, game state and the dismissal.
- The xG timeline uses elapsed time including stoppage; half lengths come from the last recorded event in each period.
- All-match shot-goal counts are checked against this match's final score. Own goals would require separate treatment in another match.

## Repository guide

`src/statsbomb.py` contains data access and normalisation helpers; `src/build.py` produces the match outputs. `tests/` checks published totals, event identity and timeline ordering. `reports/` contains the finished analysis, charts and dashboard. `powerbi/` contains the report build pack. Generated local CSVs are under `data/processed/` and are excluded from git.

## Data source and terms

Data supplied by [StatsBomb Open Data](https://github.com/statsbomb/open-data), pinned to the commit in `source_commit.txt`. The official logo is included below. Source terms are retained in `data/STATS_BOMB_LICENSE.pdf`. This is a research portfolio; conclusions are my analysis and are not endorsed by StatsBomb. Source JSON, row-level event exports and the local database are not redistributed in this repository. Run the pipeline to download from the official source and generate them locally. Derived analytical summaries are in `reports/`.

![StatsBomb](reports/statsbomb-logo.png)

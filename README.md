# Which new study programme should EMI offer?

Student project (AI Project, Project 3) at OTH Amberg-Weiden, faculty Elektrotechnik, Medien und
Informatik (EMI).

**Question:** Which new Bachelor programme would attract students and fit EMI, and does public data
support what AI chatbots recommend?

**Status (31.12.2026):** data analysis and semester plan finished; extra sources added (Wikipedia, DAAD, Federal
Employment Agency, KMK forecasts, DZHW dropout, second job-ad count, StepStone); the same method repeated for a
Master programme (M.Sc.). Open: the report.

**Answer:** Cybersecurity (65.8 points of 100), ahead of Games (56.7) and Robotics (55.8). It is first in 22
of 35 tests (2 shared with Robotics), so our data mostly supports the AI answers (9 of 9 put Cybersecurity first).
Its weakest point is the job market: with the official shortage scores of the Federal Employment Agency it falls to
5th–6th, while Robotics (mechatronics/automation) is a shortage occupation in Germany and Bavaria.
The main weak spot: Robotics comes first when competition is counted within 100 km of Amberg or across Germany
with the directories; with the complete DAAD list both share first place there.
Its strengths: a strong job market, Cybersecurity programmes attract about as many students as Informatik at
the same university, no public programme in the Oberpfalz, and EMI can reuse about 64 % of the modules
(the task allows 40–80 %). Its weak points: student numbers are not growing, and EMI would have to build
7 new security modules.

A 7-semester plan (210 ECTS) shows how EMI could run it: 72 % of the taught credit points are modules
EMI already has, and 8 new modules start from semester 3 on (documentation, section 4).

**Master (M.Sc.), same method (31.12.2026):** Cybersecurity again has the best market signals (67.5 points, first
in 13 of 15 tests), but EMI's Master modules cover only 31 % of a real Cybersecurity Master (Deggendorf), below the
allowed 40–80 %. So a Cybersecurity Master is not realistic now; it fits as a later step after the B.Sc. Among
the Masters that pass the reuse check, Data Science and Medizininformatik come first (documentation, section 5).

- Method, results and limitations: [docs/documentation.md](docs/documentation.md)
- All data sources (used, blocked, left out): [docs/data_inventory.md](docs/data_inventory.md)
- AI answers and their claims: [baseline/summary.md](baseline/summary.md)
- Plan and progress: [docs/plan.md](docs/plan.md)

## Run it

The cleaned data is in `data/processed/`, so the scores and charts work without any download:

```
pip install -r requirements.txt
python src/scoring.py
python src/semester_plan.py
python src/charts.py
```

To rebuild the data, run the scripts in this order:

| Step | Scripts | Needs |
|---|---|---|
| 2 Modules | `module_inventory.py`, `benchmark_download.py`, `benchmark_modules.py`, `module_reuse.py`, `module_fit.py` | EMI timetable PDFs in `data/raw/` (internal, not in this repo) |
| 3 Demand | `genesis_download.py`, `genesis_clean.py`, `demand_analysis.py`, `admission_caps.py` | free Destatis GENESIS token in `.env` (`GENESIS_TOKEN=...`) |
| 3 Demand in Bavaria (check) | `bavaria_reports.py` | 6 public Excel reports of the Bavarian statistics office in `data/raw/bavaria_reports/` (download links in the script) |
| 3 Public interest (check) | `wikipedia_interest.py` | – (downloads from the Wikimedia Pageviews API, saved in `data/raw/wikipedia/`) |
| 4 Competition | `competition_analysis.py`, `competition_public.py`, `competition_levels.py` | – |
| 4 Competition, DAAD list (check) | `daad_programmes.py` | DAAD programme list in `data/raw/daad/` (collected by us, not in this repo) |
| 3 Future students (context) | `kmk_demand.py` | KMK forecast tables in `data/raw/kmk/` (download links in the script) |
| 5 Job market | `job_market.py` (`--snapshot` for a second count, kept apart from the score) | – |
| 5 Shortage per occupation (check) | `ba_labour_market.py` | BA Engpassanalyse table `epa_2025.csv` in `data/raw/ba/` (download link in the script) |
| 6 Scores, 8 Plan, 7 Charts | `scoring.py`, `robustness.py`, `semester_plan.py`, `charts.py` | results of the steps above |
| Master (M.Sc.) | `master_analysis.py` | results of the steps above, Destatis reports in `data/raw/destatis_reports/`, Master handbooks from `benchmark_download.py` |
| Source log | `data_inventory.py` (writes `docs/data_inventory.md`) | – |

Tables made by hand, each row with its source: `data/manual/module_review.csv` and `master_module_review.csv` (module reuse, B.Sc. and M.Sc.),
`programme_intake.csv` and `programme_trends.csv` (real student numbers), `programme_supply_germany.csv`
(programmes in Germany), `job_search_terms.csv` (job ads for other search words), `professor_areas.csv`
(subject areas of EMI's professors, no names), `ba_engpass_report_2019.csv` (BA reports 2019), `dzhw_dropout.csv`
(dropout rates), `job_ads_other_portals.csv` (StepStone, counted by hand) and `semester_plan_cybersecurity.csv` (7-semester plan).

Never commit `.env` or anything in `data/raw/`.

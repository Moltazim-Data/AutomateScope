# AutomateScope

[![tests](https://github.com/Moltazim-Data/AutomateScope/actions/workflows/tests.yml/badge.svg)](https://github.com/Moltazim-Data/AutomateScope/actions/workflows/tests.yml)
![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)
![Python](https://img.shields.io/badge/Python-3.10%2B-blue)

**Live demo:** [automatescope.streamlit.app](https://automatescope.streamlit.app/)

**Which processes should we automate first?**

AutomateScope is a lightweight Streamlit tool for digital transformation and low-code teams.
You list manual business processes, and the tool estimates the time and money each one costs,
scores how valuable and how feasible automation would be, ranks them into an automation backlog,
and suggests a first low-code tool (Power Automate, Power Apps, AI Builder, Power Automate Desktop).

The interface and the example data are available in **German and English**.

### Results: KPIs, priority matrix and savings by department
![AutomateScope results](docs/screenshot_results.png)

### Ranked automation backlog (German interface)
![AutomateScope backlog in German](docs/screenshot_backlog_de.png)

### Input: process list and adjustable assumptions
![AutomateScope input](docs/screenshot_input.png)

## Why

Teams usually have many automation ideas but limited time. The loudest request often gets built
first, not the most valuable one. AutomateScope gives a simple, transparent first answer:

- How much manual time does each process cost today?
- How much could automation save per year, and when does it pay back?
- How easy is it to automate (clear rules, digital data, few exceptions, few systems)?
- Which processes are quick wins, and which need a redesign first?

## Features

- Upload a CSV or edit the process list directly in the app (add rows, change values)
- Input checks with clear error messages (missing columns, values outside 1-5, unknown input types)
- Adjustable assumptions: hourly cost, share of time saved, rework time, build and running cost
- KPI cards: manual hours, hours saved, potential savings, number of quick wins
- Priority matrix (value vs. feasibility) and savings by department
- Ranked backlog with payback time and a suggested tool
- Download the backlog as CSV, a Markdown summary, or a designed **3-page PDF report** (German or English):
  management summary (problem today, solution, ROI, next steps), analysis charts, and the full prioritised backlog
- 11 automated tests and CI with GitHub Actions

Example PDF report: [docs/sample_report_de.pdf](docs/sample_report_de.pdf)

## Quick start

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

Run the tests:

```bash
pip install pytest
python -m pytest -q
```

## Input format

One row per process (see `data/sample_processes.csv`):

| Column | Meaning |
|---|---|
| `process_name`, `department` | What the process is and who owns it |
| `minutes_per_run` | Manual minutes for one run |
| `runs_per_month` | How often it happens per month |
| `error_rate_pct` | Share of runs with an error that must be fixed (0-100) |
| `rule_based` | 1 = needs human judgement, 5 = clear fixed rules |
| `data_digital` | 1 = paper or phone, 5 = all data already digital |
| `exceptions` | 1 = almost no special cases, 5 = many special cases |
| `systems_count` | Number of systems or tools the process touches |
| `input_type` | `form`, `email`, `document`, `spreadsheet`, `desktop_app` or `system` |

## How the scores work

| Output | Calculation |
|---|---|
| Hours per month | minutes per run × runs per month ÷ 60 |
| Savings per year | (manual hours + rework hours) × share automated × 12 × hourly cost |
| Value score (0-100) | 80% savings (relative to the largest process) + 20% error rate |
| Feasibility score (0-100) | clear rules 35% + digital data 30% + few exceptions 20% + few systems 15% |
| Priority score | 60% value + 40% feasibility |
| Priority group | Quick win, Big bet, Fill-in or Not now (cut-off 50 on both scores) |
| Build cost | rough hours by input type + extra hours per system and exception × hourly rate |
| Payback | build cost ÷ (monthly savings − running cost) |
| Suggested tool | based on input type; "Simplify the process first" if feasibility is below 35 |

## Project structure

```text
.
├── app.py                      # Streamlit interface
├── automate_scope/
│   ├── scoring.py              # all calculations (no UI code, fully testable)
│   ├── labels.py               # German and English interface text
│   └── report_pdf.py           # 3-page PDF report (summary, analysis, backlog)
├── data/sample_processes*.csv  # 16 synthetic example processes (English and German)
├── docs/
│   ├── screenshot_*.png        # screenshots of the live app
│   ├── sample_report_de.pdf    # example PDF report (German)
│   └── DEMO_SCRIPT_DE.md       # 1-minute demo script in German
├── tests/test_scoring.py
└── .github/workflows/tests.yml
```

## Limitations

- The example data is **synthetic**. It does not describe any real company.
- Results are **estimates** from the inputs and assumptions, not measured savings.
- The weights are a simple, transparent heuristic. They are a starting point for a conversation
  with the process owner, not a final business case.
- Check data protection, licences and IT governance before building any automation.

## Ideas for next steps

- Export the backlog directly to a SharePoint list or Microsoft Planner
- Track real savings after go-live and compare them with the estimate
- Let users change the score weights in the app

---

## Kurzbeschreibung (Deutsch)

**AutomateScope** beantwortet die Frage: *Welche Prozesse automatisieren wir zuerst?*

Man erfasst manuelle Prozesse (Dauer, Häufigkeit, Fehlerquote, wie regelbasiert und digital sie sind).
Das Tool berechnet Zeit- und Kosteneinsparung, bewertet Nutzen und Umsetzbarkeit, erstellt ein
priorisiertes Automatisierungs-Backlog mit Amortisationszeit und schlägt ein passendes Low-Code-Tool vor
(Power Automate, Power Apps, AI Builder, Power Automate Desktop). Die Oberfläche gibt es auf Deutsch und Englisch.

Live-Demo: [automatescope.streamlit.app](https://automatescope.streamlit.app/)

Die Beispieldaten sind synthetisch. Die Ergebnisse sind Schätzungen als Diskussionsbasis.

## Author

Abdelhamid Moltazim · [github.com/Moltazim-Data](https://github.com/Moltazim-Data) · MIT License

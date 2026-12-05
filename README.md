# AI Troubleshooting Knowledge Assistant

![Python 3.12](https://img.shields.io/badge/Python-3.12-177e89?style=flat) ![SQL SQLite](https://img.shields.io/badge/SQL-SQLite-177e89?style=flat) [![Portfolio checks](https://github.com/deepmittal0/ai-troubleshooting-knowledge-assistant/actions/workflows/portfolio.yml/badge.svg)](https://github.com/deepmittal0/ai-troubleshooting-knowledge-assistant/actions/workflows/portfolio.yml)

Matches a reported symptom to a troubleshooting runbook and returns a concrete next step.

## Business impact

Measured on the bundled synthetic fixture. These figures describe the example workload.

| Metric | Sample result |
|---|---:|
| Labelled queries | 3 |
| Correct first results | 2 |
| Queries requiring review | 1 |

An unmatched symptom is sent for review. The interactive retriever returns a source path with every matched answer.

## Architecture

```mermaid
flowchart TD
    A["Symptom observations · CSV"] --> B["Typed SQLite table"]
    B --> C["Knowledge Base rules"]
    C --> D["Decision rows"]
    C --> E["Three aggregate KPIs"]
    D --> F["Report view"]
    E --> F
```

## Features

- Inspect [input definitions](docs/data-dictionary.md) and change the [synthetic data](data/observations.csv).
- Trace a decision through the [query](sql/report.sql) and [metric formulas](docs/interpretation.md).
- Export report rows as CSV for downstream analysis.
- [docs/retrieval-evaluation.json](docs/retrieval-evaluation.json)
- [docs/retrieval.md](docs/retrieval.md)
- [kb/access.md](kb/access.md)
- [kb/storage.md](kb/storage.md)
- [kb/timeouts.md](kb/timeouts.md)

## Tech stack

Python 3.12 · SQLite 3.37+ (STRICT tables). The main report uses the Python standard library.

## Screenshots and demo

![Measured sample results for AI Troubleshooting Knowledge Assistant](assets/report-view.png)

[Open the HTML dashboard source](docs/dashboard.html) · [Original illustrated walkthrough](https://github.com/deepmittal0/ai-troubleshooting-knowledge-assistant/blob/project-improvements/example/walkthrough.mp4)

![Retrieval example](assets/retrieval.gif)

## Quick start

From the repository root, with Python 3.12 installed:

```sh
python report.py
python report.py --input data/observations.csv --csv
```

Open `docs/dashboard.html` in a browser for the bundled sample view. The live CLI recalculates every time it runs.

## Sample output

First decision row. [Full output](docs/sample-output.json).

```json
{
  "symptom": "disk full",
  "expected": "KB-02",
  "returned": "KB-02",
  "citation": "kb/storage.md",
  "hit": 1
}
```

## Folder tree

```text
.github/
.gitignore
.pre-commit-config.yaml
assets/
data/
docs/
example/
kb-eval.json
kb/
portfolio-metadata.json
report.py
requirements-dev.txt
retrieval.json
search_kb.py
sql/
tests/
```

## Tests

```sh
python -m pip install -r requirements-dev.txt
python -m pytest --cov=report --cov-fail-under=60
```

The coverage gate applies to the reporting module. The reference fixture, CSV export, JSON output, malformed header and empty input are tested.
- `python search_kb.py --evaluate`

## Roadmap

Validate the decision rule on a larger authorised sample, record failure cases, and measure the effect on the decision described above.

## Author and contact

Deep Mittal · Bengaluru · [GitHub](https://github.com/deepmittal0) · [LinkedIn](https://www.linkedin.com/in/deepmittal0/) · [Email](mailto:itsdeepmittal@gmail.com)

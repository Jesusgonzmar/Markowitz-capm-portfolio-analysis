# Changelog

All notable changes are documented here. The format follows [Keep a Changelog](https://keepachangelog.com/).

## [1.1.0] - 2026-12-11

### Added
- Test suite (`tests/`, 12 tests) covering data loading, annualisation, the minimum-variance portfolio, the frontier, CAPM, CML and the Excel reconciliation.
- Continuous integration: lint, tests, full analysis with Excel verification and report compilation.
- British English LaTeX report in `report/`; its numbers and tables are generated from `data/*.csv` by `src/export_report_tables.py`.
- `pyproject.toml`, `requirements-dev.txt`, `Makefile`, `CITATION.cff`, `SECURITY.md`, `CONTRIBUTING.md`, issue and pull-request templates, Dependabot.

### Changed
- Removed the shebang from `src/portfolio_analysis.py` (it is run with `python`). No numerical change.

## [1.0.0]

- Excel workbook, Python replication, results in `data/`, charts in `images/` and documentation.

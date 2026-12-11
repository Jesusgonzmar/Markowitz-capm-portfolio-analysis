# Contributing

Suggestions and corrections are welcome.

1. Install: `pip install -r requirements-dev.txt`
2. Check: `make lint test`
3. If a change alters results, run `python src/portfolio_analysis.py` and `python src/export_report_tables.py`, then commit the updated `data/`, `images/` and `report/`.
4. Open a pull request using the template.

Please keep the analysis reproducible: every number in the README and the report must come from `data/*.csv`.

.PHONY: install analysis report test lint all clean
install:
	pip install -r requirements-dev.txt
analysis:
	python src/portfolio_analysis.py
report: analysis
	python src/export_report_tables.py
	cd report && latexmk -pdf -interaction=nonstopmode main.tex
test:
	pytest
lint:
	ruff check .
all: lint test report
clean:
	cd report && latexmk -C

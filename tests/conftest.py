"""Make ``src/portfolio_analysis.py`` importable and share the workbook fixtures."""
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

import portfolio_analysis as pa  # noqa: E402

EXCEL = ROOT / "excel" / "Datos-Caso-Final.xlsx"


@pytest.fixture(scope="session")
def prices():
    return pa.load_prices(EXCEL)


@pytest.fixture(scope="session")
def inputs():
    return pa.load_inputs(EXCEL)


@pytest.fixture(scope="session")
def returns(prices):
    return pa.arithmetic_returns(prices)


@pytest.fixture(scope="session")
def stats(returns):
    return pa.asset_statistics(returns)


@pytest.fixture(scope="session")
def cov4(returns):
    return pa.annual_covariance(returns)

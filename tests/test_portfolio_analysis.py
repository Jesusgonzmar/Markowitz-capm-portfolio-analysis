"""Tests for the Markowitz / CAPM / CML calculations."""
import numpy as np
import pandas as pd
import pytest

import portfolio_analysis as pa


# --------------------------------------------------------------------------- data
def test_price_data_shape(prices):
    assert prices.shape == (505, 4)
    assert list(prices.columns) == pa.ASSETS
    assert prices.index.is_monotonic_increasing
    assert str(prices.index.min().date()) == "2019-09-03"
    assert str(prices.index.max().date()) == "2021-09-01"
    assert (prices > 0).all().all()


def test_returns_are_arithmetic(prices, returns):
    assert len(returns) == 504
    manual = prices.iloc[1, 0] / prices.iloc[0, 0] - 1
    assert returns.iloc[0, 0] == pytest.approx(manual)


def test_inputs_read_from_workbook(inputs):
    assert inputs.rf == pytest.approx(0.0131)
    assert inputs.betas.tolist() == [1.15, 1.12, 0.72, 1.0]
    assert inputs.w_rf == pytest.approx(0.5) and inputs.w_mkt == pytest.approx(0.5)
    assert inputs.years == 10 and inputs.capital == 2_000_000


# ----------------------------------------------------------------------- phase A
def test_asset_statistics_headline_numbers(stats):
    assert stats.loc["AAPL", "annual_return"] == pytest.approx(0.8590, abs=5e-5)
    assert stats.loc["AAPL", "annual_vol"] == pytest.approx(0.3704, abs=5e-5)
    assert stats.loc["AMZN", "annual_vol"] == pytest.approx(0.3144, abs=5e-5)
    assert stats.loc["S&P500", "annual_return"] == pytest.approx(0.2899, abs=5e-5)


def test_annualisation_convention(stats):
    sigma = stats["daily_vol"] * np.sqrt(pa.TRADING_DAYS)
    assert np.allclose(sigma, stats["annual_vol"])
    compounded = (1 + stats["daily_return"]) ** pa.TRADING_DAYS - 1
    assert np.allclose(compounded, stats["annual_return"])


# ----------------------------------------------------------------------- phase B
def test_covariance_matrix_is_symmetric_psd(cov4):
    m = cov4.to_numpy()
    assert np.allclose(m, m.T)
    assert np.linalg.eigvalsh(m).min() > 0
    # diagonal = annual variance = (annual volatility)^2
    assert cov4.loc["AAPL", "AAPL"] == pytest.approx(0.3704**2, abs=1e-4)


def test_minimum_variance_portfolio(cov4, stats):
    cov = cov4.loc[pa.STOCKS, pa.STOCKS].to_numpy()
    w = pa.min_variance_portfolio(cov)
    assert w.sum() == pytest.approx(1.0)
    assert (w >= -1e-12).all()
    assert w == pytest.approx([0.0770, 0.3227, 0.6003], abs=2e-4)
    vol = pa.portfolio_vol(w, cov)
    assert vol == pytest.approx(0.2991, abs=5e-5)
    # it must beat every individual stock and any random long-only mix
    assert vol < np.sqrt(np.diag(cov)).min()
    rng = np.random.default_rng(0)
    for _ in range(500):
        r = rng.dirichlet(np.ones(3))
        assert pa.portfolio_vol(r, cov) >= vol - 1e-9


def test_efficient_frontier(cov4, stats):
    cov = cov4.loc[pa.STOCKS, pa.STOCKS].to_numpy()
    mu = stats.loc[pa.STOCKS, "annual_return"].to_numpy()
    fr = pa.efficient_frontier(mu, cov)
    assert len(fr) == 13
    assert fr["ret"].is_monotonic_increasing
    assert np.allclose(fr[pa.STOCKS].sum(axis=1), 1.0)
    assert (fr[pa.STOCKS] >= -1e-9).all().all()
    assert fr["ret"].iloc[0] == pytest.approx(mu.min())
    assert fr["ret"].iloc[-1] == pytest.approx(mu.max())
    # exactly points 5..13 are efficient (vertex included)
    assert fr["efficient"].tolist() == [False] * 4 + [True] * 9
    # risk falls to the vertex and rises afterwards
    vol = fr["vol"].to_numpy()
    assert vol.argmin() == 4


# ------------------------------------------------------------------ phases C and D
def test_capm(inputs, stats):
    rm = stats.loc["S&P500", "annual_return"]
    capm = pa.capm_returns(inputs, rm)
    assert capm["S&P500"] == pytest.approx(rm)          # beta = 1 on the SML
    assert capm["AAPL"] == pytest.approx(0.3314, abs=5e-5)
    assert capm["AMZN"] == pytest.approx(0.2124, abs=5e-5)
    assert (stats["annual_return"] - capm).drop("S&P500").gt(0).all()


def test_capital_market_line(inputs, stats):
    rm, sm = stats.loc["S&P500", ["annual_return", "annual_vol"]]
    cml = pa.capital_market_line(inputs, rm, sm)
    assert cml["market_sharpe"] == pytest.approx(1.0762, abs=5e-5)
    assert cml["portfolio_return"] == pytest.approx(0.1515, abs=5e-5)
    assert cml["portfolio_vol"] == pytest.approx(0.5 * sm)   # risk-free asset has zero vol
    assert cml["future_value"] == pytest.approx(8_196_024.31, abs=0.01)


# ------------------------------------------------------------ Excel reconciliation
def test_python_matches_excel_workbook(prices, inputs, stats, cov4):
    cov = cov4.loc[pa.STOCKS, pa.STOCKS].to_numpy()
    mu = stats.loc[pa.STOCKS, "annual_return"].to_numpy()
    w = pa.min_variance_portfolio(cov)
    rm, sm = stats.loc["S&P500", ["annual_return", "annual_vol"]]
    res = {"stats": stats, "cov4": cov4, "w_gmv": w, "ret_gmv": float(w @ mu),
           "vol_gmv": pa.portfolio_vol(w, cov), "capm": pa.capm_returns(inputs, rm),
           "cml": pa.capital_market_line(inputs, rm, sm),
           "frontier": pa.efficient_frontier(mu, cov)}
    check = pa.verify_against_excel(pa.ROOT / "excel" / "Datos-Caso-Final.xlsx", res)
    assert len(check) == 63
    assert check["abs_diff"].max() < 1e-5


def test_committed_csv_matches_recomputation(stats):
    committed = pd.read_csv(pa.ROOT / "data" / "asset_results.csv", index_col="asset")
    assert np.allclose(committed[stats.columns], stats, atol=1e-12)

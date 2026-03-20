import pytest
from execution.portfolio import Portfolio
from risk.risk_engine import RiskEngine

@pytest.fixture
def mock_portfolio(tmp_path):
    state_file = tmp_path / "test_portfolio.json"
    return Portfolio(initial_capital=100000, state_file=str(state_file))

def test_risk_engine_atr_sizing(mock_portfolio):
    config = {
        "asset_class": "indian_equity",
        "capital_settings": {"risk_per_trade": 0.01}, # $1000 risk
        "market_mechanics": {"lot_size": 1}
    }
    re = RiskEngine(mock_portfolio, config)
    
    # Current px = 100, ATR = 5. sl_distance = 1.5 * 5 = 7.5
    # Risk cash = 1000. Size = 1000 / 7.5 = 133.3 -> rounded to 133 for indian_equity
    approved, size, sl, tp, msg = re.evaluate_trade("AAPL", "BUY", 100.0, atr=5.0)
    
    assert approved is True
    assert size == 133
    assert sl == 100.0 - 7.5
    assert tp == 100.0 + 15.0

def test_risk_engine_forex_rounding(mock_portfolio):
    config = {
        "asset_class": "forex",
        "capital_settings": {"risk_per_trade": 0.02}, # $2000 risk
        "market_mechanics": {"lot_size": 100000}
    }
    re = RiskEngine(mock_portfolio, config)
    
    # Current px = 1.10, ATR = 0.0020. SL = 1.5 * 0.002 = 0.0030
    # size = 2000 / (0.0030 * 100000) = 2000 / 300 = 6.666
    # Forex should round to 2 decimals -> 6.67 lots (micro/mini dependent on logic)
    approved, size, sl, tp, msg = re.evaluate_trade("EURUSD", "SELL", 1.1000, atr=0.0020)
    
    assert approved is True
    assert size == 6.67
    assert sl == 1.1000 + 0.0030

def test_risk_engine_circuit_breaker(mock_portfolio):
    config = {
        "asset_class": "indian_equity",
        "capital_settings": {"risk_per_trade": 0.01},
        "market_mechanics": {"lot_size": 1}
    }
    # Simulate a 25% drawdown
    mock_portfolio.current_cash = 75000
    
    re = RiskEngine(mock_portfolio, config)
    approved, size, sl, tp, msg = re.evaluate_trade("ABC", "BUY", 100.0, atr=5.0)
    
    assert approved is False
    assert "CIRCUIT BREAKER" in msg
    assert size == 0.0

def test_risk_engine_fallback_sizing(mock_portfolio):
    config = {
        "asset_class": "indian_equity",
        "capital_settings": {"leverage_allowed": 2},
        "market_mechanics": {"lot_size": 1}
    }
    re = RiskEngine(mock_portfolio, config)
    
    # No ATR provided. Max Notional = 100,000 * 2 * 0.25 (code logic) = 50,000
    # Price = 500. Size = 50,000 / 500 = 100
    approved, size, sl, tp, msg = re.evaluate_trade("XYZ", "BUY", 500.0, atr=None)
    
    assert approved is True
    assert size == 100

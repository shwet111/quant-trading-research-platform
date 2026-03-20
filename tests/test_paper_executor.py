import pytest
from execution.portfolio import Portfolio
from execution.paper_executor import PaperExecutor

@pytest.fixture
def mock_portfolio(tmp_path):
    state_file = tmp_path / "test_portfolio.json"
    return Portfolio(initial_capital=100000, state_file=str(state_file))

def test_paper_executor_forex_slippage(mock_portfolio):
    config = {
        "asset_class": "forex",
        "market_mechanics": {"spread_cost_pips": 1.5, "pip_size": 0.0001, "lot_size": 100000}
    }
    exec = PaperExecutor(mock_portfolio, config)
    
    # Buy slippage adds to price
    buy_px, buy_comm = exec._apply_slippage(1.1000, "BUY", 1)
    assert buy_px == pytest.approx(1.10015)
    assert buy_comm == 0.0
    
    # Sell slippage subtracts from price
    sell_px, sell_comm = exec._apply_slippage(1.1000, "SELL", 1)
    assert sell_px == pytest.approx(1.09985)
    assert sell_comm == 0.0

def test_paper_executor_indian_equity_slippage(mock_portfolio):
    config = {
        "asset_class": "indian_equity",
        "market_mechanics": {"slip_comm_pct": 0.0005, "lot_size": 1}
    }
    exec = PaperExecutor(mock_portfolio, config)
    
    buy_px, _ = exec._apply_slippage(100.0, "BUY", 1)
    assert buy_px == 100.05
    
    sell_px, _ = exec._apply_slippage(100.0, "SELL", 1)
    assert sell_px == 99.95

def test_paper_executor_execute_trade(mock_portfolio):
    config = {
        "asset_class": "indian_equity",
        "market_mechanics": {"slip_comm_pct": 0.0, "lot_size": 1}
    }
    exec = PaperExecutor(mock_portfolio, config)
    
    # Open Buy
    exec.execute_signal("INFY", "BUY", 10, 1500.0)
    assert "INFY" in mock_portfolio.open_positions
    assert mock_portfolio.open_positions["INFY"]["size"] == 10
    assert mock_portfolio.open_positions["INFY"]["side"] == "BUY"
    
    # Execute flat closes position
    # The price is 1600. So realized PnL should be (1600 - 1500) * 10 = +1000
    exec.execute_signal("INFY", "FLAT", 0, 1600.0)
    assert "INFY" not in mock_portfolio.open_positions
    assert mock_portfolio.realized_pnl == 1000.0

def test_paper_executor_reverse_position(mock_portfolio):
    config = {
        "asset_class": "commodity",
        "market_mechanics": {"slip_comm_amount": 50, "tick_size": 0.0, "lot_size": 1}
    }
    exec = PaperExecutor(mock_portfolio, config)
    
    # Open BUY 2 lots @ 100 --> Comm: 100 per direction
    exec.execute_signal("GOLD", "BUY", 2, 100.0)
    assert mock_portfolio.realized_pnl == -100.0 # open comm
    
    # Reverse to SELL 2 lots @ 150
    # Closing leg: PnL = (150 - 100) * 2 = +100. Close Comm = -100. Net close leg = 0 realized
    # Opening new leg: Open comm = -100
    # Total realized PnL = -100 (init) + 0 - 100 (new) = -200
    exec.execute_signal("GOLD", "SELL", 2, 150.0)
    
    assert "GOLD" in mock_portfolio.open_positions
    assert mock_portfolio.open_positions["GOLD"]["side"] == "SELL"
    assert mock_portfolio.open_positions["GOLD"]["entry_price"] == 150.0
    
    # Original entry comm (-100). Closing leg gross PnL +100. Closing comm -100. Opening new SELL comm -100.
    # Therefore net realized buffer = -100 (init) + (-100 + 100) (close leg) - 100 (new open leg) = -200
    assert mock_portfolio.realized_pnl == -200.0

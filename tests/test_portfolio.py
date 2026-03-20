import pytest
import os
import json
from execution.portfolio import Portfolio

def test_portfolio_initialization(tmp_path):
    state_file = tmp_path / "test_portfolio.json"
    p = Portfolio(initial_capital=100000, state_file=str(state_file))
    
    assert p.initial_capital == 100000
    assert p.current_cash == 100000
    assert p.realized_pnl == 0.0
    assert p.unrealized_pnl == 0.0
    assert p.equity == 100000
    assert len(p.open_positions) == 0

def test_portfolio_update_position(tmp_path):
    state_file = tmp_path / "test_portfolio.json"
    p = Portfolio(initial_capital=50000, state_file=str(state_file))
    
    # Open BUY 2 Lots @ 100 (No comm in abstract portfolio)
    p.update_position("AAPL", "BUY", 2, 100.0, realized_trade_pnl=-5.0) # $5 commission
    
    assert "AAPL" in p.open_positions
    assert p.open_positions["AAPL"]["size"] == 2
    assert p.open_positions["AAPL"]["entry_price"] == 100.0
    assert p.current_cash == 49995.0
    assert p.realized_pnl == -5.0

def test_portfolio_update_mark_price(tmp_path):
    state_file = tmp_path / "test_portfolio.json"
    p = Portfolio(initial_capital=50000, state_file=str(state_file))
    
    p.update_position("AAPL", "BUY", 10, 150.0)
    
    # Mark price moves to 155
    # unrealized PnL = (155 - 150) * 10 = +50
    p.update_mark_price("AAPL", 155.0, lot_multiplier=1.0)
    
    assert p.unrealized_pnl == 50.0
    assert p.equity == 50050.0
    
    # Mark price drops to 140
    # unrealized pnl = (140 - 150) * 10 = -100
    p.update_mark_price("AAPL", 140.0, lot_multiplier=1.0)
    assert p.unrealized_pnl == -100.0
    assert p.equity == 49900.0

def test_portfolio_persistence(tmp_path):
    state_file = tmp_path / "test_portfolio.json"
    p1 = Portfolio(initial_capital=10000, state_file=str(state_file))
    p1.update_position("BTC", "SELL", 1.5, 40000)
    p1.realized_pnl = 500.0
    p1.current_cash = 10500.0
    p1.save_state()
    
    # Reload in p2
    p2 = Portfolio(initial_capital=10000, state_file=str(state_file))
    assert p2.realized_pnl == 500.0
    assert p2.current_cash == 10500.0
    assert "BTC" in p2.open_positions
    assert p2.open_positions["BTC"]["side"] == "SELL"
    assert p2.open_positions["BTC"]["entry_price"] == 40000

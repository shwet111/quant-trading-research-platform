from execution.portfolio import Portfolio

class PaperExecutor:
    """
    Simulates a live broker environment.
    Applies asset-specific slippage and commissions, tracks position flips, and updates the portfolio.
    """
    def __init__(self, portfolio: Portfolio, config: dict):
        self.portfolio = portfolio
        self.config = config
        self.mechanics = config.get("market_mechanics", {})
        self.asset_class = config.get("asset_class", "unknown")
        self.lot_size = self.mechanics.get("lot_size", 1)
        
    def _apply_slippage(self, price: float, side: str, size: float):
        """Calculates realistic execution price based on asset class config."""
        exec_price = price
        commission = 0.0
        
        if self.asset_class == "forex":
            spread = self.mechanics.get("spread_cost_pips", 1.0)
            pip = self.mechanics.get("pip_size", 0.0001)
            # Buy higher, sell lower
            exec_price = price + (spread * pip) if side == "BUY" else price - (spread * pip)
            
        elif self.asset_class == "indian_equity":
            slip_pct = self.mechanics.get("slip_comm_pct", 0.0002)
            exec_price = price * (1 + slip_pct) if side == "BUY" else price * (1 - slip_pct)
            
        elif self.asset_class == "commodity":
            # For commodities, we often have flat commission per lot
            tick = self.mechanics.get("tick_size", 1.0)
            exec_price = price + tick if side == "BUY" else price - tick
            commission = self.mechanics.get("slip_comm_amount", 50) * (size / self.lot_size)
            
        return exec_price, commission

    def execute_signal(self, symbol: str, signal_side: str, size: float, current_price: float):
        """
        Takes a raw signal (BUY/SELL/FLAT) and executes the necessary sub-orders.
        Handles flatting out existing inverse positions before opening new ones.
        """
        if signal_side not in ["BUY", "SELL", "FLAT"]:
            return

        current_position = self.portfolio.open_positions.get(symbol)
        
        realized_pnl = 0.0
        
        # 1. Check if we need to close an existing position first
        if current_position:
            pos_side = current_position["side"]
            pos_size = current_position["size"]
            entry_px = current_position["entry_price"]
            
            # If the signal is opposite to our position, or it's a FLAT signal, we close it
            if signal_side != pos_side or signal_side == "FLAT":
                close_side = "SELL" if pos_side == "BUY" else "BUY"
                close_price, close_comm = self._apply_slippage(current_price, close_side, pos_size)
                
                # Calculate PnL
                if pos_side == "BUY":
                    gross_pnl = (close_price - entry_px) * pos_size * self.lot_size
                else:
                    gross_pnl = (entry_px - close_price) * pos_size * self.lot_size
                    
                realized_pnl = gross_pnl - close_comm
                
                # Inform portfolio to close position
                self.portfolio.update_position(symbol, "", 0.0, 0.0, realized_pnl)
                print(f"[EXECUTION] Closed {pos_side} {pos_size} {symbol} @ {close_price:.4f} | PnL: {realized_pnl:.2f}")

        # 2. Open the new position if it's not FLAT
        if signal_side in ["BUY", "SELL"]:
            exec_price, open_comm = self._apply_slippage(current_price, signal_side, size)
            # Subtract open commission immediately from realized PnL buffer
            self.portfolio.update_position(symbol, signal_side, size, exec_price, -open_comm)
            print(f"[EXECUTION] Opened {signal_side} {size} {symbol} @ {exec_price:.4f} | Comm: {-open_comm:.2f}")


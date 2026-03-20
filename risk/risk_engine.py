from execution.portfolio import Portfolio

class RiskEngine:
    """
    Evaluates trading signals before execution.
    Calculates exact position sizes, sets SL/TP levels mathematically, 
    and acts as a circuit breaker if equity is too low.
    """
    def __init__(self, portfolio: Portfolio, config: dict):
        self.portfolio = portfolio
        self.config = config
        self.capital_settings = config.get("capital_settings", {})
        self.mechanics = config.get("market_mechanics", {})
        self.asset_class = config.get("asset_class", "unknown")
        
    def evaluate_trade(self, symbol: str, signal_side: str, current_price: float, atr: float = None) -> tuple:
        """
        Returns (approved: bool, size: float, sl_price: float, tp_price: float, msg: str)
        """
        if signal_side not in ["BUY", "SELL"]:
            return False, 0.0, 0.0, 0.0, "Invalid signal side."
            
        equity = self.portfolio.equity
        if equity <= 0:
            return False, 0.0, 0.0, 0.0, "Portfolio equity is zero or negative."
            
        risk_pct = self.capital_settings.get("risk_per_trade", 0.01)
        risk_cash = equity * risk_pct
        lot_size = self.mechanics.get("lot_size", 1)
        
        # Very simplified sizing if ATR is provided: ATR-based position sizing
        if atr is not None and atr > 0:
            sl_distance = atr * 1.5 # 1.5 ATR trailing/initial stop
            
            sl_price = current_price - sl_distance if signal_side == "BUY" else current_price + sl_distance
            # 2:1 Reward to Risk ratio
            tp_price = current_price + (sl_distance * 2) if signal_side == "BUY" else current_price - (sl_distance * 2)
            
            # Risk Math: Risk $ / (Distance * Lot Size multiplier)
            size = risk_cash / (sl_distance * lot_size)
        else:
            # Fallback naive sizing based on rough leverage limits
            leverage = self.capital_settings.get("leverage_allowed", 1)
            raw_notional = equity * leverage * 0.25  # Use 25% of absolute max allowed margin
            size = raw_notional / (current_price * lot_size)
            sl_price = 0.0
            tp_price = 0.0
            
        # Instrument specific roundings
        if self.asset_class == "indian_equity":
            size = round(size)
        elif self.asset_class == "forex":
            size = round(size, 2)
        elif self.asset_class == "commodity":
            size = round(size)
        else:
            size = round(size, 4)
            
        if size <= 0:
            return False, 0.0, 0.0, 0.0, "Calculated position size is zero based on strict risk parameters."
            
        # Circuit Breaker: Example checking daily DD could go here
        if equity < self.portfolio.initial_capital * 0.8:
            return False, 0.0, 0.0, 0.0, "CIRCUIT BREAKER: 20% drawdown breach. Trading halted."
            
        return True, size, sl_price, tp_price, "Trade Approved"

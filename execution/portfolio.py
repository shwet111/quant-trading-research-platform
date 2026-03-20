import json
import os

class Portfolio:
    def __init__(self, initial_capital: float, state_file: str = "portfolio_state.json"):
        self.initial_capital = initial_capital
        self.current_cash = initial_capital
        self.realized_pnl = 0.0
        self.unrealized_pnl = 0.0
        
        # Structure: {"EURUSD": {"side": "BUY", "size": 100000, "entry_price": 1.0850}}
        self.open_positions = {}
        
        self.state_file = state_file
        self.load_state()

    @property
    def equity(self):
        return self.current_cash + self.unrealized_pnl
        
    def update_position(self, symbol: str, side: str, size: float, fill_price: float, realized_trade_pnl: float = 0.0):
        """
        Called by the Executor when a trade is successfully filled.
        """
        self.current_cash += realized_trade_pnl
        self.realized_pnl += realized_trade_pnl
        
        if size == 0:
            if symbol in self.open_positions:
                del self.open_positions[symbol]
        else:
            self.open_positions[symbol] = {
                "side": side,
                "size": size,
                "entry_price": fill_price
            }
            
        self.save_state()
        
    def update_mark_price(self, symbol: str, current_price: float, lot_multiplier: float = 1.0):
        """
        Updates the unrealized PnL based on the latest tick/candle price.
        """
        if symbol not in self.open_positions:
            return
            
        position = self.open_positions[symbol]
        side = position["side"]
        size = position["size"]
        entry = position["entry_price"]
        
        if side == "BUY":
            # For forex it might be slightly different depending on quote currency, 
            # but standardizing raw calculation here for now.
            price_diff = (current_price - entry)
        else: # SELL
            price_diff = (entry - current_price)
            
        # Unrealized PnL calculation
        # This will be refined based on the asset class's tick/pip mechanics in the executor
        self.unrealized_pnl = price_diff * size * lot_multiplier
        
    def save_state(self):
        """Persists portfolio state so the bot can restart safely."""
        state = {
            "initial_capital": self.initial_capital,
            "current_cash": self.current_cash,
            "realized_pnl": self.realized_pnl,
            "open_positions": self.open_positions
        }
        with open(self.state_file, "w") as f:
            json.dump(state, f, indent=4)
            
    def load_state(self):
        """Loads state if bot is resuming."""
        if os.path.exists(self.state_file):
            print(f"Loading persistent portfolio state from {self.state_file}")
            with open(self.state_file, "r") as f:
                state = json.load(f)
                self.initial_capital = state.get("initial_capital", self.initial_capital)
                self.current_cash = state.get("current_cash", self.initial_capital)
                self.realized_pnl = state.get("realized_pnl", 0.0)
                self.open_positions = state.get("open_positions", {})

import numpy as np
from dataclasses import dataclass
from typing import Dict

@dataclass
class MarketState:
    mid_price: float
    inventory: int
    spread: float

class AutomatedMarketMaker:
    def __init__(self, base_spread=0.02, inventory_skew=0.01):
        self.base_spread = base_spread
        self.inventory_skew = inventory_skew
        self.markets: Dict[str, MarketState] = {}

    def add_market(self, market_id: str, initial_price: float):
        self.markets[market_id] = MarketState(
            mid_price=initial_price,
            inventory=0,
            spread=self.base_spread
        )

    def adjust_spread(self, market_id: str, order_flow_toxicity: float):
        """Dynamic spread adjustment based on order flow toxicity"""
        market = self.markets[market_id]
        market.spread = self.base_spread * (1 + order_flow_toxicity)

    def get_quotes(self, market_id: str) -> tuple:
        """Generate bid/ask quotes with inventory management"""
        market = self.markets[market_id]
        inventory_adjustment = market.inventory * self.inventory_skew

        bid = market.mid_price - market.spread/2 - inventory_adjustment
        ask = market.mid_price + market.spread/2 - inventory_adjustment

        return (max(0.01, bid), min(0.99, ask))

    def execute_trade(self, market_id: str, side: str, quantity: int):
        """Update inventory after trade execution"""
        market = self.markets[market_id]
        if side == "buy":
            market.inventory += quantity
        else:
            market.inventory -= quantity

if __name__ == "__main__":
    mm = AutomatedMarketMaker()

    # Simulate 50 markets
    for i in range(50):
        mm.add_market(f"market_{i}", np.random.uniform(0.3, 0.7))

    # Demo: adjust spreads and generate quotes
    mm.adjust_spread("market_0", order_flow_toxicity=0.5)
    bid, ask = mm.get_quotes("market_0")
    print(f"Market 0 - Bid: {bid:.4f}, Ask: {ask:.4f}")

    mm.execute_trade("market_0", "buy", 100)
    bid, ask = mm.get_quotes("market_0")
    print(f"After trade - Bid: {bid:.4f}, Ask: {ask:.4f} (inventory skewed)")

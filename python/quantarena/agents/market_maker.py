"""Market maker agent with inventory control."""

import numpy as np
from typing import Dict, Any, Tuple

from .base import BaseAgent


class MarketMakerAgent(BaseAgent):
    """Simple market maker with inventory risk management."""
    
    def __init__(
        self,
        agent_id: int,
        spread_factor: float = 0.001,
        inventory_target: int = 0,
        inventory_aversion: float = 0.01,
        order_size: int = 10,
        name: str = "",
    ):
        """Initialize market maker.
        
        Args:
            agent_id: Unique agent identifier
            spread_factor: Base spread as fraction of mid price
            inventory_target: Target inventory level
            inventory_aversion: How much to skew prices based on inventory
            order_size: Default order size
            name: Agent name
        """
        super().__init__(agent_id, name or "market_maker")
        
        self.spread_factor = spread_factor
        self.inventory_target = inventory_target
        self.inventory_aversion = inventory_aversion
        self.order_size = order_size
    
    def get_action(
        self,
        observation: Dict[str, Any],
        training: bool = True,
    ) -> Tuple[int, float, int]:
        """Get market making action.
        
        Returns alternating buy/sell limit orders.
        """
        mid_price = observation.get("mid_price", 100.0)
        spread = observation.get("spread", mid_price * self.spread_factor)
        
        inventory_deviation = self.position - self.inventory_target
        skew = self.inventory_aversion * inventory_deviation
        
        if inventory_deviation > 0:
            side = 1
            price = mid_price + spread / 2 - skew
        elif inventory_deviation < 0:
            side = 0
            price = mid_price - spread / 2 - skew
        else:
            side = np.random.randint(0, 2)
            if side == 0:
                price = mid_price - spread / 2
            else:
                price = mid_price + spread / 2
        
        return side, round(price, 2), self.order_size
    
    def update(
        self,
        observation: Dict[str, Any],
        action: Tuple[int, float, int],
        reward: float,
        next_observation: Dict[str, Any],
        done: bool,
    ):
        """Market maker doesn't learn, just tracks reward."""
        self.episode_reward += reward
    
    def save(self, path: str):
        """Market maker has no learned parameters."""
        pass
    
    def load(self, path: str):
        """Market maker has no learned parameters."""
        pass

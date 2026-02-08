"""Random order generator for baseline testing."""

import numpy as np
from typing import List, Optional
from dataclasses import dataclass


@dataclass
class RandomOrder:
    """Randomly generated order."""
    
    side: int
    price: float
    quantity: int
    is_cancel: bool


class RandomOrderGenerator:
    """Simple random order generator."""
    
    def __init__(
        self,
        order_rate: float = 10.0,
        cancel_rate: float = 0.3,
        spread_factor: float = 0.001,
        quantity_mean: float = 10.0,
        quantity_std: float = 5.0,
        seed: Optional[int] = None,
    ):
        """Initialize random generator.
        
        Args:
            order_rate: Average orders per step
            cancel_rate: Probability of cancel vs new order
            spread_factor: Price deviation factor
            quantity_mean: Mean order quantity
            quantity_std: Std of order quantity
            seed: Random seed
        """
        self.order_rate = order_rate
        self.cancel_rate = cancel_rate
        self.spread_factor = spread_factor
        self.quantity_mean = quantity_mean
        self.quantity_std = quantity_std
        
        self._rng = np.random.default_rng(seed)
    
    def generate(
        self,
        num_orders: int,
        mid_price: float = 100.0,
    ) -> List[RandomOrder]:
        """Generate random orders.
        
        Args:
            num_orders: Number of orders
            mid_price: Current mid price
            
        Returns:
            List of generated orders
        """
        orders = []
        
        for _ in range(num_orders):
            side = self._rng.integers(0, 2)
            
            price_offset = self._rng.normal(0, mid_price * self.spread_factor)
            if side == 0:
                price = mid_price - abs(price_offset)
            else:
                price = mid_price + abs(price_offset)
            
            quantity = max(1, int(self._rng.normal(self.quantity_mean, self.quantity_std)))
            
            is_cancel = self._rng.random() < self.cancel_rate
            
            orders.append(RandomOrder(
                side=side,
                price=round(price, 2),
                quantity=quantity,
                is_cancel=is_cancel,
            ))
        
        return orders
    
    def generate_step(self, mid_price: float = 100.0) -> List[RandomOrder]:
        """Generate orders for one simulation step."""
        num_orders = self._rng.poisson(self.order_rate)
        return self.generate(num_orders, mid_price)

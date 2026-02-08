"""Multi-agent trading arena."""

import numpy as np
from typing import Dict, List, Any, Optional
from dataclasses import dataclass, field

from ..agents.base import BaseAgent
from ..generators.random_generator import RandomOrderGenerator


@dataclass
class ArenaConfig:
    """Arena configuration."""
    
    initial_price: float = 100.0
    tick_size: float = 0.01
    max_position: int = 1000
    initial_cash: float = 100000.0
    max_steps: int = 100000


@dataclass
class MarketState:
    """Current market state."""
    
    mid_price: float = 100.0
    best_bid: float = 99.95
    best_ask: float = 100.05
    spread: float = 0.10
    bid_volume: int = 0
    ask_volume: int = 0
    last_trade_price: float = 100.0
    total_volume: int = 0
    step: int = 0


@dataclass
class AgentResult:
    """Results for a single agent."""
    
    agent_id: int
    name: str
    final_pnl: float
    total_reward: float
    num_trades: int
    sharpe_ratio: float = 0.0
    max_drawdown: float = 0.0


@dataclass
class SimulationResult:
    """Complete simulation results."""
    
    steps: int
    agent_results: List[AgentResult]
    price_history: List[float]
    volume_history: List[int]
    market_metrics: Dict[str, float] = field(default_factory=dict)


class Arena:
    """Multi-agent trading arena."""
    
    def __init__(self, config: ArenaConfig = None):
        """Initialize arena.
        
        Args:
            config: Arena configuration
        """
        self.config = config or ArenaConfig()
        
        self.agents: Dict[int, BaseAgent] = {}
        self.order_generator = RandomOrderGenerator()
        
        self.market_state = MarketState(mid_price=self.config.initial_price)
        self.step_count = 0
        
        self.price_history: List[float] = []
        self.volume_history: List[int] = []
        self.agent_pnl_history: Dict[int, List[float]] = {}
        
        self._order_book_bids: Dict[float, int] = {}
        self._order_book_asks: Dict[float, int] = {}
        self._next_order_id = 1
    
    def add_agent(self, agent: BaseAgent):
        """Add agent to arena."""
        self.agents[agent.agent_id] = agent
        agent.reset(self.config.initial_cash)
        self.agent_pnl_history[agent.agent_id] = []
    
    def set_order_generator(self, generator):
        """Set order flow generator."""
        self.order_generator = generator
    
    def reset(self):
        """Reset arena to initial state."""
        self.market_state = MarketState(mid_price=self.config.initial_price)
        self.step_count = 0
        
        self.price_history = []
        self.volume_history = []
        
        self._order_book_bids = {}
        self._order_book_asks = {}
        
        for agent in self.agents.values():
            agent.reset(self.config.initial_cash)
            self.agent_pnl_history[agent.agent_id] = []
    
    def step(self) -> Dict[str, Any]:
        """Execute one simulation step."""
        self.step_count += 1
        
        observation = self._get_observation()
        
        agent_actions = {}
        for agent_id, agent in self.agents.items():
            action = agent.get_action(observation, training=True)
            agent_actions[agent_id] = action
        
        if self.order_generator:
            background_orders = self.order_generator.generate_step(self.market_state.mid_price)
            self._process_background_orders(background_orders)
        
        step_volume = 0
        for agent_id, action in agent_actions.items():
            side, price, quantity = action
            
            if side in [0, 1]:
                fills = self._process_order(agent_id, side, price, quantity)
                step_volume += sum(f["quantity"] for f in fills)
        
        self._update_market_state()
        
        next_observation = self._get_observation()
        
        for agent_id, agent in self.agents.items():
            pnl = agent.get_pnl(self.market_state.mid_price)
            reward = self._calculate_reward(agent, pnl)
            
            done = self.step_count >= self.config.max_steps
            agent.update(observation, agent_actions[agent_id], reward, next_observation, done)
            
            self.agent_pnl_history[agent_id].append(pnl)
        
        self.price_history.append(self.market_state.mid_price)
        self.volume_history.append(step_volume)
        
        return {
            "step": self.step_count,
            "mid_price": self.market_state.mid_price,
            "volume": step_volume,
            "agent_pnls": {a.agent_id: a.get_pnl(self.market_state.mid_price) for a in self.agents.values()},
        }
    
    def run(self, steps: int = None) -> SimulationResult:
        """Run simulation for specified steps."""
        if steps is None:
            steps = self.config.max_steps
        
        self.reset()
        
        for _ in range(steps):
            self.step()
        
        agent_results = []
        for agent in self.agents.values():
            pnl = agent.get_pnl(self.market_state.mid_price)
            pnl_history = self.agent_pnl_history[agent.agent_id]
            
            sharpe = self._calculate_sharpe(pnl_history)
            max_dd = self._calculate_max_drawdown(pnl_history)
            
            agent_results.append(AgentResult(
                agent_id=agent.agent_id,
                name=agent.name,
                final_pnl=pnl - self.config.initial_cash,
                total_reward=agent.episode_reward,
                num_trades=0,
                sharpe_ratio=sharpe,
                max_drawdown=max_dd,
            ))
        
        return SimulationResult(
            steps=self.step_count,
            agent_results=agent_results,
            price_history=self.price_history,
            volume_history=self.volume_history,
            market_metrics={
                "total_volume": sum(self.volume_history),
                "price_volatility": np.std(self.price_history) if self.price_history else 0,
                "final_price": self.market_state.mid_price,
            },
        )
    
    def _get_observation(self) -> Dict[str, Any]:
        """Build observation for agents."""
        return {
            "mid_price": self.market_state.mid_price,
            "best_bid": self.market_state.best_bid,
            "best_ask": self.market_state.best_ask,
            "spread": self.market_state.spread,
            "bid_volume": self.market_state.bid_volume,
            "ask_volume": self.market_state.ask_volume,
            "last_trade_price": self.market_state.last_trade_price,
            "step": self.step_count,
        }
    
    def _process_order(self, agent_id: int, side: int, price: float, quantity: int) -> List[Dict]:
        """Process agent order."""
        fills = []
        price = round(price, 2)
        
        if side == 0:
            for ask_price in sorted(self._order_book_asks.keys()):
                if ask_price <= price and quantity > 0:
                    available = self._order_book_asks[ask_price]
                    fill_qty = min(quantity, available)
                    
                    fills.append({"price": ask_price, "quantity": fill_qty})
                    self.agents[agent_id].on_fill(ask_price, fill_qty, 0)
                    
                    self._order_book_asks[ask_price] -= fill_qty
                    if self._order_book_asks[ask_price] <= 0:
                        del self._order_book_asks[ask_price]
                    
                    quantity -= fill_qty
                    self.market_state.last_trade_price = ask_price
                    self.market_state.total_volume += fill_qty
            
            if quantity > 0:
                self._order_book_bids[price] = self._order_book_bids.get(price, 0) + quantity
        
        else:
            for bid_price in sorted(self._order_book_bids.keys(), reverse=True):
                if bid_price >= price and quantity > 0:
                    available = self._order_book_bids[bid_price]
                    fill_qty = min(quantity, available)
                    
                    fills.append({"price": bid_price, "quantity": fill_qty})
                    self.agents[agent_id].on_fill(bid_price, fill_qty, 1)
                    
                    self._order_book_bids[bid_price] -= fill_qty
                    if self._order_book_bids[bid_price] <= 0:
                        del self._order_book_bids[bid_price]
                    
                    quantity -= fill_qty
                    self.market_state.last_trade_price = bid_price
                    self.market_state.total_volume += fill_qty
            
            if quantity > 0:
                self._order_book_asks[price] = self._order_book_asks.get(price, 0) + quantity
        
        return fills
    
    def _process_background_orders(self, orders):
        """Process background order flow."""
        for order in orders:
            if order.is_cancel:
                continue
            
            price = round(self.market_state.mid_price + order.price * 0.01, 2)
            
            if order.side == 0:
                self._order_book_bids[price] = self._order_book_bids.get(price, 0) + order.quantity
            else:
                self._order_book_asks[price] = self._order_book_asks.get(price, 0) + order.quantity
    
    def _update_market_state(self):
        """Update market state from order book."""
        if self._order_book_bids:
            self.market_state.best_bid = max(self._order_book_bids.keys())
            self.market_state.bid_volume = sum(self._order_book_bids.values())
        else:
            self.market_state.best_bid = self.market_state.mid_price - 0.05
            self.market_state.bid_volume = 0
        
        if self._order_book_asks:
            self.market_state.best_ask = min(self._order_book_asks.keys())
            self.market_state.ask_volume = sum(self._order_book_asks.values())
        else:
            self.market_state.best_ask = self.market_state.mid_price + 0.05
            self.market_state.ask_volume = 0
        
        if self._order_book_bids and self._order_book_asks:
            self.market_state.mid_price = (self.market_state.best_bid + self.market_state.best_ask) / 2
            self.market_state.spread = self.market_state.best_ask - self.market_state.best_bid
    
    def _calculate_reward(self, agent: BaseAgent, pnl: float) -> float:
        """Calculate step reward for agent."""
        pnl_history = self.agent_pnl_history.get(agent.agent_id, [])
        
        if len(pnl_history) > 0:
            prev_pnl = pnl_history[-1]
            return (pnl - prev_pnl) / self.config.initial_cash
        
        return 0.0
    
    def _calculate_sharpe(self, pnl_history: List[float]) -> float:
        """Calculate Sharpe ratio from PnL history."""
        if len(pnl_history) < 2:
            return 0.0
        
        returns = np.diff(pnl_history) / np.array(pnl_history[:-1])
        returns = np.nan_to_num(returns)
        
        if np.std(returns) < 1e-10:
            return 0.0
        
        return np.mean(returns) / np.std(returns) * np.sqrt(252)
    
    def _calculate_max_drawdown(self, pnl_history: List[float]) -> float:
        """Calculate max drawdown from PnL history."""
        if len(pnl_history) < 2:
            return 0.0
        
        equity = np.array(pnl_history)
        running_max = np.maximum.accumulate(equity)
        drawdown = (running_max - equity) / running_max
        
        return np.max(drawdown)

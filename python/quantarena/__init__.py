"""QuantArena: Adversarial Multi-Agent Trading Simulator."""

__version__ = "1.0.0"

from .simulation import Arena
from .generators import GANOrderBookGenerator
from .agents import PPOAgent, D4PGAgent

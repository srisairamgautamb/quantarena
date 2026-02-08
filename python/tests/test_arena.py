"""Tests for QuantArena."""

import pytest
import numpy as np

from quantarena.simulation.arena import Arena, ArenaConfig
from quantarena.agents.ppo_agent import PPOAgent
from quantarena.agents.market_maker import MarketMakerAgent
from quantarena.generators.random_generator import RandomOrderGenerator
from quantarena.generators.gan_generator import GANOrderBookGenerator


class TestArena:
    """Test trading arena."""
    
    @pytest.fixture
    def arena(self):
        config = ArenaConfig(initial_price=100.0, max_steps=1000)
        return Arena(config)
    
    def test_add_agent(self, arena):
        agent = MarketMakerAgent(agent_id=1)
        arena.add_agent(agent)
        assert 1 in arena.agents
    
    def test_step(self, arena):
        agent = MarketMakerAgent(agent_id=1)
        arena.add_agent(agent)
        
        result = arena.step()
        assert "step" in result
        assert "mid_price" in result
    
    def test_run(self, arena):
        agent1 = MarketMakerAgent(agent_id=1)
        agent2 = MarketMakerAgent(agent_id=2)
        arena.add_agent(agent1)
        arena.add_agent(agent2)
        
        result = arena.run(steps=100)
        assert result.steps == 100
        assert len(result.agent_results) == 2


class TestGenerators:
    """Test order generators."""
    
    def test_random_generator(self):
        gen = RandomOrderGenerator(seed=42)
        orders = gen.generate(10, mid_price=100.0)
        assert len(orders) == 10
    
    def test_gan_generator(self):
        gen = GANOrderBookGenerator(latent_dim=32)
        orders = gen.generate(10, mid_price=100.0)
        assert len(orders) == 10


class TestAgents:
    """Test trading agents."""
    
    def test_market_maker(self):
        agent = MarketMakerAgent(agent_id=1)
        obs = {"mid_price": 100.0, "spread": 0.10}
        action = agent.get_action(obs)
        assert len(action) == 3
    
    def test_ppo_agent(self):
        agent = PPOAgent(agent_id=1, obs_dim=10)
        obs = {"mid_price": 100.0, "spread": 0.10}
        action = agent.get_action(obs)
        assert len(action) == 3

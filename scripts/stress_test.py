#!/usr/bin/env python
"""Run stress tests on trained agents."""

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "python"))

from quantarena.simulation import Arena, StressTester
from quantarena.simulation.arena import ArenaConfig
from quantarena.agents import PPOAgent, MarketMakerAgent


def main():
    parser = argparse.ArgumentParser(description="Run stress tests")
    parser.add_argument("--agents-dir", type=str, default="results/agents")
    parser.add_argument("--output", type=str, default="stress_results")
    args = parser.parse_args()
    
    output_dir = Path(args.output)
    output_dir.mkdir(parents=True, exist_ok=True)
    
    config = ArenaConfig(initial_price=100.0)
    arena = Arena(config)
    
    arena.add_agent(PPOAgent(agent_id=0, name="ppo_0"))
    arena.add_agent(MarketMakerAgent(agent_id=1, name="mm_0"))
    
    agents_dir = Path(args.agents_dir)
    if agents_dir.exists():
        for agent in arena.agents.values():
            agent_path = agents_dir / f"{agent.name}.pt"
            if agent_path.exists():
                agent.load(str(agent_path))
                print(f"Loaded {agent.name}")
    
    tester = StressTester(arena)
    
    print("\n=== Flash Crash Test ===")
    flash_result = tester.run_flash_crash(magnitude=0.05, duration=100)
    print(f"Agent Survival: {flash_result.agent_survival}")
    print(f"Max Drawdowns: {flash_result.max_drawdowns}")
    
    print("\n=== Liquidity Crisis Test ===")
    liquidity_result = tester.run_liquidity_crisis(spread_multiplier=10.0, duration=500)
    print(f"Agent Survival: {liquidity_result.agent_survival}")
    print(f"Max Drawdowns: {liquidity_result.max_drawdowns}")
    
    print("\n=== Momentum Ignition Test ===")
    momentum_result = tester.run_momentum_ignition(direction=1, intensity=0.001, duration=100)
    print(f"Agent Survival: {momentum_result.agent_survival}")
    print(f"Max Drawdowns: {momentum_result.max_drawdowns}")
    
    print(f"\nStress test results saved to {output_dir}")


if __name__ == "__main__":
    main()

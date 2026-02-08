#!/usr/bin/env python
"""Run multi-agent simulation."""

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "python"))

from quantarena.simulation import Arena
from quantarena.simulation.arena import ArenaConfig
from quantarena.simulation.coordinator import SimulationCoordinator
from quantarena.agents import PPOAgent, D4PGAgent, MarketMakerAgent
from quantarena.generators import GANOrderBookGenerator
from quantarena.analytics.visualization import plot_simulation_results


def main():
    parser = argparse.ArgumentParser(description="Run QuantArena simulation")
    parser.add_argument("--episodes", type=int, default=100)
    parser.add_argument("--steps", type=int, default=10000)
    parser.add_argument("--num-ppo", type=int, default=2)
    parser.add_argument("--num-makers", type=int, default=2)
    parser.add_argument("--output", type=str, default="results")
    args = parser.parse_args()
    
    output_dir = Path(args.output)
    output_dir.mkdir(parents=True, exist_ok=True)
    
    config = ArenaConfig(
        initial_price=100.0,
        initial_cash=100000.0,
        max_steps=args.steps,
    )
    arena = Arena(config)
    
    agent_id = 0
    for i in range(args.num_ppo):
        agent = PPOAgent(agent_id=agent_id, name=f"ppo_{i}")
        arena.add_agent(agent)
        agent_id += 1
    
    for i in range(args.num_makers):
        agent = MarketMakerAgent(agent_id=agent_id, name=f"mm_{i}")
        arena.add_agent(agent)
        agent_id += 1
    
    arena.set_order_generator(GANOrderBookGenerator())
    
    coordinator = SimulationCoordinator(arena)
    
    print(f"Training {len(arena.agents)} agents for {args.episodes} episodes...")
    stats = coordinator.train(episodes=args.episodes, steps_per_episode=args.steps)
    
    print("\nEvaluating...")
    eval_metrics = coordinator.evaluate(episodes=10, steps_per_episode=args.steps)
    
    print("\nEvaluation Results:")
    for key, value in eval_metrics.items():
        print(f"  {key}: {value:.4f}")
    
    coordinator.save_agents(str(output_dir / "agents"))
    
    if arena.agent_pnl_history:
        agent_names = {a.agent_id: a.name for a in arena.agents.values()}
        plot_simulation_results(
            arena.price_history,
            arena.agent_pnl_history,
            agent_names,
            save_path=str(output_dir / "results.png"),
        )
        print(f"\nPlots saved to {output_dir}")


if __name__ == "__main__":
    main()

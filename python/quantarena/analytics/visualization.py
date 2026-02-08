"""Visualization for multi-agent simulations."""

import numpy as np
import matplotlib.pyplot as plt
from typing import Dict, List, Optional
from pathlib import Path


def plot_simulation_results(
    price_history: List[float],
    agent_pnl_histories: Dict[int, List[float]],
    agent_names: Optional[Dict[int, str]] = None,
    save_path: Optional[str] = None,
):
    """Plot simulation results.
    
    Args:
        price_history: Market price history
        agent_pnl_histories: PnL history per agent
        agent_names: Optional agent name mapping
        save_path: Path to save figure
    """
    fig, axes = plt.subplots(2, 2, figsize=(14, 10))
    
    ax1 = axes[0, 0]
    ax1.plot(price_history, linewidth=1)
    ax1.set_title("Market Price")
    ax1.set_xlabel("Step")
    ax1.set_ylabel("Price")
    ax1.grid(True, alpha=0.3)
    
    ax2 = axes[0, 1]
    for agent_id, pnl in agent_pnl_histories.items():
        name = agent_names.get(agent_id, f"Agent {agent_id}") if agent_names else f"Agent {agent_id}"
        ax2.plot(pnl, label=name, linewidth=1)
    ax2.set_title("Agent P&L")
    ax2.set_xlabel("Step")
    ax2.set_ylabel("P&L")
    ax2.legend()
    ax2.grid(True, alpha=0.3)
    
    ax3 = axes[1, 0]
    final_pnls = {aid: pnl[-1] if len(pnl) > 0 else 0 for aid, pnl in agent_pnl_histories.items()}
    names = [agent_names.get(aid, f"Agent {aid}") if agent_names else f"Agent {aid}" for aid in final_pnls.keys()]
    values = list(final_pnls.values())
    colors = ["green" if v > 0 else "red" for v in values]
    ax3.bar(names, values, color=colors, alpha=0.7)
    ax3.axhline(y=0, color="black", linewidth=0.5)
    ax3.set_title("Final P&L by Agent")
    ax3.set_ylabel("P&L")
    plt.setp(ax3.xaxis.get_majorticklabels(), rotation=45, ha="right")
    
    ax4 = axes[1, 1]
    for agent_id, pnl in agent_pnl_histories.items():
        if len(pnl) < 2:
            continue
        name = agent_names.get(agent_id, f"Agent {agent_id}") if agent_names else f"Agent {agent_id}"
        equity = np.array(pnl)
        running_max = np.maximum.accumulate(equity)
        drawdown = (running_max - equity) / running_max * 100
        ax4.fill_between(range(len(drawdown)), drawdown, alpha=0.3, label=name)
    ax4.set_title("Agent Drawdowns")
    ax4.set_xlabel("Step")
    ax4.set_ylabel("Drawdown (%)")
    ax4.legend()
    ax4.grid(True, alpha=0.3)
    
    plt.tight_layout()
    
    if save_path:
        plt.savefig(save_path, dpi=150, bbox_inches="tight")
    
    plt.close()


def plot_stress_test_results(
    results: List[Dict],
    save_path: Optional[str] = None,
):
    """Plot stress test comparison.
    
    Args:
        results: List of stress test results
        save_path: Path to save figure
    """
    scenarios = [r["scenario_name"] for r in results]
    agent_ids = list(results[0]["max_drawdowns"].keys())
    
    fig, axes = plt.subplots(1, 2, figsize=(12, 5))
    
    ax1 = axes[0]
    x = np.arange(len(scenarios))
    width = 0.8 / len(agent_ids)
    
    for i, aid in enumerate(agent_ids):
        drawdowns = [r["max_drawdowns"][aid] * 100 for r in results]
        ax1.bar(x + i * width, drawdowns, width, label=f"Agent {aid}")
    
    ax1.set_xlabel("Scenario")
    ax1.set_ylabel("Max Drawdown (%)")
    ax1.set_title("Max Drawdown by Scenario")
    ax1.set_xticks(x + width * (len(agent_ids) - 1) / 2)
    ax1.set_xticklabels(scenarios)
    ax1.legend()
    
    ax2 = axes[1]
    for i, aid in enumerate(agent_ids):
        survival = [1 if r["agent_survival"][aid] else 0 for r in results]
        ax2.bar(x + i * width, survival, width, label=f"Agent {aid}")
    
    ax2.set_xlabel("Scenario")
    ax2.set_ylabel("Survived")
    ax2.set_title("Agent Survival by Scenario")
    ax2.set_xticks(x + width * (len(agent_ids) - 1) / 2)
    ax2.set_xticklabels(scenarios)
    ax2.legend()
    
    plt.tight_layout()
    
    if save_path:
        plt.savefig(save_path, dpi=150, bbox_inches="tight")
    
    plt.close()

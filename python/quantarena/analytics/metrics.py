"""Metrics computation for multi-agent simulations."""

import numpy as np
from typing import Dict, List, Any


def compute_agent_metrics(
    pnl_histories: Dict[int, List[float]],
    initial_capital: float = 100000.0,
) -> Dict[int, Dict[str, float]]:
    """Compute performance metrics for each agent.
    
    Args:
        pnl_histories: PnL history for each agent
        initial_capital: Starting capital
        
    Returns:
        Metrics dictionary per agent
    """
    metrics = {}
    
    for agent_id, pnl_history in pnl_histories.items():
        if len(pnl_history) < 2:
            metrics[agent_id] = {
                "sharpe_ratio": 0.0,
                "sortino_ratio": 0.0,
                "max_drawdown": 0.0,
                "total_return": 0.0,
                "volatility": 0.0,
            }
            continue
        
        pnl = np.array(pnl_history)
        returns = np.diff(pnl) / np.array(pnl[:-1])
        returns = np.nan_to_num(returns)
        
        mean_return = np.mean(returns)
        std_return = np.std(returns)
        
        if std_return > 1e-10:
            sharpe = mean_return / std_return * np.sqrt(252)
        else:
            sharpe = 0.0
        
        negative_returns = returns[returns < 0]
        if len(negative_returns) > 0:
            downside_std = np.sqrt(np.mean(negative_returns ** 2))
            sortino = mean_return / downside_std * np.sqrt(252) if downside_std > 1e-10 else 0.0
        else:
            sortino = float("inf") if mean_return > 0 else 0.0
        
        running_max = np.maximum.accumulate(pnl)
        drawdown = (running_max - pnl) / running_max
        max_drawdown = np.max(drawdown)
        
        total_return = (pnl[-1] - pnl[0]) / pnl[0]
        
        volatility = std_return * np.sqrt(252)
        
        metrics[agent_id] = {
            "sharpe_ratio": sharpe,
            "sortino_ratio": sortino if sortino != float("inf") else 999.0,
            "max_drawdown": max_drawdown,
            "total_return": total_return,
            "volatility": volatility,
        }
    
    return metrics


def compute_relative_performance(
    pnl_histories: Dict[int, List[float]],
) -> Dict[str, Dict[int, float]]:
    """Compute relative performance between agents.
    
    Args:
        pnl_histories: PnL history for each agent
        
    Returns:
        Relative performance metrics
    """
    final_pnls = {aid: pnl[-1] if len(pnl) > 0 else 0 for aid, pnl in pnl_histories.items()}
    
    rankings = sorted(final_pnls.items(), key=lambda x: x[1], reverse=True)
    rank_dict = {aid: rank + 1 for rank, (aid, _) in enumerate(rankings)}
    
    max_pnl = max(final_pnls.values()) if final_pnls else 1.0
    min_pnl = min(final_pnls.values()) if final_pnls else 0.0
    range_pnl = max_pnl - min_pnl if max_pnl != min_pnl else 1.0
    
    normalized = {aid: (pnl - min_pnl) / range_pnl for aid, pnl in final_pnls.items()}
    
    return {
        "rankings": rank_dict,
        "final_pnls": final_pnls,
        "normalized_scores": normalized,
    }

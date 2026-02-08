# QuantArena

A high-performance adversarial multi-agent trading simulation platform for stress-testing algorithmic trading strategies. Combines a C++ order book engine with Python-based reinforcement learning agents and GAN-powered order flow generation.

## Overview

QuantArena provides a realistic market microstructure environment where multiple trading agents compete in a shared order book. The platform is designed for:

- Strategy robustness testing under adversarial conditions
- Market impact analysis and optimal execution research
- Multi-agent reinforcement learning experiments
- Flash crash and liquidity crisis simulation

## Architecture

The system employs a hybrid C++/Python design:

- **C++ Core**: Ultra-low-latency matching engine and order book with nanosecond-precision timestamps
- **Python Layer**: Agent training, simulation orchestration, analytics, and visualization
- **pybind11 Bridge**: Zero-copy data transfer between C++ and Python components

## Features

### Matching Engine

- Price-time priority order matching
- Limit and market order support
- Order cancellation and modification
- Fill notification with execution details
- Throughput: 10,000+ orders per second

### Order Book

- L2/L3 market depth tracking
- Nanosecond timestamp precision
- Bid-ask spread monitoring
- Volume-weighted price calculation
- Order imbalance metrics

### Order Flow Generation

- **GAN Generator**: Generative adversarial network trained on historical order flow patterns
- **Random Generator**: Configurable stochastic order generation for baseline testing
- **Replay Mode**: Historical order flow replay for backtesting

### Trading Agents

- **PPO Agent**: Proximal Policy Optimization with continuous action space
- **D4PG Agent**: Distributed Distributional Deep Deterministic Policy Gradient
- **Market Maker**: Spread-based liquidity provision strategy
- **Custom Agents**: Base class for implementing proprietary strategies

### Stress Testing

- Flash crash simulation with configurable magnitude and duration
- Liquidity crisis scenarios with spread widening
- Market impact measurement
- Agent performance degradation analysis

## Requirements

### C++ Build

- C++17 compatible compiler (GCC 9+, Clang 10+, MSVC 2019+)
- CMake 3.16+
- pybind11 2.10+

### Python

- Python 3.9+
- PyTorch 2.0+
- NumPy 1.21+
- Pandas 1.4+
- Gymnasium 0.28+
- Matplotlib 3.5+

## Installation

### Build C++ Library

```bash
cd cpp
cmake -B build -DCMAKE_BUILD_TYPE=Release
cmake --build build --config Release
```

### Install Python Package

```bash
pip install -e python/
```

For development dependencies:

```bash
pip install -e "python/[dev]"
```

## Usage

### Running Multi-Agent Simulation

```python
from quantarena.simulation import Arena
from quantarena.agents import PPOAgent, D4PGAgent, MarketMaker
from quantarena.generators import GANOrderBookGenerator

# Initialize arena with 5 agent slots
arena = Arena(num_agents=5, initial_price=100.0, tick_size=0.01)

# Add competing agents
arena.add_agent(PPOAgent(name="momentum_trader"))
arena.add_agent(D4PGAgent(name="mean_reversion"))
arena.add_agent(MarketMaker(name="liquidity_provider", spread=0.05))

# Configure order flow generator
generator = GANOrderBookGenerator(
    model_path="models/gan_orderflow.pt",
    intensity=100.0
)
arena.set_order_generator(generator)

# Run simulation
results = arena.run(steps=100000)
print(f"Total fills: {results['total_fills']}")
print(f"Average spread: {results['avg_spread']:.4f}")
```

### Stress Testing

```python
from quantarena.simulation import StressTester

tester = StressTester(arena)

# Flash crash: 5% drop over 100 steps
crash_results = tester.run_flash_crash(magnitude=0.05, duration=100)
print(f"Max drawdown during crash: {crash_results['max_drawdown']:.2%}")

# Liquidity crisis: 10x spread widening
liquidity_results = tester.run_liquidity_crisis(spread_multiplier=10)
print(f"Execution slippage: {liquidity_results['avg_slippage']:.4f}")
```

### Analytics

```python
from quantarena.analytics import compute_metrics, plot_pnl_distribution

# Compute agent performance metrics
metrics = compute_metrics(results)
for agent_name, agent_metrics in metrics.items():
    print(f"{agent_name}:")
    print(f"  Total P&L: {agent_metrics['total_pnl']:.2f}")
    print(f"  Sharpe Ratio: {agent_metrics['sharpe']:.4f}")
    print(f"  Win Rate: {agent_metrics['win_rate']:.2%}")

# Visualize P&L distribution
plot_pnl_distribution(results, save_path="pnl_distribution.png")
```

## Project Structure

```
quantarena/
├── configs/
│   └── default.yaml              # Default simulation parameters
├── cpp/
│   ├── include/
│   │   ├── market/
│   │   │   ├── event.hpp         # Market event definitions
│   │   │   └── market.hpp        # Market state management
│   │   └── orderbook/
│   │       ├── order.hpp         # Order and fill structures
│   │       └── orderbook.hpp     # Order book implementation
│   ├── src/                      # C++ implementation files
│   └── tests/                    # C++ unit tests
├── python/
│   ├── quantarena/
│   │   ├── agents/               # RL agent implementations
│   │   │   ├── base.py           # Agent base class
│   │   │   ├── d4pg_agent.py     # D4PG implementation
│   │   │   ├── market_maker.py   # Market making agent
│   │   │   └── ppo_agent.py      # PPO implementation
│   │   ├── analytics/            # Performance metrics
│   │   │   ├── metrics.py        # Quantitative metrics
│   │   │   └── visualization.py  # Plotting utilities
│   │   ├── generators/           # Order flow generators
│   │   │   ├── gan_generator.py  # GAN-based generator
│   │   │   └── random_generator.py
│   │   └── simulation/           # Simulation engine
│   │       ├── arena.py          # Multi-agent arena
│   │       ├── coordinator.py    # Simulation coordinator
│   │       └── stress_tester.py  # Stress testing
│   ├── setup.py                  # Python package setup
│   └── tests/                    # Python tests
└── scripts/
    └── run_simulation.py         # Example simulation script
```

## Configuration

Key configuration parameters in `configs/default.yaml`:

| Section | Parameter | Description | Default |
|---------|-----------|-------------|---------|
| market | tick_size | Minimum price increment | 0.01 |
| market | initial_price | Starting price | 100.0 |
| orderbook | max_levels | Maximum price levels | 100 |
| simulation | steps | Simulation steps | 100000 |
| agents | num_agents | Number of agent slots | 5 |
| generator | type | Order generator type | gan |
| generator | intensity | Orders per second | 100.0 |

## Testing

Run C++ tests:

```bash
cd cpp/build
ctest --output-on-failure
```

Run Python tests:

```bash
pytest python/tests/ -v
```

## Performance Benchmarks

| Metric | Value |
|--------|-------|
| Order insertion | < 1 microsecond |
| Order matching | < 500 nanoseconds |
| Throughput | 10,000+ orders/sec |
| Memory per order | 64 bytes |

## License

MIT License

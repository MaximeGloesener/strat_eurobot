# Eurobot Strategy Manager

A modular Python system for creating, executing, and visualizing robot strategies for the Eurobot competition.

## Features

- **Graph-based state machine** with named states and event-driven transitions
- **Async event system** that can interrupt actions mid-execution
- **JSON export** for backend parser consumption
- **Graphical visualization** using graphviz
- **Modular file structure** for maintainability

## Quick Start

```python
from strategy_manager import StrategyManager
from actions import move_toward, perform_action
from events import position_reached, timer_elapsed

# Create strategy
strategy = StrategyManager()

# Add states
strategy.add_state("start", [move_toward((100, 200))])
strategy.add_state("grab", [perform_action("grab")])

# Add transitions
strategy.add_transition("start", "position_reached", "grab")
strategy.add_transition("grab", "timer_elapsed", "end", {"seconds": 2})

# Execute strategy
await strategy.execute()

# Export to JSON
strategy.to_json("strategy.json")

# Visualize
strategy.visualize("strategy.png")
```

## Project Structure

- `actions.py` - Action function definitions
- `events.py` - Event function definitions
- `strategy_manager.py` - Core state machine manager
- `visualizer.py` - Graphical visualization tools
- `example_strategy.py` - Complete example implementation

## Installation

```bash
pip install -r requirements.txt
```

## Usage

See `example_strategy.py` for a complete working example.

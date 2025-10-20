"""
Complete example demonstrating the Eurobot Strategy Manager.

This example shows how to create, execute, and visualize a complete
robot strategy using the strategy management system.
"""

import asyncio
import json
from strategy_manager import StrategyManager, ActionCall
from actions import move_toward, perform_action, wait, rotate, set_speed
from events import position_reached, timer_elapsed, obstacle_found, battery_low
from visualizer import visualize_strategy, quick_visualize

async def create_simple_movement_strategy():
    """Create a simple movement strategy example."""
    print("=== Creating Simple Movement Strategy ===")

    # Create strategy manager
    strategy = StrategyManager("simple_movement")

    # Define states with actions
    start_state = strategy.add_state("start")
    start_state.add_action("set_speed", speed=50.0)
    start_state.add_action("move_toward", position=(100, 200))

    grab_state = strategy.add_state("grab")
    grab_state.add_action("perform_action", action_name="grab")
    grab_state.add_action("wait", seconds=1.0)

    return_state = strategy.add_state("return")
    return_state.add_action("move_toward", position=(0, 0))
    return_state.add_action("perform_action", action_name="release")

    end_state = strategy.add_state("end")
    end_state.add_action("wait", seconds=2.0)

    # Define transitions
    strategy.add_transition("start", "position_reached", "grab", {"tolerance": 5.0})
    strategy.add_transition("grab", "timer_elapsed", "return", {"seconds": 2.0})
    strategy.add_transition("return", "position_reached", "end", {"tolerance": 5.0})

    # Set initial state
    strategy.set_initial_state("start")

    return strategy

async def create_obstacle_avoidance_strategy():
    """Create a more complex strategy with obstacle avoidance."""
    print("=== Creating Obstacle Avoidance Strategy ===")

    strategy = StrategyManager("obstacle_avoidance")

    # Define states
    start_state = strategy.add_state("start")
    start_state.add_action("set_speed", speed=30.0)
    start_state.add_action("move_toward", position=(200, 300))

    avoid_state = strategy.add_state("avoid")
    avoid_state.add_action("rotate", angle=90.0)
    avoid_state.add_action("move_toward", position=(250, 300))
    avoid_state.add_action("rotate", angle=-90.0)
    avoid_state.add_action("move_toward", position=(200, 300))

    grab_state = strategy.add_state("grab")
    grab_state.add_action("perform_action", action_name="grab")
    grab_state.add_action("wait", seconds=1.5)

    return_state = strategy.add_state("return")
    return_state.add_action("move_toward", position=(0, 0))
    return_state.add_action("perform_action", action_name="release")

    end_state = strategy.add_state("end")

    # Define transitions with conditions
    strategy.add_transition("start", "obstacle_found", "avoid")
    strategy.add_transition("start", "position_reached", "grab", {"tolerance": 8.0})
    strategy.add_transition("avoid", "position_reached", "grab", {"tolerance": 8.0})
    strategy.add_transition("grab", "timer_elapsed", "return", {"seconds": 2.0})
    strategy.add_transition("return", "position_reached", "end", {"tolerance": 5.0})

    strategy.set_initial_state("start")

    return strategy

async def create_battery_aware_strategy():
    """Create a strategy that monitors battery level."""
    print("=== Creating Battery-Aware Strategy ===")

    strategy = StrategyManager("battery_aware")

    # Define states
    start_state = strategy.add_state("start")
    start_state.add_action("move_toward", position=(150, 150))

    work_state = strategy.add_state("work")
    work_state.add_action("perform_action", action_name="grab")
    work_state.add_action("move_toward", position=(300, 200))
    work_state.add_action("perform_action", action_name="place")

    low_battery_state = strategy.add_state("low_battery")
    low_battery_state.add_action("move_toward", position=(0, 0))
    low_battery_state.add_action("perform_action", action_name="charge")
    low_battery_state.add_action("wait", seconds=5.0)

    end_state = strategy.add_state("end")

    # Define transitions
    strategy.add_transition("start", "position_reached", "work", {"tolerance": 5.0})
    strategy.add_transition("work", "battery_low", "low_battery", {"threshold": 25.0})
    strategy.add_transition("work", "timer_elapsed", "end", {"seconds": 10.0})
    strategy.add_transition("low_battery", "timer_elapsed", "work", {"seconds": 5.0})

    strategy.set_initial_state("start")

    return strategy

async def demonstrate_strategy_operations():
    """Demonstrate various strategy operations."""
    print("\n" + "="*60)
    print("EUROBOT STRATEGY MANAGER DEMONSTRATION")
    print("="*60)

    # Create strategies
    strategies = {
        "simple": await create_simple_movement_strategy(),
        "obstacle": await create_obstacle_avoidance_strategy(),
        "battery": await create_battery_aware_strategy()
    }

    for name, strategy in strategies.items():
        print(f"\n--- {name.upper()} STRATEGY ---")

        # Export to JSON
        json_filename = f"strategy_{name}.json"
        strategy.to_json(json_filename)
        print(f"✓ Exported to {json_filename}")

        # Generate visualizations
        print("✓ Generating visualizations...")
        try:
            files = visualize_strategy(strategy, f"visualizations/{name}")
            for viz_type, filepath in files.items():
                print(f"  - {viz_type}: {filepath}")
        except Exception as e:
            print(f"  - Visualization failed: {e}")

        # Show strategy summary
        print(f"✓ Strategy '{strategy.name}' has {len(strategy.states)} states")
        print(f"  States: {list(strategy.states.keys())}")
        print(f"  Initial state: {strategy.initial_state}")

async def demonstrate_execution():
    """Demonstrate strategy execution."""
    print("\n" + "="*60)
    print("STRATEGY EXECUTION DEMONSTRATION")
    print("="*60)

    # Create and execute a simple strategy
    strategy = await create_simple_movement_strategy()

    print(f"Executing strategy: {strategy.name}")
    print("Note: This is a simulation - actions will complete after delays")

    try:
        # Execute the strategy
        result = await strategy.execute(max_iterations=10)

        print(f"\n✓ Execution completed!")
        print(f"  Status: {result['status']}")
        print(f"  Iterations: {result['iterations']}")
        print(f"  Final state: {result['final_state']}")

        # Show execution summary
        summary = strategy.get_execution_summary()
        print(f"\nExecution Summary:")
        print(f"  Total actions executed: {summary.get('total_actions', 0)}")
        print(f"  Execution time: {summary.get('execution_time', 0):.2f} seconds")

    except Exception as e:
        print(f"✗ Execution failed: {e}")

async def demonstrate_json_import_export():
    """Demonstrate JSON import/export functionality."""
    print("\n" + "="*60)
    print("JSON IMPORT/EXPORT DEMONSTRATION")
    print("="*60)

    # Create a strategy
    original_strategy = await create_simple_movement_strategy()

    # Export to JSON
    json_str = original_strategy.to_json()
    print("✓ Original strategy exported to JSON")

    # Import from JSON
    imported_strategy = StrategyManager.from_json(json_str)
    print("✓ Strategy imported from JSON")

    # Compare strategies
    print(f"Original strategy name: {original_strategy.name}")
    print(f"Imported strategy name: {imported_strategy.name}")
    print(f"Original states: {len(original_strategy.states)}")
    print(f"Imported states: {len(imported_strategy.states)}")

    # Export imported strategy
    imported_strategy.to_json("imported_strategy.json")
    print("✓ Imported strategy re-exported to imported_strategy.json")

def show_available_actions_and_events():
    """Show available actions and events."""
    print("\n" + "="*60)
    print("AVAILABLE ACTIONS AND EVENTS")
    print("="*60)

    from actions import get_action_registry
    from events import get_event_registry

    print("\nAvailable Actions:")
    for name, func in get_action_registry().items():
        print(f"  - {name}: {func.__doc__.split('.')[0] if func.__doc__ else 'No description'}")

    print("\nAvailable Events:")
    for name, func in get_event_registry().items():
        print(f"  - {name}: {func.__doc__.split('.')[0] if func.__doc__ else 'No description'}")

async def main():
    """Main demonstration function."""
    print("🤖 Eurobot Strategy Manager - Complete Demonstration")
    print("=" * 60)

    # Show available components
    show_available_actions_and_events()

    # Demonstrate strategy operations
    await demonstrate_strategy_operations()

    # Demonstrate execution
    await demonstrate_execution()

    # Demonstrate JSON functionality
    await demonstrate_json_import_export()

    print("\n" + "="*60)
    print("DEMONSTRATION COMPLETE!")
    print("="*60)
    print("\nGenerated files:")
    print("  - strategy_*.json: Strategy definitions")
    print("  - visualizations/: Graphical representations")
    print("  - imported_strategy.json: Import/export example")

    print("\nNext steps:")
    print("  1. Examine the generated JSON files")
    print("  2. View the visualization images")
    print("  3. Modify strategies in the JSON files")
    print("  4. Create your own custom strategies!")

if __name__ == "__main__":
    # Run the demonstration
    asyncio.run(main())

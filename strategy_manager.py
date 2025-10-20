"""
Core strategy manager for Eurobot state machine.

This module implements the main StrategyManager class that orchestrates
state machines with actions and events.
"""

import asyncio
import json
from typing import Any, Dict, List, Optional, Tuple, Callable
from dataclasses import dataclass, asdict
from actions import ACTION_REGISTRY, get_simulation_state, reset_simulation_state
from events import EVENT_REGISTRY, EventMonitor, evaluate_event

@dataclass
class ActionCall:
    """Represents an action call with its parameters."""
    function: str
    params: Dict[str, Any]

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)

@dataclass
class StateTransition:
    """Represents a state transition triggered by an event."""
    from_state: str
    to_state: str
    event: str
    event_params: Dict[str, Any]
    condition: Optional[Callable] = None

    def to_dict(self) -> Dict[str, Any]:
        return {
            "from": self.from_state,
            "to": self.to_state,
            "event": self.event,
            "params": self.event_params
        }

class State:
    """Represents a single state in the state machine."""

    def __init__(self, name: str, actions: List[ActionCall] = None):
        self.name = name
        self.actions = actions or []
        self.transitions: List[StateTransition] = []

    def add_action(self, function: str, **params) -> 'State':
        """Add an action to this state."""
        action_call = ActionCall(function=function, params=params)
        self.actions.append(action_call)
        return self

    def add_transition(self, event: str, to_state: str, event_params: Dict[str, Any] = None, condition: Callable = None) -> 'State':
        """Add a transition from this state to another state."""
        transition = StateTransition(
            from_state=self.name,
            to_state=to_state,
            event=event,
            event_params=event_params or {},
            condition=condition
        )
        self.transitions.append(transition)
        return self

    def to_dict(self) -> Dict[str, Any]:
        """Convert state to dictionary for JSON export."""
        return {
            "name": self.name,
            "actions": [action.to_dict() for action in self.actions]
        }

class StrategyManager:
    """
    Main strategy manager that orchestrates state machines.

    This class manages states, transitions, and execution of strategies
    with async event monitoring and action interruption capabilities.
    """

    def __init__(self, name: str = "strategy"):
        self.name = name
        self.states: Dict[str, State] = {}
        self.initial_state: Optional[str] = None
        self.current_state: Optional[str] = None
        self.event_monitor = EventMonitor()
        self.execution_history: List[Dict[str, Any]] = []
        self.is_running = False

    def add_state(self, name: str, actions: List[ActionCall] = None) -> State:
        """
        Add a new state to the strategy.

        Args:
            name: Name of the state
            actions: List of actions to execute in this state

        Returns:
            The created State object
        """
        state = State(name, actions)
        self.states[name] = state

        # Set as initial state if it's the first one
        if self.initial_state is None:
            self.initial_state = name

        return state

    def add_transition(self, from_state: str, event: str, to_state: str,
                      event_params: Dict[str, Any] = None, condition: Callable = None) -> 'StrategyManager':
        """
        Add a transition between states.

        Args:
            from_state: Source state name
            event: Event that triggers the transition
            to_state: Destination state name
            event_params: Parameters for the event
            condition: Optional additional condition function

        Returns:
            Self for method chaining
        """
        if from_state not in self.states:
            raise ValueError(f"State '{from_state}' not found")

        if to_state not in self.states:
            raise ValueError(f"State '{to_state}' not found")

        if event not in EVENT_REGISTRY:
            raise ValueError(f"Event '{event}' not found in registry")

        self.states[from_state].add_transition(event, to_state, event_params, condition)
        return self

    def set_initial_state(self, state_name: str) -> 'StrategyManager':
        """Set the initial state for the strategy."""
        if state_name not in self.states:
            raise ValueError(f"State '{state_name}' not found")

        self.initial_state = state_name
        return self

    async def execute(self, max_iterations: int = 100) -> Dict[str, Any]:
        """
        Execute the strategy starting from the initial state.

        Args:
            max_iterations: Maximum number of state transitions to prevent infinite loops

        Returns:
            Execution summary
        """
        if not self.states:
            raise ValueError("No states defined in strategy")

        if self.initial_state is None:
            raise ValueError("No initial state set")

        self.is_running = True
        self.current_state = self.initial_state
        self.execution_history = []
        iteration = 0

        print(f"Starting strategy execution from state: {self.initial_state}")

        try:
            while self.is_running and iteration < max_iterations:
                iteration += 1
                current_state_obj = self.states[self.current_state]

                print(f"Iteration {iteration}: Executing state '{self.current_state}'")

                # Execute actions in current state
                action_results = await self._execute_state_actions(current_state_obj)

                # Record execution
                self.execution_history.append({
                    "iteration": iteration,
                    "state": self.current_state,
                    "actions": action_results,
                    "timestamp": asyncio.get_event_loop().time()
                })

                # Check for transitions
                next_state = await self._check_transitions(current_state_obj)

                if next_state:
                    print(f"Transitioning to state: {next_state}")
                    self.current_state = next_state
                else:
                    print(f"No transitions available from state '{self.current_state}' - strategy complete")
                    break

            if iteration >= max_iterations:
                print(f"Strategy execution stopped after {max_iterations} iterations")

        except Exception as e:
            print(f"Strategy execution failed: {e}")
            raise
        finally:
            self.is_running = False

        return {
            "status": "completed",
            "iterations": iteration,
            "final_state": self.current_state,
            "history": self.execution_history
        }

    async def _execute_state_actions(self, state: State) -> List[Dict[str, Any]]:
        """Execute all actions in a state."""
        results = []

        for action_call in state.actions:
            if not self.is_running:
                break

            print(f"Executing action: {action_call.function} with params: {action_call.params}")

            try:
                # Get action function from registry
                if action_call.function not in ACTION_REGISTRY:
                    raise ValueError(f"Action '{action_call.function}' not found in registry")

                action_func = ACTION_REGISTRY[action_call.function]

                # Execute action (can be interrupted by events)
                result = await action_func(**action_call.params)
                results.append({
                    "action": action_call.function,
                    "params": action_call.params,
                    "result": result,
                    "status": "completed"
                })

            except asyncio.CancelledError:
                print(f"Action {action_call.function} was interrupted")
                results.append({
                    "action": action_call.function,
                    "params": action_call.params,
                    "result": None,
                    "status": "interrupted"
                })
                break
            except Exception as e:
                print(f"Action {action_call.function} failed: {e}")
                results.append({
                    "action": action_call.function,
                    "params": action_call.params,
                    "result": None,
                    "status": "failed",
                    "error": str(e)
                })

        return results

    async def _check_transitions(self, state: State) -> Optional[str]:
        """Check if any transitions should be triggered from the current state."""
        for transition in state.transitions:
            try:
                # Evaluate the event
                event_result = evaluate_event(transition.event, **transition.event_params)

                # Check additional condition if provided
                if transition.condition and not transition.condition():
                    continue

                if event_result:
                    return transition.to_state

            except Exception as e:
                print(f"Error evaluating transition event {transition.event}: {e}")
                continue

        return None

    def stop(self):
        """Stop the strategy execution."""
        self.is_running = False
        print("Strategy execution stopped")

    def to_json(self, filename: Optional[str] = None) -> str:
        """
        Export the strategy to JSON format.

        Args:
            filename: Optional filename to save the JSON

        Returns:
            JSON string representation of the strategy
        """
        strategy_data = {
            "name": self.name,
            "initial_state": self.initial_state,
            "states": [state.to_dict() for state in self.states.values()],
            "transitions": []
        }

        # Collect all transitions
        for state in self.states.values():
            for transition in state.transitions:
                strategy_data["transitions"].append(transition.to_dict())

        json_str = json.dumps(strategy_data, indent=2)

        if filename:
            with open(filename, 'w') as f:
                f.write(json_str)
            print(f"Strategy exported to {filename}")

        return json_str

    @classmethod
    def from_json(cls, json_str: str) -> 'StrategyManager':
        """
        Create a StrategyManager from JSON representation.

        Args:
            json_str: JSON string representation

        Returns:
            StrategyManager instance
        """
        data = json.loads(json_str)
        manager = cls(data.get("name", "strategy"))

        # Create states
        for state_data in data.get("states", []):
            actions = [ActionCall(**action_data) for action_data in state_data.get("actions", [])]
            manager.add_state(state_data["name"], actions)

        # Add transitions
        for transition_data in data.get("transitions", []):
            manager.add_transition(
                transition_data["from"],
                transition_data["event"],
                transition_data["to"],
                transition_data.get("params", {})
            )

        # Set initial state
        if "initial_state" in data:
            manager.set_initial_state(data["initial_state"])

        return manager

    def get_execution_summary(self) -> Dict[str, Any]:
        """Get a summary of the last execution."""
        if not self.execution_history:
            return {"status": "not_executed"}

        return {
            "status": "executed",
            "total_iterations": len(self.execution_history),
            "final_state": self.current_state,
            "total_actions": sum(len(entry["actions"]) for entry in self.execution_history),
            "execution_time": self.execution_history[-1]["timestamp"] - self.execution_history[0]["timestamp"] if len(self.execution_history) > 1 else 0
        }

    def reset(self):
        """Reset the strategy to initial state."""
        self.current_state = self.initial_state
        self.execution_history = []
        self.is_running = False
        reset_simulation_state()
        print("Strategy reset to initial state")

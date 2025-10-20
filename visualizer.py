"""
Graphical visualization tools for Eurobot strategies.

This module provides functions to generate visual representations
of state machines using graphviz.
"""

import os
from typing import Dict, List, Optional, Any
from graphviz import Digraph
from strategy_manager import StrategyManager, State, StateTransition

class StrategyVisualizer:
    """Handles visualization of strategy state machines."""

    def __init__(self):
        self.colors = {
            'initial': '#90EE90',      # Light green
            'state': '#87CEEB',        # Sky blue
            'final': '#FFB6C1',        # Light pink
            'transition': '#000000',   # Black
            'event': '#FF6347',        # Tomato
            'action': '#4169E1'        # Royal blue
        }

    def generate_graph(self, strategy: StrategyManager,
                      filename: Optional[str] = None,
                      format: str = 'png',
                      view: bool = False) -> Digraph:
        """
        Generate a graphviz diagram for the strategy.

        Args:
            strategy: StrategyManager instance to visualize
            filename: Optional filename (without extension)
            format: Output format ('png', 'pdf', 'svg', etc.)
            view: Whether to open the generated file

        Returns:
            Digraph object
        """
        # Create directed graph
        dot = Digraph(comment=f'Strategy: {strategy.name}')
        dot.attr(rankdir='TB', size='12,8')
        dot.attr('node', shape='box', style='rounded,filled', fontname='Arial')
        dot.attr('edge', fontname='Arial', fontsize='10')

        # Add states
        for state_name, state in strategy.states.items():
            self._add_state_node(dot, state, strategy.initial_state)

        # Add transitions
        for state in strategy.states.values():
            for transition in state.transitions:
                self._add_transition_edge(dot, transition)

        # Add execution info if available
        if strategy.execution_history:
            self._add_execution_info(dot, strategy)

        # Render the graph
        if filename:
            dot.render(filename, format=format, cleanup=True, view=view)
            print(f"Strategy visualization saved as {filename}.{format}")

        return dot

    def _add_state_node(self, dot: Digraph, state: State, initial_state: Optional[str]):
        """Add a state node to the graph."""
        # Determine node color
        if state.name == initial_state:
            color = self.colors['initial']
            label = f"START\\n{state.name}"
        else:
            color = self.colors['state']
            label = state.name

        # Add actions to label
        if state.actions:
            action_names = [action.function for action in state.actions]
            label += f"\\nActions: {', '.join(action_names)}"

        # Add node
        dot.node(state.name, label=label, fillcolor=color)

    def _add_transition_edge(self, dot: Digraph, transition: StateTransition):
        """Add a transition edge to the graph."""
        # Create edge label
        label = f"Event: {transition.event}"

        # Add event parameters if any
        if transition.event_params:
            params_str = ', '.join([f"{k}={v}" for k, v in transition.event_params.items()])
            label += f"\\n({params_str})"

        # Add edge
        dot.edge(
            transition.from_state,
            transition.to_state,
            label=label,
            color=self.colors['event'],
            fontcolor=self.colors['event']
        )

    def _add_execution_info(self, dot: Digraph, strategy: StrategyManager):
        """Add execution information to the graph."""
        if not strategy.execution_history:
            return

        # Add execution summary as a subgraph
        with dot.subgraph(name='execution_info') as exec_info:
            exec_info.attr(style='filled', color='lightgray', label='Execution Summary')

            summary = strategy.get_execution_summary()
            exec_text = f"Total Iterations: {summary.get('total_iterations', 0)}\\n"
            exec_text += f"Total Actions: {summary.get('total_actions', 0)}\\n"
            exec_text += f"Final State: {summary.get('final_state', 'N/A')}\\n"
            exec_text += f"Execution Time: {summary.get('execution_time', 0):.2f}s"

            exec_info.node('exec_summary', label=exec_text, shape='plaintext')

    def generate_action_flow_diagram(self, strategy: StrategyManager,
                                   filename: Optional[str] = None,
                                   format: str = 'png') -> Digraph:
        """
        Generate a detailed action flow diagram showing action sequences.

        Args:
            strategy: StrategyManager instance
            filename: Optional filename (without extension)
            format: Output format

        Returns:
            Digraph object
        """
        dot = Digraph(comment=f'Action Flow: {strategy.name}')
        dot.attr(rankdir='LR', size='16,10')
        dot.attr('node', shape='box', style='filled', fontname='Arial')

        # Create nodes for each action
        action_nodes = {}
        node_counter = 0

        for state_name, state in strategy.states.items():
            for i, action in enumerate(state.actions):
                node_id = f"{state_name}_action_{i}"
                action_nodes[node_id] = {
                    'state': state_name,
                    'action': action,
                    'index': i
                }

                # Create action label
                action_label = f"{action.function}\\n{state_name}"
                if action.params:
                    params_str = ', '.join([f"{k}={v}" for k, v in action.params.items()])
                    action_label += f"\\n({params_str})"

                dot.node(node_id, label=action_label, fillcolor=self.colors['action'])

        # Connect actions within states
        for state_name, state in strategy.states.items():
            for i in range(len(state.actions) - 1):
                current_id = f"{state_name}_action_{i}"
                next_id = f"{state_name}_action_{i + 1}"
                dot.edge(current_id, next_id, style='solid', color='blue')

        # Connect actions between states via transitions
        for state in strategy.states.values():
            for transition in state.transitions:
                if state.actions:  # Only if source state has actions
                    last_action_id = f"{state.name}_action_{len(state.actions) - 1}"

                    # Find first action in target state
                    target_state = strategy.states[transition.to_state]
                    if target_state.actions:
                        first_action_id = f"{transition.to_state}_action_0"
                        dot.edge(last_action_id, first_action_id,
                               label=f"Event: {transition.event}",
                               style='dashed', color='red')

        if filename:
            dot.render(filename, format=format, cleanup=True)
            print(f"Action flow diagram saved as {filename}.{format}")

        return dot

    def generate_timeline_diagram(self, strategy: StrategyManager,
                                filename: Optional[str] = None,
                                format: str = 'png') -> Digraph:
        """
        Generate a timeline diagram showing execution history.

        Args:
            strategy: StrategyManager instance
            filename: Optional filename (without extension)
            format: Output format

        Returns:
            Digraph object
        """
        if not strategy.execution_history:
            print("No execution history available for timeline diagram")
            return Digraph()

        dot = Digraph(comment=f'Execution Timeline: {strategy.name}')
        dot.attr(rankdir='TB', size='16,12')
        dot.attr('node', shape='box', style='filled', fontname='Arial')

        # Create timeline nodes
        for i, entry in enumerate(strategy.execution_history):
            node_id = f"iteration_{i}"

            # Create iteration label
            label = f"Iteration {entry['iteration']}\\n"
            label += f"State: {entry['state']}\\n"
            label += f"Actions: {len(entry['actions'])}"

            # Add action details
            for j, action_result in enumerate(entry['actions']):
                status_color = {
                    'completed': 'green',
                    'interrupted': 'orange',
                    'failed': 'red'
                }.get(action_result['status'], 'gray')

                label += f"\\n{j+1}. {action_result['action']} ({action_result['status']})"

            dot.node(node_id, label=label, fillcolor='lightblue')

            # Connect to next iteration
            if i < len(strategy.execution_history) - 1:
                next_id = f"iteration_{i + 1}"
                dot.edge(node_id, next_id, style='solid', color='black')

        if filename:
            dot.render(filename, format=format, cleanup=True)
            print(f"Timeline diagram saved as {filename}.{format}")

        return dot

def visualize_strategy(strategy: StrategyManager,
                      output_dir: str = "visualizations",
                      formats: List[str] = ['png', 'svg']) -> Dict[str, str]:
    """
    Generate multiple visualizations for a strategy.

    Args:
        strategy: StrategyManager instance
        output_dir: Directory to save visualizations
        formats: List of output formats

    Returns:
        Dictionary mapping visualization type to filename
    """
    # Create output directory
    os.makedirs(output_dir, exist_ok=True)

    visualizer = StrategyVisualizer()
    generated_files = {}

    # Generate main state machine diagram
    for fmt in formats:
        filename = os.path.join(output_dir, f"{strategy.name}_state_machine")
        visualizer.generate_graph(strategy, filename, fmt)
        generated_files['state_machine'] = f"{filename}.{fmt}"

    # Generate action flow diagram
    for fmt in formats:
        filename = os.path.join(output_dir, f"{strategy.name}_action_flow")
        visualizer.generate_action_flow_diagram(strategy, filename, fmt)
        generated_files['action_flow'] = f"{filename}.{fmt}"

    # Generate timeline if execution history exists
    if strategy.execution_history:
        for fmt in formats:
            filename = os.path.join(output_dir, f"{strategy.name}_timeline")
            visualizer.generate_timeline_diagram(strategy, filename, fmt)
            generated_files['timeline'] = f"{filename}.{fmt}"

    return generated_files

def quick_visualize(strategy: StrategyManager, filename: str = "strategy") -> str:
    """
    Quick visualization function for simple use cases.

    Args:
        strategy: StrategyManager instance
        filename: Base filename for output

    Returns:
        Path to generated PNG file
    """
    visualizer = StrategyVisualizer()
    dot = visualizer.generate_graph(strategy, filename, 'png', view=True)
    return f"{filename}.png"

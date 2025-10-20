"""
Action functions for Eurobot strategy management.

This module defines standard action functions that can be used in robot strategies.
Each action is a function that can be interrupted by events during execution.
"""

import asyncio
from typing import Any, Dict, List, Callable, Optional
from functools import wraps

# Registry for action functions
ACTION_REGISTRY: Dict[str, Callable] = {}

def action(name: str = None):
    """
    Decorator to register action functions.

    Args:
        name: Optional name for the action. If not provided, uses function name.
    """
    def decorator(func: Callable) -> Callable:
        action_name = name or func.__name__
        ACTION_REGISTRY[action_name] = func

        @wraps(func)
        async def wrapper(*args, **kwargs):
            """Wrapper that makes actions interruptible."""
            try:
                return await func(*args, **kwargs)
            except asyncio.CancelledError:
                # Action was interrupted by an event
                print(f"Action {action_name} was interrupted")
                raise
        return wrapper
    return decorator

# Global state for simulation (can be overridden by actual hardware)
_simulation_state = {
    "position": (0, 0),
    "target_position": None,
    "is_moving": False,
    "action_in_progress": None,
    "obstacles": []
}

@action("move_toward")
async def move_toward(position: tuple) -> Dict[str, Any]:
    """
    Déplace le robot vers la position donnée.

    Args:
        position: Tuple (x, y) de la position cible

    Returns:
        Dict avec le statut du mouvement
    """
    print(f"Moving toward position {position}")
    _simulation_state["target_position"] = position
    _simulation_state["is_moving"] = True
    _simulation_state["action_in_progress"] = "move_toward"

    # Simulate movement time (can be interrupted)
    await asyncio.sleep(2.0)  # Simulated movement time

    _simulation_state["position"] = position
    _simulation_state["is_moving"] = False
    _simulation_state["action_in_progress"] = None

    return {
        "status": "completed",
        "position": position,
        "message": f"Reached position {position}"
    }

@action("perform_action")
async def perform_action(action_name: str, **params) -> Dict[str, Any]:
    """
    Exécute une action spécifique (grab, release, etc.).

    Args:
        action_name: Nom de l'action à exécuter
        **params: Paramètres additionnels pour l'action

    Returns:
        Dict avec le statut de l'action
    """
    print(f"Performing action: {action_name} with params: {params}")
    _simulation_state["action_in_progress"] = action_name

    # Simulate action execution time
    await asyncio.sleep(1.0)

    _simulation_state["action_in_progress"] = None

    return {
        "status": "completed",
        "action": action_name,
        "message": f"Action {action_name} completed"
    }

@action("wait")
async def wait(seconds: float) -> Dict[str, Any]:
    """
    Attend pendant le nombre de secondes spécifié.

    Args:
        seconds: Nombre de secondes à attendre

    Returns:
        Dict avec le statut de l'attente
    """
    print(f"Waiting for {seconds} seconds")
    _simulation_state["action_in_progress"] = "wait"

    await asyncio.sleep(seconds)

    _simulation_state["action_in_progress"] = None

    return {
        "status": "completed",
        "duration": seconds,
        "message": f"Waited for {seconds} seconds"
    }

@action("set_speed")
async def set_speed(speed: float) -> Dict[str, Any]:
    """
    Définit la vitesse du robot.

    Args:
        speed: Vitesse en unités par seconde

    Returns:
        Dict avec le statut de la configuration
    """
    print(f"Setting speed to {speed}")

    return {
        "status": "completed",
        "speed": speed,
        "message": f"Speed set to {speed}"
    }

@action("rotate")
async def rotate(angle: float) -> Dict[str, Any]:
    """
    Fait tourner le robot d'un angle donné.

    Args:
        angle: Angle de rotation en degrés

    Returns:
        Dict avec le statut de la rotation
    """
    print(f"Rotating by {angle} degrees")
    _simulation_state["action_in_progress"] = "rotate"

    # Simulate rotation time
    await asyncio.sleep(0.5)

    _simulation_state["action_in_progress"] = None

    return {
        "status": "completed",
        "angle": angle,
        "message": f"Rotated by {angle} degrees"
    }

def get_action_registry() -> Dict[str, Callable]:
    """Retourne le registre des actions disponibles."""
    return ACTION_REGISTRY.copy()

def get_simulation_state() -> Dict[str, Any]:
    """Retourne l'état actuel de la simulation."""
    return _simulation_state.copy()

def reset_simulation_state():
    """Remet à zéro l'état de la simulation."""
    global _simulation_state
    _simulation_state = {
        "position": (0, 0),
        "target_position": None,
        "is_moving": False,
        "action_in_progress": None,
        "obstacles": []
    }

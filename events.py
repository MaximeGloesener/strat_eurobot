"""
Event functions for Eurobot strategy management.

This module defines event functions that can interrupt actions and trigger state transitions.
Events are evaluated asynchronously and can interrupt ongoing actions.
"""

import asyncio
from typing import Any, Dict, List, Callable, Optional, Tuple
from functools import wraps
from actions import get_simulation_state

# Registry for event functions
EVENT_REGISTRY: Dict[str, Callable] = {}

def event(name: str = None):
    """
    Decorator to register event functions.

    Args:
        name: Optional name for the event. If not provided, uses function name.
    """
    def decorator(func: Callable) -> Callable:
        event_name = name or func.__name__
        EVENT_REGISTRY[event_name] = func
        return func
    return decorator

@event("lecture_position_ax")
def lecture_position_ax() -> float:
    """
    Retourne la position actuelle de l'axe X.

    Returns:
        Position X actuelle
    """
    state = get_simulation_state()
    return state["position"][0]

@event("lecture_position_ay")
def lecture_position_ay() -> float:
    """
    Retourne la position actuelle de l'axe Y.

    Returns:
        Position Y actuelle
    """
    state = get_simulation_state()
    return state["position"][1]

@event("obstacle_found")
def obstacle_found() -> Tuple[bool, Optional[Tuple[float, float]], Optional[float]]:
    """
    Retourne la position et la taille de l'obstacle détecté.

    Returns:
        Tuple (obstacle_detected, position, size)
    """
    state = get_simulation_state()
    obstacles = state["obstacles"]

    if obstacles:
        # Return first obstacle found
        obstacle = obstacles[0]
        return True, obstacle["position"], obstacle["size"]

    return False, None, None

@event("position_reached")
def position_reached(tolerance: float = 5.0) -> bool:
    """
    Vérifie si la position cible est atteinte.

    Args:
        tolerance: Tolérance en unités pour considérer la position atteinte

    Returns:
        True si la position est atteinte, False sinon
    """
    state = get_simulation_state()
    current_pos = state["position"]
    target_pos = state["target_position"]

    if target_pos is None:
        return False

    # Calculate distance
    distance = ((current_pos[0] - target_pos[0])**2 + (current_pos[1] - target_pos[1])**2)**0.5

    return distance <= tolerance

@event("when_ax_reached_position")
def when_ax_reached_position(target_position: Tuple[float, float], tolerance: float = 5.0) -> bool:
    """
    Event déclenché lorsque l'axe atteint une position donnée.

    Args:
        target_position: Position cible (x, y)
        tolerance: Tolérance en unités

    Returns:
        True si la position est atteinte
    """
    state = get_simulation_state()
    current_pos = state["position"]

    # Calculate distance
    distance = ((current_pos[0] - target_position[0])**2 + (current_pos[1] - target_position[1])**2)**0.5

    return distance <= tolerance

@event("timer_elapsed")
def timer_elapsed(seconds: float, start_time: Optional[float] = None) -> bool:
    """
    Retourne True lorsque le temps indiqué est écoulé.

    Args:
        seconds: Nombre de secondes à attendre
        start_time: Temps de début (si None, utilise le temps actuel)

    Returns:
        True si le temps est écoulé
    """
    import time

    if start_time is None:
        # This is a simple implementation - in practice, you'd want to track
        # start times per timer instance
        return False

    return time.time() - start_time >= seconds

@event("action_completed")
def action_completed(action_name: str) -> bool:
    """
    Vérifie si une action spécifique est terminée.

    Args:
        action_name: Nom de l'action à vérifier

    Returns:
        True si l'action est terminée
    """
    state = get_simulation_state()
    return state["action_in_progress"] != action_name

@event("is_moving")
def is_moving() -> bool:
    """
    Vérifie si le robot est en mouvement.

    Returns:
        True si le robot bouge
    """
    state = get_simulation_state()
    return state["is_moving"]

@event("battery_low")
def battery_low(threshold: float = 20.0) -> bool:
    """
    Vérifie si la batterie est faible.

    Args:
        threshold: Seuil de batterie faible en pourcentage

    Returns:
        True si la batterie est faible
    """
    # Simulation - in practice, this would read actual battery level
    import random
    battery_level = random.uniform(0, 100)
    return battery_level < threshold

@event("sensor_triggered")
def sensor_triggered(sensor_name: str) -> bool:
    """
    Vérifie si un capteur spécifique est déclenché.

    Args:
        sensor_name: Nom du capteur

    Returns:
        True si le capteur est déclenché
    """
    # Simulation - in practice, this would read actual sensor state
    import random
    return random.random() < 0.1  # 10% chance of being triggered

class EventMonitor:
    """
    Classe pour surveiller les événements de manière asynchrone.
    """

    def __init__(self):
        self._monitoring = False
        self._event_tasks: Dict[str, asyncio.Task] = {}
        self._event_callbacks: Dict[str, List[Callable]] = {}

    async def start_monitoring(self, events: List[Dict[str, Any]]):
        """
        Démarre la surveillance des événements.

        Args:
            events: Liste des événements à surveiller avec leurs paramètres
        """
        self._monitoring = True

        for event_config in events:
            event_name = event_config["name"]
            params = event_config.get("params", {})
            callback = event_config.get("callback")

            if event_name in EVENT_REGISTRY:
                task = asyncio.create_task(
                    self._monitor_event(event_name, params, callback)
                )
                self._event_tasks[event_name] = task

    async def stop_monitoring(self):
        """Arrête la surveillance des événements."""
        self._monitoring = False

        # Cancel all monitoring tasks
        for task in self._event_tasks.values():
            task.cancel()

        self._event_tasks.clear()

    async def _monitor_event(self, event_name: str, params: Dict[str, Any], callback: Optional[Callable]):
        """Surveille un événement spécifique."""
        event_func = EVENT_REGISTRY[event_name]

        while self._monitoring:
            try:
                # Evaluate the event
                result = event_func(**params)

                if result and callback:
                    # Event triggered, call callback
                    await callback(event_name, result)

                # Small delay to prevent excessive CPU usage
                await asyncio.sleep(0.1)

            except asyncio.CancelledError:
                break
            except Exception as e:
                print(f"Error monitoring event {event_name}: {e}")
                await asyncio.sleep(0.1)

    def add_event_callback(self, event_name: str, callback: Callable):
        """Ajoute un callback pour un événement."""
        if event_name not in self._event_callbacks:
            self._event_callbacks[event_name] = []
        self._event_callbacks[event_name].append(callback)

def get_event_registry() -> Dict[str, Callable]:
    """Retourne le registre des événements disponibles."""
    return EVENT_REGISTRY.copy()

def evaluate_event(event_name: str, **params) -> Any:
    """
    Évalue un événement avec les paramètres donnés.

    Args:
        event_name: Nom de l'événement
        **params: Paramètres pour l'événement

    Returns:
        Résultat de l'évaluation de l'événement
    """
    if event_name not in EVENT_REGISTRY:
        raise ValueError(f"Event {event_name} not found in registry")

    event_func = EVENT_REGISTRY[event_name]
    return event_func(**params)

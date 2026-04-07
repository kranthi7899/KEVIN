"""KevinSessionState — the LangGraph session state for orchestrating ingestion."""

from typing import Any, TypedDict
from kevin.models import Event, MemoryUnit


class KevinSessionState(TypedDict, total=False):
    """
    Shared state across a Kevin ingestion session.
    Passed through LangGraph nodes, accumulating data.
    """

    # Session identity
    session_id: str
    domain: str

    # Structural position (path integration)
    g_current: list[float]  # current position in g-space (64-dim)
    g_history: list[list[float]]  # full trajectory this session

    # Events and Memory Units processed
    events: list[Event]  # Events extracted so far
    memory_units: list[str]  # MU IDs created this session
    memory_unit_objects: list[MemoryUnit]  # Full MU objects

    # EGO State for comparison
    ego_state_snapshot: dict[str, Any]  # EGO State at session start

    # Tracking
    prediction_errors: list[float]  # running prediction error log
    processed_signals_count: int  # how many signals processed

    # Error handling
    errors: list[str]  # any errors encountered


def initialize_session_state(session_id: str, domain: str) -> KevinSessionState:
    """Create a fresh session state."""
    return {
        "session_id": session_id,
        "domain": domain,
        "g_current": [],  # Will be initialized in pipeline
        "g_history": [],
        "events": [],
        "memory_units": [],
        "memory_unit_objects": [],
        "ego_state_snapshot": {},
        "prediction_errors": [],
        "processed_signals_count": 0,
        "errors": [],
    }

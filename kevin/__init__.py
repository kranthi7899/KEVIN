"""
Kevin — an artificial hippocampus for personal cognitive mapping.
Captures how you know, not what you know.
"""

__version__ = "0.1.0"

from kevin.config import (
    PROJECT_ROOT,
    DATA_DIR,
    CHROMA_DIR,
    REFERENCE_GRAPHS_DIR,
    SESSIONS_DIR,
    DB_PATH,
)
from kevin.models import (
    Signal,
    Event,
    Trace,
    MemoryUnit,
    Thread,
    EGOState,
    ReferenceModel,
)

__all__ = [
    "PROJECT_ROOT",
    "DATA_DIR",
    "CHROMA_DIR",
    "REFERENCE_GRAPHS_DIR",
    "SESSIONS_DIR",
    "DB_PATH",
    "Signal",
    "Event",
    "Trace",
    "MemoryUnit",
    "Thread",
    "EGOState",
    "ReferenceModel",
]

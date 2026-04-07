"""Thread — trajectory of Memory Units that belong together."""

from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any
import uuid


@dataclass
class TrajectoryMatch:
    """A match between two g-trajectories using DTW."""

    trajectory_id: str
    session_id: str
    domain: str
    dtw_distance: float
    mu_ids_in_match: list[str] = field(default_factory=list)  # MU IDs in the matching trajectory
    timestamp_of_trajectory: datetime = field(default_factory=lambda: datetime.now(timezone.utc))


@dataclass
class Thread:
    """
    Thread — trajectory of MUs that belong together by structural shape, direction, origin.
    Forms automatically by comparing g_trajectories across sessions using DTW.
    """

    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    domain: str = ""
    mu_ids: list[str] = field(default_factory=list)  # MU IDs in this thread, in order

    # Trajectory info
    g_trajectory_shape: list[list[float]] = field(
        default_factory=list
    )  # the canonical g-trajectory shape
    trajectory_matches: list[TrajectoryMatch] = field(
        default_factory=list
    )  # other sessions matching this shape

    # Metadata
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    session_count: int = 0  # how many sessions have traversed this thread
    mu_count: int = 0  # how many MUs in this thread

    # Pattern info
    pattern_description: str = ""  # what kind of pattern is this?
    pattern_strength: float = 0.5  # 0.0 - 1.0, how consistent is the pattern?
    cross_domain: bool = False  # does this thread span multiple domains?

    def add_match(self, match: TrajectoryMatch) -> None:
        """Add a trajectory match to this thread."""
        self.trajectory_matches.append(match)
        self.session_count = len(set(m.session_id for m in self.trajectory_matches))
        self.updated_at = datetime.now(timezone.utc)

    def get_mu_count(self) -> int:
        """Get number of unique MUs in this thread."""
        return len(set(self.mu_ids))

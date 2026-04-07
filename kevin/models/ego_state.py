"""EGO State — the slow-updating cognitive fingerprint of the user."""

from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum
from typing import Any


class EGOWarmth(str, Enum):
    """How much signal has Kevin accumulated?"""
    COLD = "cold"  # little Signal
    WARMING = "warming"  # accumulating
    WARM = "warm"  # enough to be personally calibrated


@dataclass
class DomainProfile:
    """User's engagement with a specific domain."""

    domain: str
    mu_count: int = 0
    depth_distribution: dict[str, int] = field(default_factory=dict)  # depth -> count
    knowledge_types: dict[str, int] = field(default_factory=dict)  # knowledge_type -> count
    avg_prediction_error: float = 0.5  # average prediction error in this domain
    trajectory_count: int = 0  # how many distinct g_trajectories
    last_engagement: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    gaps: list[str] = field(default_factory=list)  # identified knowledge gaps
    strengths: list[str] = field(default_factory=list)  # identified strengths


@dataclass
class EGOState:
    """
    EGO State — the slowly evolving cognitive fingerprint.
    This is the W_action analogue from TEM: domain-agnostic, generalizes across all domains.
    Updates asynchronously, not on every MU.
    """

    user_id: str = ""

    # Cognitive profile (slow — W_action analogue)
    learning_patterns: list[dict[str, Any]] = field(
        default_factory=list
    )  # recurring structural patterns
    cognitive_signatures: list[dict[str, Any]] = field(
        default_factory=list
    )  # trajectory shapes that repeat
    approach_tendencies: dict[str, str] = field(
        default_factory=dict
    )  # e.g., "seeks_analogies_first", "requires_examples"

    # Domain depth map
    domains: dict[str, DomainProfile] = field(default_factory=dict)

    # Evolution history
    version: int = 1
    last_evolution: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    evolution_triggers: list[str] = field(default_factory=list)  # what caused evolutions
    mu_count_at_last_evolution: int = 0

    # Cold/Warm state
    warmth: EGOWarmth = EGOWarmth.COLD
    warmth_threshold: int = 5  # MU count needed to transition
    total_mu_count: int = 0

    # Narrative
    narrative: str = ""  # human-readable summary of who this learner is

    def should_evolve(self, current_mu_count: int, threshold: int = 10) -> bool:
        """Should we evolve the EGO State?"""
        return current_mu_count - self.mu_count_at_last_evolution >= threshold

    def update_warmth(self) -> None:
        """Update warmth based on MU count."""
        if self.total_mu_count < self.warmth_threshold:
            self.warmth = EGOWarmth.COLD
        elif self.total_mu_count < self.warmth_threshold * 2:
            self.warmth = EGOWarmth.WARMING
        else:
            self.warmth = EGOWarmth.WARM

    def add_domain_profile(self, domain: str) -> None:
        """Initialize a new domain profile."""
        if domain not in self.domains:
            self.domains[domain] = DomainProfile(domain=domain)

    def get_domain_profile(self, domain: str) -> DomainProfile | None:
        """Get profile for a domain."""
        return self.domains.get(domain)

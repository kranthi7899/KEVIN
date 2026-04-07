"""Memory Unit — the core persistent unit, with TEM-augmented factorized representation."""

from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum
from typing import Any, Literal
import uuid


class KnowledgeType(str, Enum):
    """Types of knowledge captured in a Memory Unit."""
    DECLARATIVE = "declarative"  # "what" knowledge
    PROCEDURAL = "procedural"  # "how" knowledge
    CONCEPTUAL = "conceptual"  # understanding of relationships
    METACOGNITIVE = "metacognitive"  # knowledge about own thinking


class DepthSignal(str, Enum):
    """How deeply the user understands this concept."""
    SURFACE = "surface"  # verbatim copy, no user voice
    WORKING = "working"  # user's words, some structure imposed
    DEEP = "deep"  # analogies, confident compression, own terms
    GENERATIVE = "generative"  # can apply and extend to new domains


@dataclass
class MemoryUnitRelation:
    """A typed relation from this MU to another."""

    target_mu_id: str
    relation_type: Literal[
        "extends", "contradicts", "supports", "questions", "answers", "precedes", "follows"
    ]
    strength: float = 1.0  # 0.0 - 1.0 confidence


@dataclass
class MemoryUnit:
    """
    Memory Unit — smallest permanently stored unit.
    TEM-augmented: includes factorized g (structural) and x (sensory) vectors,
    then conjunctively bound into p (hippocampal) vector.
    """

    # Identity
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    event_id: str = ""  # which Event produced this MU
    session_id: str = ""  # which session is this from

    # Factorized representation (TEM core)
    g_vector: list[float] = field(default_factory=list)  # 64-dim structural (node2vec)
    x_vector: list[float] = field(default_factory=list)  # 1536-dim content (Claude embedding)
    p_vector: list[float] = field(default_factory=list)  # 1600-dim conjunctive binding

    # Trajectory context (splitter cell analogue)
    g_trajectory_at_formation: list[list[float]] = field(
        default_factory=list
    )  # session g_history up to this point
    arrival_direction: str = ""  # which conceptual path led here

    # Kevin canonical fields
    source: str = "notes"
    source_content: str = ""  # original signal content
    domain: str = ""
    subdomain: str = ""
    knowledge_type: KnowledgeType = KnowledgeType.CONCEPTUAL
    intent: str = ""  # what was the user trying to do
    depth_signal: DepthSignal = DepthSignal.WORKING
    confidence_user: float = 0.5  # user's apparent confidence from Trace
    confidence_reference: float = 0.5  # Reference Model's assessment
    prediction_error: float = 0.5  # divergence from User Model to Reference Model
    narrative_position: str = ""  # where in learning arc (MANDATORY)

    # Relations to other MUs
    relations: list[MemoryUnitRelation] = field(default_factory=list)

    # Temporal
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    version: int = 1

    # Reference Model anchor
    concept_node_id: str = ""  # which node in Reference Model graph this anchors to

    # Backward compat with existing prototype
    user_representation: str = ""  # the core statement about user's understanding
    relations_old: list = field(default_factory=list)  # old format

    @property
    def is_high_salience(self) -> bool:
        """Should this MU be promoted to persistent storage?"""
        # High salience if: high prediction error, deep engagement, or high confidence divergence
        return (
            self.prediction_error > 0.6
            or self.depth_signal == DepthSignal.DEEP
            or abs(self.confidence_user - self.confidence_reference) > 0.4
        )

    def __post_init__(self):
        """Set user_representation if not already set."""
        if not self.user_representation and self.narrative_position:
            self.user_representation = self.narrative_position

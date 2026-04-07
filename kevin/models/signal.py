"""Signal, Event, Trace — the input layer of Kevin."""

from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum
from typing import Any, Literal
import uuid


class SourceType(str, Enum):
    """Types of Signal sources."""
    TEXT = "text"
    CONVERSATION = "conversation"
    CODE = "code"
    LECTURE = "lecture"
    PHENOMENA = "phenomena"


class EventType(str, Enum):
    """Types of cognitive Events."""
    INSIGHT = "insight"
    CONFUSION = "confusion"
    CORRECTION = "correction"
    QUESTION = "question"
    SYNTHESIS = "synthesis"
    APPLICATION = "application"
    UNKNOWN = "unknown"


class EngagementDepth(str, Enum):
    """How deeply the user engaged with the material."""
    SURFACE = "surface"
    WORKING = "working"
    DEEP = "deep"
    GENERATIVE = "generative"


@dataclass
class Signal:
    """Raw unprocessed input from any source."""

    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    source_type: SourceType = SourceType.TEXT
    source_path: str = ""  # file path, URL, or session ID
    raw_content: str = ""  # the actual content
    timestamp: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    metadata: dict[str, Any] = field(default_factory=dict)  # source-specific


@dataclass
class Trace:
    """Metadata on an Event: hedging language, questions, corrections, time, confidence."""

    hedging_markers: list[str] = field(default_factory=list)  # "maybe", "I think", "not sure"
    questions_asked: list[str] = field(default_factory=list)  # explicit questions
    corrections_made: list[str] = field(default_factory=list)  # self-corrections, backtracking
    confidence_level: float = 0.5  # 0.0 - 1.0 from linguistic markers
    engagement_depth: EngagementDepth = EngagementDepth.WORKING
    time_spent_estimate: float | None = None  # seconds, if detectable

    @property
    def is_high_confidence(self) -> bool:
        """Is the user confident?"""
        return self.confidence_level > 0.7

    @property
    def is_low_confidence(self) -> bool:
        """Is the user uncertain?"""
        return self.confidence_level < 0.4


@dataclass
class Event:
    """Discrete unit of cognitive engagement extracted from a Signal."""

    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    signal_id: str = ""  # which Signal this came from
    content: str = ""  # the extracted cognitive engagement
    event_type: EventType = EventType.UNKNOWN
    boundary_reason: str = ""  # why Persona detected this as an Event boundary
    trace: Trace = field(default_factory=Trace)
    timestamp: datetime = field(default_factory=lambda: datetime.now(timezone.utc))

    def __post_init__(self):
        """Ensure trace is initialized if None."""
        if self.trace is None:
            self.trace = Trace()

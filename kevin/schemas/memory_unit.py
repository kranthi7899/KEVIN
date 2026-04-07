from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Literal
import uuid


@dataclass
class MemoryUnit:
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    timestamp: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    source: str = "notes"
    source_content: str = ""
    domain: str = ""
    knowledge_type: Literal["concept", "process", "question", "insight", "reflection"] = "concept"
    user_representation: str = ""
    depth_signal: Literal["surface", "engaged", "deep"] = "surface"
    relations: list = field(default_factory=list)

"""
TraceExtractor — converts raw JSON trace data from Persona output
into structured Trace dataclasses.
"""

from kevin.models.signal import EngagementDepth, Trace


def extract_trace(raw: dict) -> Trace:
    """Convert raw JSON trace dict → Trace dataclass."""
    depth_str = raw.get("engagement_depth", "working")
    try:
        depth = EngagementDepth(depth_str)
    except ValueError:
        depth = EngagementDepth.WORKING

    confidence = float(raw.get("confidence_level", 0.5))
    confidence = max(0.0, min(1.0, confidence))  # clamp to [0, 1]

    return Trace(
        hedging_markers=raw.get("hedging_markers", []),
        questions_asked=raw.get("questions_asked", []),
        corrections_made=raw.get("corrections_made", []),
        confidence_level=confidence,
        engagement_depth=depth,
    )

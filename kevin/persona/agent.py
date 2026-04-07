"""
PersonaAgent — Kevin's sensory layer.
Takes a Signal, types it, detects Events, extracts Traces.
Does NOT interpret. EGO interprets.
"""

from __future__ import annotations

import json
import re
from pathlib import Path

import anthropic
from dotenv import load_dotenv

load_dotenv(Path(__file__).parent.parent.parent / ".env")

from kevin.config import ANTHROPIC_API_KEY, MODEL_PERSONA
from kevin.models.signal import Event, EventType, Signal, SourceType, Trace
from kevin.persona.prompts import load_event_detection_prompt, load_signal_typing_prompt
from kevin.persona.trace_extractor import extract_trace

_client = None


def _get_client() -> anthropic.Anthropic:
    global _client
    if _client is None:
        _client = anthropic.Anthropic(api_key=ANTHROPIC_API_KEY)
    return _client


def _parse_json(raw: str) -> list | dict:
    raw = raw.strip()
    raw = re.sub(r"^```json\s*", "", raw)
    raw = re.sub(r"\s*```$", "", raw)
    return json.loads(raw)


class PersonaAgent:
    """
    Sensory layer between Signal and EGO.
    Filters noise, types Signal by modality, detects Event boundaries,
    attaches minimal Trace metadata.
    """

    def __init__(self):
        self.client = _get_client()

    def type_signal(self, signal: Signal) -> SourceType:
        """Classify the Signal type using Claude Haiku."""
        # Use a preview of the content for typing (first 1500 chars is enough)
        preview = signal.raw_content[:1500]
        prompt = load_signal_typing_prompt(preview)

        response = self.client.messages.create(
            model=MODEL_PERSONA,
            max_tokens=256,
            messages=[{"role": "user", "content": prompt}],
        )

        raw = response.content[0].text
        try:
            data = _parse_json(raw)
            return SourceType(data.get("source_type", "text"))
        except (json.JSONDecodeError, ValueError):
            return SourceType.TEXT

    def detect_events(self, signal: Signal) -> list[Event]:
        """
        Main Persona method: takes a Signal → returns list[Event] with Traces.
        Splits long content into chunks to stay within token limits.
        """
        chunks = self._chunk(signal.raw_content, max_chars=4000)
        all_events: list[Event] = []

        for chunk in chunks:
            prompt = load_event_detection_prompt(chunk)

            response = self.client.messages.create(
                model=MODEL_PERSONA,
                max_tokens=2048,
                messages=[{"role": "user", "content": prompt}],
            )

            raw = response.content[0].text
            try:
                raw_events = _parse_json(raw)
                if not isinstance(raw_events, list):
                    continue
            except json.JSONDecodeError:
                continue

            for raw_event in raw_events:
                try:
                    event_type_str = raw_event.get("event_type", "unknown")
                    try:
                        event_type = EventType(event_type_str)
                    except ValueError:
                        event_type = EventType.UNKNOWN

                    trace = extract_trace(raw_event.get("trace", {}))

                    event = Event(
                        signal_id=signal.id,
                        content=raw_event.get("content", ""),
                        event_type=event_type,
                        boundary_reason=raw_event.get("boundary_reason", ""),
                        trace=trace,
                    )
                    all_events.append(event)
                except Exception:
                    continue

        return all_events

    def process_signal(self, signal: Signal) -> tuple[SourceType, list[Event]]:
        """
        Full Persona pipeline: type Signal → detect Events.
        Returns (source_type, events).
        """
        source_type = self.type_signal(signal)
        signal.source_type = source_type
        events = self.detect_events(signal)
        return source_type, events

    @staticmethod
    def _chunk(text: str, max_chars: int = 4000) -> list[str]:
        if len(text) <= max_chars:
            return [text]
        chunks = []
        paragraphs = text.split("\n\n")
        current, current_len = [], 0
        for para in paragraphs:
            if current_len + len(para) > max_chars and current:
                chunks.append("\n\n".join(current))
                current, current_len = [para], len(para)
            else:
                current.append(para)
                current_len += len(para)
        if current:
            chunks.append("\n\n".join(current))
        return chunks

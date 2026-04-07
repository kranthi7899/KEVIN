"""
Run Persona on a note file and print detected Events + Traces.

Usage:
    python scripts/run_persona.py
    python scripts/run_persona.py --file data/notes/ML_with_MATH__linear_algebra_for_NN.md
"""

import argparse
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent.parent))

from dotenv import load_dotenv
load_dotenv(Path(__file__).parent.parent / ".env")

from kevin.models.signal import Signal
from kevin.persona.agent import PersonaAgent


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--file", default="data/notes/ML_with_MATH__linear_algebra_for_NN.md")
    args = parser.parse_args()

    path = Path(args.file)
    if not path.exists():
        print(f"File not found: {path}")
        sys.exit(1)

    content = path.read_text()
    signal = Signal(source_path=str(path), raw_content=content)

    print(f"\n=== Persona Processing: {path.name} ===\n")

    agent = PersonaAgent()
    source_type, events = agent.process_signal(signal)

    print(f"Signal type: {source_type.value}")
    print(f"Events detected: {len(events)}\n")

    for i, event in enumerate(events, 1):
        print(f"--- Event {i}: [{event.event_type.value.upper()}] ---")
        print(f"Content:      {event.content}")
        print(f"Boundary:     {event.boundary_reason}")
        print(f"Confidence:   {event.trace.confidence_level:.1f}")
        print(f"Depth:        {event.trace.engagement_depth.value}")
        if event.trace.questions_asked:
            print(f"Questions:    {event.trace.questions_asked}")
        if event.trace.hedging_markers:
            print(f"Hedging:      {event.trace.hedging_markers}")
        if event.trace.corrections_made:
            print(f"Corrections:  {event.trace.corrections_made}")
        print()


if __name__ == "__main__":
    main()

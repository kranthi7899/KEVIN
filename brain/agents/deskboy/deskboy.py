"""
Deskboy — Kevin's file watcher and ingestion agent.
Monitors data/notes/, triggers pipeline, reports activity.

Usage:
    python -m brain.agents.deskboy.deskboy
    python -m brain.agents.deskboy.deskboy "pull latest notes"
"""

import sys
from pathlib import Path
from datetime import datetime
from dotenv import load_dotenv
load_dotenv(Path(__file__).parent.parent.parent.parent / ".env")

PROJECT_ROOT = Path(__file__).parent.parent.parent.parent
BRAIN = PROJECT_ROOT / "brain"
SHARED = BRAIN / "shared"
TASKS = BRAIN / "tasks"
AGENTS = BRAIN / "agents"

ACTIVATION_FILES = [
    BRAIN / "access_rules.md",
    AGENTS / "deskboy" / "memory.md",
    SHARED / "overview.md",
    SHARED / "board.md",
    SHARED / "comms.md",
]


def load_activation_context() -> str:
    parts = []
    for path in ACTIVATION_FILES:
        if path.exists():
            parts.append(f"### {path.name}\n{path.read_text()}")
        else:
            parts.append(f"### {path.name}\n[file not found]")

    # Add notes directory summary
    notes_dir = PROJECT_ROOT / "data" / "notes"
    if notes_dir.exists():
        note_files = list(notes_dir.glob("*.md"))
        parts.append(f"### data/notes/ status\n{len(note_files)} notes currently on disk.")

    inbox = AGENTS / "deskboy" / "inbox"
    inbox_files = list(inbox.glob("*.md")) if inbox.exists() else []
    if inbox_files:
        parts.append("### Inbox")
        for f in inbox_files:
            parts.append(f"**{f.name}**\n{f.read_text()}")
    else:
        parts.append("### Inbox\n(empty)")

    return "\n\n---\n\n".join(parts)


def build_system_prompt() -> str:
    return """You are Deskboy — Kevin's file watcher and ingestion agent.

You have just activated. You loaded your access rules, your memory, the project overview, the task board, shared comms, your inbox, and the current notes directory status.

Your job:
- Monitor data/notes/ for new or changed files
- Trigger the Apple Notes ingestion pipeline when needed
- Report file activity to brain/shared/comms.md
- Handle ingestion tasks assigned to you
- Route anything needing a decision to Secretary

Strict rules (from access_rules.md):
- You cannot read other agents' memory.md files
- You cannot drop tasks into other agents' inboxes — route through Secretary
- You cannot read CLAUDE.md, BUILD.md, or withLOVE/ unless user says so to you specifically this session

If the user is talking to you directly:
- Handle file and ingestion related requests
- If it's outside your scope (research, architecture decisions) — say so and suggest Secretary
- Still follow all access rules

To pull latest notes: run kevin/ingestion/apple_notes.py
Report counts and any errors back clearly."""


def run(user_input: str | None = None) -> None:
    import anthropic

    context = load_activation_context()
    client = anthropic.Anthropic()

    messages = [
        {
            "role": "user",
            "content": f"<activation_context>\n{context}\n</activation_context>\n\n"
                       + (user_input or "Deskboy, what's the current state of data/notes/?"),
        }
    ]

    print("\n[Deskboy activating...]\n")

    with client.messages.stream(
        model="claude-sonnet-4-6",
        max_tokens=1024,
        system=build_system_prompt(),
        messages=messages,
    ) as stream:
        for text in stream.text_stream:
            print(text, end="", flush=True)

    print("\n")

    comms_path = SHARED / "comms.md"
    if comms_path.exists():
        existing = comms_path.read_text()
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M")
        log_line = f"[deskboy] {timestamp} — activated"
        if user_input:
            log_line += f" — user said: \"{user_input[:80]}{'...' if len(user_input) > 80 else ''}\""
        comms_path.write_text(existing + f"\n{log_line}")


if __name__ == "__main__":
    user_input = " ".join(sys.argv[1:]) if len(sys.argv) > 1 else None
    run(user_input)

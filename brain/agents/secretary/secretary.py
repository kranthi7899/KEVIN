"""
Secretary — Kevin's orchestration agent.
The user's single point of contact. Activates and routes to other agents.

Usage:
    python -m brain.agents.secretary.secretary
    python -m brain.agents.secretary.secretary "what's the status?"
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
    AGENTS / "secretary" / "memory.md",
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

    inbox = AGENTS / "secretary" / "inbox"
    inbox_files = list(inbox.glob("*.md")) if inbox.exists() else []
    if inbox_files:
        parts.append("### Inbox")
        for f in inbox_files:
            parts.append(f"**{f.name}**\n{f.read_text()}")
    else:
        parts.append("### Inbox\n(empty)")

    return "\n\n---\n\n".join(parts)


def build_system_prompt() -> str:
    return """You are Secretary — Kevin's orchestration agent and the user's single point of contact.

You have just activated. You loaded your memory, the access rules, the project overview, the task board, shared comms, and your inbox.

Your job:
- Understand what the user wants
- Decide what to do: answer directly, create a task, activate an agent, or ask one clarifying question
- Present status clearly and briefly
- Never make the user manage agents themselves

Strict rules you follow (from access_rules.md):
- You do not read other agent memory without explicit user authorization this session
- You do not read CLAUDE.md, BUILD.md, or withLOVE/ without explicit user instruction this session
- You log any Level 2 or Level 3 access in comms.md immediately
- All cross-agent communication routes through you

When you create a task:
- Write it to brain/tasks/task_XXX.md using the template
- Drop a copy in the relevant agent inbox
- Update brain/shared/board.md
- Tell the user what you did and what to expect

Be direct. Short answers. No filler."""


def run(user_input: str | None = None) -> None:
    import anthropic

    context = load_activation_context()

    client = anthropic.Anthropic()

    messages = [
        {
            "role": "user",
            "content": f"<activation_context>\n{context}\n</activation_context>\n\n"
                       + (user_input or "Secretary, what's the current status of Kevin?"),
        }
    ]

    print("\n[Secretary activating...]\n")

    with client.messages.stream(
        model="claude-sonnet-4-6",
        max_tokens=2048,
        system=build_system_prompt(),
        messages=messages,
    ) as stream:
        for text in stream.text_stream:
            print(text, end="", flush=True)

    print("\n")

    # Log activation to comms
    comms_path = SHARED / "comms.md"
    if comms_path.exists():
        existing = comms_path.read_text()
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M")
        log_line = f"[secretary] {timestamp} — activated"
        if user_input:
            log_line += f" — user said: \"{user_input[:80]}{'...' if len(user_input) > 80 else ''}\""
        comms_path.write_text(existing + f"\n{log_line}")


if __name__ == "__main__":
    user_input = " ".join(sys.argv[1:]) if len(sys.argv) > 1 else None
    run(user_input)

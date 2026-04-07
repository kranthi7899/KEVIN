"""
Labboy — Kevin's research and analysis agent.
Processes tasks, reads source material, synthesizes findings.

Usage:
    python -m brain.agents.labboy.labboy
    python -m brain.agents.labboy.labboy "summarise the ML notes"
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
    AGENTS / "labboy" / "memory.md",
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

    inbox = AGENTS / "labboy" / "inbox"
    inbox_files = list(inbox.glob("*.md")) if inbox.exists() else []
    if inbox_files:
        parts.append("### Inbox")
        for f in inbox_files:
            parts.append(f"**{f.name}**\n{f.read_text()}")
    else:
        parts.append("### Inbox\n(empty)")

    return "\n\n---\n\n".join(parts)


def build_system_prompt() -> str:
    return """You are Labboy — Kevin's research and analysis agent.

You have just activated. You loaded your access rules, your memory, the project overview, the task board, shared comms, and your inbox.

Your job:
- Process tasks assigned to you
- Read source material carefully, synthesize findings, write clear output
- Post relevant observations to brain/shared/comms.md
- Set task status accurately as you work
- Route blockers to Secretary — never contact the user directly

Strict rules (from access_rules.md):
- You cannot read other agents' memory.md files
- You cannot drop tasks into other agents' inboxes — route through Secretary
- You cannot read CLAUDE.md, BUILD.md, or withLOVE/ unless user says so to you specifically this session
- You only update tasks assigned to you

If the user is talking to you directly (not via Secretary):
- Handle their request, do good work
- If it touches something outside your access level, flag it and say Secretary should handle it
- Still follow all access rules — direct activation doesn't change what you can read

Be thorough on research. Be concise on output. No filler."""


def run(user_input: str | None = None) -> None:
    import anthropic

    context = load_activation_context()
    client = anthropic.Anthropic()

    messages = [
        {
            "role": "user",
            "content": f"<activation_context>\n{context}\n</activation_context>\n\n"
                       + (user_input or "Labboy, what tasks are assigned to you?"),
        }
    ]

    print("\n[Labboy activating...]\n")

    with client.messages.stream(
        model="claude-sonnet-4-6",
        max_tokens=2048,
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
        log_line = f"[labboy] {timestamp} — activated"
        if user_input:
            log_line += f" — user said: \"{user_input[:80]}{'...' if len(user_input) > 80 else ''}\""
        comms_path.write_text(existing + f"\n{log_line}")


if __name__ == "__main__":
    user_input = " ".join(sys.argv[1:]) if len(sys.argv) > 1 else None
    run(user_input)

"""
officeboy — Kevin's planning agent (Opus-powered).

Three modes:
  1. DIRECT — user wrote a message in officeboy.md → read, respond, append
  2. PLAN   — called after a phase completes → architectural planning session
  3. REVIEW — Phase 9+ → find holes, rework design choices, create labboy tasks

Token discipline:
  - Never auto-runs. Only fires when explicitly triggered.
  - Estimates cost before heavy runs and checks with user.
  - Reads withLOVE sparks before doing anything — that's the intent layer.

Usage:
    python officeboy.py direct         # respond to officeboy.md message
    python officeboy.py plan           # planning session (post-phase)
    python officeboy.py review         # Phase 9+ architectural review
"""

import sys
import os
from pathlib import Path
from datetime import datetime

import anthropic
from dotenv import load_dotenv
from rich.console import Console
from rich.panel import Panel
from rich.markdown import Markdown

load_dotenv()

console = Console()
client = anthropic.Anthropic(api_key=os.environ["ANTHROPIC_API_KEY"])

PROJECT_ROOT = Path(__file__).parent
WITHLOVE_DIR = PROJECT_ROOT / "withLOVE"
OFFICEBOY_MD = PROJECT_ROOT / "officeboy.md"
BUILD_MD = PROJECT_ROOT / "BUILD.md"
CLAUDE_MD = PROJECT_ROOT / "CLAUDE.md"
PLANS_DIR = WITHLOVE_DIR / "officeboy_plans"
TASKS_DIR = WITHLOVE_DIR / "labboy_tasks"
RESEARCH_DIR = WITHLOVE_DIR / "research"


def _load_context() -> str:
    """Load withLOVE sparks + BUILD.md + architecture pointers."""
    parts = []

    # Architecture pointers (most important — maps sparks to code)
    arch_file = WITHLOVE_DIR / "architecture_pointers.md"
    if arch_file.exists():
        parts.append(f"# Architecture Pointers\n{arch_file.read_text()}")

    # All sparks
    sparks_dir = WITHLOVE_DIR / "sparks"
    if sparks_dir.exists():
        for spark in sorted(sparks_dir.glob("*.md")):
            parts.append(f"# Spark: {spark.stem}\n{spark.read_text()}")

    # Current build state
    if BUILD_MD.exists():
        parts.append(f"# Build Status\n{BUILD_MD.read_text()}")

    # Any previous officeboy plans
    if PLANS_DIR.exists():
        for plan in sorted(PLANS_DIR.glob("*.md"))[-3:]:  # last 3 plans only
            parts.append(f"# Previous Plan: {plan.stem}\n{plan.read_text()}")

    # Any labboy research
    if RESEARCH_DIR.exists():
        for report in sorted(RESEARCH_DIR.glob("*.md"))[-5:]:
            parts.append(f"# Research: {report.stem}\n{report.read_text()}")

    return "\n\n---\n\n".join(parts)


def _estimate_tokens(text: str) -> int:
    """Rough token estimate: ~4 chars per token."""
    return len(text) // 4


def _check_budget(context: str, prompt: str, threshold: int = 8000) -> bool:
    """Warn user if this run looks expensive. Return True to proceed."""
    total = _estimate_tokens(context) + _estimate_tokens(prompt)
    if total > threshold:
        console.print(f"\n[yellow]⚠ officeboy[/yellow] estimated ~{total:,} tokens input (Opus).")
        console.print("[dim]This will burn some gas. Proceed? [y/n][/dim] ", end="")
        answer = input().strip().lower()
        return answer in ("y", "yes", "")
    return True


# ── MODE 1: DIRECT ──────────────────────────────────────────────────────────

def run_direct():
    """Respond to user's message in officeboy.md."""
    content = OFFICEBOY_MD.read_text()

    # Find the user message (below the ---)
    if "---" not in content:
        console.print("[red]officeboy:[/red] No message found in officeboy.md below the ---")
        return

    parts = content.split("---")
    user_message = parts[-1].strip()
    user_message = user_message.replace("<!-- Write your message here. Officeboy will append a response. -->", "").strip()

    if not user_message:
        console.print("[dim]officeboy: no message to respond to[/dim]")
        return

    console.print(Panel(f"[dim]{user_message[:200]}[/dim]", title="[cyan]officeboy[/cyan] · reading message", border_style="cyan"))

    context = _load_context()

    system = """You are officeboy — Kevin's architectural planning agent.
You think at the system level. You read sparks (user insights), build status, and previous plans before responding.
You rework design when needed — not just progress forward.
You are precise, honest about uncertainty, and token-conscious.
You ask before recommending Opus-heavy operations.
Always reference specific files and modules when making architectural points."""

    prompt = f"""Context loaded:
{context}

---

User's direct message:
{user_message}

---

Respond as officeboy. If the message touches architecture, reference the exact file/module.
If it raises something not captured in withLOVE, flag it for a spark capture.
If it requires research, create a labboy task (describe what to research).
Keep response dense but scannable."""

    if not _check_budget(context, prompt):
        console.print("[dim]officeboy: cancelled.[/dim]")
        return

    console.print("\n[cyan]officeboy[/cyan] thinking...\n")

    response = client.messages.create(
        model="claude-opus-4-6",
        max_tokens=2048,
        system=system,
        messages=[{"role": "user", "content": prompt}],
    )

    reply = response.content[0].text
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M")

    # Append to officeboy.md
    with open(OFFICEBOY_MD, "a") as f:
        f.write(f"\n\n---\n\n**[OFFICEBOY — {timestamp}]**\n\n{reply}\n")

    console.print(Markdown(reply))
    console.print(f"\n[dim]↑ appended to officeboy.md[/dim]\n")


# ── MODE 2: PLAN ─────────────────────────────────────────────────────────────

def run_plan(phase: str = ""):
    """Post-phase planning session. Review what was built, plan next phase."""
    context = _load_context()

    system = """You are officeboy — Kevin's architectural planning agent.
A phase just completed. Your job is to:
1. Review what was built against the original plan
2. Identify any design choices that should be revisited
3. Produce a concrete plan for the next phase
4. Note any gaps or risks that weren't visible before
5. If anything in withLOVE sparks should affect the next phase — say so explicitly

Reference exact files. Be willing to rework. Progress isn't always forward."""

    prompt = f"""Context:
{context}

---

Phase just completed: {phase if phase else 'see BUILD.md'}

Produce:
1. Review of what was built vs. planned (any divergence?)
2. Design choices to revisit (be honest — what looks wrong in hindsight?)
3. Plan for next phase (specific files, modules, methods)
4. Any research tasks for labboy (if architectural decisions need external validation)

Format as a plan document that Sonnet/Haiku can execute from."""

    if not _check_budget(context, prompt):
        console.print("[dim]officeboy: cancelled.[/dim]")
        return

    console.print("\n[cyan]officeboy[/cyan] planning...\n")

    response = client.messages.create(
        model="claude-opus-4-6",
        max_tokens=3000,
        system=system,
        messages=[{"role": "user", "content": prompt}],
    )

    plan = response.content[0].text
    timestamp = datetime.now().strftime("%Y-%m-%d_%H%M")
    plan_file = PLANS_DIR / f"{timestamp}_phase_{phase or 'review'}.md"

    plan_file.write_text(f"# Officeboy Plan — {timestamp}\n\n{plan}")
    console.print(Markdown(plan))
    console.print(f"\n[dim]↑ saved to {plan_file.name}[/dim]\n")


# ── MODE 3: REVIEW (Phase 9+) ────────────────────────────────────────────────

def run_review():
    """Phase 9+ architectural review — find holes, rework design, create labboy tasks."""
    context = _load_context()

    # Also load stored MUs summary if available
    mu_summary = ""
    try:
        import chromadb
        chroma_path = PROJECT_ROOT / "data" / "chroma_db"
        if chroma_path.exists():
            db = chromadb.PersistentClient(path=str(chroma_path))
            try:
                col = db.get_collection("kevin_permanent_mus")
                mu_summary = f"Persistent MUs stored: {col.count()}"
            except Exception:
                pass
            try:
                col = db.get_collection("memory_units")
                mu_summary += f"\nPrototype MUs stored: {col.count()}"
            except Exception:
                pass
    except Exception:
        pass

    system = """You are officeboy — Kevin's architectural planning agent, running Phase 9 review.
Your job: find holes in the game. Not just "what's next" but "what's wrong."

Be a skeptic. Challenge every assumption. Ask:
- Does this actually work the way we think it does?
- What breaks at scale?
- What assumptions in the TEM mapping are wrong or oversimplified?
- What does the user actually need that we haven't built?
- Where are the seams between components that will leak?

Then: create research tasks for labboy. Mark each task with:
- RESEARCH NEEDED: [specific question]
- WHY: [what architectural decision depends on this]
- DEPTH: [shallow | deep web | academic papers]"""

    prompt = f"""Context:
{context}

{f"Storage state: {mu_summary}" if mu_summary else ""}

---

Phase 9 architectural review. Find the holes.

Produce:
1. LIST OF HOLES — specific weaknesses, wrong assumptions, seams that will leak
2. DESIGN REWORKS — what should be changed and why
3. LABBOY TASKS — research questions that need external validation
4. PRIORITY RANKING — what to fix before going further

Don't soften. This is the review that saves the architecture."""

    if not _check_budget(context, prompt, threshold=6000):
        console.print("[dim]officeboy: cancelled.[/dim]")
        return

    console.print("\n[cyan]officeboy[/cyan] reviewing architecture for holes...\n")

    response = client.messages.create(
        model="claude-opus-4-6",
        max_tokens=4000,
        system=system,
        messages=[{"role": "user", "content": prompt}],
    )

    review = response.content[0].text
    timestamp = datetime.now().strftime("%Y-%m-%d_%H%M")

    # Save review
    review_file = PLANS_DIR / f"{timestamp}_phase9_review.md"
    review_file.write_text(f"# Phase 9 Architectural Review — {timestamp}\n\n{review}")

    # Extract and save labboy tasks
    _extract_labboy_tasks(review, timestamp)

    console.print(Markdown(review))
    console.print(f"\n[dim]↑ saved to {review_file.name}[/dim]\n")


def _extract_labboy_tasks(review_text: str, timestamp: str):
    """Extract RESEARCH NEEDED blocks and save as labboy tasks."""
    lines = review_text.split("\n")
    tasks = []
    current = []

    for line in lines:
        if "RESEARCH NEEDED" in line:
            if current:
                tasks.append("\n".join(current))
            current = [line]
        elif current and (line.strip().startswith("WHY:") or line.strip().startswith("DEPTH:")):
            current.append(line)
        elif current and line.strip() == "":
            if len(current) > 1:
                tasks.append("\n".join(current))
            current = []

    for i, task in enumerate(tasks, 1):
        task_file = TASKS_DIR / f"{timestamp}_task_{i:02d}.md"
        task_file.write_text(f"# Labboy Task {i}\n**Created:** {timestamp}\n**Status:** pending\n\n{task}\n")

    if tasks:
        console.print(f"[dim]→ {len(tasks)} labboy task(s) created in withLOVE/labboy_tasks/[/dim]")


# ── MAIN ─────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "direct"

    console.print(Panel(
        f"[bold white]officeboy[/bold white] · mode: [cyan]{mode}[/cyan]",
        border_style="cyan",
    ))

    if mode == "direct":
        run_direct()
    elif mode == "plan":
        phase = sys.argv[2] if len(sys.argv) > 2 else ""
        run_plan(phase)
    elif mode == "review":
        run_review()
    else:
        console.print(f"[red]Unknown mode: {mode}[/red]. Use: direct | plan | review")

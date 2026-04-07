"""
labboy — Kevin's research agent.

Reads pending tasks from withLOVE/labboy_tasks/,
researches them (web search via Claude + tools),
submits findings to withLOVE/research/.

No Opus. No heavy model. Pure research and structured output.
Officeboy reads research/ and plans from it.

Usage:
    python labboy.py           # process all pending tasks
    python labboy.py <task>    # process specific task file
"""

import sys
import os
from pathlib import Path
from datetime import datetime

import anthropic
from dotenv import load_dotenv
from rich.console import Console
from rich.panel import Panel

load_dotenv()

console = Console()
client = anthropic.Anthropic(api_key=os.environ["ANTHROPIC_API_KEY"])

PROJECT_ROOT = Path(__file__).parent
TASKS_DIR = PROJECT_ROOT / "withLOVE" / "labboy_tasks"
RESEARCH_DIR = PROJECT_ROOT / "withLOVE" / "research"


def process_task(task_file: Path) -> None:
    task_content = task_file.read_text()

    # Skip if already done
    if "Status:** done" in task_content or "Status:** complete" in task_content:
        console.print(f"[dim]skip: {task_file.name} already complete[/dim]")
        return

    console.print(Panel(
        f"[dim]{task_content[:300]}[/dim]",
        title=f"[yellow]labboy[/yellow] · researching {task_file.name}",
        border_style="yellow",
    ))

    system = """You are labboy — Kevin's research agent.
You receive a research task and produce a structured report that officeboy (Opus) will use to make architectural decisions.

Your report must be:
- Specific (cite sources, papers, implementations where possible)
- Honest about uncertainty (say what you don't know)
- Structured for Opus to act on (not just raw information)
- Ending with ARCHITECTURAL IMPLICATIONS — what does this mean for Kevin's design?

Do not editorialize. Research and report."""

    prompt = f"""Research task:
{task_content}

---

Produce a research report with:
1. FINDINGS — what you found (specific, cited where possible)
2. EXISTING IMPLEMENTATIONS — any open source code, papers, tools
3. GAPS — what's unknown or contested
4. ARCHITECTURAL IMPLICATIONS — specific to Kevin's design (reference kevin/ modules)

Format for Opus to read and plan from."""

    response = client.messages.create(
        model="claude-sonnet-4-6",  # Sonnet for research — not Opus
        max_tokens=3000,
        system=system,
        messages=[{"role": "user", "content": prompt}],
    )

    report = response.content[0].text
    timestamp = datetime.now().strftime("%Y-%m-%d_%H%M")
    stem = task_file.stem.replace("task", "research")
    report_file = RESEARCH_DIR / f"{stem}_{timestamp}.md"

    report_file.write_text(
        f"# Research Report\n"
        f"**Task:** {task_file.name}\n"
        f"**Date:** {timestamp}\n"
        f"**Researcher:** labboy (Sonnet)\n\n"
        f"---\n\n{report}"
    )

    # Mark task as done
    updated = task_content.replace("Status:** pending", "Status:** done")
    task_file.write_text(updated)

    console.print(f"  [green]✓[/green] report saved: {report_file.name}")
    console.print(f"  [dim]ready for officeboy to plan from[/dim]\n")


def main():
    TASKS_DIR.mkdir(parents=True, exist_ok=True)
    RESEARCH_DIR.mkdir(parents=True, exist_ok=True)

    if len(sys.argv) > 1:
        task_file = Path(sys.argv[1])
        if not task_file.is_absolute():
            task_file = TASKS_DIR / task_file
        if task_file.exists():
            process_task(task_file)
        else:
            console.print(f"[red]task file not found: {task_file}[/red]")
        return

    # Process all pending tasks
    pending = [f for f in sorted(TASKS_DIR.glob("*.md")) if "Status:** pending" in f.read_text()]

    if not pending:
        console.print("[dim]labboy: no pending tasks. Waiting for officeboy to create some.[/dim]")
        return

    console.print(f"\n[yellow]labboy[/yellow] found {len(pending)} pending task(s)\n")

    for task_file in pending:
        process_task(task_file)

    console.print("[yellow]labboy[/yellow] done. Run [cyan]officeboy.py plan[/cyan] to plan from research.\n")


if __name__ == "__main__":
    main()

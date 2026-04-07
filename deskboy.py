"""
deskboy — Kevin's file watcher.

Watches two things:
  1. data/notes/       → new notes dropped → runs Kevin pipeline
  2. officeboy.md      → user wrote a message → routes to officeboy

No commands needed. Drop the file. Write the message. Walk away.

Usage:
    python deskboy.py
"""

import subprocess
import time
from pathlib import Path
from datetime import datetime

from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler
from rich.console import Console
from rich.panel import Panel
from rich.text import Text

console = Console()

PROJECT_ROOT = Path(__file__).parent
NOTES_DIR = PROJECT_ROOT / "data" / "notes"
OFFICEBOY_MD = PROJECT_ROOT / "officeboy.md"
SUPPORTED_EXTENSIONS = {".md", ".txt"}

# Track files already processed this session (avoid double-firing)
_processed: set[str] = set()
_officeboy_last_size: int = 0


# ── Kevin pipeline ────────────────────────────────────────────────────────────
# Swaps out as phases are built:
# Phase 0-1: chunker → extractor → store (prototype)
# Phase 2+:  Persona → path integration → EGO → conjunctive MU → all stores

def run_pipeline(filepath: str) -> None:
    from kevin.pipeline.chunker import chunk
    from kevin.pipeline.extractor import extract
    from kevin.pipeline.store import store

    text = Path(filepath).read_text()
    chunks = chunk(text)

    console.print(f"  [dim]→ {len(chunks)} chunk(s) detected[/dim]")

    for i, c in enumerate(chunks, 1):
        mu = extract(c)
        store(mu)
        console.print(f"  [green]✓[/green] MU [{i}/{len(chunks)}] stored")
        console.print(f"    [cyan]domain:[/cyan]      {mu.domain}")
        console.print(f"    [cyan]depth:[/cyan]       {mu.depth_signal}")
        console.print(f"    [cyan]knowledge:[/cyan]   {mu.knowledge_type}")
        console.print(f"    [dim]{mu.user_representation[:120]}...[/dim]")
        console.print()


# ── Notes handler ─────────────────────────────────────────────────────────────

class NoteHandler(FileSystemEventHandler):
    def on_created(self, event):
        if event.is_directory:
            return

        path = Path(event.src_path)

        if path.suffix.lower() not in SUPPORTED_EXTENSIONS:
            return

        if str(path) in _processed:
            return
        _processed.add(str(path))

        timestamp = datetime.now().strftime("%H:%M:%S")
        console.print()
        console.print(Panel(
            f"[bold white]{path.name}[/bold white]\n[dim]{timestamp}[/dim]",
            title="[bold green]deskboy[/bold green] · notes detected",
            border_style="green",
        ))

        try:
            time.sleep(0.5)
            run_pipeline(str(path))
            console.print(f"  [bold green]done.[/bold green] {path.name} processed.\n")
        except Exception as e:
            console.print(f"  [bold red]error:[/bold red] {e}\n")
            _processed.discard(str(path))


# ── Officeboy.md handler ──────────────────────────────────────────────────────

class OfficeboyHandler(FileSystemEventHandler):
    def on_modified(self, event):
        if event.is_directory:
            return

        path = Path(event.src_path)
        if path.name != "officeboy.md":
            return

        global _officeboy_last_size

        # Only trigger if file got bigger (user added content, not officeboy responding)
        current_size = path.stat().st_size
        if current_size <= _officeboy_last_size:
            _officeboy_last_size = current_size
            return

        _officeboy_last_size = current_size

        # Check there's actually a new user message (not just officeboy's own append)
        content = path.read_text()
        if "[OFFICEBOY" in content.split("---")[-1]:
            return  # Last block is an officeboy response, not a user message

        timestamp = datetime.now().strftime("%H:%M:%S")
        console.print()
        console.print(Panel(
            f"[bold white]message detected[/bold white]\n[dim]{timestamp}[/dim]",
            title="[bold cyan]deskboy[/bold cyan] · routing to officeboy",
            border_style="cyan",
        ))

        try:
            time.sleep(0.5)
            venv_python = PROJECT_ROOT / ".venv" / "bin" / "python"
            subprocess.Popen(
                [str(venv_python), str(PROJECT_ROOT / "officeboy.py"), "direct"],
                cwd=str(PROJECT_ROOT),
            )
            console.print(f"  [cyan]→[/cyan] officeboy is thinking...\n")
        except Exception as e:
            console.print(f"  [bold red]error routing to officeboy:[/bold red] {e}\n")


# ── Main ──────────────────────────────────────────────────────────────────────

def main():
    global _officeboy_last_size

    NOTES_DIR.mkdir(parents=True, exist_ok=True)

    # Initialize officeboy.md size
    if OFFICEBOY_MD.exists():
        _officeboy_last_size = OFFICEBOY_MD.stat().st_size

    observer = Observer()

    # Watch notes directory
    note_handler = NoteHandler()
    observer.schedule(note_handler, str(NOTES_DIR), recursive=False)

    # Watch project root for officeboy.md changes
    officeboy_handler = OfficeboyHandler()
    observer.schedule(officeboy_handler, str(PROJECT_ROOT), recursive=False)

    observer.start()

    console.print()
    console.print(Panel(
        Text.assemble(
            ("deskboy", "bold white"),
            " is watching\n\n",
            ("notes:      ", "dim"), (str(NOTES_DIR), "dim cyan"), ("\n", ""),
            ("officeboy:  ", "dim"), (str(OFFICEBOY_MD.name), "dim cyan"),
            "\n\nDrop notes → pipeline runs.\nWrite in officeboy.md → officeboy responds.",
        ),
        title="[bold green]kevin[/bold green]",
        border_style="green",
    ))
    console.print()

    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        observer.stop()
        console.print("\n[dim]deskboy clocked out.[/dim]\n")

    observer.join()


if __name__ == "__main__":
    main()

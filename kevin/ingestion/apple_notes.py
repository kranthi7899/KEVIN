"""
Apple Notes ingestion — pulls notes via AppleScript, saves as .md to data/notes/.
Delta tracking via a JSON manifest so repeat runs only pull changed notes.
"""

import json
import re
import subprocess
from datetime import datetime
from pathlib import Path

from kevin.config import DATA_DIR

NOTES_DIR = DATA_DIR / "notes"
MANIFEST_PATH = DATA_DIR / "notes_manifest.json"

FOLDERS = [
    "ADA",
    "business",
    "Kevin",
    "Linear algebra",
    "Linear Regression",
    "Machine learning",
    "ML with MATH",
    "Notes",
    "psycology",
    "WINTER",
]

def _build_script(folders: list[str]) -> str:
    quoted = ", ".join(f'"{f}"' for f in folders)
    return f"""set noteDelim to "|||NOTE|||"
set output to ""

tell application "Notes"
    set folderList to {{{quoted}}}
    repeat with fName in folderList
        set fName to fName as string
        try
            set theFolder to folder fName
            repeat with n in (notes of theFolder)
                try
                    set noteTitle to name of n
                    set noteBody to plaintext of n
                    set noteModified to modification date of n as string
                    set output to output & fName & tab & noteTitle & tab & noteModified & tab & noteBody & noteDelim
                end try
            end repeat
        end try
    end repeat
end tell

return output
"""


def _run_applescript(script: str) -> str:
    import tempfile
    with tempfile.NamedTemporaryFile(suffix=".applescript", mode="w", delete=False) as f:
        f.write(script)
        tmp_path = f.name
    try:
        result = subprocess.run(
            ["osascript", tmp_path],
            capture_output=True,
            text=True,
            timeout=120,
        )
        if result.returncode != 0:
            raise RuntimeError(f"AppleScript failed: {result.stderr.strip()}")
        return result.stdout
    finally:
        Path(tmp_path).unlink(missing_ok=True)


def _safe_filename(folder: str, title: str) -> str:
    combined = f"{folder}__{title}"
    safe = re.sub(r"[^\w\s-]", "", combined).strip()
    safe = re.sub(r"[\s]+", "_", safe)
    return safe[:120] + ".md"


def _load_manifest() -> dict:
    if MANIFEST_PATH.exists():
        return json.loads(MANIFEST_PATH.read_text())
    return {}


def _save_manifest(manifest: dict) -> None:
    MANIFEST_PATH.write_text(json.dumps(manifest, indent=2))


def pull(dry_run: bool = False) -> dict:
    """
    Pull all notes from configured folders.
    Only writes files that are new or have changed (delta via manifest).

    Returns summary: {new: int, updated: int, unchanged: int, errors: int}
    """
    NOTES_DIR.mkdir(parents=True, exist_ok=True)
    manifest = _load_manifest()

    script = _build_script(FOLDERS)
    raw = _run_applescript(script)

    records = [r for r in raw.split("|||NOTE|||") if r.strip()]

    summary = {"new": 0, "updated": 0, "unchanged": 0, "errors": 0, "files": []}

    for record in records:
        try:
            parts = record.strip().split("\t", 3)
            if len(parts) < 4:
                continue
            folder, title, modified, body = parts

            filename = _safe_filename(folder, title)
            filepath = NOTES_DIR / filename
            manifest_key = filename

            prev = manifest.get(manifest_key, {})
            if prev.get("modified") == modified and filepath.exists():
                summary["unchanged"] += 1
                continue

            content = f"# {title}\n\n**Folder:** {folder}  \n**Modified:** {modified}\n\n---\n\n{body.strip()}\n"

            if not dry_run:
                filepath.write_text(content, encoding="utf-8")
                manifest[manifest_key] = {
                    "folder": folder,
                    "title": title,
                    "modified": modified,
                    "pulled_at": datetime.now().isoformat(),
                }

            status = "new" if not prev else "updated"
            summary[status] += 1
            summary["files"].append(str(filepath))

        except Exception as e:
            summary["errors"] += 1
            print(f"  [error] {e}")

    if not dry_run:
        _save_manifest(manifest)

    return summary


if __name__ == "__main__":
    print("Pulling Apple Notes...")
    result = pull()
    print(f"\nDone.")
    print(f"  New:       {result['new']}")
    print(f"  Updated:   {result['updated']}")
    print(f"  Unchanged: {result['unchanged']}")
    print(f"  Errors:    {result['errors']}")
    print(f"\nFiles written to: {NOTES_DIR}")

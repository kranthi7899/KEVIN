"""
GraphSeeder — seeds a domain's Reference Model graph from raw text.
Calls Claude with the graph_seeder prompt to extract concept triples.
"""

from __future__ import annotations

import json
import re
from pathlib import Path

import anthropic
from dotenv import load_dotenv

load_dotenv(Path(__file__).parent.parent.parent / ".env")

from kevin.config import ANTHROPIC_API_KEY, PROMPTS_DIR, MODEL_EGO
from kevin.gspace.reference_graph import ReferenceGraph

_client = None


def _get_client() -> anthropic.Anthropic:
    global _client
    if _client is None:
        _client = anthropic.Anthropic(api_key=ANTHROPIC_API_KEY)
    return _client


def _load_prompt() -> str:
    prompt_path = PROMPTS_DIR / "graph_seeder.md"
    return prompt_path.read_text()


def _extract_triples(text: str) -> list[dict]:
    """Call Claude to extract concept triples from raw text."""
    client = _get_client()
    prompt_template = _load_prompt()

    # Replace the placeholder with actual content
    prompt = prompt_template.replace("[USER PROVIDES CONTENT HERE]", text)

    response = client.messages.create(
        model=MODEL_EGO,
        max_tokens=4096,
        messages=[{"role": "user", "content": prompt}],
    )

    raw = response.content[0].text.strip()

    # Strip markdown fences if present
    raw = re.sub(r"^```json\s*", "", raw)
    raw = re.sub(r"\s*```$", "", raw)

    try:
        triples = json.loads(raw)
        if not isinstance(triples, list):
            return []
        return triples
    except json.JSONDecodeError:
        print(f"  [warn] Failed to parse triples JSON. Raw output:\n{raw[:200]}")
        return []


def seed_from_text(domain: str, text: str, chunk_size: int = 3000) -> ReferenceGraph:
    """
    Seed or extend a domain graph from raw text.
    Splits large text into chunks, processes each, merges into graph.
    """
    if ReferenceGraph.exists(domain):
        rg = ReferenceGraph.load(domain)
        print(f"  Loaded existing graph: {rg.node_count} nodes, {rg.edge_count} edges")
    else:
        rg = ReferenceGraph(domain)
        print(f"  Creating new graph for domain: {domain}")

    # Split into chunks to stay within token limits
    chunks = _chunk_text(text, chunk_size)
    print(f"  Processing {len(chunks)} chunk(s)...")

    total_nodes = 0
    total_edges = 0

    for i, chunk in enumerate(chunks, 1):
        print(f"  Chunk {i}/{len(chunks)}...", end=" ")
        triples = _extract_triples(chunk)
        nodes_added, edges_added = rg.add_triples(triples)
        total_nodes += nodes_added
        total_edges += edges_added
        print(f"+{nodes_added} nodes, +{edges_added} edges")

    rg.save()
    print(f"  Graph saved: {rg.node_count} total nodes, {rg.edge_count} total edges")
    return rg


def seed_from_files(domain: str, file_paths: list[Path]) -> ReferenceGraph:
    """Seed a domain graph from a list of markdown note files."""
    combined = []
    for path in file_paths:
        if path.exists():
            combined.append(f"=== {path.stem} ===\n{path.read_text()}")

    if not combined:
        raise ValueError("No valid files provided for seeding.")

    full_text = "\n\n".join(combined)
    print(f"  Seeding from {len(file_paths)} files ({len(full_text)} chars total)")
    return seed_from_text(domain, full_text)


def seed_from_notes_folder(domain: str, folder_names: list[str], notes_dir: Path) -> ReferenceGraph:
    """
    Seed a domain graph from Apple Notes folders already pulled to data/notes/.
    folder_names: e.g. ["Machine learning", "ML with MATH", "Linear algebra"]
    """
    files = []
    for note_file in sorted(notes_dir.glob("*.md")):
        stem = note_file.stem
        for folder in folder_names:
            folder_prefix = folder.replace(" ", "_") + "__"
            if stem.startswith(folder_prefix) or stem.lower().startswith(folder.lower().replace(" ", "_") + "__"):
                files.append(note_file)
                break

    if not files:
        raise ValueError(f"No notes found for folders: {folder_names}")

    print(f"  Found {len(files)} notes for domain '{domain}'")
    return seed_from_files(domain, files)


def _chunk_text(text: str, chunk_size: int) -> list[str]:
    """Split text into chunks, preferring paragraph boundaries."""
    if len(text) <= chunk_size:
        return [text]

    chunks = []
    paragraphs = text.split("\n\n")
    current = []
    current_len = 0

    for para in paragraphs:
        if current_len + len(para) > chunk_size and current:
            chunks.append("\n\n".join(current))
            current = [para]
            current_len = len(para)
        else:
            current.append(para)
            current_len += len(para)

    if current:
        chunks.append("\n\n".join(current))

    return chunks

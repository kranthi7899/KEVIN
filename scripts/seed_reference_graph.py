"""
Seed the Reference Model graph for a domain from Apple Notes.

Usage:
    python scripts/seed_reference_graph.py
    python scripts/seed_reference_graph.py --domain machine_learning
"""

import argparse
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent.parent))

from dotenv import load_dotenv
load_dotenv(Path(__file__).parent.parent / ".env")

from kevin.config import DATA_DIR
from kevin.gspace.graph_seeder import seed_from_notes_folder
from kevin.gspace.structural_embeddings import StructuralEmbeddings

DOMAIN_FOLDER_MAP = {
    "machine_learning": ["ML with MATH", "Linear Regression", "Linear algebra"],
    "linear_algebra": ["Linear algebra"],
    "ada": ["ADA"],
    "psychology": ["psycology"],
    "business": ["business"],
}

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--domain", default="machine_learning", choices=list(DOMAIN_FOLDER_MAP.keys()))
    args = parser.parse_args()

    domain = args.domain
    folders = DOMAIN_FOLDER_MAP[domain]
    notes_dir = DATA_DIR / "notes"

    print(f"\n=== Seeding Reference Graph: {domain} ===")
    print(f"Source folders: {folders}")
    print(f"Notes dir: {notes_dir}\n")

    # Step 1: Seed graph from notes
    rg = seed_from_notes_folder(domain, folders, notes_dir)

    print(f"\n=== Graph complete ===")
    print(f"  Nodes: {rg.node_count}")
    print(f"  Edges: {rg.edge_count}")

    # Step 2: Run node2vec to get g-vectors
    print(f"\n=== Computing g-vectors (node2vec) ===")
    se = StructuralEmbeddings(domain)
    embeddings = se.get_or_run(rg)

    print(f"\n=== Phase 1 complete for domain: {domain} ===")
    print(f"  {rg.node_count} concepts mapped in g-space")
    print(f"  Graph saved to: data/reference_graphs/{domain}.graphml")
    print(f"  Embeddings saved to: data/reference_graphs/{domain}_embeddings.json")
    print(f"\nSample concepts:")
    for node in list(rg.node_list())[:10]:
        print(f"  - {node}")

if __name__ == "__main__":
    main()

import sys
from pathlib import Path

from kevin.pipeline.chunker import chunk
from kevin.pipeline.extractor import extract
from kevin.pipeline.store import store


def run(filepath: str) -> None:
    text = Path(filepath).read_text()
    chunks = chunk(text)

    print(f"Processing {len(chunks)} chunk(s) from {filepath}\n")

    for i, c in enumerate(chunks, 1):
        print(f"--- Chunk {i}/{len(chunks)} ---")
        mu = extract(c)
        store(mu)
        print(f"  id:                  {mu.id}")
        print(f"  domain:              {mu.domain}")
        print(f"  knowledge_type:      {mu.knowledge_type}")
        print(f"  depth_signal:        {mu.depth_signal}")
        print(f"  user_representation: {mu.user_representation}")
        print()


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python -m kevin.main <filepath>")
        sys.exit(1)
    run(sys.argv[1])

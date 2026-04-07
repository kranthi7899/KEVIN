"""
StructuralEmbeddings — runs node2vec on the Reference Model graph
to produce 64-dim g-vectors for every concept node.
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
from node2vec import Node2Vec

from kevin.config import (
    REFERENCE_GRAPHS_DIR,
    NODE2VEC_DIMENSIONS,
    NODE2VEC_WALK_LENGTH,
    NODE2VEC_NUM_WALKS,
    NODE2VEC_P,
    NODE2VEC_Q,
    GRAPH_RESEED_THRESHOLD,
)
from kevin.gspace.reference_graph import ReferenceGraph


class StructuralEmbeddings:
    def __init__(self, domain: str):
        self.domain = domain
        self._embeddings_path = REFERENCE_GRAPHS_DIR / f"{domain}_embeddings.json"
        self.embeddings: dict[str, list[float]] = {}
        self._node_count_at_last_run: int = 0

    def load(self) -> bool:
        """Load embeddings from disk. Returns True if found."""
        if self._embeddings_path.exists():
            data = json.loads(self._embeddings_path.read_text())
            self.embeddings = data.get("embeddings", {})
            self._node_count_at_last_run = data.get("node_count", 0)
            return True
        return False

    def save(self) -> None:
        REFERENCE_GRAPHS_DIR.mkdir(parents=True, exist_ok=True)
        data = {
            "domain": self.domain,
            "node_count": self._node_count_at_last_run,
            "dimensions": NODE2VEC_DIMENSIONS,
            "embeddings": self.embeddings,
        }
        self._embeddings_path.write_text(json.dumps(data, indent=2))

    def needs_rerun(self, rg: ReferenceGraph) -> bool:
        """True if graph has grown >10% since last embedding run."""
        if not self.embeddings:
            return True
        if self._node_count_at_last_run == 0:
            return True
        growth = (rg.node_count - self._node_count_at_last_run) / self._node_count_at_last_run
        return growth > GRAPH_RESEED_THRESHOLD

    def run(self, rg: ReferenceGraph) -> dict[str, list[float]]:
        """
        Run node2vec on the reference graph.
        Returns dict of node_id → g_vector (64-dim).
        """
        if rg.node_count < 2:
            raise ValueError(f"Graph too small to embed: {rg.node_count} nodes. Need at least 2.")

        print(f"  Running node2vec on {rg.node_count} nodes, {rg.edge_count} edges...")

        node2vec = Node2Vec(
            rg.graph,
            dimensions=NODE2VEC_DIMENSIONS,
            walk_length=NODE2VEC_WALK_LENGTH,
            num_walks=NODE2VEC_NUM_WALKS,
            p=NODE2VEC_P,
            q=NODE2VEC_Q,
            workers=1,
            quiet=True,
        )

        model = node2vec.fit(window=10, min_count=1, batch_words=4)

        embeddings = {}
        for node_id in rg.graph.nodes:
            if node_id in model.wv:
                embeddings[node_id] = model.wv[node_id].tolist()
            else:
                # Isolated node — use zero vector
                embeddings[node_id] = [0.0] * NODE2VEC_DIMENSIONS

        self.embeddings = embeddings
        self._node_count_at_last_run = rg.node_count
        self.save()

        print(f"  Embeddings computed for {len(embeddings)} nodes ({NODE2VEC_DIMENSIONS}-dim)")
        return embeddings

    def get_vector(self, node_id: str) -> np.ndarray | None:
        """Get g-vector for a concept node."""
        if node_id in self.embeddings:
            return np.array(self.embeddings[node_id])
        return None

    def get_or_run(self, rg: ReferenceGraph) -> dict[str, list[float]]:
        """Load embeddings if fresh enough, otherwise re-run node2vec."""
        self.load()
        if self.needs_rerun(rg):
            return self.run(rg)
        print(f"  Embeddings up to date ({len(self.embeddings)} nodes)")
        return self.embeddings

    def find_nearest(self, query_vector: np.ndarray, k: int = 5) -> list[tuple[str, float]]:
        """
        Find k nearest concept nodes by cosine similarity.
        Returns list of (node_id, similarity) sorted descending.
        """
        if not self.embeddings:
            return []

        query_norm = query_vector / (np.linalg.norm(query_vector) + 1e-8)
        scores = []

        for node_id, vec in self.embeddings.items():
            v = np.array(vec)
            v_norm = v / (np.linalg.norm(v) + 1e-8)
            sim = float(np.dot(query_norm, v_norm))
            scores.append((node_id, sim))

        scores.sort(key=lambda x: x[1], reverse=True)
        return scores[:k]

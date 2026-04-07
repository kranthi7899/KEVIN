"""
ReferenceGraph — Kevin's domain knowledge graph.
Concepts as nodes, typed relations as edges.
Persisted as GraphML in data/reference_graphs/.
"""

from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path

import networkx as nx

from kevin.config import REFERENCE_GRAPHS_DIR

VALID_RELATIONS = {
    "depends_on",
    "extends",
    "part_of",
    "uses",
    "enables",
    "contrasts",
    "equivalent_to",
}


class ReferenceGraph:
    def __init__(self, domain: str):
        self.domain = domain
        self.graph: nx.DiGraph = nx.DiGraph()
        self.created_at = datetime.now().isoformat()
        self.updated_at = self.created_at
        self._path = REFERENCE_GRAPHS_DIR / f"{domain}.graphml"
        self._meta_path = REFERENCE_GRAPHS_DIR / f"{domain}_meta.json"

    # ------------------------------------------------------------------
    # Mutation
    # ------------------------------------------------------------------

    def add_concept(self, name: str, description: str = "") -> str:
        """Add a concept node. Returns node id (normalised name)."""
        node_id = self._normalise(name)
        if not self.graph.has_node(node_id):
            self.graph.add_node(node_id, label=name, description=description, added_at=datetime.now().isoformat())
        self.updated_at = datetime.now().isoformat()
        return node_id

    def add_relation(self, source: str, relation: str, target: str) -> None:
        """Add a typed edge between two concepts."""
        if relation not in VALID_RELATIONS:
            raise ValueError(f"Invalid relation '{relation}'. Must be one of {VALID_RELATIONS}")
        src_id = self.add_concept(source)
        tgt_id = self.add_concept(target)
        self.graph.add_edge(src_id, tgt_id, relation=relation)
        self.updated_at = datetime.now().isoformat()

    def add_triples(self, triples: list[dict]) -> tuple[int, int]:
        """
        Bulk add triples from graph seeder output.
        Each triple: {source, relation, target}
        Returns (nodes_added, edges_added).
        """
        nodes_before = self.graph.number_of_nodes()
        edges_before = self.graph.number_of_edges()

        for triple in triples:
            try:
                self.add_relation(triple["source"], triple["relation"], triple["target"])
            except (KeyError, ValueError):
                continue

        return (
            self.graph.number_of_nodes() - nodes_before,
            self.graph.number_of_edges() - edges_before,
        )

    # ------------------------------------------------------------------
    # Query
    # ------------------------------------------------------------------

    def get_node(self, name: str) -> dict | None:
        node_id = self._normalise(name)
        if self.graph.has_node(node_id):
            return {"id": node_id, **self.graph.nodes[node_id]}
        return None

    def get_neighbors(self, name: str, relation: str | None = None) -> list[dict]:
        node_id = self._normalise(name)
        neighbors = []
        for _, tgt, data in self.graph.out_edges(node_id, data=True):
            if relation is None or data.get("relation") == relation:
                neighbors.append({"id": tgt, "relation": data.get("relation"), **self.graph.nodes[tgt]})
        return neighbors

    def find_node(self, name: str) -> str | None:
        """Find closest matching node id for a concept name."""
        node_id = self._normalise(name)
        if self.graph.has_node(node_id):
            return node_id
        # Partial match fallback
        for nid in self.graph.nodes:
            if name.lower() in nid or nid in name.lower():
                return nid
        return None

    @property
    def node_count(self) -> int:
        return self.graph.number_of_nodes()

    @property
    def edge_count(self) -> int:
        return self.graph.number_of_edges()

    def node_list(self) -> list[str]:
        return list(self.graph.nodes)

    # ------------------------------------------------------------------
    # Persistence
    # ------------------------------------------------------------------

    def save(self) -> None:
        REFERENCE_GRAPHS_DIR.mkdir(parents=True, exist_ok=True)
        nx.write_graphml(self.graph, self._path)
        meta = {
            "domain": self.domain,
            "node_count": self.node_count,
            "edge_count": self.edge_count,
            "created_at": self.created_at,
            "updated_at": self.updated_at,
        }
        self._meta_path.write_text(json.dumps(meta, indent=2))

    @classmethod
    def load(cls, domain: str) -> "ReferenceGraph":
        rg = cls(domain)
        if rg._path.exists():
            rg.graph = nx.read_graphml(rg._path)
            if rg._meta_path.exists():
                meta = json.loads(rg._meta_path.read_text())
                rg.created_at = meta.get("created_at", rg.created_at)
                rg.updated_at = meta.get("updated_at", rg.updated_at)
        return rg

    @classmethod
    def exists(cls, domain: str) -> bool:
        return (REFERENCE_GRAPHS_DIR / f"{domain}.graphml").exists()

    # ------------------------------------------------------------------
    # Internal
    # ------------------------------------------------------------------

    @staticmethod
    def _normalise(name: str) -> str:
        return name.strip().lower().replace(" ", "_").replace("-", "_")

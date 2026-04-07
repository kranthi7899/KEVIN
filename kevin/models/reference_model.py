"""Reference Model — the domain knowledge graph with structural embeddings."""

from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any
import networkx as nx


@dataclass
class ReferenceModel:
    """
    Reference Model — the domain knowledge graph with node2vec embeddings.
    Analogous to medial entorhinal cortex: structural backbone, domain-wide.
    """

    domain: str
    graph: nx.DiGraph = field(default_factory=nx.DiGraph)  # concepts as nodes, relations as edges
    node_embeddings: dict[str, list[float]] = field(
        default_factory=dict
    )  # node_id -> g-vector (64-dim)
    edge_types: set[str] = field(
        default_factory=lambda: {
            "depends_on",
            "extends",
            "part_of",
            "uses",
            "enables",
            "contrasts",
            "equivalent_to",
        }
    )

    last_updated: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    last_embedding_run: datetime = field(default_factory=lambda: datetime.now(timezone.utc))

    @property
    def node_count(self) -> int:
        """Number of concept nodes."""
        return self.graph.number_of_nodes()

    @property
    def edge_count(self) -> int:
        """Number of relations."""
        return self.graph.number_of_edges()

    def add_concept(
        self, node_id: str, **metadata: Any
    ) -> None:
        """Add a concept node to the graph."""
        self.graph.add_node(node_id, **metadata)
        self.last_updated = datetime.now(timezone.utc)

    def add_relation(
        self, source: str, target: str, relation_type: str, **metadata: Any
    ) -> None:
        """Add a typed relation between two concepts."""
        self.graph.add_edge(source, target, relation_type=relation_type, **metadata)
        self.last_updated = datetime.now(timezone.utc)

    def get_node(self, node_id: str) -> dict[str, Any] | None:
        """Get a concept node."""
        if self.graph.has_node(node_id):
            return dict(self.graph.nodes[node_id])
        return None

    def get_neighbors(self, node_id: str, direction: str = "both") -> list[str]:
        """Get neighboring concepts."""
        if not self.graph.has_node(node_id):
            return []

        if direction == "out":
            return list(self.graph.successors(node_id))
        elif direction == "in":
            return list(self.graph.predecessors(node_id))
        else:
            return list(self.graph.neighbors(node_id))

    def get_embedding(self, node_id: str) -> list[float] | None:
        """Get g-vector for a concept."""
        return self.node_embeddings.get(node_id)

    def set_embeddings(self, embeddings: dict[str, list[float]]) -> None:
        """Set node2vec embeddings."""
        self.node_embeddings = embeddings
        self.last_embedding_run = datetime.now(timezone.utc)

    def needs_reembedding(self, threshold: float = 0.1) -> bool:
        """Has the graph changed significantly since last embedding?"""
        # Reembed if >10% of nodes are new (not in embeddings)
        if not self.node_embeddings:
            return True

        new_nodes = self.node_count - len(self.node_embeddings)
        return new_nodes / max(self.node_count, 1) > threshold

    def get_subgraph(self, nodes: list[str]) -> nx.DiGraph:
        """Get subgraph containing specified nodes."""
        return self.graph.subgraph(nodes).copy()

    def to_dict(self) -> dict[str, Any]:
        """Serialize to dict for storage."""
        return {
            "domain": self.domain,
            "nodes": list(self.graph.nodes()),
            "edges": list(self.graph.edges(data=True)),
            "node_embeddings": self.node_embeddings,
            "last_updated": self.last_updated.isoformat(),
            "last_embedding_run": self.last_embedding_run.isoformat(),
        }

import json
from pathlib import Path

import chromadb

from kevin.schemas.memory_unit import MemoryUnit

_STORE_PATH = str(Path(__file__).parent.parent / "store")
_client = chromadb.PersistentClient(path=_STORE_PATH)
_collection = _client.get_or_create_collection(
    name="memory_units",
    metadata={"hnsw:space": "cosine"},
)


def store(mu: MemoryUnit) -> None:
    _collection.add(
        ids=[mu.id],
        documents=[mu.user_representation],
        metadatas=[{
            "source": mu.source,
            "domain": mu.domain,
            "knowledge_type": mu.knowledge_type,
            "depth_signal": mu.depth_signal,
            "timestamp": mu.timestamp,
            "source_content": mu.source_content,
        }],
    )


def retrieve(query: str, n: int = 5) -> list[MemoryUnit]:
    results = _collection.query(query_texts=[query], n_results=min(n, _collection.count()))
    units = []
    for i, doc in enumerate(results["documents"][0]):
        meta = results["metadatas"][0][i]
        mu = MemoryUnit(
            id=results["ids"][0][i],
            source=meta["source"],
            source_content=meta["source_content"],
            domain=meta["domain"],
            knowledge_type=meta["knowledge_type"],
            user_representation=doc,
            depth_signal=meta["depth_signal"],
            timestamp=meta["timestamp"],
        )
        units.append(mu)
    return units

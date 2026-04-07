"""
PathIntegrator — tracks the user's trajectory through g-space during a session.
Maintains g_current (64-dim) and g_history (full session trajectory).
"""

from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path

import numpy as np

from kevin.config import PATH_INTEGRATION_ALPHA, SESSIONS_DIR, VECTOR_DIM_G


class PathIntegrator:
    def __init__(self, domain: str, session_id: str):
        self.domain = domain
        self.session_id = session_id
        self.g_current: np.ndarray = np.zeros(VECTOR_DIM_G)
        self.g_history: list[np.ndarray] = []
        self.concept_history: list[str] = []  # node_ids visited
        self._initialized = False
        self._session_path = SESSIONS_DIR / f"{session_id}_trajectory.json"

    def initialize(self, domain_centroid: np.ndarray | None = None) -> None:
        """
        Initialize g_current.
        If centroid provided (mean of all g-vectors in domain), start there.
        Otherwise start at zero.
        """
        if domain_centroid is not None:
            self.g_current = domain_centroid.copy()
        else:
            self.g_current = np.zeros(VECTOR_DIM_G)
        self._initialized = True

    def update(self, node_id: str, g_node: np.ndarray) -> np.ndarray:
        """
        Smooth update: g_new = α * g_current + (1-α) * g_node
        High α = momentum (trajectory has inertia).
        Low α = jumps to new position immediately.
        Returns new g_current.
        """
        if not self._initialized:
            self.initialize()

        alpha = PATH_INTEGRATION_ALPHA
        self.g_current = alpha * self.g_current + (1 - alpha) * g_node
        self.g_history.append(self.g_current.copy())
        self.concept_history.append(node_id)
        return self.g_current

    def get_trajectory(self) -> list[list[float]]:
        """Return full session trajectory as list of g-vectors."""
        return [g.tolist() for g in self.g_history]

    def detect_return(self, threshold: float = 0.85) -> tuple[bool, int | None]:
        """
        Check if current g_current is near a previously visited position.
        Returns (is_return, step_index_of_prior_visit).
        Uses cosine similarity.
        """
        if len(self.g_history) < 2:
            return False, None

        current_norm = self.g_current / (np.linalg.norm(self.g_current) + 1e-8)

        # Check all positions except the most recent
        for i, past_g in enumerate(self.g_history[:-1]):
            past_norm = past_g / (np.linalg.norm(past_g) + 1e-8)
            sim = float(np.dot(current_norm, past_norm))
            if sim >= threshold:
                return True, i

        return False, None

    def get_arrival_direction(self) -> str:
        """
        Describe which conceptual path led to current position.
        Returns a string of the last 3 concept nodes visited.
        """
        if not self.concept_history:
            return "session_start"
        recent = self.concept_history[-3:]
        return " → ".join(recent)

    def domain_centroid(self, embeddings: dict[str, list[float]]) -> np.ndarray:
        """Compute mean g-vector across all domain nodes — used for initialization."""
        if not embeddings:
            return np.zeros(VECTOR_DIM_G)
        vectors = [np.array(v) for v in embeddings.values()]
        return np.mean(vectors, axis=0)

    def save(self) -> None:
        """Persist trajectory to sessions directory."""
        SESSIONS_DIR.mkdir(parents=True, exist_ok=True)
        data = {
            "session_id": self.session_id,
            "domain": self.domain,
            "saved_at": datetime.now().isoformat(),
            "g_current": self.g_current.tolist(),
            "concept_history": self.concept_history,
            "trajectory": self.get_trajectory(),
        }
        self._session_path.write_text(json.dumps(data, indent=2))

    @classmethod
    def load(cls, session_id: str, domain: str) -> "PathIntegrator":
        pi = cls(domain, session_id)
        path = SESSIONS_DIR / f"{session_id}_trajectory.json"
        if path.exists():
            data = json.loads(path.read_text())
            pi.g_current = np.array(data["g_current"])
            pi.concept_history = data["concept_history"]
            pi.g_history = [np.array(g) for g in data["trajectory"]]
            pi._initialized = True
        return pi

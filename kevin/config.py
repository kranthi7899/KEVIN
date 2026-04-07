"""
Kevin configuration — environment vars, paths, model IDs, constants.
"""

import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

# Project paths
PROJECT_ROOT = Path(__file__).parent.parent
DATA_DIR = PROJECT_ROOT / "data"
CHROMA_DIR = PROJECT_ROOT / "data" / "chroma_db"
REFERENCE_GRAPHS_DIR = DATA_DIR / "reference_graphs"
SESSIONS_DIR = DATA_DIR / "sessions"
PROMPTS_DIR = PROJECT_ROOT / "prompts"
DB_PATH = DATA_DIR / "kevin.db"

# Create directories if they don't exist
for directory in [DATA_DIR, CHROMA_DIR, REFERENCE_GRAPHS_DIR, SESSIONS_DIR]:
    directory.mkdir(parents=True, exist_ok=True)

# API keys
ANTHROPIC_API_KEY = os.environ.get("ANTHROPIC_API_KEY")

# Model IDs
MODEL_PERSONA = "claude-haiku-4-5-20251001"  # Fast, sensory layer
MODEL_EGO = "claude-opus-4-6"  # Heavy interpretation
MODEL_RETRIEVAL = "claude-opus-4-6"  # Reconstruction

# Vector & embedding dimensions
VECTOR_DIM_G = 64  # Structural position (node2vec)
VECTOR_DIM_X = 1536  # Content embedding (Claude text-embedding-3-small equivalent)
VECTOR_DIM_P = VECTOR_DIM_G + VECTOR_DIM_X  # Conjunctive binding

# Path integration
PATH_INTEGRATION_ALPHA = 0.7  # Smoothing factor: high α = momentum, low α = jumps
CONJUNCTIVE_BINDING_G_WEIGHT = 0.4  # Weight for g in conjunction
CONJUNCTIVE_BINDING_X_WEIGHT = 0.6  # Weight for x in conjunction

# Graph seeding
NODE2VEC_DIMENSIONS = 64
NODE2VEC_WALK_LENGTH = 30
NODE2VEC_NUM_WALKS = 200
NODE2VEC_P = 1.0  # Return parameter
NODE2VEC_Q = 1.0  # In-out parameter
GRAPH_RESEED_THRESHOLD = 0.1  # Re-run node2vec if >10% new nodes

# Storage
CHROMA_COLLECTION_PERSISTENT = "kevin_permanent_mus"

# EGO State
EGO_STATE_PATH = DATA_DIR / "ego_state.json"
EGO_STATE_EVOLUTION_THRESHOLD = 10  # Evolve EGO State every N MUs
WARMTH_THRESHOLD = 5  # MU count to transition from cold to warm

# Retrieval
TOP_K_RETRIEVAL = 5
PREDICTION_ERROR_THRESHOLD_HIGH = 0.7  # High divergence
PREDICTION_ERROR_THRESHOLD_LOW = 0.3  # Low divergence

# Thread formation
DTW_TRAJECTORY_THRESHOLD = 0.5  # DTW distance for matching trajectories
DTW_MIN_LENGTH = 3  # Min trajectory length to consider for threading

# Logging
LOG_LEVEL = os.environ.get("LOG_LEVEL", "INFO")

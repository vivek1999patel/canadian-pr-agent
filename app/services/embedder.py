import logging
from functools import lru_cache
from sentence_transformers import SentenceTransformer

logger = logging.getLogger(__name__)

# Load sentencetransformer models once and cache it for later use
@lru_cache(maxsize=1)
def get_embedder() -> SentenceTransformer:
    return SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")

# Function to embed text using sentencetransformer model
def embed_text(text):
    try:
        logger.info("Embedding user query for vector search.")
        model = get_embedder()
        vector = model.encode(text, normalize_embeddings=True).tolist()
        logger.info("Embedded user query.")
        return vector
    except Exception as e:
        logger.exception("Failed to embed user query.")
        return [0.0] * 384  # Return zero vector (all-MiniLM-L6-v2 has 384 dimensions)

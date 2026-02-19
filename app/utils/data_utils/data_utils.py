import json
import logging
from functools import lru_cache
from sentence_transformers import SentenceTransformer

logger = logging.getLogger(__name__)

def read_json_file(file_path):
    logger.info(f"Loading JSON data for {file_path}")
    try:
        with open(file_path, 'r', encoding='utf-8') as file:
            data = json.load(file)

        logger.info("Successfully loaded JSON data.")
        return data
    except FileNotFoundError:
        logger.exception(f"The file was not found. Check if the file path {file_path} is correct.")
        raise
    except json.JSONDecodeError:
        logger.exception(f"The file {file_path} contains invalid JSON syntax.")
        raise
    except UnicodeDecodeError:
        logger.exception(f"Unable to decode the file {file_path}. Please check the file's encoding.")
        raise

def store_json_data(file_path, data):
    """Store data as pretty JSON file."""

    logger.info(f"Storing JSON Data at {file_path}")
    try:
        if data is None:
            raise ValueError("Cannot store None data")

        with open(file_path, 'w') as file:
            json.dump(data, file, indent=2)
        logger.info(f"Successfully stored JSON: {len(str(data))} chars.")
    except (PermissionError, OSError) as e:
        logger.exception(f"Cannot write to {file_path} (permissions/disk)")
        raise RuntimeError(f"Failed to store JSON at {file_path}") from e
        
    except (TypeError, ValueError) as e:
        logger.exception(f"Invalid data for JSON at {file_path}: {e}")
        raise ValueError(f"Cannot serialize {type(data)} to JSON") from e
        
    except UnicodeEncodeError as e:
        logger.exception(f"Encoding issue writing {file_path}")
        raise RuntimeError(f"JSON contains invalid UTF-8 at {file_path}") from e
        
    except Exception as e:
        logger.exception(f"Unexpected error storing {file_path}")
        raise RuntimeError(f"JSON storage failed: {e}") from e

def read_text_file(file_path):
    logger.info(f"Reading Text data from {file_path}")
    try:
        with open(file_path, 'r', encoding='utf-8') as file:
            data = file.read()

        logger.info("Successfully read text data.")
        return data
    except FileNotFoundError as e:
        logger.exception(f"File not found: {file_path}")
        raise
    except UnicodeDecodeError as e:
        logger.exception(f"Failed to decode {file_path} (encoding issue)")
        raise
    except (PermissionError, OSError) as e:
        logger.exception(f"File access failed for {file_path}")
        raise

# Load sentencetransformer models once and cache it for later use
@lru_cache(maxsize=1)
def get_embedder() -> SentenceTransformer:
    """
    Load MiniLM embedder once (384-dim, fast, English-optimized).
    
    Returns 384-dim normalized vectors perfect for Weaviate hybrid search.
    """

    logger.info("Loading SentenceTransformer 'all-MiniLM-L6-v2'...")
    try:
        model = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")
        logger.info(f"✅ Embedder ready (dim={model.get_sentence_embedding_dimension()}, device={model.device})")
        return model
    except Exception as e:
        logger.exception("Failed to load embedder model")
        raise RuntimeError("Cannot load embedding model") from e

def embed_text(text: str):
    """
    Generate 384-dim embedding for semantic search.
    
    Args:
        text: Search text (e.g., from build_search_text())
        
    Returns:
        Normalized 384-dim vector [float] for Weaviate
        
    Raises:
        RuntimeError: Model failure, OOM, invalid input
    """
    
    if not text or not text.strip():
        logger.warning("Empty text passed to embed_text")
        raise ValueError("Cannot embed empty text")

    logger.debug(f"Embedding text ({len(text)} chars)")
    try:
        model = get_embedder()

        vector = model.encode(
            text, 
            normalize_embeddings=True,
            show_progress_bar=False,
            batch_size=1
            ).tolist()
        
        logger.debug(f"✅ Embedding complete (dim={len(vector)})")
        return vector
    
    except RuntimeError as e:
        # SentenceTransformer internal errors (rare)
        logger.exception("Model encode failed")
        raise RuntimeError("Embedding computation failed") from e
        
    except Exception as e:
        logger.exception("Unexpected embedding error")
        raise RuntimeError("Cannot generate embedding") from e
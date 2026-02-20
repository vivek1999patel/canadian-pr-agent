import os
import json
import redis
import logging
from dotenv import load_dotenv
from datetime import datetime, date
from typing import Any, Dict, Optional

logger = logging.getLogger(__name__)
load_dotenv()

REDIS_URL = os.getenv("REDIS_URL")
redis_client: Optional[redis.Redis] = None

def get_redis_client() -> redis.Redis:
    """
    Singleton Redis client from REDIS_URL env var.
    
    Lazy init with ping health check.
    
    Examples:
        redis://localhost:6379/0
        redis://:password@cluster.aws:6379/0
        rediss://tls-host:6380/0 (TLS)
    
    Raises:
        RuntimeError: Connection/ping failure
    """
    global redis_client

    if redis_client is not None:
        logger.debug("Returning cached Redis client")
        return redis_client
    
    if not REDIS_URL:
        raise ValueError("REDIS_URL environment variable required")
    
    logger.info(f"Initializing Redis client: {REDIS_URL.split('@')[-1] if '@' in REDIS_URL else REDIS_URL}")

    try:
        redis_client = redis.Redis.from_url(
            REDIS_URL, 
            decode_responses = True,
            socket_connect_timeout = 5,
            socket_timeout = 5,
        )

        # Health Check
        redis_client.ping()
        logger.info("Redis client connected")
        return redis_client
    
    except redis.ConnectionError as e:
        logger.error(f"Redis connection failed: {REDIS_URL}: {e}", exc_info=True)
        raise RuntimeError(f"Failed to connect to Redis at {REDIS_URL}") from e
        
    except Exception as e:
        logger.error(f"Redis init error: {e}", exc_info=True)
        raise RuntimeError(f"Redis initialization failed: {e}") from e

def _json_serializer(obj):
    """Custom JSON serializer for datetime/date."""

    if isinstance(obj, (datetime, date)):
        return obj.isoformat()
    try:
        return str(obj)
    except Exception:
        raise TypeError(f"Type {type(obj)} not serializable")

def session_key(session_id: str) -> str:
    """
    Redis key pattern for sessions.
    
    Format: "session:{uuid}"
    """
    if not session_id:
        raise ValueError("session_id cannot be empty")
    return f"session:{session_id}"

def set_session_data(session_id: str, data: Dict[str, Any], ttl_seconds: int) -> None:
    """
    Store session state as JSON with TTL expiry.
    
    Overwrites existing session_id.
    
    Args:
        session_id: UUID string
        data: SessionState.model_dump()
        ttl_seconds: Expiry (e.g., 12*3600 = 12hr)
    """
    logger.debug(f"Saving session {session_id} (TTL={ttl_seconds}s)")

    client = get_redis_client()
    key = session_key(session_id)

    try:
        payload = json.dumps(data, default=_json_serializer)
        client.setex(key, ttl_seconds, payload)
        logger.debug(f"Session saved: {session_id}")
    except redis.RedisError as e:
        logger.error(f"Redis SET failed {session_id}: {e}", exc_info=True)
        raise RuntimeError(f"Failed to save session {session_id}") from e
    except Exception as e:
        logger.error(f"JSON serialization failed {session_id}: {e}", exc_info=True)
        raise RuntimeError(f"Session serialization error: {e}") from e

def get_session_data(session_id: str) -> Optional[Dict[str, Any]]:
    """
    Load session JSON → dict or None (expired/missing).
    
    Args:
        session_id: UUID string
        
    Returns:
        SessionState.model_dump() or None
    """
    logger.debug(f"Loading session: {session_id}")

    client = get_redis_client()
    key = session_key(session_id)

    raw = client.get(session_key(session_id))
    if raw is None:
        return None
    
    try:
        raw = client.get(key)
        if raw is None:
            logger.debug(f"Session missing/expired: {session_id}")
            return None
        
        data = json.loads(raw)
        logger.debug(f"Session loaded: {session_id}")
        return data
        
    except redis.RedisError as e:
        logger.error(f"Redis GET failed {session_id}: {e}", exc_info=True)
        raise RuntimeError(f"Failed to load session {session_id}") from e
        
    except json.JSONDecodeError as e:
        logger.error(f"Corrupt session data {session_id}: {e}", exc_info=True)
        return None  # Graceful degradation
        
    except Exception as e:
        logger.error(f"Unexpected session load error {session_id}: {e}", exc_info=True)
        raise RuntimeError(f"Session load error: {e}") from e
    
def delete_session_data(session_id: str) -> None:
    """
    Delete session key (idempotent).
    
    Args:
        session_id: UUID string
    """
    logger.debug(f"Deleting session: {session_id}")

    if not session_id:
        raise ValueError("session_id cannot be empty")
    
    client = get_redis_client()
    key = session_key(session_id)
    
    try:
        deleted = client.delete(key)
        logger.info(f"Session deleted: {session_id} (count={deleted})")
    except redis.RedisError as e:
        logger.error(f"Redis DELETE failed {session_id}: {e}", exc_info=True)
        raise RuntimeError(f"Failed to delete session {session_id}") from e
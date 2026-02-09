import os
import json
import redis
from dotenv import load_dotenv
from datetime import datetime, date
from typing import Any, Dict, Optional

load_dotenv()

REDIS_URL = os.getenv("REDIS_URL")

redis_client: Optional[redis.Redis] = None

def get_redis_client() -> redis.Redis:
    """
    Return a singleton Redis client, configured from REDIS_URL.

    Expected REDIS_URL examples:
    - redis://localhost:6379/0
    - redis://:password@hostname:6379/0
    """
    global redis_client

    if redis_client is not None:
        return redis_client
    
    redis_client = redis.Redis.from_url(
        REDIS_URL, 
        decode_responses = True,
    )

    try:
        redis_client.ping()
    except Exception as e:
        raise RuntimeError(f"Failed to connect to Redis at {REDIS_URL}: {e}") from e
    
    return redis_client

def _json_serializer(obj):
    if isinstance(obj, (datetime, date)):
        return obj.isoformat()
    try:
        return str(obj)
    except Exception:
        raise TypeError(f"Type {type(obj)} not serializable")

def session_key(session_id: str) -> str:
    """
    Build the Redis key for a given session id.
    """
    return f"session:{session_id}"

def set_session_data(session_id: str, data: Dict[str, Any], ttl_seconds: int) -> None:
    """
    Store entire session payload (profile + matched_programs + conversation) as JSON.

    Overwrites any existing value for that session_id.
    TTL (in seconds) controls session expiry (e.g., 12 * 3600 for 12 hours).
    """

    client = get_redis_client()
    payload = json.dumps(data, default=_json_serializer)
    client.setex(session_key(session_id), ttl_seconds, payload)

def get_session_data(session_id: str) -> Optional[Dict[str, Any]]:
    """
    Retrieve entire session payload as dict, or None if not found/expired.

    Expected structure (example):
    {
        "user_profile": {...},
        "matched_programs": [...],
        "conversation": [
            {"role": "assistant", "content": "initial recommendation"},
            {"role": "user", "content": "question 1"},
            ...
        ],
        "created_at": "...",
        "last_accessed": "..."
    }
    """
    client = get_redis_client()
    raw = client.get(session_key(session_id))
    if raw is None:
        return None
    
    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        return None
    
def delete_session_data(session_id: str) -> None:
    """
    Delete a session from Redis.
    """
    client = get_redis_client()
    client.delete(session_key(session_id))
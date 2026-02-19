import os
import logging
import weaviate
from dotenv import load_dotenv
from weaviate.classes.init import Auth, Config

load_dotenv()
logger = logging.getLogger(__name__)

def instantiate_weaviate_client():
    """Instantiate ready Weaviate Cloud client or raise."""
    WEAVIATE_URL = os.getenv("WEAVIATE_URL")
    WEAVIATE_API_KEY = os.getenv("WEAVIATE_API_KEY")

    if not WEAVIATE_URL or not WEAVIATE_API_KEY:
        raise ValueError("Missing WEAVIATE_URL or WEAVIATE_API_KEY env vars")

    logger.info("Connecting to Weaviate Cloud...")
    try:
        client=weaviate.connect_to_weaviate_cloud(
            cluster_url=WEAVIATE_URL,
            auth_credentials=Auth.api_key(WEAVIATE_API_KEY),
            additional_config=Config(
                timeout_config=weaviate.config.TimeoutConfig(
                    init=30.0,
                    query=10.0
                )
            )
        )

        # Verify connection
        if not client.is_ready():
            client.close()
            raise RuntimeError("Weaviate client connected but not ready")
        
        logger.info("Weaviate client ready ✓")
        return client
    except ValueError as e:
        logger.exception("Invalid configuration")
        raise
        
    except (weaviate.WeaviateConnectionError, weaviate.WeaviateStartUpError):
        logger.exception("Cannot connect to Weaviate cluster")
        raise RuntimeError("Weaviate unavailable") from e
        
    except weaviate.WeaviateAuthenticationFailedError:
        logger.exception("Invalid Weaviate API key")
        raise RuntimeError("Weaviate authentication failed") from e
        
    except Exception as e:
        logger.exception("Unexpected Weaviate connection error")
        raise RuntimeError("Failed to initialize Weaviate") from e
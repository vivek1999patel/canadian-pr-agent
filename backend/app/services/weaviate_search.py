import logging
import weaviate.classes as wvc
from app.services.weaviate_client import get_weaviate_client

logger = logging.getLogger(__name__)

'''
Function to perfomr vector search on weaviate database
'''
def perform_vector_search_weaviate(search_vector):
    client = None
    try:
        logger.info("Performing vector search in Weaviate.")
        client = get_weaviate_client()
        pr_programs_data = client.collections.get("pr_programs")
        response = pr_programs_data.query.near_vector(
            near_vector=search_vector,
            limit=3,
            return_metadata=wvc.query.MetadataQuery(certainty=True)
        )
        logger.info("Completed vector search in Weaviate.")

        return response
    except Exception:
        logger.exception("Failed to perform vector search in Weaviate.")
        raise
    finally:
        if client is not None:
            try:
                client.close()
            except Exception:
                logger.exception("Error while closing Weaviate client")
import weaviate.classes as wvc
from app.services.weaviate_client import get_weaviate_client

'''
Function to perfomr vector search on weaviate database
'''
def perform_vector_search_weaviate(search_vector):
    try:
        client = get_weaviate_client()
        pr_programs_data = client.collections.get("pr_programs")
        response = pr_programs_data.query.near_vector(
            near_vector=search_vector,
            limit=3,
            return_metadata=wvc.query.MetadataQuery(certainty=True)
        )

        return response
    finally:
        client.close()
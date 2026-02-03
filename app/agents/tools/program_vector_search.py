import logging
import weaviate.classes as wvc
from app.services.embedder import embed_text
from typing import TypedDict, List, Any, Dict
from app.utils.data_utils.weaviate_utils import instantiate_weaviate_client

logger = logging.getLogger(__name__)

def format_weaviate_response(response):
    formatted_results: List[Dict[str, Any]] = []
    for i, obj in enumerate(response.objects):
        program = obj.properties
        formatted_results.append(program)

    return formatted_results

def search_programs_by_profile(profile, query_text):
    '''
    Function to perform vector search on Weaviate Database
    to find out the best programs based on user profile
    '''
    client = None
    try:
        print("Start Operation to find related PR programs.")
        # vectorize the client profile
        search_vector = embed_text(query_text)

        # Get matching programs from DB
        client = instantiate_weaviate_client()
        pr_programs_data = client.collections.get("Pr_programs")
        response = pr_programs_data.query.near_vector(
            near_vector=search_vector,
            limit=5,
            return_metadata=wvc.query.MetadataQuery(certainty=True)
        )
        print("Successfully found related PR programs.")

        # Format response
        formatted_response = format_weaviate_response(response)
        return formatted_response
    except Exception as e:
        print(f"Unexpected error occured {e}")
    finally:
        if client is not None:
            try:
                client.close()
            except Exception as e:
                print(f"Error occured while closing Weaviate client connection {e}")

# def main():
#     profile = {
#         "age": 27,
#         "occupation": "Dental frontdesk administrator",
#         "years_experience": 2,
#         "language_clb": 8,
#         "target_province": "Any",
#     }

#     query_text = f"{profile['age']} year old {profile['occupation']} with {profile['years_experience']} years of experience CLB {profile['language_clb']}, wants PR in {profile['target_province']}."

#     response = search_programs_by_profile(profile=profile, query_text=query_text)
#     print(response)

# if __name__=="__main__":
#     main()
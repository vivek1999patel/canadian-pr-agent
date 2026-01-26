import logging
from app.services.embedder import embed_text
from app.services.weaviate_search import perform_vector_search_weaviate

logger = logging.getLogger(__name__)

'''
Function to perform vector search on Weaviate Database
to find out the best programs based on user profile
'''
def search_programs_by_profile(profile, query_text):

    logger.info("Start Operation to find related PR programs.")
    # vectorize the client profile
    search_vector = embed_text(query_text)
    # call function to perform vector search for client profile
    response = perform_vector_search_weaviate(profile, search_vector)
    # return matched programs details
    logger.info("Successfully found related PR programs.")

    # # Below code is added for testing purpose
    # if len(response.objects) < 1:
    #     print("No matched programs found")
    # for i, obj in enumerate(response.objects):
    #     # temp variable to store details of each object (pr_program)
    #     program = obj.properties
    #     print(f"PR Program # {i+1}")
    #     print(f"PR Program Name: {program.get("name")}")
    #     print(f"Certainty of program: {obj.metadata.certainty}")
    
    return response

# def main():
#     profile = {
#         "age": 27,
#         "occupation": "Dental frontdesk administrator",
#         "years_experience": 2,
#         "language_clb": 8,
#         "target_province": "Any",
#     }

#     query_text = f"{profile['age']} year old {profile['occupation']} with {profile['years_experience']} years of experience CLB {profile['language_clb']}, wants PR in {profile['target_province']}."

#     search_programs_by_profile(profile=profile, query_text=query_text)

# if __name__=="__main__":
#     main()
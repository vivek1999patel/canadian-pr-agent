import logging
from app.services.embedder import embed_text
from app.services.weaviate_search import perform_vector_search_weaviate

logger = logging.getLogger(__name__)

'''
Function to perform vector search on Weaviate Database
to find out the best programs based on user profile
'''
def search_programs_by_profile(profile):

    logger.info("Start Operation to find related PR programs.")
    # vectorize the client profile
    search_vector = embed_text(profile)
    # call function to perform vector search for client profile
    response = perform_vector_search_weaviate(search_vector)
    # return matched programs details
    logger.info("Successfully found related PR programs.")
    
    return response
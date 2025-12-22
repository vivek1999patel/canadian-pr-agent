from app.models.embedder_model import embed_text
from app.services.weaviate_search import perform_vector_search_weaviate

'''
Function to perform vector search on Weaviate Database
to find out the best programs based on user profile
'''
def search_programs_by_profile(profile):
    try:
        # vectorize the client profile
        search_vector = embed_text(profile)
        # call function to perform vector search for client profile
        response = perform_vector_search_weaviate(search_vector)
        # return matched programs details
        for i, obj in enumerate(response.objects):
            print(f"\n--- Object {i+1} ---")
            print(f"Properties: {obj.properties}")
            print(f"Certainty: {obj.metadata.certainty}")
            print(f"UUID: {obj.uuid}")
    finally:
        print("PR Programs search completed")

if __name__ == "__main__":
    search_programs_by_profile("Skilled worker with 5 years foreign experience, IELTS 7.5, wants PR in Canada via Express Entry and not living in Ontario")
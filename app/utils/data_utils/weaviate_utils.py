import os
import weaviate
from dotenv import load_dotenv
from weaviate.classes.init import Auth

load_dotenv()

def instantiate_weaviate_client():
    """Instantiate Weaviate DB client."""
    WEAVIATE_URL = os.getenv("WEAVIATE_URL")
    WEAVIATE_API_KEY = os.getenv("WEAVIATE_API_KEY")

    try:
        client=weaviate.connect_to_weaviate_cloud(
            cluster_url=WEAVIATE_URL,
            auth_credentials=Auth.api_key(WEAVIATE_API_KEY)
        )
    except Exception as e:
        print(f"Unexpected error occured {e}")

    if not client.is_ready():
        client.close()

    return client
import os
import weaviate.classes as wvc
import logging

from app.core.logging import setup_logging
from app.services.weaviate_client import get_weaviate_client, create_weaviate_collection, insert_data_into_weaviate_database
from app.services.embedder import embed_text
from app.utils.utils import read_yaml_data, combine_search_text

logger = logging.getLogger(__name__)

def load_data():
    client = None
    try:
        logger.info("Start Loading PR Programs Data")

        client = get_weaviate_client()
        create_weaviate_collection(client)
        pr_program_data = read_yaml_data(
            os.path.join(os.path.dirname(__file__), "../data/programs.yaml")
        )

        for program in pr_program_data['programs']:
            # Call combine_search_text function
            search_text = combine_search_text(program)
            # Embed data using sentence transformer model
            vector = embed_text(search_text)
            # Insert data into weaviate collection
            insert_data_into_weaviate_database(client, program, search_text, vector)

        logger.info("PR Programs are loaded successfully")
    except Exception as e:
        logger.error(f"An error occurred while loading PR Programs Data: {e}")
    finally:
        if client:
            client.close()

if __name__=="__main__":
    setup_logging()
    load_data()
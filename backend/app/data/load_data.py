from ..services import weaviate_client as wc
from ..models import embedder_model as m
from ..utils import utils as utils
import weaviate.classes as wvc
import os

def load_data():
    try:
        client = wc.get_weaviate_client()
        wc.create_weaviate_collection(client)
        pr_program_data = utils.read_yaml_data(
            os.path.join(os.path.dirname(__file__), "programs.yaml")
        )

        # print("PR program data: ", pr_program_data)

        for program in pr_program_data['programs']:
            # Call combine_search_text function
            search_text = utils.combine_search_text(program)
            # Embed data using sentence transformer model
            vector = m.embed_text(search_text)
            # Insert data into weaviate collection
            wc.insert_data_into_weaviate_database(client, program, search_text, vector)
            print(f"Program {program['name']} is inserted into weaviate database.")
    finally:
        client.close()

if __name__=="__main__":
    load_data()
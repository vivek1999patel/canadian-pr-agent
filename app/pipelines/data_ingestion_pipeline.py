from app.utils.data_utils.data_utils import read_json_file
from app.components.data_ingestion import create_weaviate_collection, ingest_program_into_weaviate

PROGRAM_JSON_DATA_BASEPATH="data/extracted_program_json_data/pr_programs_data.json"

def inseart_data():
    try:
        print("Start Loading PR Programs Data")

        create_weaviate_collection()

        pr_program_json_data=read_json_file(PROGRAM_JSON_DATA_BASEPATH)
        for program in pr_program_json_data:
            ingest_program_into_weaviate(program)
        
        print("PR Programs are loaded successfully")
    except Exception as e:
        print(f"Unexpected Error occured {e}")

if __name__=="__main__":
    inseart_data()
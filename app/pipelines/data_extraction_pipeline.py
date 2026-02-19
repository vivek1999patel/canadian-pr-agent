import json
import logging
from app.components.data_extraction import (
    build_extraction_prompt, 
    load_pr_program_names_urls, 
    load_pr_program_content, 
    store_generated_json_data, 
    extract_json_data
)

logger = logging.getLogger(__name__)

def extract_and_store_json_data():
    logger.info("START JSON Data Extraction and Storing Pipeline")
    try:
        result=[]
        pr_programs=load_pr_program_names_urls()
        
        for key, value in pr_programs.items():
            content=load_pr_program_content(key, "v2")
            
            prompt=build_extraction_prompt(content)

            extracted_json_data=extract_json_data(prompt)
            extracted_json_data=json.loads(extracted_json_data)
            extracted_json_data['program_urls']=value
            result.append(extracted_json_data)
            logger.info(f"Successfully extracted JSON data for {key}")

        store_generated_json_data(result)
        logger.info("END JSON Data Extraction and Storing Pipeline.")
    except Exception as e:
        logger.exception(f"An unexpected error occured: {e}")

if __name__=="__main__":
    extract_and_store_json_data()
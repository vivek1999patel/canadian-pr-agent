# TO-DO:
# 1. Build json data extraction pipeline

import json
from app.components.data_extraction import build_extraction_prompt, load_pr_programs_name_urls, load_pr_program_content, store_generated_json_data, extract_json_data

def extract_and_store_json_data():
    try:
        result=[]
        pr_programs=load_pr_programs_name_urls()
        
        for key, value in pr_programs.items():
            content=load_pr_program_content(key, "v2")
            
            prompt=build_extraction_prompt(content)

            extracted_json_data=extract_json_data(prompt)
            extracted_json_data=json.loads(extracted_json_data)
            extracted_json_data['program_urls']=value
            result.append(extracted_json_data)
            print(f"{key}: JSON Data Extracted.")

        store_generated_json_data(result)
    except Exception as e:
        print(f"An unexpected error occured: {e}")

if __name__=="__main__":
    extract_and_store_json_data()
# TO-DO:
# 1. load universal JSON Schema
#   1.1 Util function to read JSON file data
# 2. load prompt template
# 3. load PR Programs -> URL mapping JSON
# 4. load content for each program
# 5. Build final prompt by injecting JSON schema and content
# 6. Extract structured JSON data for each program and store it

import os
import json
import anthropic
from dotenv import load_dotenv
from app.utils.data_utils.data_utils import read_json_file, store_json_data, read_text_file

load_dotenv()

PR_PROGRAM_CONTENT_BASE_PATH="data/scrapped_data"
SYSTEM_PROMPT_TEMPLATE_PATH="app/agents/prompts/data_extraction_prompt.txt"
UNIVERSAL_JSON_SCHEMA_PATH="data/universal_json_schema/universal_json_schema_v2.json"
EXTRACTED_PR_PROGRAM_JSON_DATA_PATH="data/extracted_program_json_data/pr_programs_data.json"
PR_PROGRAMS_TO_URLS_PATH="data/curated_programs_to_urls_data/20_pr_programs_to_urls_mapping.json"

# Get Anthropic API key from environment variable
anthropic_api_key = os.getenv("ANTHROPIC_API_KEY")

def load_universal_json_schema() -> dict:
    """Load the optimized universal JSON schema from file."""
    json_schema = read_json_file(UNIVERSAL_JSON_SCHEMA_PATH)
    return json_schema

def load_prompt_template() -> str:
    """Load the extraction prompt template from file."""
    system_prompt = read_text_file(SYSTEM_PROMPT_TEMPLATE_PATH)
    return system_prompt

def build_extraction_prompt(scraped_content: str, json_schema: dict = None, prompt_template: str = None) -> str:
    """
    Build the final extraction prompt by injecting schema and content.
    
    Args:
        scraped_content: The cleaned scraped text for one program
        json_schema: Optional pre-loaded schema dict (loaded from file if None)
        prompt_template: Optional pre-loaded template string (loaded from file if None)
    
    Returns:
        Final prompt string ready to send to Claude
    """
    if json_schema is None:
        json_schema = load_universal_json_schema()
    if prompt_template is None:
        prompt_template = load_prompt_template()

    json_schema = json.dumps(json_schema, indent=2)

    # Inject both json_schema and content into template
    prompt = prompt_template.replace("{{universal_json_schema}}", json_schema).replace("{{content}}", scraped_content)

    return prompt

def load_pr_programs_name_urls() -> dict:
    """Load PR programs name to it's URLs mapping data."""
    pr_programs_to_url_mapping=read_json_file(PR_PROGRAMS_TO_URLS_PATH)
    return pr_programs_to_url_mapping

def load_pr_program_content(pr_program_name: str, version: str) -> str:
    """Load each PR program scrapped content."""
    content=read_text_file(f"{PR_PROGRAM_CONTENT_BASE_PATH}/{pr_program_name}/{version}/content.html")
    return content

def store_generated_json_data(data: list):
    store_json_data(EXTRACTED_PR_PROGRAM_JSON_DATA_PATH, data)

def clean_llm_json_data(output: str) -> str:
    """
    Takes an LLM string like:
    ```json
    { ... }
    ```
    and returns just the inner JSON.
    """
    if not output:
        raise ValueError("Empty LLM output")

    s = output.strip()

    # If it starts with a code fence
    if s.startswith("```"):
        # Drop the first fence line: ```json or ``` something
        lines = s.splitlines()
        # remove the first line (```json)
        lines = lines[1:]
        # If the last line is ``` remove it
        if lines and lines[-1].strip().startswith("```"):
            lines = lines[:-1]
        s = "\n".join(lines).strip()

    return s

def extract_json_data(prompt: str) -> dict:
    try:
        # Create Anthropic instance
        client = anthropic.Anthropic(
            api_key=anthropic_api_key
        )

        message = client.messages.create(
            model="claude-haiku-4-5-20251001",
            max_tokens=5000, 
            messages=[
                {
                    "role":"user", 
                    "content": prompt
                }
            ]
        )

        return clean_llm_json_data(message.content[0].text)
    except Exception as e:
        print(f"An unexpected error occured: {e}")
import os
import json
import logging
import anthropic
from dotenv import load_dotenv
from app.utils.data_utils.data_utils import read_json_file, store_json_data, read_text_file

load_dotenv()

logger = logging.getLogger(__name__)

PR_PROGRAM_CONTENT_BASE_PATH="data/scrapped_data"
SYSTEM_PROMPT_TEMPLATE_PATH="app/agents/prompts/data_extraction_prompt.txt"
UNIVERSAL_JSON_SCHEMA_PATH="data/universal_json_schema/universal_json_schema_v2.json"
EXTRACTED_PR_PROGRAM_JSON_DATA_PATH="data/extracted_program_json_data/pr_programs_data.json"
PR_PROGRAMS_TO_URLS_PATH="data/curated_programs_to_urls_data/20_pr_programs_to_urls_mapping.json"

# Get Anthropic API key from environment variable
anthropic_api_key = os.getenv("ANTHROPIC_API_KEY")

def load_universal_json_schema() -> dict:
    """Load the optimized universal JSON schema from file."""

    logger.info(f"Loading Unviersal JSON Schema from {UNIVERSAL_JSON_SCHEMA_PATH}")
    json_schema = read_json_file(UNIVERSAL_JSON_SCHEMA_PATH)
    logger.info("Successfully loaded Universal JSON Schema.")
    return json_schema

def load_prompt_template() -> str:
    """Load the extraction prompt template from file."""

    logger.info(f"Loading Prompt Template from {SYSTEM_PROMPT_TEMPLATE_PATH}")
    system_prompt = read_text_file(SYSTEM_PROMPT_TEMPLATE_PATH)
    logger.info("Successfully Loaded Prompt Template.")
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

    logger.info("Building Customized Exctraction Prompt.")
    if json_schema is None:
        logger.info("Universal JSON Schema is not available.")
        json_schema = load_universal_json_schema()
    if prompt_template is None:
        logger.info("Prompt Template is not available.")
        prompt_template = load_prompt_template()

    json_schema = json.dumps(json_schema, indent=2)

    logger.info("Injecting JSON Schema and Content Into Prompt Template.")
    # Inject both json_schema and content into template
    prompt = prompt_template.replace("{{universal_json_schema}}", json_schema).replace("{{content}}", scraped_content)

    logger.info("Successfully Built Customized Extraction Prompt.")
    return prompt

def load_pr_program_names_urls() -> dict:
    """Load PR programs name to it's URLs mapping data."""

    logger.info("Loading PR Program names and URLs.")
    pr_programs_to_url_mapping=read_json_file(PR_PROGRAMS_TO_URLS_PATH)
    logger.info(f"Loaded {len(pr_programs_to_url_mapping)} programs.")

    return pr_programs_to_url_mapping

def load_pr_program_content(pr_program_name: str, version: str) -> str:
    """Load each PR program scrapped content."""

    logger.info("Loading PR Program Scrapped Content.")
    content=read_text_file(f"{PR_PROGRAM_CONTENT_BASE_PATH}/{pr_program_name}/{version}/content.html")
    logger.info("Successfully Loaded PR Program Content.")
    return content

def store_generated_json_data(data: list):
    logger.info("Storing Extracted JSON Data.")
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
    """Extract structured JSON from prompt using Claude API."""

    if not anthropic_api_key or anthropic_api_key == "your-api-key-here":
        raise ValueError("Anthropic API key missing or invalid")
    
    logger.info("Extracing JSON Data using Claude API.")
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

        logger.info("Claude API call succeeded.")
        return clean_llm_json_data(message.content[0].text)
    except ValueError as e:
        # API key, prompt validation
        logger.exception("Invalid input")
        raise
        
    except anthropic.AuthenticationError:
        logger.exception("Invalid Anthropic API key")
        raise RuntimeError("Anthropic authentication failed") from e
        
    except anthropic.RateLimitError as e:
        retry_after = e.response.headers.get("retry-after", "unknown")
        logger.warning(f"Rate limited. Retry after {retry_after}s")
        raise RuntimeError("Claude rate limit exceeded") from e
        
    except (anthropic.BadRequestError, anthropic.UnprocessableEntityError) as e:
        logger.exception(f"Bad request to Claude: {e.message}")
        raise ValueError(f"Invalid prompt for Claude: {e.message}") from e
        
    except anthropic.APIConnectionError:
        logger.exception("Failed to connect to Anthropic")
        raise RuntimeError("Cannot reach Claude API") from e
        
    except (anthropic.NotFoundError, anthropic.InternalServerError) as e:
        logger.exception(f"Claude API error: {e}")
        raise RuntimeError("Claude service unavailable") from e
        
    except Exception as e:
        logger.exception("Unexpected Claude API error")
        raise RuntimeError("JSON extraction failed") from e
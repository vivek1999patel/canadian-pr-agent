import logging
from typing import Dict, List, Any
from app.components.data_scraper import (
    create_folder, 
    scrap_content_from_url, 
    store_scrapped_content
)
from app.utils.data_utils.data_utils import read_json_file

logger = logging.getLogger(__name__)

PR_PROGRAM_MAPPING_FILE = "../../data/curated_programs_to_urls_data/15_programs_to_urls_mapping.json"
SCRAPPED_DATA_BASE_PATH = "../../data/scrapped_programs_data"

# Function to loop over through each Pr program and it's URLs to extract and store content.
def extract_and_store_content(version):
    """
    Original scraping pipeline - extracts content from PR program URLs and stores locally.
    
    Flow (unchanged):
    1. Load programs→URLs JSON mapping
    2. For each program → create folder → scrape each URL → store content
    3. Log success/failure per program
    
    Args:
        version: Folder version tag ("v2")
    """

    logger.info(f"START Scraping Pipeline (v{version})")

    try:
        # Load programs to URLs mapping JSON data
        logger.info("Loading PR programs→URLs mapping...")
        pr_programs = read_json_file(PR_PROGRAM_MAPPING_FILE)
        logger.info(f"Loaded {len(pr_programs)} programs")

        try:
            # Loop through each pr program
            for key, value in pr_programs.items():
                # Create python folder to store content
                folder_path = f"{SCRAPPED_DATA_BASE_PATH}/{key}/{version}"
                create_folder(folder_path)

                logger.info(f"Scraping and storing content for {key}...")
                for _, url in enumerate(value):
                    content = scrap_content_from_url(url)
                    path = f"{SCRAPPED_DATA_BASE_PATH}/{key}/{version}/content.html"
                    store_scrapped_content(path, content)
                logger.info(f"Successfully scraped and stored content for {key}")

        except Exception as e:
            logger.error(f"Failed Program {key}: {e}")
            raise

        logger.info("END Scraping Pipeline - All programs complete")

    except Exception as e:
        logger.exception("Pipeline failed")
        raise RuntimeError(f"Scraping pipeline crashed: {e}") from e
    
if __name__ == "__main__":
    try:
        extract_and_store_content("v2")
    except Exception as e:
        logger.critical(f"Fatal: {e}")
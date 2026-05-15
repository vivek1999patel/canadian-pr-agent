import time
import requests
import logging
from pathlib import Path
from bs4 import BeautifulSoup
from selenium import webdriver
from selenium.webdriver.common.by import By
from requests.exceptions import RequestException, Timeout, ConnectionError
from selenium.common.exceptions import (
    NoSuchElementException,
    WebDriverException,
    TimeoutException,
)

logger = logging.getLogger(__name__)


# Function to check if webpage is static or dynamic
def is_static_enough(html: str) -> bool:
    soup = BeautifulSoup(html, "html.parser")
    main = (
        soup.find("main")
        or soup.find("article")
        or soup.find(id="content")
        or soup.body
    )
    if not main:
        return False

    text = main.get_text(separator=" ", strip=True)
    if len(text) < 1500:
        return False

    keywords = ["Eligibility", "Who can apply", "How to apply", "Requirements"]
    if not any(k.lower() in text.lower() for k in keywords):
        return False

    # crude JS-shell check
    if "enable javascript" in text.lower():
        return False

    return True


# Function to scrap content from webpage
def scrap_content_from_url(url):
    logger.info(f"Scraping content from {url}...")
    driver = None
    try:
        response = requests.get(url)
        content = ""
        if is_static_enough(response.text):
            logger.info(f"{url} is static.")
            # Performs scraping for static webpages
            soup = BeautifulSoup(response.text, "html.parser")
            content = soup.find("main")
            content = content.get_text(" ", strip=True)
            content = " ".join(content.split())
        else:
            logger.info(f"{url} requires dynamic scraping.")
            # Performs scraping for dynamic webpages
            driver = webdriver.Chrome()
            driver.get(url)
            content = driver.find_element(By.TAG_NAME, "main")
            content = content.text
            time.sleep(5)

        logger.info(f"Successfully scapped content for {url}")
        return content
    except (Timeout, ConnectionError, RequestException) as e:
        logger.exception(f"HTTP request failed for {url}")
        raise RuntimeError(f"Failed to fetch {url}") from e

    except (NoSuchElementException, WebDriverException, TimeoutException) as e:
        logger.exception(f"Selenium failed for {url}")
        raise RuntimeError(f"Dynamic scrape failed for {url}") from e

    except ValueError as e:
        logger.error(f"Parsing error: {e}")
        raise

    except Exception as e:  # Unexpected
        logger.exception(f"Unexpected error scraping {url}")
        raise RuntimeError(f"Scraper crashed: {e}") from e

    finally:
        if driver:
            driver.quit()


# Function to create folder if it doesn't exist
def create_folder(path):
    logger.info(f"Creating folder {path}.")
    folder_path = Path(path)
    try:
        # Create the directory structure, creating parents as needed and ignoring if it already exists
        folder_path.mkdir(parents=True, exist_ok=True)
        logger.info(
            f"Directory structure for '{folder_path}' created or already exists."
        )
    except OSError as e:
        logger.exception(
            f"An OS error occured while creating directory {folder_path}: {e}"
        )
        raise


# Function to store content in file for each program
def store_scrapped_content(path, content):
    try:
        with open(f"{path}", "a", encoding="utf-8") as file:
            file.write(content)
    except (FileNotFoundError, PermissionError, OSError) as e:
        logger.exception(f"File write failed for {path}")
        # Bubble up as a pipeline-level error
        raise RuntimeError(f"Failed to store scraped content at {path}") from e
    except (TypeError, ValueError) as e:
        logger.exception(f"Invalid content passed to store_scrapped_content for {path}")
        raise

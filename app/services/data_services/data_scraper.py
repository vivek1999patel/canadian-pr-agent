# TO-DO:
# 1. Create a function to scrap content from webpage
# 2. Create a function to store content in file for each program
# 3. Create a function to create folder
# 4. Create a function to loop through each PR program and it's URLs to extract and store content.
#   This function should check if URL content is static or dynamic
#   Based on the type of content, route it out selenium or beautifulsoup

import json
import time
import requests
from pathlib import Path
from bs4 import BeautifulSoup
from selenium import webdriver
from selenium.webdriver.common.by import By

PR_PROGRAM_MAPPING_FILE = "../../../data/20_pr_programs_to_urls_mapping.json"
SCRAPPED_DATA_BASE_PATH = "../../../data/scrapped_data"

# Function to check if webpage is static or dynamic
def is_static_enough(html: str) -> bool:
    soup = BeautifulSoup(html, "html.parser")
    main = soup.find("main") or soup.find("article") or soup.find(id="content") or soup.body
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
    try:
        response = requests.get(url)
        content = ""
        if is_static_enough(response.text):
            # Performs scraping for static webpages
            soup = BeautifulSoup(response.text, "html.parser")
            content = soup.find("main")
            content = content.get_text(" ", strip=True)
            content = " ".join(content.split())
            return content
        else:
            # Performs scraping for dynamic webpages
            driver = webdriver.Chrome()
            driver.get(url)
            content = driver.find_element(By.TAG_NAME, "main")
            content = content.text
            time.sleep(5)
            return content
        
    except Exception as e:
        print("Error scraping content from {url}", e)

# Function to create folder if it doesn't exist
def create_folder(path):
    folder_path = Path(path)

    try:
        # Create the directory structure, creating parents as needed and ignoring if it already exists
        folder_path.mkdir(parents=True, exist_ok=True)
        print(f"Directory structure '{folder_path}' created or already exists.")
    except OSError as e:
        print(f"Error creating directory: {e}")

# Function to store content in file for each program
def store_scrapped_content(path, content):
    try:
        with open(f"{path}", "w", encoding="utf-8") as file:
            file.write(content)
    except Exception as e:
        print("Error storing data", e)

# Function to load JSON data
def load_json(file_path):
    try:
        with open(file_path, 'r') as file:
            pr_programs = json.load(file)

            return pr_programs
    except Exception as e:
        print("Error loading JSON data", e)

# Function to loop over through each Pr program and it's URLs to extract and store content.
def extract_and_store_content(version):
    try:
        # Load JSON data
        pr_programs = load_json(PR_PROGRAM_MAPPING_FILE)

        # Loop through each pr program
        for key, value in pr_programs.items():
            # Create python folder to store content
            create_folder(f"{SCRAPPED_DATA_BASE_PATH}/{key}/{version}")
            print("Scraping content for {key}...")
            for index, url in enumerate(value):
                # Call function extract the content
                content = scrap_content_from_url(url)
                # Call function to store scrapped content
                path = f"{SCRAPPED_DATA_BASE_PATH}/{key}/{version}/content_{index}.html"
                store_scrapped_content(path, content)

    except Exception as e:
        print("Error extracting and storing content", e)

if __name__ == "__main__":
    extract_and_store_content("v1")
import yaml
import os
import logging

logger = logging.getLogger(__name__)

# Function to read YAML data
def read_yaml_data(path):
    try:
        logger.info("Reading data from YAML file.")
        with open(path) as file:
            data = yaml.safe_load(file)
        logger.info("Data is successfully read from YAML")
        return data
    except FileNotFoundError:
        logger.error(f"YAML file not found at path: {path}")
        raise
    except yaml.YAMLError as e:
        logger.error(f"Error parsing YAML file: {e}")
        raise
    except Exception as e:
        logger.error(f"Unexpected error reading YAML file: {e}")
        raise

# Funtion to combine search text
def combine_search_text(program):
    lines = [
        program["name"],
        program["description"],
        f"Target applicants: {program['target_applicants']}",
        f"Category: {program['category']}, System: {program['system']}, Level: {program['level']}, Province: {program['province']}",
        f"Minimum education: {program['min_education']}",
        f"Minimum experience (years): {program['min_experience_years']}",
        f"Minimum language CLB: {program['min_language_clb']}",
        "Key eligibility points:",
        *program["key_eligibility_points"],
    ]

    search_text = "\n".join(lines)

    return search_text
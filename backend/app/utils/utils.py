import yaml
import os

# Function to read YAML data
def read_yaml_data(path):
    with open(path) as file:
        data = yaml.safe_load(file)
    
    return data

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
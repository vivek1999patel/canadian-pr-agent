import json
import logging
import weaviate.classes as wvc
from weaviate.classes.query import Filter
from app.utils.data_utils.data_utils import embed_text
from typing import List, Any, Dict
from app.utils.data_utils.weaviate_utils import instantiate_weaviate_client

logger = logging.getLogger(__name__)

def build_jurisdiction_filter(profile: Dict) -> Filter | None:
    allowed = {"Federal"}

    if isinstance(profile.current_country, str) and profile.current_country.lower().startswith("canada"):
        current_province = (profile.current_province or "").strip()
        if current_province:
            allowed.add(current_province)

    j_filters = [
        Filter.by_property("jurisdiction").equal(j)
        for j in allowed
    ]
    return Filter.any_of(j_filters)

def build_where_filter_from_profile(profile: Dict) -> Filter | None:
    filters: List[Filter] = []

    j_filter = build_jurisdiction_filter(profile)
    if j_filter is not None:
        filters.append(j_filter)

    total_exp = profile.canadian_years_experience
    if total_exp is not None:
        f_no_req = Filter.by_property("work_experience_required").not_equal("Required")
        f_meets = Filter.by_property("min_work_exp_years").less_or_equal(total_exp)
        work_filter = f_no_req | f_meets
        filters.append(work_filter)

    filters.append(
        Filter.by_property("program_category").not_equal("Family Sponsorship")
    )

    if not filters:
        return None

    return Filter.all_of(filters)

def format_weaviate_response(response) -> List[Dict[str, Any]]:
    formatted_results: List[Dict[str, Any]] = []
    for obj in response.objects:
        program = obj.properties.copy()  # Copy properties
        # Add certainty score (0.0-1.0, higher = more similar)
        if obj.metadata and obj.metadata.certainty is not None:
            program['certainty'] = float(obj.metadata.certainty)  # Vector similarity score [web:2][web:91]
        else:
            program['certainty'] = None
        formatted_results.append(program)
    return formatted_results

def search_programs_by_profile(profile: Dict, query_text: str) -> List[Dict[str, Any]]:
    """
    Vector search with relaxed filters for LLM ranking.
    """
    client = None
    try:
        print("Start Operation to find related PR programs.")
        search_vector = embed_text(query_text)

        client = instantiate_weaviate_client()
        pr_programs_data = client.collections.get("Pr_programs")

        filters = build_where_filter_from_profile(profile)

        if filters is not None:
            response = pr_programs_data.query.near_vector(
                near_vector=search_vector,
                filters=filters,
                limit=10,
                return_metadata=wvc.query.MetadataQuery(certainty=True),
            )
        else:
            response = pr_programs_data.query.near_vector(
                near_vector=search_vector,
                limit=10,
                return_metadata=wvc.query.MetadataQuery(certainty=True),
            )

        print("Successfully found related PR programs.")
        formatted_response = format_weaviate_response(response)
        return formatted_response
    except Exception as e:
        print(f"Unexpected error occured {e}")
        return []
    finally:
        if client is not None:
            try:
                client.close()
            except Exception as e:
                print(f"Error closing Weaviate client: {e}")

# def build_search_query(p: Dict) -> str:
#     parts = [
#         f"Current country: {p.current_country}",
#         f"Current province: {p.current_province}" if p.current_province else None,
#         f"Canadian education: {p.has_canadian_education}",
#         f"Education level: {p.education_level}",
#         f"Total years experience: {p.total_years_experience}",
#         f"Canadian work experience: {p.canadian_years_experience}",
#         f"Occupation: {p.occupation}" if p.occupation else None,
#     ]
    
#     valid_parts = [part for part in parts if part is not None]
#     return " | ".join(valid_parts)

# if __name__ == "__main__":
#     # Updated sample for new model
#     sample_profile_dict = {
#         "current_country": "Canada",
#         "current_province": "Ontario",
#         "has_canadian_education": "Yes",
#         "education_level": "Master's",
#         "total_years_experience": 5,
#         "canadian_years_experience": 2,
#         "occupation": "Software Engineer"
#     }
     
#     query_text = build_search_query(sample_profile_dict)
#     search_programs_by_profile(sample_profile_dict, query_text)

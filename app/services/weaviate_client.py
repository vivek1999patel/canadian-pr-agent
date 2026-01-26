import os
import weaviate
import weaviate.classes as wvc
import logging

from weaviate.classes.init import Auth
from dotenv import load_dotenv
from weaviate.classes.config import Configure, Property, DataType

logger = logging.getLogger(__name__)

load_dotenv()

def get_weaviate_client():
    WEAVIATE_URL = os.getenv("WEAVIATE_URL")
    WEAVIATE_API_KEY = os.getenv("WEAVIATE_API_KEY")

    if not WEAVIATE_URL or not WEAVIATE_API_KEY:
        raise RuntimeError("WEAVIATE_URL and WEAVIATE_API_KEY must be set")

    try:
        logger.info("Connecting to Weaviate Database.")

        client = weaviate.connect_to_weaviate_cloud(
            cluster_url=WEAVIATE_URL,
            auth_credentials=Auth.api_key(WEAVIATE_API_KEY),
        )

        logger.info("Successfully Connected to Weaviate Database.")
    except Exception as e:
        logger.error(f"Failed to connect to weaviate {str(e)}.")
        raise RuntimeError("Failed to connect to Weaviate") from e

    if not client.is_ready():
        client.close()
        raise RuntimeError("Weaviate is not ready")

    return client

def create_weaviate_collection(client):
    try:
        logger.info("Checking if weaviate collection already exists.")
        if not client.collections.exists("pr_programs"):
            logger.info("Weaviate collection doesn't exist, it's being created.")
            client.collections.create(
                "pr_programs",
                properties=[
                    Property(name="program_id", data_type=DataType.TEXT),
                    Property(name="name", data_type=DataType.TEXT),
                    Property(name="category", data_type=DataType.TEXT),
                    Property(name="system", data_type=DataType.TEXT),
                    Property(name="level", data_type=DataType.TEXT),
                    Property(name="province", data_type=DataType.TEXT),
                    Property(name="provinces_covered", data_type=DataType.TEXT_ARRAY),
                    Property(name="official_url", data_type=DataType.TEXT),
                    Property(name="description", data_type=DataType.TEXT),
                    Property(name="target_applicants", data_type=DataType.TEXT),
                    Property(name="min_education", data_type=DataType.TEXT),
                    Property(name="min_experience_years", data_type=DataType.INT),
                    Property(name="experience_window_years", data_type=DataType.INT),
                    Property(name="experience_exemptions", data_type=DataType.TEXT_ARRAY),
                    Property(name="experience_location", data_type=DataType.TEXT),
                    Property(name="experience_type", data_type=DataType.TEXT),
                    Property(name="noc_focus", data_type=DataType.TEXT_ARRAY),
                    Property(name="min_language_clb", data_type=DataType.INT),
                    Property(name="min_language_clb_by_teer", data_type=DataType.TEXT),
                    Property(name="language_tests_accepted", data_type=DataType.TEXT_ARRAY),
                    Property(name="selection_model", data_type=DataType.TEXT),
                    Property(name="includes_streams", data_type=DataType.TEXT_ARRAY),
                    Property(name="requires_active_express_entry_profile", data_type=DataType.BOOL),
                    Property(name="linked_federal_programs", data_type=DataType.TEXT_ARRAY),
                    Property(name="typical_crs_min_recent_draws", data_type=DataType.INT),
                    Property(name="min_selection_grid_points", data_type=DataType.INT),
                    Property(name="proof_of_funds_required", data_type=DataType.TEXT),
                    Property(name="job_offer_required", data_type=DataType.TEXT),
                    Property(name="job_offer_required_or_certification", data_type=DataType.TEXT),
                    Property(name="designated_employer_required", data_type=DataType.BOOL),
                    Property(name="processing_time_months_estimate", data_type=DataType.INT),
                    Property(name="key_eligibility_points", data_type=DataType.TEXT_ARRAY),
                    Property(name="notes_for_agent", data_type=DataType.TEXT_ARRAY),
                    Property(name="search_text", data_type=DataType.TEXT),
                ],
                vector_config=wvc.config.Configure.Vectors.self_provided(),
            )
            logger.info("Weaviate collection created successfully with schema.")
        else:
            logger.info("Weaviate collection already exists.")
    except Exception as e:
        logger.error(f"Failed to create or check weaviate collection: {str(e)}.")
        raise RuntimeError("Failed to create Weaviate collection") from e

def insert_data_into_weaviate_database(client, program, search_text, vector):
    try:
        logger.info(f"Inserting program {program['name']} data into Weaviate database.")
        obj = {
            "program_id": program.get("id", ""),
            "name": program.get("name", ""),
            "category": program.get("category", ""),
            "system": program.get("system", ""),
            "level": program.get("level", ""),
            "province": program.get("province", ""),
            "provinces_covered": program.get("provinces_covered", []),
            "official_url": program.get("official_url", ""),
            "description": program.get("description", ""),
            "target_applicants": program.get("target_applicants", ""),
            "min_education": program.get("min_education", ""),
            "min_experience_years": program.get("min_experience_years", None),
            "experience_window_years": program.get("experience_window_years", None),
            "experience_exemptions": program.get("experience_exemptions", []),
            "experience_location": program.get("experience_location", ""),
            "experience_type": program.get("experience_type", ""),
            "noc_focus": program.get("noc_focus", []),
            "min_language_clb": program.get("min_language_clb", None),
            "min_language_clb_by_teer": program.get("min_language_clb_by_teer", ""),
            "language_tests_accepted": program.get("language_tests_accepted", []),
            "selection_model": program.get("selection_model", ""),
            "includes_streams": program.get("includes_streams", []),
            "requires_active_express_entry_profile": program.get("requires_active_express_entry_profile", None),
            "linked_federal_programs": program.get("linked_federal_programs", []),
            "typical_crs_min_recent_draws": program.get("typical_crs_min_recent_draws", None),
            "min_selection_grid_points": program.get("min_selection_grid_points", None),
            "proof_of_funds_required": str(program.get("proof_of_funds_required", "")),
            "job_offer_required": str(program.get("job_offer_required", "")),
            "job_offer_required_or_certification": str(program.get("job_offer_required_or_certification", "")),
            "designated_employer_required": program.get("designated_employer_required", None),
            "processing_time_months_estimate": program.get("processing_time_months_estimate", None),
            "key_eligibility_points": program.get("key_eligibility_points", []),
            "notes_for_agent": program.get("notes_for_agent", []),
            "search_text": search_text,
        }

        collection = client.collections.get("pr_programs")
        collection.data.insert(
            properties=obj,
            vector=vector
        )
        logger.info(f"Program {program['name']} data is inserted into Weaviate database.")
    except Exception as e:
        logger.error(f"Failed to insert data into Weaviate: {str(e)}.")
        raise RuntimeError("Failed to insert data into Weaviate") from e
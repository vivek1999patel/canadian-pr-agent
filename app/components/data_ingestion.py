# TO-DO
# 1. Instantiate weaviate client
# 2. Create weaviate collection
# 3. Ingest data into weaviate database
#   3.1 Create Search Text
#   3.2 Flattern URLs

import os
import json
import weaviate
from dotenv import load_dotenv
import weaviate.classes.config as wvc
from weaviate.classes.init import Auth
from app.utils.data_utils.data_utils import embed_text
from weaviate.classes.config import Property, DataType

load_dotenv()

def instantiate_weaviate_client():
    """Instantiate Weaviate DB client."""
    WEAVIATE_URL = os.getenv("WEAVIATE_URL")
    WEAVIATE_API_KEY = os.getenv("WEAVIATE_API_KEY")

    try:
        client=weaviate.connect_to_weaviate_cloud(
            cluster_url=WEAVIATE_URL,
            auth_credentials=Auth.api_key(WEAVIATE_API_KEY)
        )
    except Exception as e:
        print(f"Unexpected error occured {e}")

    if not client.is_ready():
        client.close()

    return client

def create_weaviate_collection():
    client = None
    try:
        client=instantiate_weaviate_client()
        print("Checking if weaviate collection already exists.")
        if not client.collections.exists("pr_programs"):
            print("Weaviate collection doesn't exist, it's being created.")
            client.collections.create(
                "pr_programs",
                properties=[
                    # Identity & classification
                    Property(name="program_id", data_type=DataType.TEXT),
                    Property(name="program_name", data_type=DataType.TEXT),
                    Property(name="jurisdiction", data_type=DataType.TEXT),
                    Property(name="program_category", data_type=DataType.TEXT),
                    Property(name="stream_type", data_type=DataType.TEXT),

                    # Language
                    Property(name="language_requirement", data_type=DataType.TEXT),
                    Property(name="min_language_clb", data_type=DataType.NUMBER),
                    Property(name="language_requirement_notes", data_type=DataType.TEXT),

                    # Work experience
                    Property(name="work_experience_required", data_type=DataType.TEXT),
                    Property(name="min_work_exp_years", data_type=DataType.NUMBER),
                    Property(name="work_exp_recency_months", data_type=DataType.NUMBER),
                    Property(name="work_exp_notes", data_type=DataType.TEXT),

                    # Education
                    Property(name="education_requirement", data_type=DataType.TEXT),
                    Property(name="education_notes", data_type=DataType.TEXT),

                    # Job offer
                    Property(name="job_offer_required", data_type=DataType.TEXT),
                    Property(name="job_offer_notes", data_type=DataType.TEXT),

                    # Settlement funds
                    Property(name="settlement_funds_required", data_type=DataType.TEXT),
                    Property(name="settlement_funds_notes", data_type=DataType.TEXT),

                    # Nomination / PNP
                    Property(name="provincial_nomination_required", data_type=DataType.TEXT),
                    Property(name="nomination_process", data_type=DataType.TEXT),
                    Property(name="nomination_validity_days", data_type=DataType.NUMBER),
                    Property(name="nomination_notes", data_type=DataType.TEXT),

                    # Age
                    Property(name="age_requirement", data_type=DataType.TEXT),
                    Property(name="age_notes", data_type=DataType.TEXT),

                    # Other eligibility
                    Property(name="additional_requirements", data_type=DataType.TEXT),

                    # Processing
                    Property(name="processing_timeline_months", data_type=DataType.TEXT),
                    Property(name="processing_notes", data_type=DataType.TEXT),

                    # Costs
                    Property(name="total_cost_estimate_cad", data_type=DataType.NUMBER),
                    Property(name="cost_notes", data_type=DataType.TEXT),

                    # Intake / quotas
                    Property(name="annual_intake", data_type=DataType.TEXT),
                    Property(name="intake_frequency", data_type=DataType.TEXT),
                    Property(name="intake_notes", data_type=DataType.TEXT),

                    # Difficulty, competition, status
                    Property(name="difficulty_level", data_type=DataType.TEXT),
                    Property(name="competition_level", data_type=DataType.TEXT),
                    Property(name="program_status", data_type=DataType.TEXT),
                    Property(name="status_notes", data_type=DataType.TEXT),

                    # Ideal candidate
                    Property(name="ideal_candidate_summary", data_type=DataType.TEXT),
                    Property(name="ideal_for", data_type=DataType.TEXT_ARRAY),

                    # High-level flags
                    Property(name="express_entry_linked", data_type=DataType.BOOL),
                    Property(name="crs_points", data_type=DataType.NUMBER),
                    Property(name="inland_outland_scope", data_type=DataType.TEXT),
                    Property(name="employer_sponsored", data_type=DataType.BOOL),
                    Property(name="program_notes", data_type=DataType.TEXT),

                    # Coverage
                    Property(name="coverage", data_type=DataType.TEXT),

                    # URLs – flatten useful bits for querying; keep raw JSON if you wish
                    Property(name="program_urls_raw", data_type=DataType.TEXT),
                    Property(name="program_urls_official_main", data_type=DataType.TEXT_ARRAY),
                    Property(name="program_urls_eligibility", data_type=DataType.TEXT_ARRAY),
                    Property(name="program_urls_application", data_type=DataType.TEXT_ARRAY),

                    # Metadata
                    Property(name="last_updated", data_type=DataType.TEXT),
                    Property(name="data_source", data_type=DataType.TEXT),
                    Property(name="extraction_method", data_type=DataType.TEXT),

                    # Optional: a combined searchable text field
                    Property(name="search_text", data_type=DataType.TEXT),
                ],
                vector_config=wvc.Configure.Vectors.self_provided(),
            )
            print("Weaviate collection created successfully with schema.")
        else:
            print("Weaviate collection already exists.")
    except Exception as e:
        print(f"Failed to create or check weaviate collection: {str(e)}.")
        raise RuntimeError("Failed to create Weaviate collection") from e
    finally:
        if client:
            client.close()

def build_search_text(program: dict) -> str:
    """Build a rich semantic text field for vector search from one program JSON."""
    ideal_for_list = program.get("ideal_for") or []

    parts = [
        program.get("program_name", ""),
        f"Jurisdiction: {program.get('jurisdiction', '')}",
        f"Category: {program.get('program_category', '')}",
        f"Stream type: {program.get('stream_type', '')}",
        f"Coverage: {program.get('coverage', '')}",
        f"Ideal candidate: {program.get('ideal_candidate_summary', '')}",

        f"Language requirement: {program.get('language_requirement', '')}; "
        f"min CLB: {program.get('min_language_clb', '')}; "
        f"notes: {program.get('language_requirement_notes', '')}",

        f"Work experience: {program.get('work_experience_required', '')}; "
        f"min years: {program.get('min_work_exp_years', '')}; "
        f"window months: {program.get('work_exp_recency_months', '')}; "
        f"notes: {program.get('work_exp_notes', '')}",

        f"Education requirement: {program.get('education_requirement', '')}; "
        f"notes: {program.get('education_notes', '')}",

        f"Job offer: {program.get('job_offer_required', '')}; "
        f"notes: {program.get('job_offer_notes', '')}",

        f"Settlement funds: {program.get('settlement_funds_required', '')}; "
        f"notes: {program.get('settlement_funds_notes', '')}",

        f"Nomination required: {program.get('provincial_nomination_required', '')}; "
        f"process: {program.get('nomination_process', '')}; "
        f"validity days: {program.get('nomination_validity_days', '')}; "
        f"notes: {program.get('nomination_notes', '')}",

        f"Age requirement: {program.get('age_requirement', '')}; "
        f"notes: {program.get('age_notes', '')}",

        f"Additional requirements: {program.get('additional_requirements', '')}",

        f"Processing timeline: {program.get('processing_timeline_months', '')}; "
        f"notes: {program.get('processing_notes', '')}",

        f"Total cost estimate: {program.get('total_cost_estimate_cad', '')} CAD; "
        f"notes: {program.get('cost_notes', '')}",

        f"Annual intake: {program.get('annual_intake', '')}; "
        f"frequency: {program.get('intake_frequency', '')}; "
        f"notes: {program.get('intake_notes', '')}",

        f"Difficulty: {program.get('difficulty_level', '')}; "
        f"Competition: {program.get('competition_level', '')}",

        f"Status: {program.get('program_status', '')}; "
        f"notes: {program.get('status_notes', '')}",

        f"Ideal for: {', '.join(ideal_for_list)}",

        f"Express Entry linked: {program.get('express_entry_linked', '')}; "
        f"CRS points: {program.get('crs_points', '')}",

        f"Inland pathway: {program.get('inland_pathway', '')}",
        f"Employer sponsored: {program.get('employer_sponsored', '')}",
        f"Program notes: {program.get('program_notes', '')}",

        f"Last updated: {program.get('last_updated', '')}",
        f"Data source: {program.get('data_source', '')}",
    ]

    return " | ".join(p for p in parts if p)

def flatten_program_urls(program: dict) -> dict:
    urls = program.get("program_urls") or []

    # If it's a list of strings, just treat them as 'official_main' or generic
    if all(isinstance(u, str) for u in urls):
        official_main_urls = urls
        eligibility_urls = []
        application_urls = []
    else:
        # If later you switch to list of objects, keep this branch
        official_main_urls = [u["url"] for u in urls if isinstance(u, dict) and u.get("url_type") == "official_main"]
        eligibility_urls = [u["url"] for u in urls if isinstance(u, dict) and u.get("url_type") == "eligibility"]
        application_urls = [u["url"] for u in urls if isinstance(u, dict) and u.get("url_type") == "application"]

    return {
        "program_urls_raw": json.dumps(urls),
        "program_urls_official_main": official_main_urls,
        "program_urls_eligibility": eligibility_urls,
        "program_urls_application": application_urls,
    }

def ingest_program_into_weaviate(program: dict):
    """
    Insert ONE PR program into Weaviate, using the optimized universal schema.
    Assumes the Weaviate collection 'pr_programs' already exists with matching properties.
    """
    client = None
    try:
        client=instantiate_weaviate_client()

        program_name = program.get("program_name", "")
        print(f"Inserting program {program_name} into Weaviate database.")

        # Build search_text and flatten URLs
        search_text = build_search_text(program)
        url_fields = flatten_program_urls(program)
        ideal_for_list = program.get("ideal_for") or []
        vector = embed_text(search_text)

        obj = {
            # Identity & classification
            "program_id": program.get("program_id", ""),
            "program_name": program_name,
            "jurisdiction": program.get("jurisdiction", ""),
            "program_category": program.get("program_category", ""),
            "stream_type": program.get("stream_type", ""),
            "coverage": program.get("coverage", ""),

            # Language
            "language_requirement": program.get("language_requirement", ""),
            "min_language_clb": program.get("min_language_clb", None),
            "language_requirement_notes": program.get("language_requirement_notes", ""),

            # Work experience
            "work_experience_required": program.get("work_experience_required", ""),
            "min_work_exp_years": program.get("min_work_exp_years", None),
            "work_exp_recency_months": program.get("work_exp_recency_months", None),
            "work_exp_notes": program.get("work_exp_notes", ""),

            # Education
            "education_requirement": program.get("education_requirement", ""),
            "education_notes": program.get("education_notes", ""),

            # Job offer
            "job_offer_required": program.get("job_offer_required", ""),
            "job_offer_notes": program.get("job_offer_notes", ""),

            # Settlement funds
            "settlement_funds_required": program.get("settlement_funds_required", ""),
            "settlement_funds_notes": program.get("settlement_funds_notes", ""),

            # Nomination / PNP
            "provincial_nomination_required": program.get("provincial_nomination_required", ""),
            "nomination_process": program.get("nomination_process", ""),
            "nomination_validity_days": program.get("nomination_validity_days", None),
            "nomination_notes": program.get("nomination_notes", ""),

            # Age
            "age_requirement": program.get("age_requirement", ""),
            "age_notes": program.get("age_notes", ""),

            # Other eligibility
            "additional_requirements": program.get("additional_requirements", ""),

            # Processing
            "processing_timeline_months": program.get("processing_timeline_months", ""),
            "processing_notes": program.get("processing_notes", ""),

            # Costs
            "total_cost_estimate_cad": program.get("total_cost_estimate_cad", None),
            "cost_notes": program.get("cost_notes", ""),

            # Intake / quotas
            "annual_intake": program.get("annual_intake", ""),
            "intake_frequency": program.get("intake_frequency", ""),
            "intake_notes": program.get("intake_notes", ""),

            # Difficulty, competition, status
            "difficulty_level": program.get("difficulty_level", ""),
            "competition_level": program.get("competition_level", ""),
            "program_status": program.get("program_status", ""),
            "status_notes": program.get("status_notes", ""),

            # Ideal candidate
            "ideal_candidate_summary": program.get("ideal_candidate_summary", ""),
            "ideal_for": ideal_for_list,

            # High-level flags
            "express_entry_linked": program.get("express_entry_linked", False),
            "crs_points": program.get("crs_points", None),
            "inland_outland_scope": program.get("inland_outland_scope", ""),
            "employer_sponsored": program.get("employer_sponsored", False),
            "program_notes": program.get("program_notes", ""),

            # URLs (flattened + raw)
            "program_urls_raw": url_fields["program_urls_raw"],
            "program_urls_official_main": url_fields["program_urls_official_main"],
            "program_urls_eligibility": url_fields["program_urls_eligibility"],
            "program_urls_application": url_fields["program_urls_application"],

            # Metadata
            "last_updated": program.get("last_updated", ""),
            "data_source": program.get("data_source", ""),
            "extraction_method": program.get("extraction_method", ""),

            # Semantic text
            "search_text": search_text,
        }

        collection = client.collections.get("pr_programs")
        collection.data.insert(
            properties=obj,
            vector=vector,
        )
        print(f"Program {program_name} inserted into Weaviate.")
    except Exception as e:
        print(f"Failed to insert data into Weaviate: {str(e)}.")
        raise RuntimeError("Failed to insert data into Weaviate") from e
    finally:
        if client:
            client.close()
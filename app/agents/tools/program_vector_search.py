import json
import logging
import weaviate.classes as wvc
from weaviate.classes.query import Filter
from app.utils.data_utils.data_utils import embed_text
from typing import List, Any, Dict
from app.utils.data_utils.weaviate_utils import instantiate_weaviate_client

logger = logging.getLogger(__name__)

def build_jurisdiction_filter(profile: Dict) -> Filter | None:
    """
    Build jurisdiction OR filter for Canadian applicants.
    
    Logic (preserved):
    1. Start with Federal
    2. Canada applicants → add current_province  
    3. any_of() all jurisdictions
    
    Args:
        profile: UserProfile dict
        
    Returns:
        Filter.any_of(["Federal", "Ontario"]) or None
    """

    allowed = {"Federal"}

    if isinstance(profile.current_country, str) and profile.current_country.lower().startswith("canada"):
        current_province = (profile.current_province or "").strip()
        if current_province:
            allowed.add(current_province)

    j_filters = [
        Filter.by_property("jurisdiction").equal(j)
        for j in allowed
    ]

    logger.debug(f"Jurisdiction filter: {list(allowed)}")
    return Filter.any_of(j_filters)

def build_where_filter_from_profile(profile: Dict) -> Filter | None:
    """
    Build Weaviate Filter clause from UserProfile (relaxed for recall).
    
    Constructs AND filters:
    1. Jurisdiction match (if specified)
    2. Work exp: NOT required OR meets min_years  
    3. Exclude Family Sponsorship (economic focus)
    
    Args:
        profile: UserProfile dict
        
    Returns:
        Filter (all_of) or None (no constraints)
    """

    logger.debug(f"Building filters from profile: {profile}")
    filters: List[Filter] = []

    # Jurisdiction (original)
    j_filter = build_jurisdiction_filter(profile)
    if j_filter is not None:
        logger.debug("Added jurisdiction filter")
        filters.append(j_filter)

    # Work experience (original logic preserved)
    total_exp = profile.canadian_years_experience
    if total_exp is not None:
        logger.debug(f"Adding work exp filter (exp={total_exp})")
        f_no_req = Filter.by_property("work_experience_required").not_equal("Required")
        f_meets = Filter.by_property("min_work_exp_years").less_or_equal(total_exp)
        work_filter = f_no_req | f_meets
        filters.append(work_filter)

    # Always exclude Family (original)
    logger.debug("Adding family sponsorship exclusion")
    filters.append(
        Filter.by_property("program_category").not_equal("Family Sponsorship")
    )

    # Combine (original)
    if not filters:
        logger.debug("No filters applied (pure semantic search)")
        return None

    result = Filter.all_of(filters)
    logger.debug(f"Built filter with {len(filters)} clauses")
    return result

def format_weaviate_response(response) -> List[Dict[str, Any]]:
    """
    Transform Weaviate QueryResponse → standardized program dicts.
    
    Flow (unchanged):
    1. Iterate response.objects
    2. Copy obj.properties 
    3. Add certainty score from metadata (0.0-1.0)
    4. Append to results
    
    Args:
        response: Weaviate near_vector QueryReturn
        
    Returns:
        List[Dict] with properties + 'certainty' score
    """

    formatted_results: List[Dict[str, Any]] = []

    for obj in response.objects:
        program = obj.properties.copy()  # Copy properties

        # Add certainty score (0.0-1.0, higher = more similar)
        if obj.metadata and obj.metadata.certainty is not None:
            program['certainty'] = float(obj.metadata.certainty)  # Vector similarity score [web:2][web:91]
        else:
            program['certainty'] = None

        formatted_results.append(program)

    logger.debug(f"Formatted {len(formatted_results)} Weaviate objects")
    return formatted_results

def search_programs_by_profile(profile: Dict, query_text: str) -> List[Dict[str, Any]]:
    """
    Hybrid vector search for PR programs matching user profile.
    
    Flow (unchanged):
    1. Embed query_text → search_vector
    2. Connect Weaviate client
    3. Build profile filters (optional)
    4. near_vector query (filtered or pure semantic)
    5. Format + return top-10 results
    
    Args:
        profile: UserProfile dict (filters CRS, occupation, etc.)
        query_text: Semantic query from build_search_query()
        
    Returns:
        List[Dict] formatted programs (with certainty scores)
    """

    client = None
    try:
        logger.info(f"Searching programs (profile: {profile.get('occupation', 'general')})")
        logger.debug(f"Query embedding: {query_text[:100]}...")

        search_vector = embed_text(query_text)

        client = instantiate_weaviate_client()
        pr_programs_data = client.collections.get("Pr_programs")

        filters = build_where_filter_from_profile(profile)

        if filters is not None:
            logger.debug("Using profile filters")
            response = pr_programs_data.query.near_vector(
                near_vector=search_vector,
                filters=filters,
                limit=10,
                return_metadata=wvc.query.MetadataQuery(certainty=True),
            )
        else:
            logger.debug("Pure semantic search (no filters)")
            response = pr_programs_data.query.near_vector(
                near_vector=search_vector,
                limit=10,
                return_metadata=wvc.query.MetadataQuery(certainty=True),
            )

        logger.info(f"Found {len(response.objects)} programs")
        formatted_response = format_weaviate_response(response)
        return formatted_response
    
    except Exception as e:
        logger.exception("Weaviate search failed")
        return []
    
    finally:
        if client is not None:
            try:
                client.close()
            except Exception as close_e:
                logger.warning(f"Client close warning (non-fatal): {close_e}")

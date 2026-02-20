import logging
from .state import MatchState
from typing import List, Any, Dict
from langgraph.graph import StateGraph, START, END
from app.models.api_models import UserProfile
from app.agents.tools.generate_llm_response import generate_llm_response
from app.agents.tools.program_vector_search import search_programs_by_profile

logger = logging.getLogger(__name__)

# Node: Build query 
def build_search_query(state: MatchState) -> MatchState:
    """
    Transform UserProfile → Weaviate hybrid search query string.
    
    Concatenates key profile factors into natural language query.
    Optimized for semantic + keyword matching in PR programs.
    
    Args:
        state: MatchState with .profile (UserProfile)
        
    Mutates:
        state.query_text: "Canada Ontario Bachelors 5 years ... Software Engineer"
        
    Returns:
        state (with query_text populated)
        
    Example:
        Profile(occupation="Software Engineer", years=5) 
        → "Canada Ontario Bachelors 5 years experience ... Software Engineer"
    """

    p = state.profile
    query_text = f"""
        {p.current_country}
        {p.current_province if p.current_province else ""}
        {p.education_level}
        {p.total_years_experience} years experience
        {p.canadian_years_experience} years in Canada
        {p.occupation if p.occupation else ""}
    """
    
    state.query_text = query_text
    return state

# Node: Search weaviate
def search_program_node(state: MatchState) -> MatchState:
    """
    Weaviate hybrid search node.
    
    Delegates to search_programs_by_profile() → populates candidate_programs.
    
    Args:
        state: MatchState with .profile, .query_text
        
    Mutates:
        state.candidate_programs: List[Dict] top-K programs
        
    Returns:
        state (with search results)
    """

    logger.debug(f"Searching Weaviate (query: {state.query_text[:50]}...)")
    
    # Search for relevant programs using query_text and profile
    matched_programs = search_programs_by_profile(state.profile, state.query_text)
    state.candidate_programs = matched_programs

    logger.debug(f"Found {len(matched_programs)} candidate programs")
    return state

# Node: Generate LLM response
def generate_llm_response_node(state: MatchState) -> MatchState:
    """
    Final LLM response generation node.
    
    Delegates to generate_llm_response() → sets agent_message.
    
    Args:
        state: MatchState with .query_text, .candidate_programs
        
    Returns:
        {"agent_message": "Natural language response..."}
    """

    logger.debug(f"Generating LLM response ({len(state.candidate_programs)} programs)")

    # Call helper function to generate response from LLM
    message = generate_llm_response(
        user_profile=state.query_text,
        pr_programs=state.candidate_programs)

    logger.debug(f"LLM response length: {len(message)} chars")
    return {
        "agent_message": message
    }

def build_pr_agent_graph():
    """
    Build LangGraph agent for PR program matching.
    
    Linear flow:
    START → build_search_query → search_programs → llm_response → END
    
    Nodes:
    - build_search_query: Profile → Weaviate hybrid query
    - search_program_node: Query → Top-K programs (semantic + keyword)
    - generate_llm_response_node: Programs + profile → natural response
    
    Returns:
        Compiled LangGraph app
    """

    builder = StateGraph(MatchState)

    builder.add_node("build_search_query", build_search_query)
    builder.add_node("search_program_node", search_program_node)
    builder.add_node("generate_llm_response_node", generate_llm_response_node)

    builder.add_edge(START, "build_search_query")
    builder.add_edge("build_search_query", "search_program_node")
    builder.add_edge("search_program_node", "generate_llm_response_node")
    builder.add_edge("generate_llm_response_node", END)

    app = builder.compile()
    return app

def run_pr_agent(profile: UserProfile) -> List[Dict[str, Any]]:
    """
    Orchestration layer for PR matching agent.
    
    Flow (unchanged):
    1. Build LangGraph agent
    2. Invoke with user profile
    3. Extract candidate_programs + agent_message
    4. Defensive validation
    5. Return structured response
    
    Args:
        profile: UserProfile with CRS factors, work exp, etc.
        
    Returns:
        {"matched_pr_programs": [...], "llm_response": "..." } or {}
        
    Raises:
        RuntimeError: Agent invocation failures
    """

    logger.info(f"Starting PR agent for profile: {profile}")
    try:
        app = build_pr_agent_graph()
        logger.debug("PR agent graph built")

        logger.info("Invoking PR agent with profile...")
        final_state = app.invoke({"profile": profile})
        logger.debug("Agent invocation complete")

        # Defensive: handle missing key or None
        matched_pr_programs = final_state.get("candidate_programs", [])
        if not matched_pr_programs:
            logger.warning("PR agent returned no matches")
            return []
        
        llm_response = final_state.get("agent_message", "")
        if not llm_response:
            logger.warning("No LLM response from agent")
            return ""

        logger.info(f"Agent complete: {len(matched_pr_programs)} programs matched")

        response = {
            "matched_pr_programs": matched_pr_programs,
            "llm_response": llm_response
        }
        return response
    
    except Exception as e:
        logger.exception("PR agent orchestration failed")
        raise RuntimeError("PR matching agent failed") from e

if __name__=="__main__":
    sample_profile_dict = {
        "current_country": "Canada",
        "current_province": "Manitoba",
        "has_canadian_education": "Yes",
        "education_level": "Advance Diploma",
        "total_years_experience": 3,
        "canadian_years_experience": 1,
        "occupation": "Dental Assistant"
    }

    response = run_pr_agent(sample_profile_dict)
    print(response)

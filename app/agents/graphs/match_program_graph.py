import logging
from .state import MatchState
from typing import TypedDict, List, Any, Dict
from langgraph.graph import StateGraph, START, END
from app.models.api_models import UserProfile
from app.agents.tools.generate_llm_response import generate_llm_response
from app.agents.tools.program_vector_search import search_programs_by_profile

# logger = logging.getLogger(__name__)

# Node: Build query 
def build_search_query(state: MatchState):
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
    # Search for relevant programs using query_text and profile
    matched_programs = search_programs_by_profile(state.profile, state.query_text)
    state.candidate_programs = matched_programs
    return state

def generate_llm_response_node(state: MatchState) -> MatchState:

    # Call helper function to generate response from LLM
    message = generate_llm_response(user_profile=state.query_text,pr_programs=state.candidate_programs)

    return {
        "agent_message": message
    }

def build_pr_agent_graph():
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
    try:
        app = build_pr_agent_graph()
        print("Invoking the PR agent to find matched PR programs based on user profile.")
        final_state = app.invoke({"profile": profile})

        # Defensive: handle missing key or None
        matched_pr_programs = final_state.get("candidate_programs", [])
        if not matched_pr_programs:
            print("PR agent returned no program results.")
            return []
        
        llm_response = final_state.get("agent_message", "")
        if not llm_response:
            print("No response from LLM.")
            return ""

        print("PR agent has found the details of related programs.")
        response = {
            "matched_pr_programs": matched_pr_programs,
            "llm_response": llm_response
        }
        return response
    except Exception:
        print("PR Agent failed to find the related PR programs details.")
        raise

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

import logging
from .state import MatchState
from typing import TypedDict, List, Any, Dict
from langgraph.graph import StateGraph, START, END
from app.models.api_models import UserProfile
from app.agents.tools.generate_llm_response import generate_llm_response
from app.agents.tools.program_vector_search import search_programs_by_profile

# logger = logging.getLogger(__name__)

# Node: Build query 
def build_search_query(state: MatchState) -> MatchState:
    p: UserProfile = state.profile

    parts = [
        f"Education: {p.education_level}",
        f"Total years of experience: {p.total_years_experience}",
        f"CLB overall: {p.clb_overall}",
        f"Canadian works experience: {p.canadian_years_experience}",
        f"Current country: {p.current_country}",
        f"Current province ( If only in Canada ): {p.current_province}",
        f"Has job offer: {p.has_job_offer}",
        f"Occupation: {p.occupation}",
        f"Age: {p.age}",
        f"has_settlement_funds: {p.has_settlement_funds}",
        f"Target provinces: {p.target_provinces}",
    ]
    state.query_text = " | ".join(str(x) for x in parts if x is not None)
    return state

# Node: Search weaviate
def search_program_node(state: MatchState) -> MatchState:
    # Search for relevant programs using query_text and profile
    matched_programs = search_programs_by_profile(state.profile, state.query_text)
    state.candidate_programs = matched_programs
    return state

def generate_llm_response_node(state: MatchState) -> MatchState:

    # Call helper function to generate response from LLM
    message = generate_llm_response(user_profile=state.profile,pr_programs=state.candidate_programs)

    print("Response from LLM: ")
    print(message)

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
        pr_result = final_state.get("candidate_programs", [])
        if not pr_result:
            print("PR agent returned no program results.")
            return []

        print("PR agent has found the details of related programs.")
        return pr_result
    except Exception:
        print("PR Agent failed to find the related PR programs details.")
        raise

if __name__=="__main__":
    sample_profile_dict = {
        "age": 27,
        "country_of_citizenship": "India",
        "current_country": "Canada",
        "current_province_in_canada": "Ontario",
        "education_level": "Bachelor",
        "years_of_experience": 2,
        "canadian_experience_years": 2,
        "noc_teer": "TEER 2",
        "clb_overall": 8,
        "has_job_offer": True,
        "has_proof_of_funds": True,
        "proof_of_funds_amount_cad": 18000.0,
        "inland_outland_scope": "Inland",
        "target_provinces": ["Any"],
    }

    run_pr_agent(sample_profile_dict)


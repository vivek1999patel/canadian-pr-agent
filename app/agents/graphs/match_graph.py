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
        f"Age: {p.age}",
        f"Education: {p.education_level}",
        f"Years of experience: {p.years_of_experience}",
        f"Canadian experience: {p.canadian_experience_years}",
        f"NOC TEER: {p.noc_teer}",
        f"CLB overall: {p.clb_overall}",
        f"Has job offer: {p.has_job_offer}",
        f"Has proof of funds: {p.has_proof_of_funds}",
        f"Inland/outland: {p.inland_outland_scope}",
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
    message = generate_llm_response(user_profile=state["profile"],pr_programs=state["program_result"])

    print("Response from LLM: ")
    print(message)

    return {
        "agent_message": message
    }

def build_pr_agent_graph():
    builder = StateGraph(MatchState)

    builder.add_node("search_program_node", search_program_node)
    builder.add_node("generate_llm_response_node", generate_llm_response_node)

    builder.add_edge(START, "search_program_node")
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
        pr_result = final_state.get("program_result", [])
        if not pr_result:
            print("PR agent returned no program results.")
            return []

        print("PR agent has found the details of related programs.")
        return pr_result
    except Exception:
        print("PR Agent failed to find the related PR programs details.")
        raise
import logging

from typing import TypedDict, List, Any, Dict
from langgraph.graph import StateGraph, START, END
from app.models.api_models import UserProfile
from app.agents.tools.generate_llm_response import generate_llm_response
from app.agents.tools.program_vector_search import search_programs_by_profile

logger = logging.getLogger(__name__)

class PRAgentState(TypedDict):
    profile: UserProfile
    query_text: str
    program_result: List[Dict[str, Any]]
    agent_message: str

# Node: Build query + search weaviate
def search_program_node(state: PRAgentState) -> PRAgentState:
    profile: UserProfile = state['profile']

    # Very simple text template for now (no LLM)
    query_text = f"{profile.age} year old {profile.occupation} with {profile.years_experience} years of experience CLB {profile.language_clb}, wants PR in {profile.target_province}."

    # Call helper function to find list of PR programs
    result = search_programs_by_profile(profile, query_text)
    formatted_results: List[Dict[str, Any]] = []
    for i, obj in enumerate(result.objects):
        # temp variable to store details of each object (pr_program)
        program = obj.properties
        formatted_results.append({
            "program_id": program.get("program_id"),
            "name": program.get("name"),
            "category": program.get("category"),
            "system": program.get("system"),
            "level": program.get("level"),
            "province": program.get("province"),
            "description": program.get("description"),
            "official_url": program.get("official_url"),
            "score": program.get("score"),
        })

    return {
        "profile": profile, 
        "query_text": query_text,
        "program_result": formatted_results
    }

def generate_llm_response_node(state: PRAgentState) -> PRAgentState:

    # Call helper function to generate response from LLM
    message = generate_llm_response(user_profile=state["profile"],pr_programs=state["program_result"])

    print("Response from LLM: ")
    print(message)

    return {
        "agent_message": message
    }

def build_pr_agent_graph():
    builder = StateGraph(PRAgentState)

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
        logger.info("Invoking the PR agent to find matched PR programs based on user profile.")
        final_state = app.invoke({"profile": profile})

        # Defensive: handle missing key or None
        pr_result = final_state.get("program_result", [])
        if not pr_result:
            logger.warning("PR agent returned no program results.")
            return []

        logger.info("PR agent has found the details of related programs.")
        return pr_result
    except Exception:
        logger.exception("PR Agent failed to find the related PR programs details.")
        raise
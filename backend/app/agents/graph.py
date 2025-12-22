from typing import TypedDict, List, Any, Dict
from langgraph.graph import StateGraph, START, END

from app.models.profile import UserProfile
from app.agents.tools.vector_search import search_programs_by_profile

# State Definition
class PRAgentState(TypedDict):
    profile: UserProfile
    query_text: str
    program_result: List[Dict[str, Any]]

# Node: Build query + search weaviate
def search_program_node(state: PRAgentState) -> PRAgentState:
    profile: UserProfile = state['profile']

    # Very simple text template for now (no LLM)
    query_text = f"{profile.age} year old {profile.occupation} with {profile.years_experience} years of experience CLB {profile.language_clb}, wants PR in {profile.target_province}."

    # Call helper function to find list of PR programs
    result = search_programs_by_profile(query_text)

    return {
        "profile": profile, 
        "query_text": query_text,
        "program_result": result
    }

# Build Graph
builder = StateGraph(PRAgentState)

builder.add_node("search_program_node", search_program_node)

builder.add_edge(START, "search_program_node")
builder.add_edge("search_program_node", END)

graph = builder.compile()

if __name__=="__main__":
    profile = UserProfile(
        age=30,
        occupation="Software Developer",
        years_experience=2,
        language_clb=8,
        target_province="Any"
    )
    graph.invoke({"profile": profile})

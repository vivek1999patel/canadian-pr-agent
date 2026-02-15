# TODO
# 1. Write function to build_user_profile_query
# 2. Write function to format conversation history
# Wrapper function to call above two functions and then pass it to LLM tool to generate the response
from typing import Dict, Any, List
from app.schemas.session_state import ChatMessage
from app.agents.tools.generate_llm_answer import generate_llm_answer

def build_user_profile(user_profile: Dict[str, Any]) -> str:
    """
    Render user profile dict into a readable, markdown friendly block
    """
    lines = []

    country = user_profile.get("current_country")
    province = user_profile.get("current_province")
    edu = user_profile.get("education_level")
    has_ca_edu = user_profile.get("has_canadian_education")
    total_exp = user_profile.get("total_years_experience")
    ca_exp = user_profile.get("canadian_years_experience")
    occupation = user_profile.get("occupation")

    if country:
        if province:
            lines.append(f"- Location: {province}, {country}")
        else:
            lines.append(f"- Location: {country}")
    if edu:
        lines.append(f"- Highest education: {edu}")
    if has_ca_edu is not None:
        lines.append(f"- Canadian education: {'Yes' if has_ca_edu else 'No'}")
    if total_exp is not None:
        lines.append(f"- Total work experience: {total_exp} year(s)")
    if ca_exp is not None:
        lines.append(f"- Canadian work experience: {ca_exp} year(s)")
    if occupation:
        lines.append(f"- Current occupation: {occupation}")

    if not lines:
        return "- (no profile details available)"

    return "\n".join(lines)

def format_conversation_history(conversation: List[ChatMessage]) -> str:
    """
    Render recent conversation messages into a simple test transcript.
    """
    if not conversation:
        return "(no previous conversation)"
    
    lines = []
    for msg in conversation:
        role = "You" if msg.role == "user" else "Assistant"
        lines.append(f"{role}: {msg.content}")

    return "\n".join(lines)

def generate_chat_response(
    user_profile_info: Dict[str, Any], 
    matched_program: List[Dict[str, Any]],
    conversation: List[ChatMessage],
    user_message: str,
) -> str:
    user_profile = build_user_profile(user_profile_info)
    formatted_conversation_history = format_conversation_history(conversation)

    # Call function from app.tool which is responsible to generate response to user query
    try:
        llm_answer = generate_llm_answer(user_profile, matched_program, formatted_conversation_history, user_message)

        if not llm_answer:
            print("No response from LLM.")
            return ""
        
        print("PR agent has responded on user query.")

        return llm_answer
    except Exception as e:
        print("PR Agent failed to answer user query: {e}")
        raise
import logging
from typing import Dict, Any, List
from app.schemas.session_state import ChatMessage
from app.agents.tools.generate_llm_answer import generate_llm_answer

logger = logging.getLogger(__name__)

def build_user_profile(user_profile: Dict[str, Any]) -> str:
    """
    Render UserProfile dict → readable markdown summary.
    
    Extracts key fields with defensive .get() → bullet list.
    
    Args:
        user_profile: Raw profile dict
        
    Returns:
        Markdown string: "- Location: Ontario, Canada\n- Education: Masters\n..."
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

    result = "\n".join(lines) if lines else "- (no profile details available)"
    logger.debug(f"Profile summary: {result[:100]}...")
    return result

def format_conversation_history(conversation: List[ChatMessage]) -> str:
    """
    Render ChatMessage list → readable conversation transcript.
    
    Args:
        conversation: List[ChatMessage] (recent turns)
        
    Returns:
        "You: Hi\nAssistant: Hello...\nYou: More details?"
    """
    if not conversation:
        logger.debug("Empty conversation history")
        return "(no previous conversation)"
    
    lines = []
    for msg in conversation:
        role = "You" if msg.role == "user" else "Assistant"
        lines.append(f"{role}: {msg.content}")

    result = "\n".join(lines)
    logger.debug(f"History length: {len(conversation)} turns")
    return result

def generate_chat_response(
    user_profile_info: Dict[str, Any], 
    matched_program: List[Dict[str, Any]],
    conversation: List[ChatMessage],
    user_message: str,
) -> str:
    """
    Chat orchestration layer → LLM answer generation.
    
    Flow (preserved):
    1. Build profile summary
    2. Format conversation history
    3. Delegate to generate_llm_answer()
    4. Validate + return response
    
    Args:
        user_profile_info: Profile dict
        matched_program: Weaviate search results
        conversation: ChatMessage history
        user_message: Latest user input
        
    Returns:
        LLM response string
        
    Raises:
        RuntimeError: LLM tool failure
    """
    logger.info("Generating chat response...")

    # 1. Profile (original)
    user_profile = build_user_profile(user_profile_info)

    # 2. History (original)
    formatted_conversation_history = format_conversation_history(conversation)

    # 3. LLM delegation (original)
    try:
        logger.debug(f"Calling LLM tool (programs: {len(matched_program)})")
        llm_answer = generate_llm_answer(
            user_profile, 
            matched_program, 
            formatted_conversation_history, user_message
        )

        # 4. Validation (original)
        if not llm_answer:
            logger.warning("LLM returned empty response")
            return ""
        
        logger.info("✅ Chat response generated")
        return llm_answer
    
    except Exception as e:
        logger.exception("Chat LLM generation failed")
        raise RuntimeError(f"Failed to generate chat response: {e}") from e
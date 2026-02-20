import os
from openai import OpenAI
from dotenv import load_dotenv
from app.core.logging import logging
from typing import List, Dict, Any
from openai import OpenAI, AuthenticationError, RateLimitError, APIError

logger = logging.getLogger(__name__)

load_dotenv()

def build_model_prompt(user_profile: str, 
                       matched_programs: List[Dict[str, Any]], 
                       conversation_history: str,
                       user_message: str) -> str:
    """
    Build structured GPT prompt for chat continuation.
    
    Template injects:
    - Profile summary
    - Matched programs  
    - Conversation context
    - Current question
    
    Args:
        user_profile: Markdown profile from build_user_profile()
        matched_programs: Weaviate search results
        conversation_history: Formatted chat transcript
        user_message: Latest user input
        
    Returns:
        Complete chat prompt (~2k-8k tokens)
    """

    logger.debug(f"Building chat prompt ({len(matched_programs)} programs)")

    prompt = f"""
    You are a Canada PR advisor. Use the information below to answer the user's follow-up questions.

    Always:
        - Speak directly to the person as "You"
        - Base your answer ONLY on the profile and programs provided.
        - Ask follow up questions to user if REQUIRED to provide answer.
        - Do NOT invent new programs, requirements, or rules.
        - If you are unsure, say so and explain what information is missing

    === USER PROFILE (SUMMARY) ===
    {user_profile}

    === MATCHED PROGRAMS ===
    {matched_programs}

    === CONVERSATION HISTORY ===
    {conversation_history}

    === CURRENT QUESTION ===
    {user_message}

    Your Task:
        - Interpret the question in the context of this profile and these matched programs.
        - Provide a concise and clear answer.
        - Refer to the user as "You", not "the user" or "they".
    """

    logger.debug(f"Chat prompt ready ({len(prompt)} chars)")
    return prompt

def generate_llm_answer(user_profile: str, 
                       matched_programs: List[Dict[str, Any]], 
                       conversation_history: str,
                       user_message: str) -> str:
    """
    Generate chat continuation using GPT-4o-mini.
    
    Args:
        user_profile: Profile markdown
        matched_programs: Weaviate results
        conversation_history: Chat transcript
        user_message: Current input
        
    Returns:
        GPT response content string
    """

    try:
        logger.info("Calling GPT-4o-mini for chat response...")
        logger.debug(f"Input: {len(user_message)} chars, {len(matched_programs)} programs")
        
        # API key validation (defensive)
        api_key = os.getenv('OPENAI_API_KEY')
        if not api_key:
            raise ValueError("OPENAI_API_KEY environment variable missing")
        
        # Initialize OpenAI Client
        client = OpenAI(api_key=api_key)

        # Build prompt
        prompt = build_model_prompt(
            user_profile, 
            matched_programs, 
            conversation_history, 
            user_message
        )

        # API call (exact original)
        response = client.chat.completions.create(
            model = 'gpt-4o-mini',
            messages = [
                {
                    "role" : "system",
                    "content" : "You're a Canada PR advisor responsible to assist user regarding PR related inquries/questions."
                },
                {
                    "role" : "user",
                    "content" : prompt
                }
            ]
        )

        content = response.choices[0].message.content
        logger.info(f"GPT chat response generated ({len(content)} chars)")
        return content
    
    except AuthenticationError as e:
        logger.exception("OpenAI authentication failed")
        raise RuntimeError("Invalid OpenAI API key") from e
        
    except RateLimitError as e:
        logger.exception("OpenAI rate limit exceeded")
        raise RuntimeError("Too many requests - please wait") from e
        
    except APIError as e:
        logger.exception(f"OpenAI service error (code {e.code}): {e.message}")
        raise RuntimeError("OpenAI service temporarily unavailable") from e
        
    except ValueError as e:
        logger.exception("Invalid input to LLM generation")
        raise
        
    except Exception as e:
        logger.exception("Unexpected LLM generation error")
        raise RuntimeError("Failed to generate chat response") from e
# TODO
# 1. Function to build prompt
# 2. Function to generate chat response using LLM

import os
from openai import OpenAI
from dotenv import load_dotenv
from app.core.logging import logging
from typing import List, Dict, Any

logger = logging.getLogger(__name__)

load_dotenv()

def build_model_prompt(user_profile: str, 
                       matched_programs: List[Dict[str, Any]], 
                       conversation_history: str,
                       user_message: str) -> str:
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

    return prompt

def generate_llm_answer(user_profile: str, 
                       matched_programs: List[Dict[str, Any]], 
                       conversation_history: str,
                       user_message: str) -> str:
    try:
        logger.info("Calling LLM to generate response.")
        # Initialize OpenAI Client
        client = OpenAI(api_key=os.getenv('OPENAI_API_KEY'))

        prompt = build_model_prompt(user_profile, matched_programs, conversation_history, user_message)
        # Define the model and the input prompt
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
        logger.info("LLM has generated the response.")

        return response.choices[0].message.content
    except Exception as e:
        logger.error(f"Failed to generate response from LLM {str(e)}")
        raise
import os
from openai import OpenAI
from dotenv import load_dotenv
from app.core.logging import logging

logger = logging.getLogger(__name__)

load_dotenv()

def get_model_prompt(user_profile, pr_programs):
    prompt = f"""
        You are a Canada PR advisor. Given this user profile and these PR programs with descriptions and requirements, 
        explain why these PR programs fit for user profile.

        User profile:
        {user_profile}

        Candidate programs:
        1. {pr_programs[0]}
        2. {pr_programs[1]}
        3. {pr_programs[2]}

        Rules:
        - Only use facts from these programs.
        - Explain eligibility in simple terms.
        - Mention province and minimum CLB explicitly.
    """

    return prompt

def generate_llm_response(user_profile, pr_programs):
    try:
        logger.info("Calling LLM to generate response.")
        # Initialize ollama client
        client = OpenAI(api_key=os.getenv('OPENAI_API_KEY'))

        prompt = get_model_prompt(user_profile, pr_programs)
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
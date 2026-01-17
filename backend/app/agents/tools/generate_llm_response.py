import ollama
from app.core.logging import logging

logger = logging.getLogger(__name__)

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
        client = ollama.Client()

        # Define the model and the input prompt
        model = "mistral"
        prompt = get_model_prompt(user_profile, pr_programs)

        # Send query to the model in order to generate the response
        response = client.generate(model=model, prompt=prompt)
        logger.info("LLM has generated the response.")

        return response.response
    except Exception as e:
        logger.error(f"Failed to generate response from LLM {str(e)}")
        raise
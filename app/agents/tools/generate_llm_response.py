import os
from openai import OpenAI
from dotenv import load_dotenv
from app.core.logging import logging

logger = logging.getLogger(__name__)

load_dotenv()

def get_model_prompt(user_profile, pr_programs):
    prompt = f"""
    You are a Canada PR advisor. Given this user profile and the list of filtered PR programs with their descriptions and requirements, 
    you must first decide which programs are the best fit, then present a ranked recommendation.

    Speak directly to the person in the profile as "you", not as "the user" or "they".

    User profile (JSON object):
    {user_profile}

    Candidate programs (filtered from database based on the profile):
    {pr_programs}

    Your tasks:

    1. Start with a short, clear summary of the user's profile:
    - Restate the key details in second person, e.g.:
        - your current country and province
        - your highest education level
        - your total and Canadian work experience
        - your current occupation
    - This section should make it obvious to the reader what information you are using.

    2. Review ALL candidate programs in the list (do NOT assume there are only three).

    3. Select the TOP 3 programs that most closely match this profile and goals.

    4. List the remaining programs as lower-priority or “additional options”.

    Style rules:
    - Always refer to the person as "you". For example, write "you have 3 years of experience" instead of "the user has 3 years of experience".
    - Do not use phrases like "the user", "this user", "they", or "the candidate" to refer to the person.
    - Write in a direct, personal tone as if you are speaking to the person.
    - Use clear headings, for example:
        - "Your profile"
        - "Top 3 recommended programs"
        - "Additional options"

    Content rules:
    - Only use facts from the provided user profile and the given program objects.
    - For each of the TOP 3 programs:
        - Explain in simple terms why it fits you.
        - Mention the province/jurisdiction explicitly.
        - Mention the minimum language requirement (CLB or equivalent), even if it is “None” or “Not Applicable”.
        - Mention Job requirements details and minimum work experience (if available)
    - For lower-priority programs:
        - Briefly explain why they are less ideal for you (e.g., higher CLB, different province, weaker alignment with your experience/education).
    - Do NOT invent programs or requirements that are not present in the candidate data.
    - If multiple programs are very similar, say so explicitly.
    """

    return prompt

def generate_llm_response(user_profile, pr_programs):
    try:
        logger.info("Calling LLM to generate response.")
        # Initialize OpenAI Client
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
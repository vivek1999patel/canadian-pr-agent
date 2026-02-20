import os
from openai import OpenAI
from dotenv import load_dotenv
from app.core.logging import logging

logger = logging.getLogger(__name__)

load_dotenv()

def get_model_prompt(user_profile, pr_programs):
    """
    Generate structured GPT prompt for PR program recommendations.
    
    Renders fixed template with:
    - User profile JSON
    - Candidate programs list  
    - Strict ranking + explanation rules
    
    Args:
        user_profile: Profile dict/string (JSON serialized in prompt)
        pr_programs: List[Dict] from Weaviate search
        
    Returns:
        Complete GPT-4o-mini prompt (~2k-10k tokens)
    """
    logger.debug(f"Building GPT prompt ({len(pr_programs)} programs)")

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

    logger.debug(f"GPT prompt built ({len(prompt)} chars)")
    return prompt

def generate_llm_response(user_profile, pr_programs):
    """
    Generate natural language response using GPT-4o-mini.
    
    Flow (preserved):
    1. Init OpenAI client
    2. Build prompt from helpers
    3. Chat completion call
    4. Extract content → return
    
    Args:
        user_profile: Profile/query text
        pr_programs: Candidate programs list
        
    Returns:
        LLM response string
    """

    try:
        logger.info("Calling GPT-4o-mini for PR response...")
        logger.debug(f"Profile snippet: {str(user_profile)[:100]}...")
        logger.debug(f"Programs: {len(pr_programs)} candidates")

        # Initialize OpenAI Client (original)
        api_key = os.getenv('OPENAI_API_KEY')
        if not api_key:
            raise ValueError("OPENAI_API_KEY missing")
        
        # Initialize OpenAI Client
        client = OpenAI(api_key=api_key)

        prompt = get_model_prompt(user_profile, pr_programs)

        # Original API call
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

        llm_content = response.choices[0].message.content
        logger.info(f"✅ GPT response generated ({len(llm_content)} chars)")
        return llm_content
    
    except Exception as e:
        logger.error(f"Failed to generate response from LLM {str(e)}")
        raise
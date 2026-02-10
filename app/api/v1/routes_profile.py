import logging

from fastapi import APIRouter, HTTPException
from app.agents.graphs.match_program_graph import run_pr_agent
from app.schemas.user_profile import UserProfile
from app.services.session_manager import (
    SessionManager,
    SessionError,
    RedisSessionStoreError,
    InvalidSessionData,
)

logger = logging.getLogger(__name__)

router = APIRouter()
session_manager = SessionManager()

@router.post("/match-program")
async def profile_router(profile: UserProfile) -> dict:
    logger.info("/match-program is being called.")

    try:
        profile_dict = profile.model_dump()

        response: dict = run_pr_agent(profile_dict)

        if "llm_response" not in response:
            logger.error("run_pr_agent() result missing 'llm_response'")
            raise HTTPException(
                status_code=500,
                detail="Could not generate a recommendation. Please try again later.",
            )
        if "matched_pr_programs" not in response:
            logger.error("run_pr_agent() result missing 'matched_pr_programs'")
            raise HTTPException(
                status_code=500,
                detail="Could not find matching programs. Please try again later.",
            )
        
        llm_response = response["llm_response"]
        matched_pr_programs = response["matched_pr_programs"]

        # Extra sanity checks
        if not isinstance(matched_pr_programs, list):
            logger.error("matched_pr_programs is not a list")
            raise HTTPException(
                status_code=500,
                detail="Internal error while processing matched programs.",
            )
        if not llm_response or not str(llm_response).strip():
            logger.error("Empty llm_response from run_pr_agent()")
            raise HTTPException(
                status_code=500,
                detail="Could not generate a recommendation. Please try again later.",
            )

        try:
            state = session_manager.create_session(
                user_profile=profile_dict,
                matched_programs=matched_pr_programs,
                initial_llm_response=llm_response,
            )
        except (SessionError, RedisSessionStoreError, InvalidSessionData) as e:
            logger.error(f"Failed to create session for /match-program: {e}")
            raise HTTPException(
                status_code=500,
                detail=(
                    "Your recommendations were generated, but we could not start a "
                    "chat session. Please try again in a few minutes."
                ),
            )

        return {
                "status": "success",
                "llm_response": response["llm_response"],
                "matched_programs": response["matched_pr_programs"],
                "session_id": state.session_id,
                "message": "Recommendations generated successfully.",
        }
    except ValueError as e:
        # Catch any unexpected ValueError (e.g., from type conversions)
        logger.error(f"ValueError in /match-program: {e}")
        raise HTTPException(
            status_code=400,
            detail="Your profile data is invalid. Please review your inputs and try again.",
        )
    except Exception as e:
        logger.error(f"Unexpected error in /match-program: {e}")
        raise HTTPException(
            status_code=500,
            detail="An unexpected error occurred while generating recommendations. Please try again later.",
        )


@router.get("/health")
async def health_check():
    return {"status": "ok"}
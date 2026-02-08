import logging

from fastapi import APIRouter, HTTPException
from app.agents.graphs.match_program_graph import run_pr_agent
from app.schemas.user_profile import UserProfile

logger = logging.getLogger()

router = APIRouter()

@router.post("/match-program")
async def profile_router(profile: UserProfile) -> dict:
    logger.info("/match-program is being called.")

    try:
        # TODO: add logic to validate user profile using pydantic model

        response: dict = run_pr_agent(profile)

        if "llm_response" not in response:
            raise RuntimeError("run_pr_agent() result missing 'llm_response'")
        if "matched_pr_programs" not in response:
            raise RuntimeError("run_pr_agent() result missing 'matched_programs'")

        return {
                "status": "success",
                "llm_response": response["llm_response"],
                "matched_programs": response["matched_pr_programs"],
                "message": "Recommendations generated successfully.",
        }
    except ValueError as e:
        # Pydantic validation error
        raise HTTPException(status_code=400, detail=f"Validation error: {str(e)}")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error running PR agent: {str(e)}")


@router.get("/health")
async def health_check():
    return {"status": "ok"}
import logging

from fastapi import APIRouter
from app.agents.graph import run_pr_agent
from app.models.profile import UserProfile

logger = logging.getLogger()

router = APIRouter()

@router.post("/analyze-profile")
async def profile_router(profile: UserProfile):
    logger.info("/analyze-profile is being called.")
    pr_programs = run_pr_agent(profile)
    return {"profile": profile, "programs": pr_programs}
import logging

from fastapi import APIRouter
from app.agents.graphs.match_graph import run_pr_agent
from app.models.api_models import ( 
    UserProfile, 
    AnalyzeProfileResponse, 
    PRProgram, 
    ChatMessage, 
    MessageRole 
)

logger = logging.getLogger()

router = APIRouter()

@router.post("/analyze-profile", response_model=AnalyzeProfileResponse)
async def profile_router(profile: UserProfile) -> AnalyzeProfileResponse:
    logger.info("/analyze-profile is being called.")

    pr_programs: list[PRProgram] = run_pr_agent(profile)
    # Mocking messages for now
    messages: list[ChatMessage] = [
        ChatMessage(
            role=MessageRole.assistant,
            content="Thanks for using the PR Agent."
        )
    ]

    return AnalyzeProfileResponse(
        profile=profile,
        programs=pr_programs,
        messages=messages,
    )
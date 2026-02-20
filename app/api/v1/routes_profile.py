import logging
from fastapi import APIRouter, HTTPException
from app.agents.graphs.match_relevant_program import run_pr_agent
from app.schemas.user_profile import UserProfile
from app.services.session_manager import (
    SessionManager,
    SessionNotFound,
    SessionError,
    RedisSessionStoreError,
    InvalidSessionData,
)
from app.schemas.chat_schemas import ChatRequest, ChatResponse
from app.agents.graphs.chat_interaction import generate_chat_response

logger = logging.getLogger(__name__)

router = APIRouter()
session_manager = SessionManager()

@router.post("/match-program")
async def profile_router(profile: UserProfile) -> dict:
    logger.info("/match-program is being called.")

    try:
        profile_dict = profile.model_dump()

        # if profile_dict.get("current_country") == "Canada":
        #     response: dict = {
        #         "status": "success",
        #         "llm_response": "Hi My Friend, Happy Testing",
        #         "matched_programs": [],
        #         "session_id": "",
        #         "message": "Recommendations generated successfully.",
        #     }
        # else:
        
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
            print(f"session_id {state.session_id} ceated from routes_profile.py file")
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

        return response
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

@router.post("/chat", response_model=ChatResponse)
async def chat_router(request: ChatRequest) -> ChatResponse:
    """
    Handle follow-up chat messages for an existing session.

    Flow:
    - Load session by session_id
    - Append user message (with truncation handled by SessionManager)
    - Build LLM prompt and get assistant response
    - Append assistant message and persist session
    - Return assistant response + turn_count + session_active flag

    Raises:
        HTTPException: 404 if session missing/expired, 500 on LLM or persistence errors.
    """
    logger.info("/chat endpoint called")

    session_id = request.session_id
    user_message = request.user_message

    logger.debug(f"session_id {session_id} in /chat endpoint in routes_profile.py")
    try:
        # 1. retrieve session
        try:
            state = session_manager.get_session(session_id)
        except SessionNotFound:
            logger.warning(f"/chat: session not found or expired: {session_id}")
            raise HTTPException(
                status_code=404,
                detail="Your session has expired. Please start a new conversation."
            )
        
        # 2. Append user message (in-memory, with truncation)
        state = session_manager.append_user_message(state, user_message)

        # 3. Call chat orchastration to get assistant reply
        try:
            assistant_answer = generate_chat_response(
                user_profile_info=state.user_profile,
                matched_program=state.matched_programs,
                conversation=state.conversation,
                user_message=user_message
            )
        except Exception as e:
            logger.error(f"/chat: failed to generate LLM answer: {e}")
            raise HTTPException(
                status_code=500,
                detail="I could not generate an answer to your question. Please try again.",
            )
        
        if not assistant_answer or not assistant_answer.strip():
            logger.error("/chat: LLM returned empty assistant_answer")
            raise HTTPException(
                status_code=500,
                detail="I could not generate an answer to your question. Please try again.",
            )
        
        # 4. Append assistant message and persist updated session
        try:
            state = session_manager.append_assistant_message(state, assistant_answer)
        except (SessionError, RedisSessionStoreError, InvalidSessionData) as e:
            logger.error(f"/chat: failed to persist session {session_id}: {e}")
            raise HTTPException(
                status_code=500,
                detail="Your answer was generated, but we could not save the conversation. Please try again.",
            )
        
        # 5) Build response payload
        return ChatResponse(
            status="success",
            assistant_response=assistant_answer,
            turn_count=state.turn_count,
            session_active=True,
        )
    
    except HTTPException:
        # Pass through HTTPExceptions as raised above
        raise
    except Exception as e:
        logger.exception(f"Unexpected error in /chat for session {session_id}: {e}")
        raise HTTPException(
            status_code=500,
            detail="An unexpected error occurred while answering your question. Please try again later.",
        )

@router.get("/health")
async def health_check():
    return {"status": "ok"}
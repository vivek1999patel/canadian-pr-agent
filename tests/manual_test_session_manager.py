from datetime import datetime
from app.services.session_manager import SessionManager, SessionNotFound
from app.services.redis_client import get_redis_client

def main():
    # 0. Sanity check Redis connection
    r = get_redis_client()
    print("PING:", r.ping())

    sm = SessionManager()

    # 1. Fake profile + programs
    profile = {
        "current_country": "Canada",
        "current_province": "Ontario",
        "has_canadian_education": True,
        "education_level": "Master",
        "total_years_experience": 5,
        "canadian_years_experience": 2,
        "occupation": "Software Engineer",
    }
    programs = [
        {"program_name": "FSWP", "jurisdiction": "Federal"},
        {"program_name": "OINP Human Capital", "jurisdiction": "Ontario"},
    ]
    initial_llm_response = "This is your initial PR recommendation summary."

    # 2. Create session
    state = sm.create_session(profile, programs, initial_llm_response)
    print("Created session:", state.session_id)
    print("Turn count after create:", state.turn_count)

    # 3. Load session back from Redis
    loaded = sm.get_session(state.session_id)
    print("Loaded session turn count:", loaded.turn_count)
    print("First message:", loaded.conversation[0].content)

    # 4. Append a user message
    sm.append_user_message(loaded, "What are my main eligibility gaps?")
    print("After user msg turn count (in-memory):", loaded.turn_count)

    # 5. Append assistant message (persists)
    sm.append_assistant_message(loaded, "You mainly need to improve your CLB.")
    print("After assistant msg turn count:", loaded.turn_count)

    # 6. Reload from Redis and confirm persisted
    reloaded = sm.get_session(state.session_id)
    print("Reloaded turn count:", reloaded.turn_count)
    for i, m in enumerate(reloaded.conversation):
        print(f"{i}: {m.role} -> {m.content}")

    # 7. Truncation check: add many turns
    for i in range(15):
        sm.append_user_message(reloaded, f"User message {i}")
        sm.append_assistant_message(reloaded, f"Assistant reply {i}")

    final_state = sm.get_session(state.session_id)
    print("Final turn count:", final_state.turn_count)
    print("Conversation length:", len(final_state.conversation))
    print("First msg (should be initial):", final_state.conversation[0].content)
    print("Last msg:", final_state.conversation[-1].content)

    # 8. Delete session and verify
    sm.delete_session(state.session_id)
    try:
        sm.get_session(state.session_id)
    except SessionNotFound:
        print("Session deletion confirmed (SessionNotFound).")

if __name__ == "__main__":
    main()

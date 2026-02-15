from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.core.logging import setup_logging
from app.api.v1.routes_profile import router as profile_router, chat_router

setup_logging()

app = FastAPI()

app.include_router(profile_router, prefix="/api/v1")

app.include_router(profile_router.router, prefix="/api/v1", tags=["profile"])
app.include_router(chat_router.router, prefix="/api/v1", tags=["chat"])

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],  # Allow your frontend origin
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

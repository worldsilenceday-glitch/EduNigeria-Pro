# EduNigeria Pro - Main Application Entry Point

from fastapi import FastAPI
from agents.tutor_agent import router as tutor_router
from agents.lesson_generator import router as lesson_router
from agents.ct_assessor import router as ct_router
from agents.moderation_agent import router as moderation_router
from agents.analytics_agent import router as analytics_router

app = FastAPI(
    title="EduNigeria Pro API",
    description="AI-powered educational platform for Nigeria with autonomous agents",
    version="1.0.0"
)

# Include agent-specific routers
app.include_router(tutor_router, prefix="/agents/tutor", tags=["tutor-agent"])
app.include_router(lesson_router, prefix="/agents/lesson", tags=["lesson-agent"])
app.include_router(ct_router, prefix="/agents/ct", tags=["ct-assessor"])
app.include_router(moderation_router, prefix="/agents/moderation", tags=["moderation-agent"])
app.include_router(analytics_router, prefix="/agents/analytics", tags=["analytics-agent"])

@app.get("/")
def read_root():
    return {"message": "Welcome to EduNigeria Pro - AI-powered educational platform"}

@app.get("/health")
def health_check():
    return {"status": "healthy", "agents": ["tutor", "lesson_generator", "ct_assessor", "moderation", "analytics"]}
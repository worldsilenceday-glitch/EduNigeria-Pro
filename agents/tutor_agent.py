"""
AI Tutor Agent for EduNigeria Pro
Provides 1:1 personalized tutoring via chat/video
"""

import asyncio
import json
from datetime import datetime
from typing import Dict, List, Optional
from fastapi import APIRouter, HTTPException, BackgroundTasks
from pydantic import BaseModel
import openai
import os
from dotenv import load_dotenv

load_dotenv()

router = APIRouter()

# Initialize OpenAI
openai.api_key = os.getenv("OPENAI_API_KEY")

class StudentData(BaseModel):
    student_id: str
    quiz_scores: List[Dict]
    time_on_task: int
    device_type: str
    learning_history: List[Dict] = []

class TutorInterventionRequest(BaseModel):
    student_id: str
    current_topic: str
    current_difficulty: str = "medium"

class TutorResponse(BaseModel):
    message: str
    suggestions: List[str]
    follow_up_question: str

class TutorAgent:
    def __init__(self):
        self.state = {"student_id": None, "struggle_areas": []}
    
    async def analyze_struggle(self, student_data: dict):
        """Detect learning gaps autonomously"""
        prompt = f"""
        Analyze this student's performance data:
        - Quiz scores: {student_data['quiz_scores']}
        - Time spent: {student_data['time_on_task']}
        - Device: {student_data['device_type']}
        
        Identify SPECIFIC knowledge gaps and suggest intervention type.
        Return JSON: {{"gap": "...", "intervention": "...", "priority": "high|medium|low"}}
        """
        
        response = await openai.ChatCompletion.acreate(
            model="gpt-4-turbo-preview",
            messages=[{"role": "system", "content": prompt}],
            temperature=0.3
        )
        
        try:
            result = json.loads(response.choices[0].message.content)
            return result
        except json.JSONDecodeError:
            # Fallback if response is not valid JSON
            return {
                "gap": "Unable to parse analysis",
                "intervention": "Standard review session",
                "priority": "medium"
            }
    
    async def generate_tutor_response(self, question: str, context: dict):
        """Generate tutoring response"""
        prompt = f"""
        You are a Nigerian STEM tutor. Student asked: "{question}"
        Context: {context}
        
        Provide a culturally relevant explanation using local examples (e.g., farming, trading).
        Include a follow-up question to check understanding.
        """
        
        response = await openai.ChatCompletion.acreate(
            model="gpt-4-turbo-preview",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.7
        )
        
        return response.choices[0].message.content

# Initialize the agent
tutor_agent = TutorAgent()

@router.post("/analyze", response_model=Dict)
async def analyze_student_struggle(student_data: StudentData):
    """
    Analyze student's struggle patterns and suggest intervention
    """
    try:
        analysis = await tutor_agent.analyze_struggle(student_data.dict())
        return analysis
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/respond", response_model=TutorResponse)
async def get_tutor_response(question: str, context: Dict):
    """
    Get personalized tutoring response from the AI tutor
    """
    try:
        response_text = await tutor_agent.generate_tutor_response(question, context)
        
        # Simple parsing to extract follow-up question (in a real implementation, 
        # this would be more sophisticated)
        lines = response_text.split('\n')
        message = lines[0] if lines else response_text
        follow_up = ""
        
        for line in lines:
            if "follow-up" in line.lower() or "question" in line.lower():
                follow_up = line.strip()
                break
        
        return TutorResponse(
            message=message,
            suggestions=["Review the concept", "Try a practice problem"],
            follow_up_question=follow_up
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/intervene")
async def trigger_tutor_intervention(request: TutorInterventionRequest, background_tasks: BackgroundTasks):
    """
    Trigger proactive tutoring intervention based on student behavior
    """
    # This would typically be called automatically by monitoring system
    # For now, we'll simulate the behavior
    
    # Example: If student has been idle for more than 5 minutes OR quiz score < 50%
    # we send a proactive message
    try:
        context = {
            "current_topic": request.current_topic,
            "difficulty": request.current_difficulty,
            "student_needs": "additional support"
        }
        
        response_text = await tutor_agent.generate_tutor_response(
            f"The student seems to be struggling with {request.current_topic}. Provide encouragement and a simpler explanation.",
            context
        )
        
        # In a real implementation, this would send a notification to the student
        # and potentially start a tutoring session
        
        return {
            "message": f"Proactive intervention triggered for student {request.student_id}",
            "response": response_text,
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# Background task to monitor students and trigger interventions
async def monitor_students():
    """
    Background task that runs every 5 minutes to check for students who need help
    """
    # This would connect to a database to get student activity data
    # For now, we'll simulate the process
    
    print(f"Monitoring students at {datetime.now()}")
    # In a real implementation:
    # 1. Query database for students with low quiz scores or long idle times
    # 2. Call tutor_agent.generate_tutor_response for each student that needs help
    # 3. Send notifications to students
    await asyncio.sleep(300)  # Wait 5 minutes
    return "Student monitoring complete"

# The monitoring task would typically run as a background process
# In production, this would be handled by a task queue like Celery
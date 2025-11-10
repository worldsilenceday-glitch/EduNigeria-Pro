"""
Critical Thinking Assessment Agent for EduNigeria Pro
Evaluates student critical thinking responses beyond simple right/wrong
"""

import json
import openai
import os
from typing import Dict, List
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from dotenv import load_dotenv

load_dotenv()

router = APIRouter()

# Initialize OpenAI
openai.api_key = os.getenv("OPENAI_API_KEY")

class AssessmentRequest(BaseModel):
    student_response: str
    prompt: str
    student_id: str

class AssessmentResult(BaseModel):
    evidence_score: int
    logic_score: int
    perspective_score: int
    creativity_score: int
    overall_ct_score: float
    feedback_points: List[str]
    follow_up_question: str

class CTAssessmentAgent:
    def __init__(self):
        self.rubric = {
            "evidence": {"weight": 0.3, "levels": ["none", "partial", "strong"]},
            "logic": {"weight": 0.3, "levels": ["flawed", "adequate", "sound"]},
            "perspective": {"weight": 0.25, "levels": ["single", "limited", "multiple"]},
            "creativity": {"weight": 0.15, "levels": ["low", "moderate", "high"]}
        }
    
    async def assess_response(self, student_response: str, prompt: str):
        """Multi-dimensional assessment"""
        assessment_prompt = f"""
        Evaluate this Nigerian student's critical thinking response:
        
        PROMPT: {prompt}
        RESPONSE: {student_response}
        
        Use this rubric: {json.dumps(self.rubric, indent=2)}
        
        Provide:
        1. Score for each dimension (0-100)
        2. Overall CT score (weighted average)
        3. 2 specific feedback points
        4. 1 question to deepen thinking
        
        Return JSON only.
        """
        
        try:
            response = await openai.ChatCompletion.acreate(
                model="gpt-4",
                messages=[{"role": "system", "content": assessment_prompt}],
                temperature=0.2
            )
            
            assessment_text = response.choices[0].message.content
            
            # Try to parse the JSON response
            start_idx = assessment_text.find('{')
            end_idx = assessment_text.rfind('}') + 1
            
            if start_idx != -1 and end_idx != 0:
                json_str = assessment_text[start_idx:end_idx]
                assessment = json.loads(json_str)
            else:
                # If JSON parsing fails, return a default assessment
                assessment = {
                    "evidence_score": 60,
                    "logic_score": 60,
                    "perspective_score": 60,
                    "creativity_score": 60,
                    "overall_ct_score": 60.0,
                    "feedback_points": ["Response needs more evidence", "Consider alternative perspectives"],
                    "follow_up_question": "Can you think of another way to approach this problem?"
                }
            
            return assessment
        except Exception as e:
            # Return a default assessment if API call fails
            return {
                "evidence_score": 50,
                "logic_score": 50,
                "perspective_score": 50,
                "creativity_score": 50,
                "overall_ct_score": 50.0,
                "feedback_points": ["Unable to assess due to system error"],
                "follow_up_question": "Can you try rephrasing your response?"
            }
    
    async def update_ct_profile(self, student_id: str, assessment: dict):
        """Update database with CT metrics (placeholder implementation)"""
        # In a real system, this would update TimescaleDB with CT metrics
        print(f"Updating CT profile for student {student_id}: {assessment}")
        return True

# Initialize the agent
ct_assessment_agent = CTAssessmentAgent()

@router.post("/assess", response_model=AssessmentResult)
async def assess_response(request: AssessmentRequest):
    """
    Assess a student's critical thinking response
    """
    try:
        assessment = await ct_assessment_agent.assess_response(
            request.student_response,
            request.prompt
        )
        
        # Update student profile with the assessment
        await ct_assessment_agent.update_ct_profile(request.student_id, assessment)
        
        return AssessmentResult(
            evidence_score=assessment.get("evidence_score", 50),
            logic_score=assessment.get("logic_score", 50),
            perspective_score=assessment.get("perspective_score", 50),
            creativity_score=assessment.get("creativity_score", 50),
            overall_ct_score=assessment.get("overall_ct_score", 50.0),
            feedback_points=assessment.get("feedback_points", ["Response needs improvement"]),
            follow_up_question=assessment.get("follow_up_question", "Can you elaborate?")
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/batch-assess")
async def batch_assess_responses(responses: List[Dict]):
    """
    Assess multiple student responses at once
    """
    try:
        results = []
        for response_data in responses:
            assessment = await ct_assessment_agent.assess_response(
                response_data["student_response"],
                response_data["prompt"]
            )
            # Update student profile
            await ct_assessment_agent.update_ct_profile(
                response_data["student_id"], 
                assessment
            )
            results.append({
                "student_id": response_data["student_id"],
                "assessment": assessment
            })
        
        return {"assessments": results, "count": len(results)}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/student-profile/{student_id}")
async def get_ct_profile(student_id: str):
    """
    Get a student's critical thinking profile
    """
    # Placeholder implementation
    # In a real system, this would fetch from the database
    return {
        "student_id": student_id,
        "profile": {
            "average_ct_score": 75.0,
            "strengths": ["Evidence use", "Logical reasoning"],
            "areas_for_improvement": ["Perspective-taking", "Creativity"],
            "trend": "improving"
        }
    }
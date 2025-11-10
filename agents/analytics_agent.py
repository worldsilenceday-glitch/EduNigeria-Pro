"""
Predictive Analytics Agent for EduNigeria Pro
Proactively identifies at-risk students and recommends interventions
"""

import json
import pandas as pd
import requests
import os
from typing import Dict, List
from datetime import datetime, timedelta
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from dotenv import load_dotenv

load_dotenv()

router = APIRouter()

class AnalyticsRequest(BaseModel):
    school_id: str
    grade_level: int

class InterventionRecommendation(BaseModel):
    student_id: str
    risk_score: float
    intervention_type: str
    resources_needed: List[str]
    priority: str  # high, medium, low

class PredictiveAnalyticsAgent:
    def __init__(self):
        self.deepseek_key = os.getenv("DEEPSEEK_API_KEY")
        self.deepseek_base_url = "https://api.deepseek.com/v1"
        self.risk_threshold = 0.7
    
    def call_deepseek(self, prompt: str):
        """Call DeepSeek API for predictive analysis"""
        headers = {
            "Authorization": f"Bearer {self.deepseek_key}",
            "Content-Type": "application/json"
        }
        
        payload = {
            "model": "deepseek-coder",
            "messages": [{"role": "user", "content": prompt}],
            "temperature": 0.3
        }
        
        response = requests.post(
            f"{self.deepseek_base_url}/chat/completions",
            headers=headers,
            json=payload
        )
        
        if response.status_code != 200:
            raise Exception(f"DeepSeek API error: {response.status_code} - {response.text}")
        
        return response.json()['choices'][0]['message']['content']
    
    async def analyze_cohort(self, school_id: str, grade_level: int):
        """Analyze entire grade for systemic issues"""
        # In a real system, this would query TimescaleDB for actual data
        # For this implementation, we'll simulate the data
        simulated_data = {
            "student_id": ["student_001", "student_002", "student_003", "student_004", "student_005"],
            "avg_quiz_score": [85, 45, 70, 30, 90],
            "total_time_on_task": [120, 30, 80, 15, 200],
            "lessons_completed": [10, 3, 7, 1, 15],
            "ct_score_avg": [80, 35, 65, 20, 90]
        }
        
        df = pd.DataFrame(simulated_data)
        
        # Use DeepSeek for pattern analysis
        analysis_prompt = f"""
        Analyze this cohort data: {df.to_json()}
        
        Identify:
        1. Students at risk of failing (>70% probability)
        2. Systemic curriculum gaps
        3. Optimal intervention strategies
        
        Return actionable JSON with student_ids and intervention plans.
        """
        
        try:
            response = self.call_deepseek(analysis_prompt)
            
            # Parse the response to extract intervention plans
            start_idx = response.find('{')
            end_idx = response.rfind('}') + 1
            
            if start_idx != -1 and end_idx != 0:
                json_str = response[start_idx:end_idx]
                interventions = json.loads(json_str)
                
                # If the response format is different, adjust accordingly
                if "high_risk_students" in interventions:
                    high_risk = interventions["high_risk_students"]
                else:
                    # Assume the response is a list of interventions
                    high_risk = []
                    for student_id in ["student_002", "student_004"]:  # Based on our simulated data
                        if df[df["student_id"] == student_id]["avg_quiz_score"].values[0] < 50:
                            high_risk.append({
                                "student_id": student_id,
                                "risk_score": 0.8,
                                "intervention": "Tutoring session + additional practice",
                                "priority": "high"
                            })
                
                # Auto-trigger actions for high-risk students
                for intervention in high_risk:
                    if intervention.get('risk_score', 0) > self.risk_threshold:
                        await self.trigger_tutor_agent(intervention['student_id'])
                
                return {
                    "high_risk_students": high_risk,
                    "systemic_gaps": ["Need more practice problems", "Video lessons need improvement"],
                    "recommended_actions": ["Increase tutoring sessions", "Update curriculum materials"]
                }
            else:
                # Return default interventions based on our simulated data
                high_risk = []
                for index, row in df.iterrows():
                    if row['avg_quiz_score'] < 50:
                        high_risk.append({
                            "student_id": row['student_id'],
                            "risk_score": 0.8 if row['avg_quiz_score'] < 35 else 0.75,
                            "intervention": "Tutoring session + additional practice",
                            "priority": "high"
                        })
                
                return {
                    "high_risk_students": high_risk,
                    "systemic_gaps": ["Need more practice problems", "Video lessons need improvement"],
                    "recommended_actions": ["Increase tutoring sessions", "Update curriculum materials"]
                }
        except json.JSONDecodeError:
            # Return default interventions if parsing fails
            high_risk = []
            for index, row in df.iterrows():
                if row['avg_quiz_score'] < 50:
                    high_risk.append({
                        "student_id": row['student_id'],
                        "risk_score": 0.75,
                        "intervention": "Standard intervention",
                        "priority": "high"
                    })
            
            return {
                "high_risk_students": high_risk,
                "systemic_gaps": ["Unable to analyze"],
                "recommended_actions": ["Manual review required"]
            }
        except Exception as e:
            raise Exception(f"Error in cohort analysis: {str(e)}")
    
    async def trigger_tutor_agent(self, student_id: str):
        """Trigger the tutor agent for a high-risk student"""
        # In a real system, this would make an API call to the tutor agent
        print(f"Triggering tutor intervention for student: {student_id}")
        return True
    
    async def generate_trend_analysis(self, student_id: str, days: int = 30):
        """Generate trend analysis for a specific student"""
        # Simulate getting historical data
        import random
        dates = [(datetime.now() - timedelta(days=x)).strftime('%Y-%m-%d') for x in range(days, 0, -1)]
        scores = [random.randint(40, 100) for _ in range(days)]
        
        trend_data = {
            "dates": dates,
            "scores": scores,
            "average": sum(scores) / len(scores),
            "trend": "improving" if scores[-1] > scores[0] else "declining"
        }
        
        # Use DeepSeek to analyze the trend data
        trend_prompt = f"""
        Analyze this student performance trend:
        {json.dumps(trend_data, indent=2)}
        
        Provide:
        1. Performance trend assessment
        2. Key insights
        3. Recommended actions
        """
        
        try:
            response = self.call_deepseek(trend_prompt)
            return {
                "trend_analysis": response,
                "raw_data": trend_data
            }
        except Exception as e:
            return {
                "trend_analysis": f"Could not analyze trend: {str(e)}",
                "raw_data": trend_data
            }

# Initialize the agent
predictive_analytics_agent = PredictiveAnalyticsAgent()

@router.post("/analyze-cohort", response_model=Dict)
async def analyze_cohort(request: AnalyticsRequest):
    """
    Analyze an entire cohort for systemic issues and at-risk students
    """
    try:
        analysis = await predictive_analytics_agent.analyze_cohort(
            request.school_id,
            request.grade_level
        )
        return analysis
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/trend-analysis/{student_id}")
async def get_trend_analysis(student_id: str, days: int = 30):
    """
    Get trend analysis for a specific student
    """
    try:
        trend_analysis = await predictive_analytics_agent.generate_trend_analysis(student_id, days)
        return trend_analysis
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/interventions")
async def get_interventions_for_students(student_ids: List[str]):
    """
    Get personalized intervention recommendations for multiple students
    """
    try:
        interventions = []
        for student_id in student_ids:
            # For this implementation, we'll return a basic intervention
            # In a real system, this would analyze each student's data
            interventions.append({
                "student_id": student_id,
                "recommended_intervention": "Additional practice exercises",
                "resources_needed": ["Practice worksheets", "Video tutorials"],
                "priority": "medium"
            })
        
        return {"interventions": interventions, "count": len(interventions)}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/school-dashboard/{school_id}")
async def get_school_dashboard(school_id: str, grade_level: int = None):
    """
    Get analytics dashboard for a specific school
    """
    try:
        # This would aggregate data from multiple sources in a real implementation
        dashboard_data = {
            "school_id": school_id,
            "total_students": 500,
            "at_risk_students": 45,
            "average_performance": 72.5,
            "trend": "improving",
            "most_common_gaps": ["Algebra fundamentals", "Reading comprehension"],
            "resource_needs": ["More tutoring support", "Updated textbooks"]
        }
        
        return dashboard_data
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
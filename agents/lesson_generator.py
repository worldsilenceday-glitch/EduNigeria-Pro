"""
Lesson Generation Agent for EduNigeria Pro
Auto-generates complete lesson plans from Nigerian curriculum standards
"""

import json
import requests
from typing import Dict, List
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
import os
from dotenv import load_dotenv

load_dotenv()

router = APIRouter()

class LessonGenerationRequest(BaseModel):
    standard: str
    grade: int
    subject: str
    topic: str

class LessonPlan(BaseModel):
    title: str
    objectives: List[str]
    video_script: str
    quiz_questions: List[Dict]
    critical_thinking_prompt: str
    three_d_model_concept: str

class LessonGeneratorAgent:
    def __init__(self):
        self.deepseek_key = os.getenv("DEEPSEEK_API_KEY")
        self.base_url = "https://api.deepseek.com/v1"
    
    def call_deepseek(self, prompt: str, model: str = "deepseek-coder"):
        """Call DeepSeek API with provided prompt"""
        headers = {
            "Authorization": f"Bearer {self.deepseek_key}",
            "Content-Type": "application/json"
        }
        
        payload = {
            "model": model,
            "messages": [{"role": "user", "content": prompt}],
            "temperature": 0.4
        }
        
        response = requests.post(
            f"{self.base_url}/chat/completions",
            headers=headers,
            json=payload
        )
        
        if response.status_code != 200:
            raise Exception(f"DeepSeek API error: {response.status_code} - {response.text}")
        
        return response.json()['choices'][0]['message']['content']
    
    async def generate_lesson(self, standard: str, grade: int, subject: str, topic: str):
        """Generate complete lesson plan"""
        prompt = f"""
        Create a Nigerian {subject} lesson for Grade {grade} based on standard: {standard}
        
        Include:
        1. Learning objectives (3)
        2. 5-minute video script (with local examples)
        3. 3 interactive quiz questions
        4. 1 critical thinking prompt
        5. 3D model concept for CNC/manufacturing (if applicable)
        
        Return valid JSON: {{"title": "...", "objectives": [...], "video_script": "...", "quiz": [...]}}
        """
        
        try:
            lesson_data = self.call_deepseek(prompt)
            
            # Try to extract JSON from the response (DeepSeek might include additional text)
            # Find the JSON part
            start_idx = lesson_data.find('{')
            end_idx = lesson_data.rfind('}') + 1
            
            if start_idx != -1 and end_idx != 0:
                json_str = lesson_data[start_idx:end_idx]
                lesson_json = json.loads(json_str)
                
                # Format the response to match our LessonPlan model
                formatted_lesson = {
                    "title": lesson_json.get("title", f"Grade {grade} {subject} - {topic}"),
                    "objectives": lesson_json.get("objectives", []),
                    "video_script": lesson_json.get("video_script", ""),
                    "quiz_questions": lesson_json.get("quiz", []),
                    "critical_thinking_prompt": lesson_json.get("critical_thinking_prompt", ""),
                    "three_d_model_concept": lesson_json.get("three_d_model_concept", "")
                }
                
                # Auto-save to database as 'draft' status (placeholder implementation)
                await self.save_draft_lesson(formatted_lesson)
                
                return formatted_lesson
            else:
                # If no JSON found, return a basic structure
                return {
                    "title": f"Grade {grade} {subject} - {topic}",
                    "objectives": ["Understand the basic concepts", "Apply knowledge to local context", "Develop critical thinking skills"],
                    "video_script": f"Welcome to our lesson on {topic}. In Nigeria, this concept is important because...",
                    "quiz_questions": [
                        {"question": f"What is {topic}?", "options": ["A", "B", "C", "D"], "answer": "A"},
                        {"question": "How is this used in Nigeria?", "options": ["A", "B", "C", "D"], "answer": "B"},
                        {"question": "Why is this important?", "options": ["A", "B", "C", "D"], "answer": "C"}
                    ],
                    "critical_thinking_prompt": f"How might you apply the concept of {topic} to solve a problem in your local community?",
                    "three_d_model_concept": f"A simple 3D model to demonstrate {topic} principles for educational use"
                }
        except json.JSONDecodeError:
            raise Exception(f"Could not parse JSON from DeepSeek response: {lesson_data}")
        except Exception as e:
            raise Exception(f"Error generating lesson: {str(e)}")
    
    async def generate_3d_model_concept(self, topic: str):
        """Generate CAD concept for manufacturing lessons"""
        prompt = f"Design a simple 3D model for {topic} suitable for educational 3D printing. Provide STL parameters and basic dimensions."
        
        response = self.call_deepseek(prompt)
        return response

    async def save_draft_lesson(self, lesson_data: Dict):
        """Save lesson as draft to database"""
        # Placeholder implementation
        # In a real system, this would save to PostgreSQL
        print(f"Saving draft lesson: {lesson_data.get('title', 'Untitled')}")
        return True

# Initialize the agent
lesson_generator_agent = LessonGeneratorAgent()

@router.post("/", response_model=LessonPlan)
async def generate_lesson(request: LessonGenerationRequest):
    """
    Generate a complete lesson plan based on curriculum standards
    """
    try:
        lesson = await lesson_generator_agent.generate_lesson(
            request.standard,
            request.grade,
            request.subject,
            request.topic
        )
        
        return LessonPlan(**lesson)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/3d-model")
async def generate_3d_model_concept(topic: str):
    """
    Generate a 3D model concept for educational manufacturing
    """
    try:
        model_concept = await lesson_generator_agent.generate_3d_model_concept(topic)
        return {"concept": model_concept}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/bulk-generate")
async def bulk_generate_lessons(standards: List[Dict]):
    """
    Generate multiple lessons at once for curriculum mapping
    """
    try:
        results = []
        for standard in standards:
            lesson = await lesson_generator_agent.generate_lesson(
                standard["standard"],
                standard["grade"],
                standard["subject"],
                standard["topic"]
            )
            results.append(lesson)
        
        return {"generated_lessons": results, "count": len(results)}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
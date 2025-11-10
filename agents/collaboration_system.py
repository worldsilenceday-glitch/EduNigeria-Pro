"""
CrewAI Multi-Agent Collaboration System for EduNigeria Pro
Enables agents to work together in crews for complex educational tasks
"""

import asyncio
from typing import Dict, List, Any
from pydantic import BaseModel
from crewai import Agent, Task, Crew
from langchain_openai import ChatOpenAI
from langchain.tools import tool
import os
from dotenv import load_dotenv

load_dotenv()

# Define a base model for crew tasks
class CrewTaskRequest(BaseModel):
    description: str
    context: Dict[str, Any]

# Define tools that agents can use to collaborate
@tool("tutor_agent_tool")
def tutor_agent_tool(query: str, context: Dict[str, Any]) -> str:
    """Tool to call the tutor agent for personalized explanations"""
    # This would make an API call to the tutor agent in a real implementation
    return f"Tutor agent response for query: {query} with context {context}"

@tool("lesson_generator_tool") 
def lesson_generator_tool(topic: str, grade_level: int, subject: str) -> str:
    """Tool to generate lesson plans"""
    # This would make an API call to the lesson generator in a real implementation
    return f"Generated lesson plan for {subject} grade {grade_level} on {topic}"

@tool("ct_assessor_tool")
def ct_assessor_tool(response: str, prompt: str) -> str:
    """Tool to assess critical thinking"""
    # This would make an API call to the CT assessor in a real implementation
    return f"CT assessment for response: {response} to prompt: {prompt}"

@tool("moderation_tool")
def moderation_tool(content: str, content_type: str) -> str:
    """Tool to moderate content"""
    # This would make an API call to the moderation agent in a real implementation
    return f"Moderation result for {content_type}: {content}"

@tool("analytics_tool")
def analytics_tool(school_id: str, grade_level: int) -> str:
    """Tool to get analytics insights"""
    # This would make an API call to the analytics agent in a real implementation
    return f"Analytics for school {school_id}, grade {grade_level}"

class MultiAgentCollaborationSystem:
    def __init__(self):
        # Initialize the language model
        self.llm = ChatOpenAI(model="gpt-4-turbo-preview", api_key=os.getenv("OPENAI_API_KEY"))
        
        # Initialize tools
        self.tools = [
            tutor_agent_tool,
            lesson_generator_tool, 
            ct_assessor_tool,
            moderation_tool,
            analytics_tool
        ]
    
    def create_lesson_crew(self):
        """
        Create a crew for lesson development and review
        Members: Lesson Generator, Tutor, CT Assessor
        """
        # Define agents
        lesson_generator = Agent(
            role="Lesson Plan Creator",
            goal="Create comprehensive lesson plans based on curriculum standards",
            backstory="You are an expert Nigerian educator with deep knowledge of the national curriculum standards.",
            verbose=True,
            allow_delegation=False,
            tools=[lesson_generator_tool],
            llm=self.llm
        )
        
        tutor_agent = Agent(
            role="Tutor Reviewer", 
            goal="Review lesson plans for student engagement and cultural relevance",
            backstory="You are an experienced tutor who knows how to make content engaging for Nigerian students using local examples.",
            verbose=True,
            allow_delegation=False,
            tools=[tutor_agent_tool],
            llm=self.llm
        )
        
        ct_assessor = Agent(
            role="Critical Thinking Evaluator",
            goal="Evaluate lesson plans for critical thinking components",
            backstory="You specialize in developing critical thinking skills in students through well-designed activities.",
            verbose=True,
            allow_delegation=False,
            tools=[ct_assessor_tool],
            llm=self.llm
        )
        
        # Define tasks
        create_lesson_task = Task(
            description="Create a lesson plan for Grade 5 Mathematics on fractions",
            agent=lesson_generator,
            expected_output="A comprehensive lesson plan with objectives, activities, and assessments"
        )
        
        review_lesson_task = Task(
            description="Review the lesson plan for student engagement and cultural relevance",
            agent=tutor_agent,
            expected_output="Feedback on how to make the lesson more engaging with Nigerian examples",
            context=[create_lesson_task]
        )
        
        evaluate_ct_task = Task(
            description="Evaluate the lesson plan for critical thinking components",
            agent=ct_assessor,
            expected_output="Suggestions to incorporate critical thinking activities",
            context=[create_lesson_task, review_lesson_task]
        )
        
        # Create crew
        lesson_crew = Crew(
            agents=[lesson_generator, tutor_agent, ct_assessor],
            tasks=[create_lesson_task, review_lesson_task, evaluate_ct_task],
            verbose=2
        )
        
        return lesson_crew
    
    def create_intervention_crew(self):
        """
        Create a crew for identifying and helping at-risk students
        Members: Analytics, Tutor, Moderator
        """
        # Define agents
        analytics_agent = Agent(
            role="Student Performance Analyst",
            goal="Identify at-risk students based on performance data",
            backstory="You specialize in analyzing student data to predict academic performance and identify intervention needs.",
            verbose=True,
            allow_delegation=False,
            tools=[analytics_tool],
            llm=self.llm
        )
        
        tutor_agent = Agent(
            role="Intervention Specialist",
            goal="Design personalized tutoring interventions for at-risk students",
            backstory="You are an expert tutor who creates effective interventions for struggling students.",
            verbose=True,
            allow_delegation=False,
            tools=[tutor_agent_tool],
            llm=self.llm
        )
        
        mod_agent = Agent(
            role="Content Safety Officer",
            goal="Ensure intervention materials are appropriate and safe",
            backstory="You ensure all educational content is safe and appropriate for students.",
            verbose=True,
            allow_delegation=False,
            tools=[moderation_tool],
            llm=self.llm
        )
        
        # Define tasks
        identify_risk_task = Task(
            description="Analyze student performance data to identify at-risk students",
            agent=analytics_agent,
            expected_output="List of at-risk students with risk scores and reasons"
        )
        
        design_intervention_task = Task(
            description="Design personalized interventions for identified at-risk students",
            agent=tutor_agent, 
            expected_output="Personalized intervention plans for each at-risk student",
            context=[identify_risk_task]
        )
        
        safety_check_task = Task(
            description="Review intervention materials for appropriateness",
            agent=mod_agent,
            expected_output="Safety and appropriateness assessment of intervention materials",
            context=[design_intervention_task]
        )
        
        # Create crew
        intervention_crew = Crew(
            agents=[analytics_agent, tutor_agent, mod_agent],
            tasks=[identify_risk_task, design_intervention_task, safety_check_task],
            verbose=2
        )
        
        return intervention_crew
    
    async def execute_lesson_crew(self, topic: str, grade_level: int, subject: str):
        """
        Execute the lesson crew to create a lesson plan
        """
        crew = self.create_lesson_crew()
        
        # In a real implementation, we would customize the crew based on inputs
        result = crew.kickoff()
        return result
    
    async def execute_intervention_crew(self, school_id: str, grade_level: int):
        """
        Execute the intervention crew to help at-risk students
        """
        crew = self.create_intervention_crew()
        
        # In a real implementation, we would customize the crew based on inputs
        result = crew.kickoff()
        return result

# Initialize the collaboration system
collaboration_system = MultiAgentCollaborationSystem()

# API endpoints for crew operations
from fastapi import APIRouter

router = APIRouter()

@router.post("/lesson-crew")
async def run_lesson_crew(topic: str, grade_level: int, subject: str):
    """
    Run the lesson development crew
    """
    try:
        result = await collaboration_system.execute_lesson_crew(topic, grade_level, subject)
        return {"result": result, "crew": "lesson-development"}
    except Exception as e:
        return {"error": str(e), "crew": "lesson-development"}

@router.post("/intervention-crew")
async def run_intervention_crew(school_id: str, grade_level: int):
    """
    Run the student intervention crew
    """
    try:
        result = await collaboration_system.execute_intervention_crew(school_id, grade_level)
        return {"result": result, "crew": "student-intervention"}
    except Exception as e:
        return {"error": str(e), "crew": "student-intervention"}

@router.post("/custom-crew")
async def run_custom_crew(crew_type: str, params: Dict):
    """
    Run a custom crew based on type and parameters
    """
    try:
        if crew_type == "lesson":
            result = await collaboration_system.execute_lesson_crew(
                params.get("topic", "General"),
                params.get("grade_level", 5),
                params.get("subject", "Mathematics")
            )
        elif crew_type == "intervention":
            result = await collaboration_system.execute_intervention_crew(
                params.get("school_id", "default_school"),
                params.get("grade_level", 5)
            )
        else:
            return {"error": f"Unknown crew type: {crew_type}"}
        
        return {"result": result, "crew_type": crew_type}
    except Exception as e:
        return {"error": str(e), "crew_type": crew_type}
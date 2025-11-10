"""
Test suite for EduNigeria Pro agents
"""

import pytest
import asyncio
from fastapi.testclient import TestClient
from api.main import app
from agents.tutor_agent import TutorAgent
from agents.lesson_generator import LessonGeneratorAgent
from agents.ct_assessor import CTAssessmentAgent
from agents.moderation_agent import ModerationAgent
from agents.analytics_agent import PredictiveAnalyticsAgent

client = TestClient(app)

def test_api_health():
    """Test the main API health endpoint"""
    response = client.get("/health")
    assert response.status_code == 200
    assert "status" in response.json()
    assert response.json()["status"] == "healthy"

def test_tutor_agent_initialization():
    """Test that the tutor agent initializes correctly"""
    agent = TutorAgent()
    assert agent is not None
    assert hasattr(agent, 'analyze_struggle')
    assert hasattr(agent, 'generate_tutor_response')

def test_lesson_generator_agent_initialization():
    """Test that the lesson generator agent initializes correctly"""
    agent = LessonGeneratorAgent()
    assert agent is not None
    assert hasattr(agent, 'generate_lesson')

def test_ct_assessor_agent_initialization():
    """Test that the CT assessor agent initializes correctly"""
    agent = CTAssessmentAgent()
    assert agent is not None
    assert hasattr(agent, 'assess_response')

def test_moderation_agent_initialization():
    """Test that the moderation agent initializes correctly"""
    agent = ModerationAgent()
    assert agent is not None
    assert hasattr(agent, 'moderate_content')

def test_analytics_agent_initialization():
    """Test that the analytics agent initializes correctly"""
    agent = PredictiveAnalyticsAgent()
    assert agent is not None
    assert hasattr(agent, 'analyze_cohort')

def test_tutor_agent_analyze_struggle():
    """Test the tutor agent's struggle analysis capability"""
    # This test would require mocking the OpenAI API in a real implementation
    # For now, we'll just test the method exists
    agent = TutorAgent()
    assert hasattr(agent, 'analyze_struggle')

def test_lesson_generator_basic():
    """Test the lesson generator with basic input"""
    # This test would require mocking the DeepSeek API in a real implementation
    agent = LessonGeneratorAgent()
    assert hasattr(agent, 'generate_lesson')

def test_ct_assessor_basic():
    """Test the critical thinking assessor with basic input"""
    # This test would require mocking the OpenAI API in a real implementation
    agent = CTAssessmentAgent()
    assert hasattr(agent, 'assess_response')

def test_moderation_agent_basic():
    """Test the moderation agent with basic input"""
    # This test would require mocking APIs in a real implementation
    agent = ModerationAgent()
    assert hasattr(agent, 'moderate_content')

def test_analytics_agent_basic():
    """Test the analytics agent with basic input"""
    # This test would require mocking the DeepSeek API in a real implementation
    agent = PredictiveAnalyticsAgent()
    assert hasattr(agent, 'analyze_cohort')
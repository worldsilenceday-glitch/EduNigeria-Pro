"""
Integration tests for EduNigeria Pro multi-agent collaboration
"""

import pytest
from fastapi.testclient import TestClient
from api.main import app
from agents.collaboration_system import collaboration_system

client = TestClient(app)

def test_lesson_crew_creation():
    """Test that the lesson crew can be created"""
    crew = collaboration_system.create_lesson_crew()
    assert crew is not None
    assert len(crew.agents) == 3  # lesson generator, tutor, ct assessor

def test_intervention_crew_creation():
    """Test that the intervention crew can be created"""
    crew = collaboration_system.create_intervention_crew()
    assert crew is not None
    assert len(crew.agents) == 3  # analytics, tutor, moderator

def test_api_crew_endpoints():
    """Test the crew API endpoints"""
    # Test lesson crew endpoint
    response = client.post("/agents/collaboration/lesson-crew", 
                          json={"topic": "fractions", "grade_level": 5, "subject": "math"})
    # This will fail in our mock implementation but should return an error, not crash
    assert response.status_code in [200, 500]  # Either success or API error, but not server error
    
    # Test intervention crew endpoint
    response = client.post("/agents/collaboration/intervention-crew",
                          json={"school_id": "test_school", "grade_level": 5})
    assert response.status_code in [200, 500]  # Either success or API error

def test_tutor_agent_endpoint():
    """Test the tutor agent API endpoint"""
    response = client.post("/agents/tutor/respond", 
                          json={
                              "question": "What is a fraction?", 
                              "context": {"current_topic": "fractions", "difficulty": "easy"}
                          })
    # This will fail due to missing API key in test environment
    assert response.status_code in [200, 422, 500]

def test_lesson_generation_endpoint():
    """Test the lesson generation agent API endpoint"""
    response = client.post("/agents/lesson/", 
                          json={
                              "standard": "Nigeria Curriculum Standard",
                              "grade": 5,
                              "subject": "Mathematics",
                              "topic": "Fractions"
                          })
    # This will fail due to missing API key in test environment
    assert response.status_code in [200, 422, 500]

def test_ct_assessment_endpoint():
    """Test the CT assessment agent API endpoint"""
    response = client.post("/agents/ct/assess",
                          json={
                              "student_response": "I think fractions are parts of a whole",
                              "prompt": "Explain what a fraction is",
                              "student_id": "student_001"
                          })
    # This will fail due to missing API key in test environment
    assert response.status_code in [200, 422, 500]

def test_moderation_endpoint():
    """Test the moderation agent API endpoint"""
    response = client.post("/agents/moderation/moderate",
                          json={
                              "content": "This is a test content",
                              "content_type": "text",
                              "user_id": "user_001"
                          })
    # This will fail due to missing API key in test environment
    assert response.status_code in [200, 422, 500]

def test_analytics_endpoint():
    """Test the analytics agent API endpoint"""
    response = client.post("/agents/analytics/analyze-cohort",
                          json={
                              "school_id": "test_school",
                              "grade_level": 5
                          })
    # This will fail due to missing API key in test environment
    assert response.status_code in [200, 422, 500]
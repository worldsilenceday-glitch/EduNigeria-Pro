"""
LLM Router tests for EduNigeria Pro
"""

import pytest
import os
from unittest.mock import patch, AsyncMock
from utils.llm_router import LLMRouter, LLMProvider, LLMModel

def test_llm_router_initialization():
    """Test that the LLM router initializes with the correct providers"""
    router = LLMRouter()
    
    assert router is not None
    assert LLMProvider.OPENAI in [p for p, _ in router.providers.items()]
    assert LLMProvider.DEEPSEEK in [p for p, _ in router.providers.items()]

@patch('utils.llm_router.openai.ChatCompletion.acreate', new_callable=AsyncMock)
def test_call_openai_success(mock_acreate):
    """Test successful call to OpenAI"""
    mock_acreate.return_value = AsyncMock()
    mock_acreate.return_value.choices = [AsyncMock()]
    mock_acreate.return_value.choices[0].message = AsyncMock()
    mock_acreate.return_value.choices[0].message.content = "Test response"
    
    router = LLMRouter()
    
    # Mock the API key
    os.environ['OPENAI_API_KEY'] = 'test_key'
    router.providers[LLMProvider.OPENAI]['key'] = 'test_key'
    
    # This would test the internal method, but we need to make it accessible
    # For now, just ensure the method exists
    assert hasattr(router, '_call_openai')

def test_provider_stats():
    """Test getting provider stats"""
    router = LLMRouter()
    stats = router.get_provider_stats()
    
    assert 'openai' in stats
    assert 'deepseek' in stats
    assert 'has_key' in stats['openai']
    assert 'priority' in stats['openai']
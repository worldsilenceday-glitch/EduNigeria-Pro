"""
LLM Router for EduNigeria Pro
Manages API calls to different LLM providers with fallback and rate limiting
"""

import os
import asyncio
import time
from typing import Dict, Any, Optional
from enum import Enum
import openai
import requests
from dotenv import load_dotenv

load_dotenv()

class LLMProvider(Enum):
    OPENAI = "openai"
    DEEPSEEK = "deepseek"

class LLMModel(Enum):
    GPT4 = "gpt-4"
    GPT4_TURBO = "gpt-4-turbo-preview"
    DEEPSEEK_CODER = "deepseek-coder"

class LLMRouter:
    def __init__(self):
        # Initialize API keys
        self.providers = {
            LLMProvider.OPENAI: {
                'key': os.getenv('OPENAI_API_KEY'),
                'priority': 1,
                'rate_limit': 1000,  # requests per minute
                'last_call_time': 0
            },
            LLMProvider.DEEPSEEK: {
                'key': os.getenv('DEEPSEEK_API_KEY'),
                'priority': 2,
                'rate_limit': 2000,  # requests per minute
                'last_call_time': 0
            }
        }
        
        # Initialize OpenAI
        if self.providers[LLMProvider.OPENAI]['key']:
            openai.api_key = self.providers[LLMProvider.OPENAI]['key']

    async def call_with_fallback(self, prompt: str, model_type: LLMModel, max_retries: int = 3):
        """
        Make API call with automatic fallback to alternative providers
        """
        # Sort providers by priority
        sorted_providers = sorted(
            self.providers.items(), 
            key=lambda x: x[1]['priority']
        )
        
        last_exception = None
        
        for provider_enum, provider_info in sorted_providers:
            if not provider_info['key']:
                continue
                
            for attempt in range(max_retries):
                try:
                    # Check rate limit
                    current_time = time.time()
                    min_interval = 60.0 / provider_info['rate_limit']
                    time_since_last_call = current_time - provider_info['last_call_time']
                    
                    if time_since_last_call < min_interval:
                        await asyncio.sleep(min_interval - time_since_last_call)
                    
                    result = await self._call_provider(provider_enum, prompt, model_type)
                    provider_info['last_call_time'] = time.time()
                    
                    return result
                except Exception as e:
                    last_exception = e
                    print(f"Attempt {attempt + 1} failed for {provider_enum.value}: {str(e)}")
                    if attempt < max_retries - 1:
                        await asyncio.sleep(2 ** attempt)  # Exponential backoff
                    continue
        
        raise Exception(f"All providers failed after {max_retries} attempts. Last error: {str(last_exception)}")

    async def _call_provider(self, provider: LLMProvider, prompt: str, model_type: LLMModel):
        """
        Make a call to a specific provider
        """
        if provider == LLMProvider.OPENAI:
            return await self._call_openai(prompt, model_type)
        elif provider == LLMProvider.DEEPSEEK:
            return await self._call_deepseek(prompt, model_type)
        else:
            raise Exception(f"Unsupported provider: {provider}")

    async def _call_openai(self, prompt: str, model_type: LLMModel):
        """
        Call OpenAI API
        """
        try:
            if model_type in [LLMModel.GPT4, LLMModel.GPT4_TURBO]:
                model_name = model_type.value
                response = await openai.ChatCompletion.acreate(
                    model=model_name,
                    messages=[{"role": "user", "content": prompt}],
                    temperature=0.7
                )
                return response.choices[0].message.content
            else:
                raise Exception(f"Unsupported OpenAI model: {model_type}")
        except Exception as e:
            raise Exception(f"OpenAI API error: {str(e)}")

    async def _call_deepseek(self, prompt: str, model_type: LLMModel):
        """
        Call DeepSeek API
        """
        try:
            headers = {
                "Authorization": f"Bearer {self.providers[LLMProvider.DEEPSEEK]['key']}",
                "Content-Type": "application/json"
            }
            
            payload = {
                "model": model_type.value if model_type == LLMModel.DEEPSEEK_CODER else "deepseek-coder",
                "messages": [{"role": "user", "content": prompt}],
                "temperature": 0.7
            }
            
            response = requests.post(
                "https://api.deepseek.com/v1/chat/completions",
                headers=headers,
                json=payload
            )
            
            if response.status_code != 200:
                raise Exception(f"DeepSeek API error: {response.status_code} - {response.text}")
            
            return response.json()['choices'][0]['message']['content']
        except Exception as e:
            raise Exception(f"DeepSeek API error: {str(e)}")

    def check_budget(self, student_id: str, cost_per_call: float = 0.001):
        """
        Check if calling LLMs is within budget for this student
        """
        # Placeholder implementation
        # In a real system, this would check against a database of student usage
        return True

    async def get_provider_stats(self):
        """
        Get usage statistics for all providers
        """
        stats = {}
        for provider_enum, provider_info in self.providers.items():
            stats[provider_enum.value] = {
                'has_key': provider_info['key'] is not None,
                'priority': provider_info['priority'],
                'rate_limit': provider_info['rate_limit'],
                'last_call_time': provider_info['last_call_time']
            }
        return stats

# Global instance
llm_router = LLMRouter()

# Cost monitoring
class CostMonitor:
    def __init__(self):
        self.budget_per_student = 0.01  # USD per month
    
    def check_budget(self, student_id: str):
        """
        Check if student is within budget
        """
        # Placeholder implementation
        # In a real system, this would query a database for actual costs
        return True
    
    def get_llm_usage(self, student_id: str):
        """
        Get LLM usage for a specific student
        """
        # Placeholder implementation
        return 0.005  # Return a sample usage amount
    
    def downgrade_agent_tier(self, student_id: str):
        """
        Downgrade to cheaper model for budget-conscious students
        """
        print(f"Downgrading agent tier for student {student_id}")
        # Placeholder implementation
        return True

cost_monitor = CostMonitor()
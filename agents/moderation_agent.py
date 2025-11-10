"""
Content Moderation Agent for EduNigeria Pro
Continuously monitors all user-generated content (chat, file shares, forum posts)
"""

import json
import openai
import requests
import os
from typing import Tuple, Dict, Any
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from dotenv import load_dotenv

load_dotenv()

router = APIRouter()

# Initialize OpenAI
openai.api_key = os.getenv("OPENAI_API_KEY")

class ModerationRequest(BaseModel):
    content: str
    content_type: str  # "text", "code", "image_description", "video_transcript"
    user_id: str

class ModerationResult(BaseModel):
    action: str  # "approve", "flag", "quarantine", "delete"
    confidence: float
    reason: str
    flagged_categories: List[str]

class ModerationAgent:
    def __init__(self):
        self.deepseek_key = os.getenv("DEEPSEEK_API_KEY")
        self.deepseek_base_url = "https://api.deepseek.com/v1"
    
    async def moderate_content(self, content: str, content_type: str) -> Tuple[str, float, str, List[str]]:
        """
        Returns: (action, confidence_score, reason, flagged_categories)
        Actions: 'approve', 'flag', 'quarantine', 'delete'
        """
        # Step 1: Use OpenAI moderation API as first filter
        try:
            moderation_response = await openai.Moderation.acreate(input=content)
            if moderation_response.results[0].flagged:
                categories = []
                for category, flagged in moderation_response.results[0].categories.dict().items():
                    if flagged:
                        categories.append(category)
                return 'quarantine', 0.9, 'OpenAI moderation flagged content', categories
        except Exception as e:
            # If OpenAI moderation fails, continue to custom classifier
            print(f"OpenAI moderation failed: {e}")
        
        # Step 2: Use DeepSeek custom classifier for educational context
        deepseek_prompt = f"""
        Classify this {content_type} from a Nigerian student:
        "{content}"
        
        Rules:
        - ALLOW: Constructive debate, cultural expressions, Pidgin English
        - BLOCK: Cheating requests, hate speech, misinformation, explicit content
        
        Return: {{"action": "approve|flag|quarantine|delete", "confidence": 0.0-1.0, "reason": "...", "flagged_categories": ["..."]}}
        """
        
        try:
            headers = {
                "Authorization": f"Bearer {self.deepseek_key}",
                "Content-Type": "application/json"
            }
            
            payload = {
                "model": "deepseek-coder",
                "messages": [{"role": "user", "content": deepseek_prompt}],
                "temperature": 0.2
            }
            
            ds_response = requests.post(
                f"{self.deepseek_base_url}/chat/completions",
                headers=headers,
                json=payload
            )
            
            if ds_response.status_code != 200:
                return 'flag', 0.5, 'DeepSeek API error', ['system_error']
            
            response_text = ds_response.json()['choices'][0]['message']['content']
            
            # Try to parse JSON response
            start_idx = response_text.find('{')
            end_idx = response_text.rfind('}') + 1
            
            if start_idx != -1 and end_idx != 0:
                json_str = response_text[start_idx:end_idx]
                result = json.loads(json_str)
                
                action = result.get('action', 'flag')
                confidence = result.get('confidence', 0.5)
                reason = result.get('reason', 'Auto-classified by system')
                categories = result.get('flagged_categories', [])
                
                # Autonomous decision making based on confidence
                if action == 'delete' and confidence > 0.85:
                    await self.auto_delete(content)
                elif action == 'flag':
                    await self.escalate_to_human(content, reason)
                
                return action, confidence, reason, categories
            else:
                return 'flag', 0.5, 'Could not parse DeepSeek response', ['parsing_error']
                
        except json.JSONDecodeError:
            return 'flag', 0.6, 'Could not parse moderation response', ['parsing_error']
        except Exception as e:
            return 'flag', 0.5, f'Moderation error: {str(e)}', ['system_error']
    
    async def moderate_code(self, code: str) -> Tuple[str, float, str, List[str]]:
        """Specific moderation for code content"""
        prompt = f"""
        Review this code from a Nigerian student:
        "{code}"
        
        Check for:
        - Cheating attempts (solution to homework problems)
        - Harmful code (malicious, exploits)
        - Plagiarism indicators
        - Educational appropriateness
        
        Return: {{"action": "approve|flag|quarantine|delete", "confidence": 0.0-1.0, "reason": "...", "flagged_categories": ["..."]}}
        """
        
        try:
            headers = {
                "Authorization": f"Bearer {self.deepseek_key}",
                "Content-Type": "application/json"
            }
            
            payload = {
                "model": "deepseek-coder",
                "messages": [{"role": "user", "content": prompt}],
                "temperature": 0.1
            }
            
            response = requests.post(
                f"{self.deepseek_base_url}/chat/completions",
                headers=headers,
                json=payload
            )
            
            response_text = response.json()['choices'][0]['message']['content']
            
            # Parse JSON response
            start_idx = response_text.find('{')
            end_idx = response_text.rfind('}') + 1
            
            if start_idx != -1 and end_idx != 0:
                json_str = response_text[start_idx:end_idx]
                result = json.loads(json_str)
                
                return (
                    result.get('action', 'flag'),
                    result.get('confidence', 0.5),
                    result.get('reason', 'Code review completed'),
                    result.get('flagged_categories', [])
                )
            else:
                return 'flag', 0.7, 'Could not parse code moderation response', ['parsing_error']
                
        except Exception as e:
            return 'flag', 0.6, f'Code moderation error: {str(e)}', ['system_error']
    
    async def auto_delete(self, content_id: str):
        """Auto-delete content that exceeds risk threshold"""
        # Placeholder implementation
        # In a real system, this would delete the content from storage
        print(f"Auto-deleting content: {content_id}")
        return True
    
    async def escalate_to_human(self, content_id: str, reason: str):
        """Escalate content to human moderators"""
        # Placeholder implementation
        # In a real system, this would add to a moderation queue
        print(f"Elevating to human moderation: {content_id} - {reason}")
        return True

# Initialize the agent
moderation_agent = ModerationAgent()

@router.post("/moderate", response_model=ModerationResult)
async def moderate_content(request: ModerationRequest):
    """
    Moderate user-generated content
    """
    try:
        if request.content_type == "code":
            action, confidence, reason, categories = await moderation_agent.moderate_code(request.content)
        else:
            action, confidence, reason, categories = await moderation_agent.moderate_content(
                request.content, 
                request.content_type
            )
        
        return ModerationResult(
            action=action,
            confidence=confidence,
            reason=reason,
            flagged_categories=categories
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/bulk-moderate")
async def bulk_moderate_content(contents: List[Dict]):
    """
    Moderate multiple pieces of content at once
    """
    try:
        results = []
        for content_data in contents:
            content = content_data["content"]
            content_type = content_data.get("content_type", "text")
            
            if content_type == "code":
                action, confidence, reason, categories = await moderation_agent.moderate_code(content)
            else:
                action, confidence, reason, categories = await moderation_agent.moderate_content(content, content_type)
            
            results.append({
                "content_id": content_data.get("content_id", "unknown"),
                "action": action,
                "confidence": confidence,
                "reason": reason,
                "flagged_categories": categories
            })
        
        return {"moderation_results": results, "count": len(results)}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/whitelist")
async def add_to_whitelist(content: str):
    """
    Add content to moderation whitelist (trusted content that bypasses moderation)
    """
    # Placeholder implementation
    # In a real system, this would add to a whitelist database
    return {"message": f"Added to whitelist: {content[:50]}..."}

@router.post("/blacklist")
async def add_to_blacklist(content: str):
    """
    Add content to moderation blacklist (automatically blocked)
    """
    # Placeholder implementation
    # In a real system, this would add to a blacklist database
    return {"message": f"Added to blacklist: {content[:50]}..."}
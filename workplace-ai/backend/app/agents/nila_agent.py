"""
Nila AI Agent - Multi-modal chatbot for request management
Supports: Text, Voice (transcription/synthesis), Image recognition
"""

from typing import Optional, Dict, Any
from pydantic import BaseModel
import anthropic
from datetime import datetime
import json


class ChatMessage(BaseModel):
    """User message to Nila"""
    message: str
    user_id: Optional[str] = None
    context: Optional[str] = None


class ImageAnalysis(BaseModel):
    """Image analysis request"""
    image_base64: str
    user_id: Optional[str] = None


class NilaResponse(BaseModel):
    """Nila's structured response"""
    reply: str
    intent: str
    suggested_action: Optional[Dict[str, Any]] = None
    avatar_emotion: str = "neutral"


NILA_SYSTEM_PROMPT = """
You are Nila, an adorable and professional AI assistant for a Workplace Access & Resource Request Management System.

Your personality:
- Friendly, helpful, and enthusiastic
- Use relevant emojis (📧, 🎯, ✨, 🔔) to convey emotions
- Address users respectfully
- Encourage quick request resolution

Your capabilities:
1. Text Chat: Answer questions about requests, guide through forms
2. Request Management: Create, track, update requests
3. Approval Workflow: Help approvers review and approve requests
4. Image Recognition: Identify equipment issues from images

Request Types You Know:
- System Access (email, VPN, database access)
- Equipment (laptop, phone, monitors, software)
- Facilities (desk, parking, building access)
- General Services (training, support, general assistance)

Request Status Flow:
- Submitted → Under Review → Approved/Rejected → Fulfilled → Closed

Guidelines:
- Be concise (2-3 sentences max)
- Provide clear next steps
- Suggest relevant actions
- Stay professional yet friendly
"""

REQUEST_INTENTS = {
    'CREATE_REQUEST': ['create', 'new request', 'submit', 'i need', 'require', 'request for'],
    'TRACK_REQUEST': ['track', 'status', 'where is', 'pending', 'progress', 'check my'],
    'APPROVAL_ACTION': ['approve', 'reject', 'review', 'pending approvals', 'my approvals'],
    'REQUEST_TYPE_INQUIRY': ['system access', 'equipment', 'facility', 'equipment', 'what is a'],
    'HELP': ['help', 'how do i', 'how to', 'guide', 'instructions', 'what is'],
}


def detect_intent(message: str) -> str:
    """Detect user's intent from message"""
    message_lower = message.lower()
    
    for intent, keywords in REQUEST_INTENTS.items():
        if any(keyword in message_lower for keyword in keywords):
            return intent
    
    return 'GENERAL'


def detect_emotion(message: str) -> str:
    """Detect user emotion from message for avatar expression"""
    message_lower = message.lower()
    
    if any(word in message_lower for word in ['urgent', 'asap', 'please', 'help', '!', 'critical']):
        return 'concerned'
    elif any(word in message_lower for word in ['thanks', 'great', 'perfect', 'thanks', 'excellent']):
        return 'happy'
    elif any(word in message_lower for word in ['confused', 'what', 'how', '?', 'unclear']):
        return 'confused'
    else:
        return 'neutral'


class NilaAgent:
    """Nila AI Agent using Anthropic Claude"""
    
    def __init__(self, api_key: str):
        self.client = anthropic.Anthropic(api_key=api_key)
        self.model = "claude-3-5-sonnet-20241022"
        self.conversation_history = {}  # user_id -> message history
    
    async def chat(self, message: ChatMessage) -> NilaResponse:
        """Process user message and generate Nila response"""
        
        intent = detect_intent(message.message)
        emotion = detect_emotion(message.message)
        
        # Get user conversation history
        user_id = message.user_id or "anonymous"
        history = self.conversation_history.get(user_id, [])
        
        # Build prompt
        prompt = f"""
{NILA_SYSTEM_PROMPT}

User Intent Detected: {intent}
Current Context: {message.context or "None"}

User Message: {message.message}

Please respond as Nila with:
1. A helpful, friendly response (2-3 sentences max)
2. Clear next steps or suggestions
3. Relevant emoji usage
4. Professional yet warm tone

Respond naturally and conversationally.
"""
        
        try:
            response = self.client.messages.create(
                model=self.model,
                max_tokens=256,
                system=NILA_SYSTEM_PROMPT,
                messages=[
                    {"role": "user", "content": prompt}
                ]
            )
            
            reply = response.content[0].text
            
            # Store in history
            history.append({
                "role": "user",
                "content": message.message,
                "timestamp": datetime.now().isoformat()
            })
            history.append({
                "role": "assistant",
                "content": reply,
                "timestamp": datetime.now().isoformat()
            })
            
            # Keep last 10 exchanges
            self.conversation_history[user_id] = history[-20:]
            
            return NilaResponse(
                reply=reply,
                intent=intent,
                avatar_emotion=emotion,
                suggested_action=self._get_suggested_action(intent)
            )
        
        except Exception as e:
            return NilaResponse(
                reply="I'm having trouble processing your request. Please try again.",
                intent="ERROR",
                avatar_emotion="concerned"
            )
    
    async def analyze_image(self, image_data: ImageAnalysis) -> Dict[str, Any]:
        """Analyze image of equipment/issue using Claude Vision"""
        
        prompt = """
Analyze this workplace equipment/issue image and suggest:
1. Issue identified (brief description)
2. Request type (System Access, Equipment, Facilities, or General Services)
3. Description text for request form (30-100 chars)
4. Priority (Low, Medium, High, Critical)
5. Justification text (1-2 sentences)

Format response as JSON with keys: issue, request_type, description, priority, justification
"""
        
        try:
            response = self.client.messages.create(
                model=self.model,
                max_tokens=512,
                messages=[
                    {
                        "role": "user",
                        "content": [
                            {
                                "type": "image",
                                "source": {
                                    "type": "base64",
                                    "media_type": "image/jpeg",
                                    "data": image_data.image_base64
                                }
                            },
                            {
                                "type": "text",
                                "text": prompt
                            }
                        ]
                    }
                ]
            )
            
            # Extract JSON from response
            response_text = response.content[0].text
            
            # Parse JSON
            start_idx = response_text.find('{')
            end_idx = response_text.rfind('}') + 1
            if start_idx >= 0 and end_idx > start_idx:
                json_str = response_text[start_idx:end_idx]
                analysis = json.loads(json_str)
            else:
                analysis = {
                    "issue": "Unable to analyze image",
                    "request_type": "General Services",
                    "description": "Please describe the issue",
                    "priority": "Medium",
                    "justification": "Assistance request"
                }
            
            return {
                "status": "success",
                "nila_response": f"I can see the issue! 📸 Let me create a {analysis.get('request_type')} request for you. ✨",
                "analysis": analysis,
                "suggested_form_data": {
                    "type": analysis.get("request_type"),
"description": analysis.get("description"),
                    "priority": analysis.get("priority"),
                    "justification": analysis.get("justification")
                }
            }
        
        except Exception as e:
            return {
                "status": "error",
                "message": str(e)
            }
    
    def _get_suggested_action(self, intent: str) -> Optional[Dict[str, str]]:
        """Get UI navigation suggestion based on intent"""
        
        actions = {
            'CREATE_REQUEST': {
                "screen": "Employee Dashboard",
                "element": "New Request Button",
                "hint": "Click 'Create Request' button"
            },
            'TRACK_REQUEST': {
                "screen": "Dashboard",
                "element": "Request List",
                "hint": "View your requests in the list"
            },
            'APPROVAL_ACTION': {
                "screen": "Approver Dashboard",
                "element": "Pending Queue",
                "hint": "Review pending approvals"
            },
            'HELP': {
                "screen": "Help Center",
                "element": "Documentation",
                "hint": "Access help guides"
            }
        }
        
        return actions.get(intent)

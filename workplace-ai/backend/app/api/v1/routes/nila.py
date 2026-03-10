"""
Nila Chatbot Routes — Multi-modal AI Assistant
Endpoints for text chat, voice transcription, and image analysis
"""

from fastapi import APIRouter, HTTPException, Depends
from fastapi.responses import JSONResponse
from typing import Optional
from pydantic import BaseModel
import os

from app.agents.nila_agent import NilaAgent, ChatMessage, ImageAnalysis, NilaResponse
from app.core.config import settings

router = APIRouter(prefix="/nila", tags=["nila-chatbot"])

# Initialize Nila Agent with API key
nila_agent = None


def get_nila_agent() -> NilaAgent:
    """Get or initialize Nila agent"""
    global nila_agent
    
    if nila_agent is None:
        api_key = settings.GROQ_API_KEY or settings.OPENAI_API_KEY
        if not api_key:
            raise HTTPException(
                status_code=500,
                detail="LLM API not configured. Set GROQ_API_KEY or OPENAI_API_KEY in .env"
            )
        nila_agent = NilaAgent(api_key)
    
    return nila_agent


@router.post("/chat", response_model=NilaResponse)
async def nila_chat(message: ChatMessage) -> NilaResponse:
    """
    Chat with Nila - Text-based interaction
    
    Supports:
    - Request creation guidance
    - Status tracking
    - Approval workflow
    - General help
    """
    try:
        agent = get_nila_agent()
        response = await agent.chat(message)
        return response
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/image-analyze")
async def nila_image_analysis(image_data: ImageAnalysis) -> dict:
    """
    Image Recognition - Nila analyzes equipment/issue images
    
    Returns:
    - Issue identification
    - Request type suggestion
    - Pre-filled form data
    """
    try:
        agent = get_nila_agent()
        result = await agent.analyze_image(image_data)
        return result
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/health")
async def nila_health() -> dict:
    """Health check endpoint"""
    try:
        agent = get_nila_agent()
        return {
            "status": "healthy",
            "nila": "ready",
            "llm_configured": True
        }
    except HTTPException:
        return {
            "status": "error",
            "nila": "not_ready",
            "llm_configured": False,
            "message": "LLM API key not configured"
        }


@router.get("/info")
async def nila_info() -> dict:
    """Get Nila information and capabilities"""
    return {
        "name": "Nila",
        "version": "1.0.0",
        "persona": "Anime-style workplace assistant",
        "description": "Multi-modal AI assistant for request management",
        "capabilities": [
            "Text chat",
            "Intent detection",
            "Request guidance",
            "Status tracking",
            "Image analysis (equipment/issues)",
            "Approval workflow assistance",
            "Emotional response matching"
        ],
        "request_types": [
            "System Access",
            "Equipment",
            "Facilities",
            "General Services"
        ],
        "supported_intents": [
            "CREATE_REQUEST",
            "TRACK_REQUEST",
            "APPROVAL_ACTION",
            "REQUEST_TYPE_INQUIRY",
            "HELP",
            "GENERAL"
        ]
    }

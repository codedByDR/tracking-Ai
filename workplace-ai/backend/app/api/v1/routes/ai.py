"""
AI Assistant endpoints.

Routes:
  POST /ai/triage          — triage a request description (returns category + priority)
  POST /ai/voice           — transcribe voice input and extract request intent
  POST /ai/image           — analyze an uploaded image and return pre-fill suggestions
  POST /ai/chat            — conversational AI support bot
"""

from __future__ import annotations

import base64

from fastapi import APIRouter, Depends, File, Form, UploadFile
from pydantic import BaseModel

from app.agents.graph import run_agent_graph
from app.core.security import TokenPayload, validate_token

router = APIRouter(prefix="/ai", tags=["AI Assistant"])


# ── Schemas ───────────────────────────────────────────────────────────────────

class TriageRequest(BaseModel):
    description: str
    language: str = "en"


class TriageResponse(BaseModel):
    category: str
    priority: str
    confidence: float
    suggested_title: str
    notes: str


class VoiceRequest(BaseModel):
    transcript: str
    language: str = "en"


class VoiceResponse(BaseModel):
    intent: str
    extracted_fields: dict
    suggested_category: str
    response_text: str


class ChatMessage(BaseModel):
    message: str
    language: str = "en"
    conversation_history: list[dict] = []


class ChatResponse(BaseModel):
    reply: str
    suggested_actions: list[str] = []


# ── Routes ────────────────────────────────────────────────────────────────────

@router.post("/triage", response_model=TriageResponse)
async def triage_request(
    payload: TriageRequest,
    token: TokenPayload = Depends(validate_token),
) -> TriageResponse:
    """
    Use the AI Triage Agent to classify a request description into a category
    and priority level.
    """
    result = await run_agent_graph(
        agent="triage",
        inputs={"description": payload.description, "language": payload.language},
    )
    return TriageResponse(**result)


@router.post("/voice", response_model=VoiceResponse)
async def process_voice(
    payload: VoiceRequest,
    token: TokenPayload = Depends(validate_token),
) -> VoiceResponse:
    """
    Process a voice transcript using the NLP Agent.
    Returns extracted intent and pre-filled request fields.
    """
    result = await run_agent_graph(
        agent="nlp",
        inputs={"transcript": payload.transcript, "language": payload.language},
    )
    return VoiceResponse(**result)


@router.post("/image", response_model=dict)
async def analyze_image(
    file: UploadFile = File(...),
    language: str = Form("en"),
    token: TokenPayload = Depends(validate_token),
) -> dict:
    """
    Analyze an uploaded image using the Vision Agent.
    Returns pre-fill suggestions for the request form (device type, issue category, etc.).
    """
    image_bytes = await file.read()
    image_b64 = base64.b64encode(image_bytes).decode("utf-8")
    result = await run_agent_graph(
        agent="vision",
        inputs={
            "image_b64": image_b64,
            "mime_type": file.content_type or "image/jpeg",
            "language": language,
        },
    )
    return result


@router.post("/chat", response_model=ChatResponse)
async def chat(
    payload: ChatMessage,
    token: TokenPayload = Depends(validate_token),
) -> ChatResponse:
    """
    Conversational AI support bot.
    Answers FAQs and guides users through complex request types.
    """
    result = await run_agent_graph(
        agent="chat",
        inputs={
            "message": payload.message,
            "language": payload.language,
            "history": payload.conversation_history,
            "user_sub": token.sub,
        },
    )
    return ChatResponse(**result)

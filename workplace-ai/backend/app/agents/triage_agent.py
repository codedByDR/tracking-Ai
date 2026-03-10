"""
Triage Agent — classifies a request description into category and priority.
Uses LangChain with Groq (llama-3.3-70b-versatile) and a structured output parser.
"""

from __future__ import annotations

from langchain_core.output_parsers import JsonOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_groq import ChatGroq
from pydantic import BaseModel, Field

from app.core.config import settings

TRIAGE_SYSTEM_PROMPT = """You are an intelligent workplace request triage assistant.
Your job is to analyze a request description and return a structured JSON response.

Categories available:
- system_access: Software, VPN, database access requests
- hardware_equipment: Devices, peripherals, equipment requests
- facilities_workspace: Room bookings, office supplies, maintenance
- general_services: HR support, travel, catering, onboarding
- visitor_guest_access: Visitor registration, guest Wi-Fi

Priority levels:
- urgent: Blocking work, security issue, or time-critical
- standard: Normal business request
- low: Nice-to-have, non-blocking

Respond ONLY with valid JSON matching this schema:
{{
  "category": "<one of the categories above>",
  "priority": "<urgent|standard|low>",
  "confidence": <float 0.0-1.0>,
  "suggested_title": "<concise 5-10 word title>",
  "notes": "<brief explanation of your classification>"
}}
"""


class TriageOutput(BaseModel):
    category: str = Field(..., description="Request category")
    priority: str = Field(..., description="Request priority")
    confidence: float = Field(..., ge=0.0, le=1.0)
    suggested_title: str
    notes: str


class TriageAgent:
    def __init__(self) -> None:
        self._llm = ChatGroq(
            model=settings.GROQ_MODEL,
            api_key=settings.GROQ_API_KEY,
            temperature=0.1,
        )
        self._parser = JsonOutputParser(pydantic_object=TriageOutput)
        self._prompt = ChatPromptTemplate.from_messages([
            ("system", TRIAGE_SYSTEM_PROMPT),
            ("human", "Request description (language: {language}):\n\n{description}"),
        ])
        self._chain = self._prompt | self._llm | self._parser

    async def run(self, inputs: dict) -> dict:
        result = await self._chain.ainvoke({
            "description": inputs.get("description", ""),
            "language": inputs.get("language", "en"),
        })
        return result

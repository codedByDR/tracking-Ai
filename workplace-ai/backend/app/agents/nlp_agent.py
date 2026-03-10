"""
NLP Agent — processes voice transcripts and chat messages using Groq.
Supports multilingual input (EN, ES, FR, DE, ZH).
"""

from __future__ import annotations

from typing import Literal

from langchain_core.messages import AIMessage, HumanMessage, SystemMessage
from langchain_core.output_parsers import JsonOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_groq import ChatGroq

from app.core.config import settings

VOICE_SYSTEM_PROMPT = """You are a multilingual workplace assistant that processes voice transcripts.
Extract the user's intent and any relevant fields from their spoken request.

Respond ONLY with valid JSON:
{{
  "intent": "<submit_request|check_status|navigate|other>",
  "extracted_fields": {{
    "title": "<optional>",
    "description": "<optional>",
    "category": "<optional>",
    "priority": "<optional>"
  }},
  "suggested_category": "<category or empty string>",
  "response_text": "<friendly confirmation or clarification question in the user's language>"
}}
"""

CHAT_SYSTEM_PROMPT = """You are WorkplaceAI Assistant, a helpful, professional, and friendly
workplace support bot. You help employees submit requests, check status, and navigate the system.
Always respond in the user's language. Be concise and action-oriented.

Respond ONLY with valid JSON:
{{
  "reply": "<your response in the user's language>",
  "suggested_actions": ["<action1>", "<action2>"]
}}
"""


class NLPAgent:
    def __init__(self, mode: Literal["voice", "chat"] = "voice") -> None:
        self._mode = mode
        self._llm = ChatGroq(
            model=settings.GROQ_MODEL,
            api_key=settings.GROQ_API_KEY,
            temperature=0.3,
        )
        self._parser = JsonOutputParser()

        system_prompt = VOICE_SYSTEM_PROMPT if mode == "voice" else CHAT_SYSTEM_PROMPT

        if mode == "voice":
            self._prompt = ChatPromptTemplate.from_messages([
                ("system", system_prompt),
                ("human", "Language: {language}\nTranscript: {transcript}"),
            ])
            self._chain = self._prompt | self._llm | self._parser
        else:
            self._system_prompt = system_prompt

    async def run(self, inputs: dict) -> dict:
        if self._mode == "voice":
            return await self._chain.ainvoke({
                "language": inputs.get("language", "en"),
                "transcript": inputs.get("transcript", ""),
            })
        else:
            return await self._run_chat(inputs)

    async def _run_chat(self, inputs: dict) -> dict:
        messages = [SystemMessage(content=self._system_prompt)]
        for turn in inputs.get("history", []):
            if turn.get("role") == "user":
                messages.append(HumanMessage(content=turn["content"]))
            elif turn.get("role") == "assistant":
                messages.append(AIMessage(content=turn["content"]))
        messages.append(
            HumanMessage(
                content=f"Language: {inputs.get('language', 'en')}\nMessage: {inputs.get('message', '')}"
            )
        )
        response = await self._llm.ainvoke(messages)
        return self._parser.parse(response.content)

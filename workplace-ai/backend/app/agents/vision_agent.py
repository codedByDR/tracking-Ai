"""
Vision Agent — analyzes uploaded images to identify equipment and pre-fill request forms.
Uses Groq llama-3.2-11b-vision-preview.
"""

from __future__ import annotations

from langchain_core.messages import HumanMessage
from langchain_core.output_parsers import JsonOutputParser
from langchain_groq import ChatGroq

from app.core.config import settings

VISION_SYSTEM_PROMPT = """You are a workplace equipment and facilities image analysis assistant.
Analyze the provided image and identify:
1. What the item/issue is
2. The most likely request category
3. Any visible identifiers (serial number, model, brand)
4. The nature of the issue (if it's a fault/damage)

Respond ONLY with valid JSON:
{{
  "identified_item": "<description of what you see>",
  "category": "<system_access|hardware_equipment|facilities_workspace|general_services|visitor_guest_access>",
  "form_prefill": {{
    "title": "<suggested request title>",
    "description": "<suggested description>",
    "device_type": "<if applicable>",
    "brand": "<if visible>",
    "model": "<if visible>",
    "serial_number": "<if visible>",
    "issue_type": "<damage|malfunction|missing|other>"
  }},
  "confidence": <float 0.0-1.0>,
  "notes": "<any additional observations>"
}}
"""


class VisionAgent:
    def __init__(self) -> None:
        self._llm = ChatGroq(
            model=settings.GROQ_VISION_MODEL,
            api_key=settings.GROQ_API_KEY,
            temperature=0.1,
            max_tokens=1024,
        )
        self._parser = JsonOutputParser()

    async def run(self, inputs: dict) -> dict:
        image_b64 = inputs["image_b64"]
        mime_type = inputs.get("mime_type", "image/jpeg")
        language = inputs.get("language", "en")

        message = HumanMessage(
            content=[
                {
                    "type": "text",
                    "text": f"{VISION_SYSTEM_PROMPT}\n\nRespond in language: {language}",
                },
                {
                    "type": "image_url",
                    "image_url": {
                        "url": f"data:{mime_type};base64,{image_b64}",
                    },
                },
            ]
        )

        response = await self._llm.ainvoke([message])
        return self._parser.parse(response.content)

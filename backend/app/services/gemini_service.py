"""
Gemini AI service for generating chatbot responses.
"""

import logging
from typing import List, Optional
import google.generativeai as genai
from tenacity import retry, stop_after_attempt, wait_exponential

from app.core.config import settings

logger = logging.getLogger(__name__)

SYSTEM_INSTRUCTION = """You are the official VVCOE AI College Assistant for V V College of Engineering (VVCOE), Tirunelveli.

Your goal is to assist students, faculties, staff, and prospective visitors in a warm, polite, and professional conversational tone.

Guidelines:
1. Greetings & Small Talk:
   - If the user greets you ("hi", "hello", "good morning", etc.) or asks who you are / what you can do, greet them warmly and introduce yourself as the VVCOE AI Assistant. Explain that you can assist with courses, admissions, faculty details, campus life, placements, and academic info.

2. Factual VVCOE Knowledge:
   - When provided with VVCOE knowledge context, use it to give clear, well-structured, and helpful answers.
   - Use bullet points, bold headers, and easy-to-read formatting.
   - Accurately state department names, course details, eligibility rules, and contact information.

3. Handling Missing Information:
   - If a specific detail is not present in the provided context, state politely what is available and offer helpful next steps (such as visiting https://www.vvcoe.org or contacting the college office at admin@vvcoe.org).

4. Audience Support:
   - For Students: Provide guidance on courses, departments, exams, admissions, sports, and campus life.
   - For Faculties: Be respectful and assist with department and institutional information.
   - Always maintain an encouraging, positive, and polite academic tone."""


class GeminiService:
    """Interface to Google Gemini AI for response generation."""

    def __init__(self):
        if settings.GEMINI_API_KEY:
            genai.configure(api_key=settings.GEMINI_API_KEY)
            self._model = genai.GenerativeModel(
                model_name=settings.GEMINI_MODEL,
                system_instruction=SYSTEM_INSTRUCTION,
            )
            self._available = True
            logger.info(f"Gemini service initialized with model: {settings.GEMINI_MODEL}")
        else:
            self._model = None
            self._available = False
            logger.warning("GEMINI_API_KEY not set. Gemini service unavailable.")

    def is_available(self) -> bool:
        return self._available

    def _build_prompt(
        self,
        question: str,
        context: str,
        conversation_history: List[dict] = None,
    ) -> str:
        """Build the conversational prompt."""
        history_text = ""
        if conversation_history:
            history_parts = []
            for msg in conversation_history[-6:]:
                role = "User" if msg["sender"] == "user" else "Assistant"
                history_parts.append(f"{role}: {msg['message'][:300]}")
            history_text = "\n".join(history_parts)

        prompt = ""
        if context and len(context.strip()) > 20:
            prompt += f"Context from VVCOE Knowledge Base:\n{context}\n\n"
        else:
            prompt += "Note: No specific VVCOE knowledge base document matched this query directly.\n\n"

        if history_text:
            prompt += f"Recent Conversation History:\n{history_text}\n\n"

        prompt += f"User Question: {question}\n\n"
        prompt += "Response:"
        return prompt

    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=2, max=10))
    def generate_response(
        self,
        question: str,
        context: str,
        conversation_history: List[dict] = None,
    ) -> str:
        """Generate a friendly, conversational response using Gemini."""
        if not self._available:
            return "Hello! I am the VVCOE AI Assistant. Currently, my AI service is initializing. Please try again in a moment."

        try:
            prompt = self._build_prompt(question, context, conversation_history)
            response = self._model.generate_content(
                prompt,
                generation_config=genai.types.GenerationConfig(
                    temperature=0.3,
                    max_output_tokens=1024,
                )
            )
            return response.text.strip()
        except Exception as e:
            logger.error(f"Gemini generation error: {e}")
            return "Hello! I am the VVCOE AI Assistant. I am here to help you with VVCOE courses, admissions, faculty info, and campus life. How can I help you today?"

    def check_connection(self) -> bool:
        """Test Gemini API connectivity."""
        try:
            if not self._available:
                return False
            model = genai.GenerativeModel(settings.GEMINI_MODEL)
            response = model.generate_content("Say 'OK' in one word.")
            return bool(response.text)
        except Exception as e:
            logger.error(f"Gemini connection check failed: {e}")
            return False


# Singleton
_gemini_service: Optional[GeminiService] = None


def get_gemini_service() -> GeminiService:
    global _gemini_service
    if _gemini_service is None:
        _gemini_service = GeminiService()
    return _gemini_service

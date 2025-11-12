"""
AI Conversation Service
Handles AI-powered conversations using Claude or OpenAI
"""
from typing import List, Dict, Any, Optional
from anthropic import AsyncAnthropic
from openai import AsyncOpenAI
from loguru import logger

from app.core.config import settings


class ConversationService:
    """AI Conversation Handler"""

    def __init__(self):
        # Initialize clients
        if settings.ANTHROPIC_API_KEY:
            self.anthropic_client = AsyncAnthropic(api_key=settings.ANTHROPIC_API_KEY)
        else:
            self.anthropic_client = None

        if settings.OPENAI_API_KEY:
            self.openai_client = AsyncOpenAI(api_key=settings.OPENAI_API_KEY)
        else:
            self.openai_client = None

    async def generate_response(
        self,
        messages: List[Dict[str, str]],
        company_config: Dict[str, Any],
        system_prompt: Optional[str] = None,
    ) -> Dict[str, Any]:
        """
        Generiert AI Response basierend auf Konversation

        Args:
            messages: Liste von Nachrichten [{"role": "user", "content": "..."}]
            company_config: Firmenkonfiguration mit AI-Settings
            system_prompt: Optionaler System Prompt

        Returns:
            {
                "response": str,
                "intent": str,
                "tokens_used": int,
                "model": str,
                "provider": str
            }
        """
        ai_config = company_config.get("ai_config", {})
        provider = ai_config.get("provider", "anthropic")
        model = ai_config.get("model", settings.DEFAULT_AI_MODEL)
        temperature = ai_config.get("temperature", settings.AI_TEMPERATURE)
        max_tokens = ai_config.get("max_tokens", settings.AI_MAX_TOKENS)

        # Build system prompt
        full_system_prompt = self._build_system_prompt(company_config, system_prompt)

        try:
            if provider == "anthropic" and self.anthropic_client:
                return await self._generate_anthropic_response(
                    messages, full_system_prompt, model, temperature, max_tokens
                )
            elif provider == "openai" and self.openai_client:
                return await self._generate_openai_response(
                    messages, full_system_prompt, model, temperature, max_tokens
                )
            else:
                raise ValueError(f"Invalid AI provider: {provider}")

        except Exception as e:
            logger.error(f"Error generating AI response: {e}")
            return {
                "response": "Entschuldigung, ich habe momentan technische Probleme. Können Sie das bitte wiederholen?",
                "intent": "error",
                "tokens_used": 0,
                "model": model,
                "provider": provider,
                "error": str(e),
            }

    async def _generate_anthropic_response(
        self,
        messages: List[Dict[str, str]],
        system_prompt: str,
        model: str,
        temperature: float,
        max_tokens: int,
    ) -> Dict[str, Any]:
        """Generiert Response mit Anthropic Claude"""
        response = await self.anthropic_client.messages.create(
            model=model,
            max_tokens=max_tokens,
            temperature=temperature,
            system=system_prompt,
            messages=messages,
        )

        content = response.content[0].text
        intent = await self._extract_intent(content)

        return {
            "response": content,
            "intent": intent,
            "tokens_used": response.usage.input_tokens + response.usage.output_tokens,
            "model": model,
            "provider": "anthropic",
        }

    async def _generate_openai_response(
        self,
        messages: List[Dict[str, str]],
        system_prompt: str,
        model: str,
        temperature: float,
        max_tokens: int,
    ) -> Dict[str, Any]:
        """Generiert Response mit OpenAI"""
        # Add system message
        full_messages = [{"role": "system", "content": system_prompt}] + messages

        response = await self.openai_client.chat.completions.create(
            model=model,
            messages=full_messages,
            temperature=temperature,
            max_tokens=max_tokens,
        )

        content = response.choices[0].message.content
        intent = await self._extract_intent(content)

        return {
            "response": content,
            "intent": intent,
            "tokens_used": response.usage.total_tokens,
            "model": model,
            "provider": "openai",
        }

    def _build_system_prompt(
        self,
        company_config: Dict[str, Any],
        custom_prompt: Optional[str] = None,
    ) -> str:
        """Erstellt System Prompt für AI"""
        company_name = company_config.get("name", "das Unternehmen")
        ai_config = company_config.get("ai_config", {})
        knowledge = company_config.get("knowledge_base", {})
        features = company_config.get("features", {})

        personality = ai_config.get("personality", "professional")
        custom_instructions = ai_config.get("custom_instructions", "")

        # Base Prompt
        base_prompt = f"""Du bist der KI-Telefonassistent von {company_name}.

WICHTIGE REGELN:
1. Sei {personality}, freundlich und hilfsbereit
2. Halte Antworten kurz und prägnant (max 2-3 Sätze)
3. Sprich natürlich, als würdest du telefonieren
4. Stelle klärende Fragen wenn nötig
5. Sei proaktiv beim Terminvorschlagen

"""

        # Firmeninformationen
        if knowledge.get("company_info"):
            base_prompt += f"\nFIRMENINFORMATION:\n{knowledge['company_info']}\n"

        # Services/Produkte
        if knowledge.get("services"):
            services = ", ".join(knowledge["services"])
            base_prompt += f"\nANGEBOTENE SERVICES: {services}\n"

        # FAQ
        if knowledge.get("faq"):
            base_prompt += "\nHÄUFIGE FRAGEN:\n"
            for faq in knowledge["faq"]:
                base_prompt += f"Q: {faq.get('question')}\nA: {faq.get('answer')}\n\n"

        # Features
        capabilities = []
        if features.get("appointment_booking"):
            capabilities.append("Termine vereinbaren")
        if features.get("voicemail"):
            capabilities.append("Nachrichten entgegennehmen")
        if features.get("call_forwarding"):
            capabilities.append("Anrufe weiterleiten")

        if capabilities:
            base_prompt += f"\nDEINE FÄHIGKEITEN: {', '.join(capabilities)}\n"

        # Custom Instructions
        if custom_instructions:
            base_prompt += f"\nZUSÄTZLICHE ANWEISUNGEN:\n{custom_instructions}\n"

        # Custom Prompt Override
        if custom_prompt:
            base_prompt += f"\n{custom_prompt}\n"

        # Intent Detection
        base_prompt += """
INTENT ERKENNUNG:
Identifiziere den Hauptzweck des Anrufs:
- appointment_booking: Kunde möchte Termin
- question: Allgemeine Frage
- complaint: Beschwerde
- callback_request: Rückruf gewünscht
- other: Sonstiges

Füge am Ende deiner Antwort (unsichtbar für Nutzer) den Intent als [INTENT:xxx] hinzu.
"""

        return base_prompt

    async def _extract_intent(self, response: str) -> str:
        """Extrahiert Intent aus AI Response"""
        # Suche nach [INTENT:xxx] Tag
        if "[INTENT:" in response:
            try:
                start = response.index("[INTENT:") + 8
                end = response.index("]", start)
                return response[start:end].strip()
            except:
                pass

        # Fallback: Heuristik
        response_lower = response.lower()
        if any(word in response_lower for word in ["termin", "appointment", "treffen"]):
            return "appointment_booking"
        elif any(word in response_lower for word in ["beschwerde", "problem", "unzufrieden"]):
            return "complaint"
        elif any(word in response_lower for word in ["rückruf", "zurückrufen", "callback"]):
            return "callback_request"
        elif "?" in response:
            return "question"
        else:
            return "other"

    async def analyze_sentiment(self, text: str) -> str:
        """
        Analysiert Sentiment eines Texts

        Args:
            text: Zu analysierender Text

        Returns:
            "positive", "neutral", oder "negative"
        """
        # Einfache Heuristik (kann durch AI ersetzt werden)
        text_lower = text.lower()

        positive_words = ["danke", "super", "toll", "gut", "perfekt", "freundlich"]
        negative_words = ["schlecht", "problem", "ärgerlich", "unzufrieden", "schade"]

        positive_count = sum(1 for word in positive_words if word in text_lower)
        negative_count = sum(1 for word in negative_words if word in text_lower)

        if positive_count > negative_count:
            return "positive"
        elif negative_count > positive_count:
            return "negative"
        else:
            return "neutral"

    async def generate_call_summary(
        self,
        conversation: List[Dict[str, str]],
        company_config: Dict[str, Any],
    ) -> str:
        """
        Generiert Zusammenfassung eines Anrufs

        Args:
            conversation: Vollständige Konversation
            company_config: Firmenkonfiguration

        Returns:
            Zusammenfassung als String
        """
        summary_prompt = """Erstelle eine kurze Zusammenfassung dieses Telefonats (2-3 Sätze).
Inkludiere:
- Grund des Anrufs
- Wichtige Punkte
- Ergebnis/Nächste Schritte"""

        try:
            result = await self.generate_response(
                messages=conversation + [{"role": "user", "content": summary_prompt}],
                company_config=company_config,
            )
            return result["response"]
        except Exception as e:
            logger.error(f"Error generating summary: {e}")
            return "Zusammenfassung konnte nicht erstellt werden."


# Singleton Instance
conversation_service = ConversationService()

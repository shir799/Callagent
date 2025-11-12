"""
Twilio Service
Handles phone call integration with Twilio
"""
from typing import Optional, Dict, Any
from twilio.rest import Client
from twilio.twiml.voice_response import VoiceResponse, Gather, Say
from loguru import logger

from app.core.config import settings


class TwilioService:
    """Twilio Integration Service"""

    def __init__(self):
        self.client = Client(
            settings.TWILIO_ACCOUNT_SID,
            settings.TWILIO_AUTH_TOKEN
        )
        self.phone_number = settings.TWILIO_PHONE_NUMBER

    async def create_call_response(
        self,
        message: str,
        voice: str = "Polly.Vicki",  # Deutsche Stimme
        language: str = "de-DE",
        gather: bool = True,
    ) -> str:
        """
        Erstellt eine TwiML Response für Twilio

        Args:
            message: Text zum Sprechen
            voice: Twilio Voice
            language: Sprache
            gather: Ob Benutzereingabe erwartet wird

        Returns:
            TwiML XML String
        """
        response = VoiceResponse()

        if gather:
            # Wartet auf Spracheingabe
            gather_obj = Gather(
                input="speech",
                language=language,
                speech_timeout="auto",
                action="/api/v1/phone/process-speech",
                method="POST",
            )
            gather_obj.say(message, voice=voice, language=language)
            response.append(gather_obj)

            # Fallback wenn keine Eingabe
            response.say(
                "Entschuldigung, ich habe Sie nicht verstanden. Bitte versuchen Sie es erneut.",
                voice=voice,
                language=language
            )
        else:
            # Nur Nachricht abspielen
            response.say(message, voice=voice, language=language)

        return str(response)

    async def create_voicemail_response(
        self,
        greeting: str,
        voice: str = "Polly.Vicki",
        language: str = "de-DE",
    ) -> str:
        """
        Erstellt Response für Anrufbeantworter

        Args:
            greeting: Begrüßungstext
            voice: Stimme
            language: Sprache

        Returns:
            TwiML XML String
        """
        response = VoiceResponse()

        # Begrüßung
        response.say(greeting, voice=voice, language=language)

        # Signalton
        response.play(digits="w")

        # Nachricht aufnehmen
        response.record(
            max_length=120,  # 2 Minuten max
            transcribe=True,
            transcribe_callback="/api/v1/phone/voicemail-transcription",
            action="/api/v1/phone/voicemail-complete",
            finish_on_key="#",
        )

        return str(response)

    async def hangup_response(
        self,
        message: Optional[str] = None,
        voice: str = "Polly.Vicki",
        language: str = "de-DE",
    ) -> str:
        """
        Beendet Anruf mit optionaler Nachricht

        Args:
            message: Abschiedsnachricht
            voice: Stimme
            language: Sprache

        Returns:
            TwiML XML String
        """
        response = VoiceResponse()

        if message:
            response.say(message, voice=voice, language=language)

        response.hangup()

        return str(response)

    async def transfer_call(
        self,
        call_sid: str,
        to_number: str,
    ) -> Dict[str, Any]:
        """
        Transferiert Anruf zu anderer Nummer

        Args:
            call_sid: Twilio Call SID
            to_number: Ziel-Telefonnummer

        Returns:
            Call Details
        """
        try:
            call = self.client.calls(call_sid).update(
                twiml=f'<Response><Dial>{to_number}</Dial></Response>'
            )

            return {
                "success": True,
                "call_sid": call.sid,
                "status": call.status,
            }
        except Exception as e:
            logger.error(f"Error transferring call: {e}")
            return {
                "success": False,
                "error": str(e),
            }

    async def end_call(self, call_sid: str) -> Dict[str, Any]:
        """
        Beendet Anruf

        Args:
            call_sid: Twilio Call SID

        Returns:
            Result
        """
        try:
            call = self.client.calls(call_sid).update(status="completed")

            return {
                "success": True,
                "call_sid": call.sid,
                "status": call.status,
            }
        except Exception as e:
            logger.error(f"Error ending call: {e}")
            return {
                "success": False,
                "error": str(e),
            }

    async def get_call_details(self, call_sid: str) -> Optional[Dict[str, Any]]:
        """
        Holt Details zu einem Anruf

        Args:
            call_sid: Twilio Call SID

        Returns:
            Call Details oder None
        """
        try:
            call = self.client.calls(call_sid).fetch()

            return {
                "sid": call.sid,
                "from": call.from_,
                "to": call.to,
                "status": call.status,
                "direction": call.direction,
                "duration": call.duration,
                "start_time": call.start_time,
                "end_time": call.end_time,
                "price": call.price,
                "price_unit": call.price_unit,
            }
        except Exception as e:
            logger.error(f"Error fetching call details: {e}")
            return None

    async def get_recordings(self, call_sid: str) -> list:
        """
        Holt alle Recordings eines Anrufs

        Args:
            call_sid: Twilio Call SID

        Returns:
            Liste von Recordings
        """
        try:
            recordings = self.client.recordings.list(call_sid=call_sid)

            return [
                {
                    "sid": rec.sid,
                    "duration": rec.duration,
                    "url": f"https://api.twilio.com{rec.uri.replace('.json', '.mp3')}",
                    "date_created": rec.date_created,
                }
                for rec in recordings
            ]
        except Exception as e:
            logger.error(f"Error fetching recordings: {e}")
            return []

    async def send_sms(
        self,
        to_number: str,
        message: str,
        from_number: Optional[str] = None,
    ) -> Dict[str, Any]:
        """
        Sendet SMS

        Args:
            to_number: Empfänger
            message: Nachricht
            from_number: Absender (optional)

        Returns:
            Result
        """
        try:
            msg = self.client.messages.create(
                to=to_number,
                from_=from_number or self.phone_number,
                body=message,
            )

            return {
                "success": True,
                "sid": msg.sid,
                "status": msg.status,
            }
        except Exception as e:
            logger.error(f"Error sending SMS: {e}")
            return {
                "success": False,
                "error": str(e),
            }


# Singleton Instance
twilio_service = TwilioService()

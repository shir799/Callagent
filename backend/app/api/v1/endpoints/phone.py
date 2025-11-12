"""
Phone API Endpoints
Handles incoming calls, webhooks from Twilio
"""
from fastapi import APIRouter, Request, Response, Depends, HTTPException
from fastapi.responses import PlainTextResponse
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from loguru import logger
from datetime import datetime

from app.core.database import get_db
from app.models import Company, Call, CallStatus, CallDirection
from app.services.phone.twilio_service import twilio_service
from app.services.ai.conversation_service import conversation_service

router = APIRouter()


@router.post("/incoming")
async def handle_incoming_call(
    request: Request,
    db: AsyncSession = Depends(get_db)
):
    """
    Webhook für eingehende Anrufe von Twilio

    Wird von Twilio aufgerufen wenn ein Anruf eingeht
    """
    try:
        # Parse Twilio Request
        form_data = await request.form()
        call_sid = form_data.get("CallSid")
        from_number = form_data.get("From")
        to_number = form_data.get("To")
        call_status = form_data.get("CallStatus")

        logger.info(f"Incoming call: {call_sid} from {from_number} to {to_number}")

        # Finde Company anhand der Telefonnummer
        stmt = select(Company).where(
            Company.twilio_phone_number == to_number,
            Company.is_active == True
        )
        result = await db.execute(stmt)
        company = result.scalar_one_or_none()

        if not company:
            logger.error(f"No active company found for number: {to_number}")
            # Standardantwort
            response = await twilio_service.hangup_response(
                message="Diese Nummer ist nicht aktiv."
            )
            return PlainTextResponse(content=response, media_type="text/xml")

        # Erstelle Call Record
        call = Call(
            company_id=company.id,
            twilio_call_sid=call_sid,
            direction=CallDirection.INBOUND,
            status=CallStatus.RINGING,
            from_number=from_number,
            to_number=to_number,
            started_at=datetime.utcnow(),
        )
        db.add(call)
        await db.commit()

        # Prüfe Öffnungszeiten
        is_business_hours = await _check_business_hours(company)

        if is_business_hours:
            # Normale Begrüßung
            greeting = company.greetings.get("business_hours", "").format(
                company_name=company.display_name or company.name
            )
        else:
            # Nach Geschäftszeiten
            greeting = company.greetings.get("after_hours", "").format(
                company_name=company.display_name or company.name
            )

            # Optional: Anrufbeantworter
            if company.features.get("voicemail"):
                voicemail_greeting = company.greetings.get("voicemail", "")
                response = await twilio_service.create_voicemail_response(
                    greeting=greeting + " " + voicemail_greeting
                )
                return PlainTextResponse(content=response, media_type="text/xml")

        # Erstelle interaktive Response
        response = await twilio_service.create_call_response(
            message=greeting,
            gather=True,
        )

        # Update Call Status
        call.status = CallStatus.IN_PROGRESS
        await db.commit()

        return PlainTextResponse(content=response, media_type="text/xml")

    except Exception as e:
        logger.error(f"Error handling incoming call: {e}", exc_info=True)
        # Fehler-Response
        response = await twilio_service.hangup_response(
            message="Es tut uns leid, es ist ein technischer Fehler aufgetreten."
        )
        return PlainTextResponse(content=response, media_type="text/xml")


@router.post("/process-speech")
async def process_speech_input(
    request: Request,
    db: AsyncSession = Depends(get_db)
):
    """
    Verarbeitet Spracheingabe vom Anrufer
    Wird von Twilio nach Gather aufgerufen
    """
    try:
        form_data = await request.form()
        call_sid = form_data.get("CallSid")
        speech_result = form_data.get("SpeechResult", "")
        confidence = form_data.get("Confidence", "0.0")

        logger.info(f"Speech input for {call_sid}: {speech_result} (confidence: {confidence})")

        # Hole Call aus DB
        stmt = select(Call).where(Call.twilio_call_sid == call_sid)
        result = await db.execute(stmt)
        call = result.scalar_one_or_none()

        if not call:
            logger.error(f"Call not found: {call_sid}")
            response = await twilio_service.hangup_response(
                message="Anruf nicht gefunden."
            )
            return PlainTextResponse(content=response, media_type="text/xml")

        # Hole Company
        stmt = select(Company).where(Company.id == call.company_id)
        result = await db.execute(stmt)
        company = result.scalar_one_or_none()

        # Füge zu Conversation hinzu
        if not call.conversation:
            call.conversation = []

        call.conversation.append({
            "role": "user",
            "content": speech_result,
            "timestamp": datetime.utcnow().isoformat(),
            "confidence": float(confidence),
        })

        # Hole Conversation History (letzte N Nachrichten)
        history_limit = company.ai_config.get("conversation_memory", 10)
        conversation_history = call.conversation[-history_limit:]

        # Generiere AI Response
        ai_response = await conversation_service.generate_response(
            messages=conversation_history,
            company_config={
                "name": company.name,
                "display_name": company.display_name,
                "ai_config": company.ai_config,
                "knowledge_base": company.knowledge_base,
                "features": company.features,
            }
        )

        # Speichere AI Response
        call.conversation.append({
            "role": "assistant",
            "content": ai_response["response"],
            "timestamp": datetime.utcnow().isoformat(),
            "intent": ai_response.get("intent"),
        })

        # Update AI Usage
        call.ai_provider = ai_response["provider"]
        call.ai_model = ai_response["model"]
        call.ai_tokens_used = (call.ai_tokens_used or 0) + ai_response.get("tokens_used", 0)
        call.intent = ai_response.get("intent")

        await db.commit()

        # Erstelle TwiML Response
        # Entferne Intent-Tag falls vorhanden
        clean_response = ai_response["response"]
        if "[INTENT:" in clean_response:
            clean_response = clean_response[:clean_response.index("[INTENT:")]

        response = await twilio_service.create_call_response(
            message=clean_response,
            gather=True,
        )

        return PlainTextResponse(content=response, media_type="text/xml")

    except Exception as e:
        logger.error(f"Error processing speech: {e}", exc_info=True)
        response = await twilio_service.create_call_response(
            message="Entschuldigung, ich habe das nicht verstanden. Können Sie das wiederholen?",
            gather=True,
        )
        return PlainTextResponse(content=response, media_type="text/xml")


@router.post("/status")
async def handle_call_status(
    request: Request,
    db: AsyncSession = Depends(get_db)
):
    """
    Webhook für Call Status Updates von Twilio
    """
    try:
        form_data = await request.form()
        call_sid = form_data.get("CallSid")
        call_status = form_data.get("CallStatus")
        call_duration = form_data.get("CallDuration")

        logger.info(f"Call status update: {call_sid} - {call_status}")

        # Hole Call
        stmt = select(Call).where(Call.twilio_call_sid == call_sid)
        result = await db.execute(stmt)
        call = result.scalar_one_or_none()

        if call:
            # Update Status
            if call_status == "completed":
                call.status = CallStatus.COMPLETED
                call.ended_at = datetime.utcnow()
                call.duration_seconds = int(call_duration) if call_duration else None

                # Generiere Summary
                if call.conversation:
                    stmt = select(Company).where(Company.id == call.company_id)
                    result = await db.execute(stmt)
                    company = result.scalar_one_or_none()

                    if company:
                        summary = await conversation_service.generate_call_summary(
                            conversation=call.conversation,
                            company_config={
                                "name": company.name,
                                "ai_config": company.ai_config,
                                "knowledge_base": company.knowledge_base,
                                "features": company.features,
                            }
                        )
                        call.summary = summary
                        call.sentiment = await conversation_service.analyze_sentiment(
                            " ".join([m["content"] for m in call.conversation])
                        )

            elif call_status == "no-answer":
                call.status = CallStatus.NO_ANSWER
            elif call_status == "busy":
                call.status = CallStatus.BUSY
            elif call_status == "failed":
                call.status = CallStatus.FAILED

            await db.commit()

        return {"success": True}

    except Exception as e:
        logger.error(f"Error handling call status: {e}", exc_info=True)
        return {"success": False, "error": str(e)}


@router.post("/voicemail-complete")
async def voicemail_complete(
    request: Request,
    db: AsyncSession = Depends(get_db)
):
    """
    Callback nach Voicemail-Aufnahme
    """
    try:
        form_data = await request.form()
        call_sid = form_data.get("CallSid")
        recording_url = form_data.get("RecordingUrl")
        recording_sid = form_data.get("RecordingSid")
        recording_duration = form_data.get("RecordingDuration")

        logger.info(f"Voicemail received for {call_sid}")

        # Hole Call
        stmt = select(Call).where(Call.twilio_call_sid == call_sid)
        result = await db.execute(stmt)
        call = result.scalar_one_or_none()

        if call:
            call.is_voicemail = True
            call.voicemail_url = recording_url
            call.recording_url = recording_url
            call.recording_sid = recording_sid
            call.recording_duration = int(recording_duration) if recording_duration else None
            call.status = CallStatus.VOICEMAIL

            await db.commit()

        # Bestätigungsnachricht
        response = await twilio_service.hangup_response(
            message="Vielen Dank für Ihre Nachricht. Wir werden uns baldmöglichst bei Ihnen melden."
        )
        return PlainTextResponse(content=response, media_type="text/xml")

    except Exception as e:
        logger.error(f"Error handling voicemail: {e}", exc_info=True)
        response = await twilio_service.hangup_response()
        return PlainTextResponse(content=response, media_type="text/xml")


@router.post("/voicemail-transcription")
async def voicemail_transcription(
    request: Request,
    db: AsyncSession = Depends(get_db)
):
    """
    Callback für Voicemail-Transkription
    """
    try:
        form_data = await request.form()
        call_sid = form_data.get("CallSid")
        transcription_text = form_data.get("TranscriptionText")

        logger.info(f"Voicemail transcription for {call_sid}")

        # Hole Call
        stmt = select(Call).where(Call.twilio_call_sid == call_sid)
        result = await db.execute(stmt)
        call = result.scalar_one_or_none()

        if call:
            call.voicemail_transcription = transcription_text
            await db.commit()

        return {"success": True}

    except Exception as e:
        logger.error(f"Error handling transcription: {e}", exc_info=True)
        return {"success": False, "error": str(e)}


async def _check_business_hours(company: Company) -> bool:
    """
    Prüft ob aktuell Geschäftszeiten sind

    TODO: Implementierung mit Timezone, Feiertagen, etc.
    """
    # Vereinfachte Implementierung
    # In Produktion: pytz, business hours logic, holidays
    return True  # Vorerst immer True

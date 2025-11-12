"""
Calendar Integration API Endpoints
"""
from fastapi import APIRouter

router = APIRouter()


@router.post("/google/connect")
async def connect_google_calendar():
    """Verbinde Google Calendar"""
    return {"message": "Google Calendar integration - TODO"}


@router.post("/outlook/connect")
async def connect_outlook_calendar():
    """Verbinde Outlook Calendar"""
    return {"message": "Outlook Calendar integration - TODO"}

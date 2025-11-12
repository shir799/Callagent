"""
Appointments API Endpoints
"""
from fastapi import APIRouter

router = APIRouter()


@router.get("/")
async def list_appointments():
    """Liste alle Termine"""
    return {"message": "Appointments endpoint - TODO"}


@router.post("/")
async def create_appointment():
    """Erstelle Termin"""
    return {"message": "Create appointment - TODO"}

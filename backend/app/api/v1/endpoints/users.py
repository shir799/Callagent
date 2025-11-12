"""
Users API Endpoints
"""
from fastapi import APIRouter

router = APIRouter()


@router.get("/")
async def list_users():
    """Liste alle Benutzer"""
    return {"message": "Users endpoint - TODO"}


@router.post("/")
async def create_user():
    """Erstelle Benutzer"""
    return {"message": "Create user - TODO"}

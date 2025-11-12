"""
API v1 Router
Bindet alle Endpoint-Router zusammen
"""
from fastapi import APIRouter

from app.api.v1.endpoints import phone, companies, appointments, calendar, users

api_router = APIRouter()

# Phone/Twilio Endpoints
api_router.include_router(
    phone.router,
    prefix="/phone",
    tags=["phone"]
)

# Company Management
api_router.include_router(
    companies.router,
    prefix="/companies",
    tags=["companies"]
)

# Appointments
api_router.include_router(
    appointments.router,
    prefix="/appointments",
    tags=["appointments"]
)

# Calendar Integration
api_router.include_router(
    calendar.router,
    prefix="/calendar",
    tags=["calendar"]
)

# User Management
api_router.include_router(
    users.router,
    prefix="/users",
    tags=["users"]
)

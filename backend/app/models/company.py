"""
Company Model - Multi-Tenant Firmenverwaltung
"""
from sqlalchemy import Column, String, Boolean, JSON, DateTime, Text, Integer
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import uuid

from app.core.database import Base


class Company(Base):
    """
    Firma/Unternehmen Model
    Jede Firma hat eigene Konfiguration, Telefonnummer, AI-Settings, etc.
    """
    __tablename__ = "companies"

    # Primary Key
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)

    # Basic Info
    name = Column(String(255), nullable=False, index=True)
    display_name = Column(String(255), nullable=True)
    email = Column(String(255), nullable=False, unique=True, index=True)
    phone = Column(String(50), nullable=True)
    website = Column(String(255), nullable=True)

    # Twilio Configuration
    twilio_phone_number = Column(String(50), unique=True, nullable=False)
    twilio_sid = Column(String(255), nullable=True)  # Falls eigener Account

    # Status
    is_active = Column(Boolean, default=True, nullable=False)
    is_verified = Column(Boolean, default=False, nullable=False)

    # AI Configuration
    ai_config = Column(JSON, nullable=False, default={
        "provider": "anthropic",  # anthropic, openai
        "model": "claude-3-5-sonnet-20241022",
        "temperature": 0.7,
        "max_tokens": 500,
        "personality": "professional",
        "language": "de",
        "custom_instructions": "",
    })

    # Business Hours (JSON Format)
    business_hours = Column(JSON, nullable=False, default={
        "timezone": "Europe/Berlin",
        "monday": {"enabled": True, "start": "09:00", "end": "17:00"},
        "tuesday": {"enabled": True, "start": "09:00", "end": "17:00"},
        "wednesday": {"enabled": True, "start": "09:00", "end": "17:00"},
        "thursday": {"enabled": True, "start": "09:00", "end": "17:00"},
        "friday": {"enabled": True, "start": "09:00", "end": "17:00"},
        "saturday": {"enabled": False, "start": "10:00", "end": "14:00"},
        "sunday": {"enabled": False, "start": "10:00", "end": "14:00"},
        "holidays": []
    })

    # Knowledge Base (für Fragen)
    knowledge_base = Column(JSON, nullable=False, default={
        "company_info": "",
        "services": [],
        "products": [],
        "faq": [],
        "custom_data": {}
    })

    # Features
    features = Column(JSON, nullable=False, default={
        "appointment_booking": True,
        "voicemail": True,
        "call_forwarding": False,
        "sms_notifications": True,
        "email_notifications": True,
        "call_recording": True,
        "multi_language": False,
    })

    # Calendar Integration
    calendar_config = Column(JSON, nullable=True, default={
        "provider": None,  # google, outlook, caldav
        "credentials": {},
        "calendar_id": None,
        "sync_enabled": False,
    })

    # Notification Settings
    notification_config = Column(JSON, nullable=False, default={
        "email": {
            "enabled": True,
            "recipients": [],
            "events": ["new_appointment", "missed_call", "voicemail"]
        },
        "sms": {
            "enabled": False,
            "recipients": [],
            "events": ["missed_call"]
        }
    })

    # Greeting & Voicemail Messages
    greetings = Column(JSON, nullable=False, default={
        "business_hours": "Guten Tag! Sie haben {company_name} erreicht. Wie kann ich Ihnen helfen?",
        "after_hours": "Vielen Dank für Ihren Anruf bei {company_name}. Wir sind momentan nicht erreichbar. Unsere Öffnungszeiten sind...",
        "voicemail": "Bitte hinterlassen Sie eine Nachricht nach dem Signalton."
    })

    # Appointment Settings
    appointment_config = Column(JSON, nullable=False, default={
        "enabled": True,
        "min_duration": 15,
        "max_duration": 120,
        "default_duration": 30,
        "buffer_minutes": 5,
        "max_per_day": 20,
        "booking_window_days": 30,
        "require_confirmation": True,
    })

    # Webhooks (für externe Integrationen)
    webhooks = Column(JSON, nullable=True, default={
        "call_started": None,
        "call_ended": None,
        "appointment_created": None,
        "voicemail_received": None,
    })

    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), onupdate=func.now(), server_default=func.now())

    # Relationships
    calls = relationship("Call", back_populates="company", cascade="all, delete-orphan")
    appointments = relationship("Appointment", back_populates="company", cascade="all, delete-orphan")
    users = relationship("CompanyUser", back_populates="company", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Company {self.name} ({self.id})>"

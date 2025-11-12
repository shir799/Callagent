"""
Appointment Model - Terminverwaltung
"""
from sqlalchemy import Column, String, DateTime, Text, Integer, ForeignKey, Enum as SQLEnum, JSON, Boolean
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import uuid
import enum

from app.core.database import Base


class AppointmentStatus(str, enum.Enum):
    """Terminstatus"""
    PENDING = "pending"  # Vorgeschlagen, wartet auf Bestätigung
    CONFIRMED = "confirmed"  # Bestätigt
    CANCELLED = "cancelled"  # Abgesagt
    COMPLETED = "completed"  # Erledigt
    NO_SHOW = "no_show"  # Kunde nicht erschienen
    RESCHEDULED = "rescheduled"  # Verschoben


class Appointment(Base):
    """
    Termin Model
    Speichert gebuchte Termine
    """
    __tablename__ = "appointments"

    # Primary Key
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)

    # Company Relationship
    company_id = Column(UUID(as_uuid=True), ForeignKey("companies.id", ondelete="CASCADE"), nullable=False, index=True)

    # Status
    status = Column(SQLEnum(AppointmentStatus), nullable=False, default=AppointmentStatus.PENDING, index=True)

    # Customer Info
    customer_name = Column(String(255), nullable=False)
    customer_phone = Column(String(50), nullable=False, index=True)
    customer_email = Column(String(255), nullable=True)

    # Appointment Time
    start_time = Column(DateTime(timezone=True), nullable=False, index=True)
    end_time = Column(DateTime(timezone=True), nullable=False)
    duration_minutes = Column(Integer, nullable=False)

    # Timezone
    timezone = Column(String(50), nullable=False, default="Europe/Berlin")

    # Type/Service
    appointment_type = Column(String(100), nullable=True)  # consultation, meeting, etc.
    service_name = Column(String(255), nullable=True)

    # Description & Notes
    description = Column(Text, nullable=True)
    customer_notes = Column(Text, nullable=True)  # Was der Kunde gesagt hat
    internal_notes = Column(Text, nullable=True)  # Interne Notizen

    # Calendar Integration
    google_event_id = Column(String(255), nullable=True)
    outlook_event_id = Column(String(255), nullable=True)
    synced_to_calendar = Column(Boolean, default=False)
    calendar_sync_error = Column(Text, nullable=True)

    # Confirmation
    is_confirmed = Column(Boolean, default=False)
    confirmed_at = Column(DateTime(timezone=True), nullable=True)
    confirmation_sent = Column(Boolean, default=False)
    confirmation_method = Column(String(50), nullable=True)  # email, sms, both

    # Reminders
    reminder_sent = Column(Boolean, default=False)
    reminder_sent_at = Column(DateTime(timezone=True), nullable=True)

    # Cancellation
    cancelled_at = Column(DateTime(timezone=True), nullable=True)
    cancelled_by = Column(String(50), nullable=True)  # customer, company, system
    cancellation_reason = Column(Text, nullable=True)

    # Rescheduling
    original_appointment_id = Column(UUID(as_uuid=True), ForeignKey("appointments.id", ondelete="SET NULL"), nullable=True)
    rescheduled_to_id = Column(UUID(as_uuid=True), ForeignKey("appointments.id", ondelete="SET NULL"), nullable=True)

    # Call Reference (falls über Anruf gebucht)
    call_id = Column(UUID(as_uuid=True), nullable=True)  # FK wird in Call Model definiert

    # Metadata
    metadata = Column(JSON, nullable=True, default={})

    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False, index=True)
    updated_at = Column(DateTime(timezone=True), onupdate=func.now(), server_default=func.now())

    # Relationships
    company = relationship("Company", back_populates="appointments")
    call = relationship("Call", back_populates="appointment", foreign_keys="Call.appointment_id")
    original_appointment = relationship("Appointment", remote_side=[id], foreign_keys=[original_appointment_id])
    rescheduled_to = relationship("Appointment", remote_side=[id], foreign_keys=[rescheduled_to_id])

    def __repr__(self):
        return f"<Appointment {self.id} - {self.customer_name} at {self.start_time}>"

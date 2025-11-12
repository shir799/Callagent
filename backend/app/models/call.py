"""
Call Model - Anrufverwaltung und -historie
"""
from sqlalchemy import Column, String, DateTime, Text, Integer, Float, ForeignKey, Enum as SQLEnum, JSON
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import uuid
import enum

from app.core.database import Base


class CallStatus(str, enum.Enum):
    """Anrufstatus"""
    INITIATED = "initiated"
    RINGING = "ringing"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    FAILED = "failed"
    BUSY = "busy"
    NO_ANSWER = "no_answer"
    VOICEMAIL = "voicemail"


class CallDirection(str, enum.Enum):
    """Anrufrichtung"""
    INBOUND = "inbound"
    OUTBOUND = "outbound"


class Call(Base):
    """
    Anruf Model
    Speichert alle Informationen über ein Telefonat
    """
    __tablename__ = "calls"

    # Primary Key
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)

    # Company Relationship
    company_id = Column(UUID(as_uuid=True), ForeignKey("companies.id", ondelete="CASCADE"), nullable=False, index=True)

    # Twilio Call SID
    twilio_call_sid = Column(String(255), unique=True, nullable=False, index=True)

    # Call Info
    direction = Column(SQLEnum(CallDirection), nullable=False, default=CallDirection.INBOUND)
    status = Column(SQLEnum(CallStatus), nullable=False, default=CallStatus.INITIATED, index=True)

    # Phone Numbers
    from_number = Column(String(50), nullable=False, index=True)
    to_number = Column(String(50), nullable=False)

    # Caller Info (falls verfügbar)
    caller_name = Column(String(255), nullable=True)
    caller_email = Column(String(255), nullable=True)

    # Call Details
    started_at = Column(DateTime(timezone=True), nullable=True)
    ended_at = Column(DateTime(timezone=True), nullable=True)
    duration_seconds = Column(Integer, nullable=True)  # Gesamtdauer
    billable_seconds = Column(Integer, nullable=True)  # Abrechenbare Zeit

    # Recording
    recording_url = Column(String(500), nullable=True)
    recording_duration = Column(Integer, nullable=True)
    recording_sid = Column(String(255), nullable=True)

    # Transcription
    transcription = Column(Text, nullable=True)
    transcription_confidence = Column(Float, nullable=True)

    # Conversation
    conversation = Column(JSON, nullable=True, default=[])  # Array von Messages
    # Format: [{"role": "user", "content": "...", "timestamp": "..."}, ...]

    # AI Usage
    ai_provider = Column(String(50), nullable=True)  # anthropic, openai
    ai_model = Column(String(100), nullable=True)
    ai_tokens_used = Column(Integer, nullable=True)
    ai_cost = Column(Float, nullable=True)

    # Summary (von AI generiert)
    summary = Column(Text, nullable=True)
    sentiment = Column(String(50), nullable=True)  # positive, neutral, negative
    intent = Column(String(100), nullable=True)  # appointment_booking, question, complaint, etc.
    key_topics = Column(JSON, nullable=True, default=[])

    # Appointment (falls Termin gemacht wurde)
    appointment_id = Column(UUID(as_uuid=True), ForeignKey("appointments.id", ondelete="SET NULL"), nullable=True)

    # Voicemail
    is_voicemail = Column(String, nullable=False, default=False)
    voicemail_transcription = Column(Text, nullable=True)
    voicemail_url = Column(String(500), nullable=True)

    # Errors/Issues
    error_message = Column(Text, nullable=True)
    error_code = Column(String(50), nullable=True)

    # Metadata
    metadata = Column(JSON, nullable=True, default={})

    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False, index=True)
    updated_at = Column(DateTime(timezone=True), onupdate=func.now(), server_default=func.now())

    # Relationships
    company = relationship("Company", back_populates="calls")
    appointment = relationship("Appointment", back_populates="call", foreign_keys=[appointment_id])

    def __repr__(self):
        return f"<Call {self.id} - {self.status}>"

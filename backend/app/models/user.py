"""
User Model - Benutzer/Admin Verwaltung
"""
from sqlalchemy import Column, String, Boolean, DateTime, ForeignKey, Enum as SQLEnum
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import uuid
import enum

from app.core.database import Base


class UserRole(str, enum.Enum):
    """Benutzerrollen"""
    SUPER_ADMIN = "super_admin"  # Systemadministrator
    COMPANY_ADMIN = "company_admin"  # Firmenadministrator
    COMPANY_USER = "company_user"  # Normaler Benutzer


class CompanyUser(Base):
    """
    Benutzer Model
    Verknüpft Benutzer mit Firmen
    """
    __tablename__ = "company_users"

    # Primary Key
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)

    # Company Relationship
    company_id = Column(UUID(as_uuid=True), ForeignKey("companies.id", ondelete="CASCADE"), nullable=False, index=True)

    # User Info
    email = Column(String(255), nullable=False, unique=True, index=True)
    hashed_password = Column(String(255), nullable=False)
    full_name = Column(String(255), nullable=False)
    phone = Column(String(50), nullable=True)

    # Role
    role = Column(SQLEnum(UserRole), nullable=False, default=UserRole.COMPANY_USER)

    # Status
    is_active = Column(Boolean, default=True, nullable=False)
    is_verified = Column(Boolean, default=False, nullable=False)
    email_verified = Column(Boolean, default=False, nullable=False)

    # Last Login
    last_login = Column(DateTime(timezone=True), nullable=True)

    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), onupdate=func.now(), server_default=func.now())

    # Relationships
    company = relationship("Company", back_populates="users")

    def __repr__(self):
        return f"<CompanyUser {self.email} - {self.role}>"

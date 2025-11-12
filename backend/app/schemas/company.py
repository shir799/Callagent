"""
Company Pydantic Schemas
"""
from pydantic import BaseModel, EmailStr, Field
from typing import Optional, Dict, Any, List
from uuid import UUID
from datetime import datetime


class CompanyBase(BaseModel):
    """Base Company Schema"""
    name: str = Field(..., min_length=1, max_length=255)
    display_name: Optional[str] = Field(None, max_length=255)
    email: EmailStr
    phone: Optional[str] = Field(None, max_length=50)
    website: Optional[str] = Field(None, max_length=255)
    twilio_phone_number: str = Field(..., max_length=50)


class CompanyCreate(CompanyBase):
    """Schema für Company Creation"""
    ai_config: Optional[Dict[str, Any]] = None
    business_hours: Optional[Dict[str, Any]] = None
    knowledge_base: Optional[Dict[str, Any]] = None
    features: Optional[Dict[str, Any]] = None
    greetings: Optional[Dict[str, str]] = None


class CompanyUpdate(BaseModel):
    """Schema für Company Update (alle Felder optional)"""
    name: Optional[str] = Field(None, min_length=1, max_length=255)
    display_name: Optional[str] = Field(None, max_length=255)
    email: Optional[EmailStr] = None
    phone: Optional[str] = Field(None, max_length=50)
    website: Optional[str] = Field(None, max_length=255)
    is_active: Optional[bool] = None
    ai_config: Optional[Dict[str, Any]] = None
    business_hours: Optional[Dict[str, Any]] = None
    knowledge_base: Optional[Dict[str, Any]] = None
    features: Optional[Dict[str, Any]] = None
    greetings: Optional[Dict[str, str]] = None
    appointment_config: Optional[Dict[str, Any]] = None
    notification_config: Optional[Dict[str, Any]] = None


class CompanyResponse(CompanyBase):
    """Schema für Company Response"""
    id: UUID
    is_active: bool
    is_verified: bool
    ai_config: Dict[str, Any]
    business_hours: Dict[str, Any]
    knowledge_base: Dict[str, Any]
    features: Dict[str, Any]
    greetings: Dict[str, str]
    appointment_config: Dict[str, Any]
    created_at: datetime
    updated_at: Optional[datetime]

    model_config = {"from_attributes": True}

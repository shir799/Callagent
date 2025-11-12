"""
Konfiguration Management
Lädt Umgebungsvariablen und validiert sie
"""
from typing import List, Optional
from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field, validator


class Settings(BaseSettings):
    """Application Settings"""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore"
    )

    # Application
    APP_NAME: str = "Callagent"
    APP_ENV: str = "development"
    DEBUG: bool = True
    SECRET_KEY: str
    API_V1_PREFIX: str = "/api/v1"

    # Server
    HOST: str = "0.0.0.0"
    PORT: int = 8000

    # Database
    DATABASE_URL: str
    DB_POOL_SIZE: int = 10
    DB_MAX_OVERFLOW: int = 20

    # Redis
    REDIS_URL: str = "redis://localhost:6379/0"
    REDIS_PASSWORD: Optional[str] = None

    # Twilio
    TWILIO_ACCOUNT_SID: str
    TWILIO_AUTH_TOKEN: str
    TWILIO_PHONE_NUMBER: str
    TWILIO_WEBHOOK_URL: str

    # AI/LLM
    ANTHROPIC_API_KEY: Optional[str] = None
    DEFAULT_AI_MODEL: str = "claude-3-5-sonnet-20241022"
    OPENAI_API_KEY: Optional[str] = None
    OPENAI_MODEL: str = "gpt-4-turbo-preview"

    # Speech-to-Text
    STT_PROVIDER: str = "openai"  # openai, deepgram, google
    DEEPGRAM_API_KEY: Optional[str] = None
    GOOGLE_CLOUD_PROJECT_ID: Optional[str] = None

    # Text-to-Speech
    TTS_PROVIDER: str = "elevenlabs"  # elevenlabs, azure, google, openai
    ELEVENLABS_API_KEY: Optional[str] = None
    ELEVENLABS_VOICE_ID: Optional[str] = None
    AZURE_TTS_KEY: Optional[str] = None
    AZURE_TTS_REGION: Optional[str] = None

    # Google Calendar
    GOOGLE_CLIENT_ID: Optional[str] = None
    GOOGLE_CLIENT_SECRET: Optional[str] = None
    GOOGLE_REDIRECT_URI: Optional[str] = None

    # Microsoft Outlook
    MICROSOFT_CLIENT_ID: Optional[str] = None
    MICROSOFT_CLIENT_SECRET: Optional[str] = None
    MICROSOFT_TENANT_ID: str = "common"
    MICROSOFT_REDIRECT_URI: Optional[str] = None

    # Email
    SMTP_HOST: str = "smtp.gmail.com"
    SMTP_PORT: int = 587
    SMTP_USER: Optional[str] = None
    SMTP_PASSWORD: Optional[str] = None
    SMTP_FROM: str = "noreply@callagent.com"

    # SMS
    SMS_ENABLED: bool = True
    SMS_FROM_NUMBER: Optional[str] = None

    # JWT
    JWT_SECRET_KEY: str
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7

    # Security
    ALLOWED_HOSTS: List[str] = ["localhost", "127.0.0.1"]
    CORS_ORIGINS: List[str] = ["http://localhost:3000"]

    @validator("CORS_ORIGINS", "ALLOWED_HOSTS", pre=True)
    def parse_list(cls, v):
        if isinstance(v, str):
            return [item.strip() for item in v.split(",")]
        return v

    # Rate Limiting
    RATE_LIMIT_PER_MINUTE: int = 60
    RATE_LIMIT_PER_HOUR: int = 1000

    # Logging
    LOG_LEVEL: str = "INFO"
    LOG_FILE: str = "logs/callagent.log"

    # Call Recording
    CALL_RECORDING_ENABLED: bool = True
    RECORDING_STORAGE: str = "local"  # local, s3, gcs
    S3_BUCKET_NAME: Optional[str] = None
    S3_ACCESS_KEY: Optional[str] = None
    S3_SECRET_KEY: Optional[str] = None

    # Features
    ENABLE_VOICEMAIL: bool = True
    ENABLE_APPOINTMENT_BOOKING: bool = True
    ENABLE_MULTI_LANGUAGE: bool = True
    DEFAULT_LANGUAGE: str = "de"

    # Business Hours
    DEFAULT_TIMEZONE: str = "Europe/Berlin"
    DEFAULT_BUSINESS_HOURS_START: str = "09:00"
    DEFAULT_BUSINESS_HOURS_END: str = "17:00"
    DEFAULT_BUSINESS_DAYS: str = "1,2,3,4,5"

    # AI Configuration
    AI_TEMPERATURE: float = 0.7
    AI_MAX_TOKENS: int = 500
    AI_TIMEOUT_SECONDS: int = 30
    AI_CONVERSATION_MEMORY: int = 10

    # Appointment Settings
    APPOINTMENT_MIN_DURATION_MINUTES: int = 15
    APPOINTMENT_MAX_DURATION_MINUTES: int = 120
    APPOINTMENT_DEFAULT_DURATION_MINUTES: int = 30
    APPOINTMENT_BUFFER_MINUTES: int = 5

    # Monitoring
    SENTRY_DSN: Optional[str] = None
    SENTRY_ENVIRONMENT: str = "production"

    # Analytics
    ENABLE_ANALYTICS: bool = False
    ANALYTICS_PROVIDER: Optional[str] = None
    ANALYTICS_KEY: Optional[str] = None


# Settings Singleton
settings = Settings()

# Callagent - KI-Telefonassistent

Ein intelligenter, multi-tenant-fähiger KI-Telefonassistent für Unternehmen.

## Features

- 📞 **Intelligente Anrufannahme** - Beantwortet Anrufe automatisch und natürlich
- 🗓️ **Terminverwaltung** - Macht Termine aus und synchronisiert mit Kalendersystemen
- 💬 **Fragenbehandlung** - Beantwortet häufige Fragen zu Produkten/Services
- 🏢 **Multi-Tenant** - Ein System für mehrere Firmen mit individuellen Konfigurationen
- 🔄 **Kalender-Sync** - Integration mit Google Calendar, Outlook, CalDAV
- 📝 **Anrufbeantworter** - Nimmt Nachrichten entgegen und transkribiert sie
- 🎯 **Anpassbar** - Jede Firma kann Antworten, Verfügbarkeit und Verhalten konfigurieren

## Architektur

```
┌─────────────┐
│   Anrufer   │
└──────┬──────┘
       │
       ▼
┌─────────────────┐
│  Twilio/Vonage  │ (Telefonie)
└────────┬────────┘
         │
         ▼
┌──────────────────────────────────────┐
│         Backend API (FastAPI)        │
│  ┌────────────────────────────────┐  │
│  │  Voice Stream Handler          │  │
│  └────────────┬───────────────────┘  │
│               │                      │
│      ┌────────┴────────┐            │
│      ▼                 ▼             │
│  ┌──────┐         ┌────────┐        │
│  │ STT  │         │  TTS   │        │
│  └──┬───┘         └───▲────┘        │
│     │                 │              │
│     └────────┬────────┘              │
│              ▼                       │
│     ┌─────────────────┐              │
│     │   AI Engine     │              │
│     │ (Claude/OpenAI) │              │
│     └────────┬────────┘              │
│              │                       │
│     ┌────────┴────────────┐          │
│     ▼                     ▼          │
│ ┌─────────┐       ┌──────────────┐  │
│ │Database │       │Calendar APIs │  │
│ └─────────┘       └──────────────┘  │
└──────────────────────────────────────┘
```

## Tech Stack

### Backend
- **Python 3.11+** - Programmiersprache
- **FastAPI** - Web Framework
- **SQLAlchemy** - ORM
- **PostgreSQL** - Datenbank
- **Redis** - Caching & Sessions

### Telefonie & AI
- **Twilio** - Telefonie-Provider
- **OpenAI Whisper** - Speech-to-Text
- **Anthropic Claude** / **OpenAI GPT-4** - Konversations-AI
- **ElevenLabs** / **Azure TTS** - Text-to-Speech

### Kalender-Integrationen
- **Google Calendar API**
- **Microsoft Graph API** (Outlook)
- **CalDAV** (Generic)

### Deployment
- **Docker** & **Docker Compose**
- **Nginx** - Reverse Proxy
- **Let's Encrypt** - SSL Certificates

## Projektstruktur

```
callagent/
├── backend/
│   ├── app/
│   │   ├── api/              # API Endpoints
│   │   ├── core/             # Konfiguration, Security
│   │   ├── models/           # Database Models
│   │   ├── schemas/          # Pydantic Schemas
│   │   ├── services/         # Business Logic
│   │   │   ├── ai/           # AI/LLM Integration
│   │   │   ├── calendar/     # Kalender-Sync
│   │   │   ├── phone/        # Twilio Integration
│   │   │   └── stt_tts/      # Speech Processing
│   │   └── main.py
│   ├── requirements.txt
│   └── Dockerfile
├── frontend/                 # (Optional) Admin Dashboard
│   ├── src/
│   ├── package.json
│   └── Dockerfile
├── docker-compose.yml
├── .env.example
└── README.md
```

## Installation & Setup

### 1. Voraussetzungen

- Python 3.11+
- PostgreSQL 15+
- Redis
- Docker & Docker Compose (optional)

### 2. Umgebungsvariablen

```bash
cp .env.example .env
# Bearbeiten Sie .env mit Ihren API-Keys
```

### 3. Installation

```bash
# Backend Dependencies
cd backend
pip install -r requirements.txt

# Database Setup
python -m alembic upgrade head

# Starten
uvicorn app.main:app --reload
```

### 4. Mit Docker

```bash
docker-compose up -d
```

## Konfiguration

### Firma hinzufügen

Jede Firma bekommt:
- **Eindeutige Telefonnummer** (Twilio)
- **AI-Konfiguration** (Persönlichkeit, Wissen, Prompts)
- **Kalender-Integration** (OAuth Credentials)
- **Öffnungszeiten** & **Verfügbarkeit**
- **Custom Workflows** (z.B. spezielle Terminlogik)

### API-Keys benötigt

- Twilio Account (SID + Auth Token)
- OpenAI API Key oder Anthropic API Key
- Google Cloud Project (für Calendar API)
- Microsoft Azure (für Outlook Integration)
- ElevenLabs API Key (optional für bessere Sprachqualität)

## Features im Detail

### 1. Anrufbehandlung
- Eingehende Anrufe werden automatisch angenommen
- STT konvertiert Sprache zu Text
- AI analysiert Anfrage und generiert Antwort
- TTS konvertiert Antwort zurück zu Sprache
- Echtzeit-Streaming für natürliche Konversation

### 2. Terminbuchung
- Prüft Verfügbarkeit im Kalender
- Schlägt freie Zeiten vor
- Bestätigt Termin mit Anrufer
- Erstellt Kalendereintrag automatisch
- Sendet Bestätigung per E-Mail/SMS

### 3. Multi-Tenant System
- Komplett isolierte Firmendaten
- Individuelle AI-Konfiguration pro Firma
- Separate Telefonnummern
- Eigene Kalender-Verbindungen
- Custom Branding & Antworten

### 4. Anrufbeantworter
- Nimmt Nachricht auf wenn gewünscht
- Transkribiert automatisch
- Speichert Audio + Text
- Benachrichtigt Firma per E-Mail
- Admin-Dashboard zur Verwaltung

## API Endpoints

### Telefonie
- `POST /api/v1/phone/incoming` - Webhook für eingehende Anrufe
- `POST /api/v1/phone/status` - Anrufstatus Updates
- `WS /api/v1/phone/stream` - Audio Stream für Echtzeit

### Firmen-Management
- `GET /api/v1/companies` - Liste aller Firmen
- `POST /api/v1/companies` - Neue Firma erstellen
- `PUT /api/v1/companies/{id}` - Firma aktualisieren
- `GET /api/v1/companies/{id}/config` - AI-Konfiguration

### Termine
- `GET /api/v1/appointments` - Alle Termine
- `POST /api/v1/appointments` - Termin erstellen
- `GET /api/v1/appointments/availability` - Verfügbare Zeiten

### Kalender
- `POST /api/v1/calendar/google/connect` - Google Calendar verbinden
- `POST /api/v1/calendar/outlook/connect` - Outlook verbinden
- `GET /api/v1/calendar/sync` - Manuelle Synchronisation

## Sicherheit

- JWT Authentication für API
- OAuth 2.0 für Kalender-Integrationen
- Verschlüsselte Datenspeicherung
- HTTPS/TLS für alle Verbindungen
- Rate Limiting
- Audit Logs für alle Aktionen

## Roadmap

- [x] Projekt-Setup
- [ ] Basic Twilio Integration
- [ ] AI Conversation Engine
- [ ] Kalender-Sync (Google)
- [ ] Multi-Tenant System
- [ ] Admin Dashboard
- [ ] Outlook Integration
- [ ] SMS Benachrichtigungen
- [ ] Analytics & Reporting
- [ ] Voicemail Management

## Lizenz

MIT

## Support

Bei Fragen oder Problemen erstellen Sie bitte ein Issue.

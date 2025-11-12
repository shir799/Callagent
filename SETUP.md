# Callagent - Setup Guide

Schritt-für-Schritt Anleitung zur Einrichtung des KI-Telefonassistenten.

## Voraussetzungen

Bevor Sie starten, benötigen Sie folgende Accounts und API-Keys:

### Pflicht:
- [ ] **Twilio Account** - https://www.twilio.com/
  - Account SID
  - Auth Token
  - Telefonnummer (können Sie in Twilio kaufen)

- [ ] **AI Provider** (mindestens einer):
  - **Anthropic Claude** - https://console.anthropic.com/
  - **OpenAI** - https://platform.openai.com/

- [ ] **PostgreSQL Datenbank** (oder nutzen Sie Docker)

### Optional:
- [ ] **Google Cloud** (für Calendar Integration)
- [ ] **Microsoft Azure** (für Outlook Integration)
- [ ] **ElevenLabs** (für bessere Text-to-Speech Qualität)
- [ ] **Deepgram** (alternative STT)

## Schritt 1: Repository klonen

```bash
git clone <your-repo-url>
cd Callagent
```

## Schritt 2: Umgebungsvariablen konfigurieren

```bash
# Kopiere Example Config
cp .env.example .env

# Bearbeite .env mit deinen API-Keys
nano .env  # oder vim, code, etc.
```

### Minimale Konfiguration (.env):

```env
# Application
SECRET_KEY=your-secure-secret-key-here
JWT_SECRET_KEY=your-jwt-secret-key-here

# Database
DATABASE_URL=postgresql://callagent:password@localhost:5432/callagent_db

# Twilio (WICHTIG!)
TWILIO_ACCOUNT_SID=ACxxxxxxxxxxxxxxxxxxxxx
TWILIO_AUTH_TOKEN=your_auth_token
TWILIO_PHONE_NUMBER=+4912345678
TWILIO_WEBHOOK_URL=https://your-domain.com/api/v1/phone/incoming

# AI Provider (mindestens einen)
ANTHROPIC_API_KEY=sk-ant-xxxxxxxxxxxxx
# ODER
OPENAI_API_KEY=sk-xxxxxxxxxxxxx
```

## Schritt 3: Installation

### Option A: Mit Docker (Empfohlen)

```bash
# Starte alle Services
docker-compose up -d

# Prüfe Logs
docker-compose logs -f backend
```

### Option B: Lokale Installation

```bash
# Python Virtual Environment
cd backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Dependencies installieren
pip install -r requirements.txt

# PostgreSQL muss laufen (separat installieren)
# Redis muss laufen (separat installieren)

# Datenbank initialisieren
python -c "from app.core.database import init_db; import asyncio; asyncio.run(init_db())"

# Server starten
uvicorn app.main:app --reload
```

## Schritt 4: Twilio konfigurieren

### 4.1 Webhook URLs einrichten

Gehen Sie zu Twilio Console → Phone Numbers → Ihre Nummer

**Voice & Fax → Configure With:**
- Webhooks, TwiML Bins, Functions, Studio, or Proxy

**A CALL COMES IN:**
- Webhook: `https://your-domain.com/api/v1/phone/incoming`
- Method: `HTTP POST`

**CALL STATUS CHANGES:**
- Webhook: `https://your-domain.com/api/v1/phone/status`
- Method: `HTTP POST`

### 4.2 ngrok für lokale Entwicklung

Wenn Sie lokal entwickeln:

```bash
# ngrok installieren: https://ngrok.com/
ngrok http 8000

# Nutze die ngrok URL in Twilio:
# https://xxxx-xx-xxx-xxx-xx.ngrok-free.app/api/v1/phone/incoming
```

## Schritt 5: Erste Firma erstellen

### API Call:

```bash
curl -X POST http://localhost:8000/api/v1/companies \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Meine Firma GmbH",
    "display_name": "Meine Firma",
    "email": "info@meinefirma.de",
    "phone": "+4912345678",
    "twilio_phone_number": "+4912345678",
    "knowledge_base": {
      "company_info": "Wir sind ein Software-Unternehmen spezialisiert auf KI-Lösungen.",
      "services": ["KI-Beratung", "Software-Entwicklung", "Cloud-Hosting"],
      "faq": [
        {
          "question": "Was sind Ihre Öffnungszeiten?",
          "answer": "Montag bis Freitag von 9 bis 17 Uhr"
        }
      ]
    }
  }'
```

### Oder Python:

```python
import requests

response = requests.post(
    "http://localhost:8000/api/v1/companies",
    json={
        "name": "Meine Firma GmbH",
        "display_name": "Meine Firma",
        "email": "info@meinefirma.de",
        "twilio_phone_number": "+4912345678",
        "knowledge_base": {
            "company_info": "Wir sind ein Software-Unternehmen.",
            "services": ["Service 1", "Service 2"],
            "faq": []
        }
    }
)

print(response.json())
```

## Schritt 6: System testen

### 6.1 Health Check

```bash
curl http://localhost:8000/health
```

### 6.2 Test Anruf

Rufen Sie Ihre Twilio-Nummer an und testen Sie den KI-Assistenten!

## Schritt 7: Konfiguration anpassen

### AI-Persönlichkeit ändern:

```bash
curl -X PUT http://localhost:8000/api/v1/companies/{company_id} \
  -H "Content-Type: application/json" \
  -d '{
    "ai_config": {
      "personality": "friendly",
      "custom_instructions": "Sprich immer sehr höflich und förmlich. Verwende Sie statt Du."
    }
  }'
```

### Geschäftszeiten anpassen:

```json
{
  "business_hours": {
    "timezone": "Europe/Berlin",
    "monday": {"enabled": true, "start": "08:00", "end": "18:00"},
    "tuesday": {"enabled": true, "start": "08:00", "end": "18:00"},
    "wednesday": {"enabled": true, "start": "08:00", "end": "18:00"},
    "thursday": {"enabled": true, "start": "08:00", "end": "18:00"},
    "friday": {"enabled": true, "start": "08:00", "end": "16:00"},
    "saturday": {"enabled": false},
    "sunday": {"enabled": false}
  }
}
```

## Erweiterte Features

### Kalender-Integration (Google)

1. Erstelle Google Cloud Project
2. Aktiviere Google Calendar API
3. Erstelle OAuth Credentials
4. Trage in .env ein:
   ```env
   GOOGLE_CLIENT_ID=your_client_id
   GOOGLE_CLIENT_SECRET=your_client_secret
   ```
5. Verbinde via API:
   ```bash
   curl -X POST http://localhost:8000/api/v1/calendar/google/connect
   ```

### SMS Benachrichtigungen

In Company Config:
```json
{
  "notification_config": {
    "sms": {
      "enabled": true,
      "recipients": ["+4912345678"],
      "events": ["missed_call", "new_appointment"]
    }
  }
}
```

## Troubleshooting

### Problem: Anrufe kommen nicht an

✅ Prüfen:
- Twilio Webhook URL korrekt?
- Server erreichbar von außen? (ngrok für lokal)
- Twilio Logs checken: https://console.twilio.com/logs

### Problem: AI antwortet nicht

✅ Prüfen:
- API Keys korrekt in .env?
- Logs checken: `docker-compose logs -f backend`
- Company korrekt erstellt?

### Problem: Datenbank Fehler

✅ Prüfen:
- PostgreSQL läuft?
- DATABASE_URL korrekt?
- Initialisierung durchgeführt?

## Monitoring & Logs

```bash
# Docker Logs
docker-compose logs -f backend

# Logs Datei
tail -f logs/callagent.log

# Datenbank checken
docker exec -it callagent_db psql -U callagent -d callagent_db
```

## Produktiv-Deployment

### Wichtige Schritte:

1. **SSL Zertifikat** (Let's Encrypt)
2. **SECRET_KEY** ändern (stark, zufällig)
3. **DEBUG=False** setzen
4. **Firewall** konfigurieren
5. **Backup** für Datenbank einrichten
6. **Monitoring** aktivieren (Sentry)

### Nginx SSL Config:

```bash
# Installiere Certbot
sudo apt-get install certbot python3-certbot-nginx

# Hole Zertifikat
sudo certbot --nginx -d your-domain.com
```

## Support

Bei Problemen:
- Logs prüfen
- GitHub Issues: [Link]
- Twilio Docs: https://www.twilio.com/docs
- Anthropic Docs: https://docs.anthropic.com

## Nächste Schritte

- [ ] Mehrere Firmen anlegen
- [ ] Kalender-Integration einrichten
- [ ] SMS Benachrichtigungen aktivieren
- [ ] Custom Workflows definieren
- [ ] Analytics Dashboard erstellen
- [ ] Voicemail-to-Email einrichten

Viel Erfolg mit Ihrem KI-Telefonassistenten! 🤖📞

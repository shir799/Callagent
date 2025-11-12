# Callagent - Kostenkalkulation

Übersicht über alle anfallenden Kosten für den Betrieb des KI-Telefonassistenten.

## Monatliche Grundkosten

### Twilio (Telefonie)
- **Telefonnummer**: ~1-5€/Monat (je nach Land)
  - USA: $1/Monat
  - Deutschland: ~5€/Monat
  - Toll-free: $2-3/Monat

- **Eingehende Anrufe**: $0.0085/Minute
- **Ausgehende Anrufe**: $0.013/Minute
- **SMS**: $0.075/SMS
- **Recording**: $0.0025/Minute
- **Transcription**: $0.05/Minute

**Beispielrechnung (100 Anrufe/Monat, Ø 3 Min):**
```
Telefonnummer:     5€
300 Min incoming:  2.55€
Recording:         0.75€
Transcription:     15€
GESAMT:           ~23€/Monat
```

### AI/LLM Kosten

#### Anthropic Claude (Empfohlen)
**Claude 3.5 Sonnet:**
- Input: $3 / 1M Tokens
- Output: $15 / 1M Tokens

**Beispielrechnung (100 Gespräche à 1000 Tokens):**
```
Input:  100k Tokens = $0.30
Output: 50k Tokens  = $0.75
GESAMT:             $1.05
```

#### OpenAI
**GPT-4 Turbo:**
- Input: $10 / 1M Tokens
- Output: $30 / 1M Tokens

**GPT-4o (günstiger):**
- Input: $5 / 1M Tokens
- Output: $15 / 1M Tokens

### Speech-to-Text

#### OpenAI Whisper (Empfohlen)
- $0.006 / Minute

**100 Anrufe à 3 Min:**
```
300 Minuten × $0.006 = $1.80/Monat
```

#### Deepgram (Alternative)
- $0.0043 / Minute (günstiger)
- Echtzeit: $0.0059 / Minute

### Text-to-Speech

#### ElevenLabs (Beste Qualität)
- Starter: $5/Monat (30k Characters)
- Creator: $22/Monat (100k Characters)
- Pro: $99/Monat (500k Characters)

#### Azure TTS (Günstiger)
- $4 / 1M Characters
- Neural Voices: $16 / 1M Characters

#### OpenAI TTS (Alternativ)
- TTS: $15 / 1M Characters
- TTS HD: $30 / 1M Characters

### Hosting

#### Minimal Setup (Docker)
**DigitalOcean / Hetzner:**
- VPS (2 vCPU, 4GB RAM): ~10-15€/Monat
- PostgreSQL Managed: ~15€/Monat
- Redis: kostenlos (selbst hosten)

**AWS EC2:**
- t3.medium: ~$30/Monat
- RDS PostgreSQL: ~$15/Monat
- ElastiCache Redis: ~$15/Monat

#### Enterprise Setup
- Load Balancer: ~$20/Monat
- Mehrere Instanzen: ~$100-300/Monat
- Backup/Storage: ~$5-20/Monat

## Gesamt-Kostenschätzung

### Kleines Setup (1 Firma, ~100 Anrufe/Monat)

| Service | Kosten |
|---------|--------|
| Twilio (Telefonie) | 23€ |
| Claude API | 1€ |
| Whisper STT | 2€ |
| ElevenLabs TTS | 5€ |
| VPS Hosting | 15€ |
| **GESAMT** | **~46€/Monat** |

### Mittleres Setup (5-10 Firmen, ~500 Anrufe/Monat)

| Service | Kosten |
|---------|--------|
| Twilio (5 Nummern) | 115€ |
| Claude API | 5€ |
| Whisper STT | 9€ |
| ElevenLabs Pro | 22€ |
| Managed Hosting | 50€ |
| **GESAMT** | **~201€/Monat** |

### Enterprise Setup (50+ Firmen, 5000+ Anrufe/Monat)

| Service | Kosten |
|---------|--------|
| Twilio (50 Nummern) | 1150€ |
| Claude API | 50€ |
| Whisper STT | 90€ |
| ElevenLabs Enterprise | Custom |
| Cloud Infrastructure | 300-500€ |
| **GESAMT** | **~1600-2000€/Monat** |

## Kosten pro Anruf

**Durchschnittlicher 3-Minuten Anruf:**

| Component | Kosten |
|-----------|--------|
| Twilio Incoming | $0.026 |
| Twilio Recording | $0.008 |
| Twilio Transcription | $0.15 |
| Whisper STT | $0.018 |
| Claude AI (~2k tokens) | $0.02 |
| TTS (~500 chars) | $0.008 |
| **TOTAL** | **~$0.23 (0.21€)** |

## Kostenoptimierung

### Tipps zur Kostenreduktion:

1. **TTS Caching**
   - Häufige Antworten cachen
   - Ersparnis: bis zu 70% TTS Kosten

2. **Günstigere AI Models**
   - Claude Haiku statt Sonnet: -80%
   - GPT-3.5 statt GPT-4: -90%

3. **Transcription nur bei Bedarf**
   - Nur für Voicemail
   - Whisper statt Twilio: -90%

4. **Regionale Telefonnummern**
   - Lokale statt internationale Nummern
   - Ersparnis: 50-80%

5. **Volume Discounts**
   - Twilio: Ab 100k Min/Monat
   - Anthropic: Enterprise Pricing
   - Deepgram: Volume Discounts

## Preismodelle für Endkunden

### Paket 1: Basic
**29€/Monat**
- 1 Telefonnummer
- 50 Anrufe inkl.
- Basic AI (Haiku)
- Email Support
- **Marge: ~10€**

### Paket 2: Professional
**99€/Monat**
- 1 Telefonnummer
- 200 Anrufe inkl.
- Premium AI (Sonnet)
- Kalender-Integration
- Priority Support
- **Marge: ~40€**

### Paket 3: Enterprise
**299€/Monat**
- 3 Telefonnummern
- 1000 Anrufe inkl.
- Custom AI Training
- Alle Integrationen
- 24/7 Support
- **Marge: ~100€**

### Pay-per-Use
**0,50€ pro Anruf** (ab 50 Anrufe)
- Keine Grundgebühr
- Flexibel skalierbar
- **Marge: ~0,30€/Anruf**

## ROI Beispiel

### Vergleich: Manuell vs. KI-Assistent

**Traditionelle Lösung:**
- Teilzeit-Rezeptionist (20h/Woche): 1200€/Monat
- Bürokosten: 200€/Monat
- **GESAMT: 1400€/Monat**

**Callagent Lösung:**
- Professional Paket: 99€/Monat
- **Ersparnis: 1301€/Monat (93%)**

**Break-Even:**
Nach dem ersten Monat amortisiert!

## Zusätzliche Kosten (Optional)

### Integrationen
- Google Workspace: ab 5€/User/Monat
- Microsoft 365: ab 4€/User/Monat
- CRM Integration: individuell

### Entwicklung/Support
- Custom Features: 80-120€/Stunde
- Support-Vertrag: ab 200€/Monat
- Training/Onboarding: 500-1000€ einmalig

### Monitoring/Analytics
- Sentry: ab $26/Monat
- DataDog: ab $15/Host/Monat
- Analytics Platform: ab $50/Monat

## Kostenkontrolle

### Empfohlene Limits:

```env
# In .env setzen
MAX_CALL_DURATION_MINUTES=15  # Stoppt nach 15 Min
MAX_DAILY_CALLS=1000          # Max 1000 Anrufe/Tag
RATE_LIMIT_PER_MINUTE=10      # Max 10 Anrufe/Min

# Twilio Limits
# Setze Spending Limits in Twilio Console
# Alert bei 80% Budget erreicht
```

### Monitoring Dashboard

Überwache in Echtzeit:
- ✅ Twilio Kosten (täglich)
- ✅ AI Token Usage
- ✅ TTS Character Count
- ✅ Storage Usage
- ✅ Bandwidth

### Alerts einrichten

```python
# Budget Alert wenn > 100€/Tag
if daily_cost > 100:
    send_alert_email()

# Rate Limiting bei ungewöhnlicher Aktivität
if calls_per_minute > 50:
    enable_rate_limit()
```

## Zusammenfassung

**Für 1 Firma mit moderatem Traffic (100-200 Anrufe/Monat):**
- Kosten: ~50-80€/Monat
- Empfohlenes Pricing: 99€/Monat
- **Profitabel ab 1 Kunde**

**Für SaaS-Modell mit 10 Kunden:**
- Kosten: ~200€/Monat
- Einnahmen: 990€/Monat (10 × 99€)
- **Profit: 790€/Monat**

**Skalierung auf 100 Kunden:**
- Kosten: ~1000€/Monat (mit Rabatten)
- Einnahmen: 9900€/Monat
- **Profit: 8900€/Monat**

---

**Hinweis:** Alle Preise sind Richtwerte und können variieren. Aktuelle Preise bei Anbietern prüfen.

**Stand:** 2024
**Währung:** EUR (1$ ≈ 0.92€)

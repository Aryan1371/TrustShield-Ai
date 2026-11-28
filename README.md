# TrustShield AI

**TrustShield AI** is a full-stack cybersecurity and anti-fraud platform designed to help everyday users detect scams, phishing links, fraudulent payment/chat screenshots, and viral fake news in real time.

## Features

- **Multi-Tab Threat Scanners**:
  - **Message Scanner**: Dual-mode (bilingual English + Hindi regex heuristics + optional Gemini/OpenAI LLM) analysis for SMS, WhatsApp, and Telegram scams.
  - **URL / Phishing Checker**: Structural heuristics (IP host, Punycode, suspicious TLDs, brand typosquatting, deep subdomains) + optional Google Safe Browsing v4.
  - **Screenshot OCR Scanner**: Pillow validation + PyTesseract OCR with fallback handling, feeding extracted text into the threat engine.
  - **Fake News & Hoax Verifier**: Viral hoax pattern matching + Wikipedia OpenSearch + DuckDuckGo Instant Answers.
- **Explainable Risk Reports & PDF Export**: Animated circular risk gauge, highlighted trigger phrases, bilingual recommendations, and server-side ReportLab PDF audit reports.
- **Bilingual UI (English + हिन्दी)**: Instant navbar language toggle.
- **Scam Awareness Quiz**: Interactive category/difficulty-filtered quizzes with scoring, explanations, and cyber badges.
- **Community Incident Reporting**: Multipart form with bounded streaming screenshot uploads (`uploads/reports/`), path-traversal guards, tracking IDs (`TSA-REP-XXXXXXXX`), and status tracking.
- **Verified Scam Alerts**: Pre-seeded advisories (Digital Arrest, UPI QR Scam, Electricity Bill SMS, Fake APK, Part-Time Job Scam, Customer Care Fraud, Pig Butchering).
- **Admin Command Center**: Recharts analytics, user role management, community report moderation queue, and audit logs.
- **Floating AI Chatbot**: Bilingual safety assistant with quick prompts and National Cyber Helpline **1930** guidance.
- **Chrome Manifest V3 Extension**: Real-time active tab URL scanner in `browser-extension/`.

## Quick Start

```bash
cd TrustShield-Ai
chmod +x start.sh
./start.sh
```

Once started:
- **Website (Frontend)**: `http://localhost:5173`
- **Backend API**: `http://localhost:8000`
- **API Swagger Docs**: `http://localhost:8000/docs`

### Bootstrap First Administrator (Optional)

```bash
cd TrustShield-Ai/backend
source venv/bin/activate
python bootstrap_admin.py --email admin@trustshield.ai --name "Admin" --password "YourStrongPassword"
```

### Chrome Extension

1. Open `chrome://extensions/` in Google Chrome.
2. Enable **Developer mode**.
3. Click **Load unpacked** and select `TrustShield-Ai/browser-extension`.

import os
import re
from typing import List, Dict, Any, Tuple

# Comprehensive Threat Pattern Dictionaries for English and Hindi / Hinglish
PATTERNS = {
    "digital_arrest": {
        "weight": 40,
        "category": "Digital Arrest / Law Enforcement Impersonation",
        "patterns": [
            r"\b(digital\s+arrest)\b",
            r"\b(cbi|enforcement\s+directorate|mumbai\s+police|cyber\s+crime\s+cell|narcotics\s+control\s+bureau|ncb)\b",
            r"\b(arrest\s+warrant|money\s+laundering\s+case|illegal\s+parcel|intercepted\s+package)\b",
            r"\b(skype\s+video\s+call|stay\s+on\s+call|supreme\s+court\s+notice)\b",
            r"(डिजिटल\s*अरेस्ट|सीबीआई|पुलिस|गिरफ्तारी|वारंट|अवैध\s*पार्सल)"
        ],
        "warning_en": "Mentions fake law enforcement or 'Digital Arrest' intimidation.",
        "warning_hi": "कानून प्रवर्तन एजेंसी या 'डिजिटल अरेस्ट' की फर्जी धमकी दी गई है।"
    },
    "upi_qr_fraud": {
        "weight": 35,
        "category": "UPI & QR Code Payment Fraud",
        "patterns": [
            r"\b(scan\s+(?:this\s+)?qr(?:\s+code)?\s+to\s+receive)\b",
            r"\b(enter\s+(?:your\s+)?(?:upi\s+)?pin\s+to\s+(?:receive|accept|get|claim))\b",
            r"\b(qr\s+code\s+bhej\s+raha\s+hu|pin\s+daalo\s+paise\s+milenge)\b",
            r"\b(collect\s+request|accept\s+payment\s+request)\b",
            r"(क्यूआर\s*कोड\s*स्कैन\s*करके\s*पैसे\s*पाएं|पिन\s*दर्ज\s*करें|पैसे\s*प्राप्त\s*करने\s*के\s*लिए)"
        ],
        "warning_en": "Requests UPI PIN entry or QR scan to receive funds (Classic reverse charge fraud).",
        "warning_hi": "पैसे प्राप्त करने के लिए क्यूआर कोड स्कैन करने या यूपीआई पिन डालने को कहा गया है।"
    },
    "electricity_smishing": {
        "weight": 35,
        "category": "Electricity / Utility Disconnection Smishing",
        "patterns": [
            r"\b(electricity\s+(?:power\s+)?(?:will\s+be\s+)?disconnected\s+(?:tonight|today))\b",
            r"\b(previous\s+month\s+bill\s+not\s+updated|power\s+office)\b",
            r"\b(contact\s+electricity\s+officer|contact\s+officer)\b",
            r"\b(bijli\s+bill|bijli\s+cut\s+jayegi|power\s+cut)\b",
            r"(बिजली\s*का\s*बिल|बिजली\s*काट\s*दी\s*जाएगी|आज\s*रात\s*बिजली\s*बंद)"
        ],
        "warning_en": "Disconnection threat pretending to be power utility from personal number.",
        "warning_hi": "बिजली विभाग के नाम पर कनेक्शन काटने की तत्काल धमकी।"
    },
    "kyc_bank_phishing": {
        "weight": 30,
        "category": "Banking KYC & Account Suspension Phishing",
        "patterns": [
            r"\b(pan\s+card\s+update|aadhaar\s+link|kyc\s+(?:is\s+)?expired|kyc\s+suspended)\b",
            r"\b(account\s+will\s+be\s+blocked|account\s+deactivated|card\s+blocked)\b",
            r"\b(yono\s+account|sbi\s+rewards|hdfc\s+netbanking\s+blocked|icici\s+alert)\b",
            r"\b(share\s+(?:your\s+)?otp|cvv|netbanking\s+password|atm\s+pin)\b",
            r"(केवाईसी\s*अपडेट|खाता\s*बंद\s*हो\s*जाएगा|ओटीपी\s*शेयर|पैन\s*कार्ड\s*लिंक)"
        ],
        "warning_en": "Threatens bank/account deactivation to solicit credentials or OTP.",
        "warning_hi": "बैंक खाता बंद होने का डर दिखाकर केवाईसी या ओटीपी मांगने का प्रयास।"
    },
    "task_job_ponzi": {
        "weight": 30,
        "category": "Part-Time Task & Ponzi Scam",
        "patterns": [
            r"\b(part[-\s]?time\s+job|work\s+from\s+home)\b",
            r"\b(like\s+youtube\s+videos|rate\s+google\s+maps|review\s+hotels)\b",
            r"\b(daily\s+(?:earn\s+)?(?:rs\.?|inr)\s*[0-9]{3,6}|earn\s+5000\s+daily)\b",
            r"\b(telegram\s+(?:group|channel|task)|prepaid\s+task|vip\s+task)\b",
            r"(घर\s*बैठे\s*कमाएं|यूट्यूब\s*लाइक|टेलीग्राम\s*टास्क|पार्ट\s*टाइम\s*जॉब)"
        ],
        "warning_en": "High return promise for trivial online tasks (Prepaid task scam).",
        "warning_hi": "आसान काम (यूट्यूब लाइक/रिव्यू) के नाम पर भारी कमाई का झांसा।"
    },
    "malicious_apk": {
        "weight": 35,
        "category": "Malicious Android APK Distribution",
        "patterns": [
            r"\b([a-zA-Z0-9_\-\.]+\.apk)\b",
            r"\b(install\s+this\s+app|download\s+apk|unknown\s+sources)\b",
            r"\b(anydesk|teamviewer|rustdesk|quicksupport)\b",
            r"(एपीके\s*फाइल|ऐप\s*डाउनलोड\s*करें|एनीडेस्क)"
        ],
        "warning_en": "Prompts downloading unknown APK or remote control tool (AnyDesk/RustDesk).",
        "warning_hi": "अज्ञात .APK फाइल या एनीडेस्क रिमोट कंट्रोल टूल डाउनलोड करने का आग्रह।"
    },
    "lottery_prize_scam": {
        "weight": 25,
        "category": "Lottery & Prize Advance Fee Fraud",
        "patterns": [
            r"\b(kbc\s+lottery|kaun\s+banega\s+crorepati|won\s+25\s+lakh|won\s+a\s+car)\b",
            r"\b(congratulations\s+you\s+have\s+won|lucky\s+winner|claim\s+your\s+prize)\b",
            r"\b(processing\s+fee|tax\s+deposit|customs\s+clearance\s+charge)\b",
            r"(केबीसी\s*लॉटरी|२५\s*लाख|लकी\s*विजेता|इनाम\s*जीतें)"
        ],
        "warning_en": "Unsolicited lottery or prize reward demanding fee advance.",
        "warning_hi": "फर्जी लॉटरी या भारी नकद इनाम का लालच देकर टैक्स/फीस मांगने का प्रयास।"
    },
    "extreme_urgency": {
        "weight": 20,
        "category": "Artificial Urgency & Coercion",
        "patterns": [
            r"\b(immediately|within\s+24\s+hours|urgent|action\s+required|last\s+chance|before\s+midnight)\b",
            r"\b(turant|aaj\s+hi|jaldi\s+kare|abhyi\s+kare)\b",
            r"(तुरंत\s*करें|अंतिम\s*चेतावनी|२४\s*घंटे\s*के\s*भीतर|जल्दी\s*करें)"
        ],
        "warning_en": "High psychological urgency designed to bypass logical deliberation.",
        "warning_hi": "जल्दबाजी और डर पैदा करने वाले शब्दों का अत्यधिक उपयोग।"
    }
}


def analyze_text_heuristics(text: str) -> Dict[str, Any]:
    """
    Evaluates message text using robust bilingual threat signature matching.
    Calculates composite risk score and generates structured explainability artifacts.
    """
    total_score = 0
    matched_flags: List[str] = []
    matched_flags_hi: List[str] = []
    highlighted_phrases: List[str] = []
    detected_categories: List[str] = []

    clean_text = text.strip()
    lower_text = clean_text.lower()

    for key, data in PATTERNS.items():
        category_matched = False
        for pat in data["patterns"]:
            matches = re.findall(pat, lower_text, re.IGNORECASE)
            if matches:
                category_matched = True
                for m in matches:
                    matched_str = m if isinstance(m, str) else m[0]
                    if matched_str and matched_str not in highlighted_phrases:
                        highlighted_phrases.append(matched_str)

        if category_matched:
            total_score += data["weight"]
            matched_flags.append(data["warning_en"])
            matched_flags_hi.append(data["warning_hi"])
            detected_categories.append(data["category"])

    # Link / URL detection in message adds context
    urls = re.findall(r"https?://[^\s]+|bit\.ly/[^\s]+|t\.me/[^\s]+", text)
    if urls:
        total_score += 15
        matched_flags.append(f"Contains {len(urls)} external web link(s) or shortener(s).")
        matched_flags_hi.append(f"संदेश में {len(urls)} बाहरी लिंक या यूआरएल शामिल हैं।")

    # Phone numbers or WhatsApp mentions
    phones = re.findall(r"(?:\+91[\-\s]?)?[6-9]\d{9}", text)
    if phones and ("call" in lower_text or "contact" in lower_text or "संपर्क" in text):
        total_score += 10
        matched_flags.append("Directs victim to call an unofficial personal mobile number.")
        matched_flags_hi.append("अनधिकृत व्यक्तिगत मोबाइल नंबर पर कॉल करने का निर्देश है।")

    # Clamp risk score to 0 - 100
    risk_score = min(max(total_score, 0), 100)

    # Risk level threshold
    if risk_score >= 70:
        risk_level = "high"
    elif risk_score >= 36:
        risk_level = "medium"
    else:
        risk_level = "low"

    primary_category = detected_categories[0] if detected_categories else "Legitimate / Low Suspicion"

    # Construct explainable narratives
    if risk_level == "high":
        explanation_en = (
            f"High danger detected. This message exhibits critical signatures of '{primary_category}'. "
            "It utilizes artificial panic, credential harvesting, or fraudulent payment redirection. "
            "Do NOT click any links, dial the numbers, or install any attachments."
        )
        explanation_hi = (
            f"गंभीर खतरा पाया गया! इस संदेश में '{primary_category}' के स्पष्ट लक्षण हैं। "
            "यह डर पैदा करके आपसे पैसे ठगने या बैंक विवरण चुराने का प्रयास है। "
            "किसी भी लिंक पर क्लिक न करें और न ही दिए गए नंबर पर कॉल करें।"
        )
        recommendations_en = [
            "Never share OTP, passwords, UPI PIN, or bank card CVV with anyone.",
            "Do not install any .apk files or screen sharing apps (AnyDesk, TeamViewer).",
            "Block the sender immediately on SMS or WhatsApp.",
            "Report fraudulent numbers to the National Cyber Crime Helpline: 1930."
        ]
        recommendations_hi = [
            "किसी के साथ भी अपना ओटीपी, यूपीआई पिन या बैंक विवरण साझा न करें।",
            "व्हाट्सएप पर भेजी गई किसी भी .apk फाइल या एनीडेस्क ऐप को इंस्टॉल न करें।",
            "प्रेषक को तुरंत ब्लॉक करें।",
            "साइबर हेल्पलाइन 1930 पर तुरंत कॉल करके शिकायत दर्ज कराएं।"
        ]
    elif risk_level == "medium":
        explanation_en = (
            f"Caution advised. This message contains suspicious elements consistent with '{primary_category}'. "
            "Verify the authenticity independently through official bank or service provider applications."
        )
        explanation_hi = (
            f"सावधानी बरतें। इस संदेश में संदिग्ध संकेत मिले हैं जो '{primary_category}' की ओर इशारा करते हैं। "
            "संदेश पर सीधे विश्वास करने के बजाय संबंधित बैंक या कंपनी की आधिकारिक वेबसाइट से पुष्टि करें।"
        )
        recommendations_en = [
            "Cross-verify the request via the official customer support app.",
            "Inspect any embedded URL carefully for deceptive domain names.",
            "Never make test payments or scan QR codes requested by strangers."
        ]
        recommendations_hi = [
            "आधिकारिक ऐप या वेबसाइट के जरिए ही किसी भी जानकारी की पुष्टि करें।",
            "संदिग्ध लिंक पर क्लिक न करें।",
            "किसी अनजान व्यक्ति के कहने पर पैसे ट्रांसफर या क्यूआर स्कैन न करें।"
        ]
    else:
        explanation_en = (
            "No aggressive fraud signatures were identified. The message appears to be routine communication or low risk. "
            "However, always stay vigilant regarding unexpected requests for financial transfers."
        )
        explanation_hi = (
            "इस संदेश में कोई सीधा साइबर फ्रॉड या धोखाधड़ी का संकेत नहीं मिला है। "
            "फिर भी किसी भी अज्ञात वित्तीय लेनदेन या व्यक्तिगत जानकारी साझा करने से पहले सावधान रहें।"
        )
        recommendations_en = [
            "Standard security best practice: Keep your login passwords confidential.",
            "Ensure two-factor authentication (2FA) is enabled on all your critical accounts."
        ]
        recommendations_hi = [
            "हमेशा अपने महत्वपूर्ण खातों पर टू-फैक्टर ऑथेंटिकेशन (2FA) चालू रखें।",
            "किसी भी अनजान लिंक को खोलने से पहले सावधानी बरतें।"
        ]

    confidence = 0.94 if (matched_flags and risk_level != "low") else (0.88 if risk_level == "low" else 0.85)

    return {
        "risk_score": risk_score,
        "risk_level": risk_level,
        "threat_category": primary_category,
        "detected_threats": matched_flags if matched_flags else ["No overt threat patterns identified."],
        "detected_threats_hi": matched_flags_hi if matched_flags_hi else ["कोई सीधा खतरा नहीं मिला।"],
        "highlighted_phrases": highlighted_phrases[:10],
        "explanation": explanation_en,
        "explanation_hi": explanation_hi,
        "recommendations": recommendations_en,
        "recommendations_hi": recommendations_hi,
        "confidence_score": confidence,
        "disclaimer": "TrustShield AI provides probabilistic risk indicators based on threat patterns. Never rely on 100% guarantees. In case of financial fraud, immediately call 1930 or visit cybercrime.gov.in."
    }


async def analyze_message_content(text: str) -> Dict[str, Any]:
    """
    Dual-mode orchestrator:
    1. First runs rule-based heuristic engine.
    2. If external LLM key is configured (Gemini / OpenAI), synthesizes insights without overriding strict security flags.
    3. Always returns standard schema.
    """
    result = analyze_text_heuristics(text)

    # Optional Gemini / OpenAI integration if configured
    gemini_key = os.getenv("GEMINI_API_KEY", "").strip()
    openai_key = os.getenv("OPENAI_API_KEY", "").strip()

    if gemini_key:
        try:
            import httpx
            prompt = (
                f"Analyze this suspicious message for cybersecurity/fraud threats:\n'{text}'\n"
                f"Existing heuristic score: {result['risk_score']}/100. "
                "Provide a brief one-sentence expert insight."
            )
            async with httpx.AsyncClient(timeout=5.0) as client:
                url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-1.5-flash:generateContent?key={gemini_key}"
                payload = {
                    "contents": [{"parts": [{"text": prompt}]}]
                }
                resp = await client.post(url, json=payload)
                if resp.status_code == 200:
                    data = resp.json()
                    ai_text = data.get("candidates", [{}])[0].get("content", {}).get("parts", [{}])[0].get("text", "")
                    if ai_text:
                        result["ai_synthesized_insight"] = ai_text.strip()
        except Exception as e:
            # Silently fallback to heuristic engine
            pass

    return result


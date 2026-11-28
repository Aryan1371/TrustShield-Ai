import os
from typing import Dict, Any, List
from fastapi import APIRouter
import httpx

from schemas.analysis import ChatbotRequest, ChatbotResponse

router = APIRouter(tags=["Cybersecurity Chatbot"])

KB_RESPONSES = [
    {
        "keywords": ["1930", "helpline", "complaint", "report", "police", "fir", "portal", "shikayat", "शिकायत"],
        "reply_en": (
            "To report online financial fraud or cybercrime in India:\n\n"
            "1. **National Cyber Helpline 1930**: Dial 1930 IMMEDIATELY. Reporting within the 'Golden Hour' (first 2-3 hours) enables law enforcement to freeze the fraudulent bank accounts and recover your funds.\n"
            "2. **Official Portal**: Lodge a formal complaint at https://cybercrime.gov.in.\n"
            "3. **Bank Notification**: Call your bank's official emergency fraud number to block your debit/credit card and internet banking immediately."
        ),
        "reply_hi": (
            "साइबर धोखाधड़ी की शिकायत दर्ज करने के लिए:\n\n"
            "1. **राष्ट्रीय साइबर हेल्पलाइन 1930**: तुरंत 1930 डायल करें। घटना के शुरुआती 2-3 घंटों (गोल्डन ऑवर) के भीतर शिकायत करने पर पुलिस फ्रॉड खाते को फ्रीज कर आपके पैसे वापस करा सकती है।\n"
            "2. **आधिकारिक पोर्टल**: https://cybercrime.gov.in पर औपचारिक एफआईआर (FIR) दर्ज करें।\n"
            "3. **बैंक को सूचित करें**: अपने बैंक के आपातकालीन नंबर पर कॉल करके अपना खाता/कार्ड तुरंत ब्लॉक करवाएं।"
        ),
        "suggestions": ["What is Digital Arrest?", "UPI money sent by mistake", "How to file on cybercrime.gov.in?"]
    },
    {
        "keywords": ["digital arrest", "skype", "cbi", "police video call", "customs", "arrest warrant", "डिजिटल अरेस्ट"],
        "reply_en": (
            "🚨 **CRITICAL NOTICE: Digital Arrest is 100% a SCAM!**\n\n"
            "• **No Legal Provision**: Indian laws have NO concept of 'Digital Arrest'.\n"
            "• Law enforcement agencies (CBI, ED, Police, NIA, Customs) **NEVER** arrest or interrogate citizens over Skype, WhatsApp, or video calls.\n"
            "• Police will **NEVER** ask you to transfer funds to any 'reserve clearing account' or 'verification account'.\n\n"
            "**What to do right now:**\n"
            "1. Immediately disconnect the call.\n"
            "2. Do not transfer any money.\n"
            "3. Report the phone number to 1930 and cybercrime.gov.in."
        ),
        "reply_hi": (
            "🚨 **सावधान: 'डिजिटल अरेस्ट' पूरी तरह से एक फ्रॉड (धोखाधड़ी) है!**\n\n"
            "• भारतीय कानून में 'डिजिटल अरेस्ट' नाम का कोई प्रावधान नहीं है।\n"
            "• पुलिस, सीबीआई, नारकोटिक्स या कस्टम्स कभी भी व्हाट्सएप या स्काइप वीडियो कॉल पर गिरफ्तारी नहीं करते।\n"
            "• कोई भी सरकारी एजेंसी आपसे किसी खाते में पैसे ट्रांसफर करने को नहीं कहती।\n\n"
            "**तुरंत क्या करें:**\n"
            "1. कॉल तुरंत काट दें।\n"
            "2. एक भी रुपया ट्रांसफर न करें।\n"
            "3. साइबर हेल्पलाइन 1930 पर तुरंत सूचना दें।"
        ),
        "suggestions": ["How to report to 1930?", "What if I already paid?", "Is Skype arrest real?"]
    },
    {
        "keywords": ["upi", "qr", "qr code", "wrong account", "olx", "pin to receive", "क्यूआर"],
        "reply_en": (
            "⚠️ **UPI & QR Code Golden Rule:**\n\n"
            "• **You NEVER enter your UPI PIN to RECEIVE money.**\n"
            "• Entering your UPI PIN or scanning a QR code ALWAYS transfers money OUT of your bank account.\n\n"
            "**If money was deducted fraudulently:**\n"
            "1. Open your UPI app (PhonePe, GPay, Paytm) and select the transaction -> Click 'Raise Dispute / Report Fraud'.\n"
            "2. Dial 1930 immediately with the Transaction UTR number.\n"
            "3. Inform your bank branch to flag the beneficiary UPI ID."
        ),
        "reply_hi": (
            "⚠️ **यूपीआई और क्यूआर कोड का सबसे महत्वपूर्ण नियम:**\n\n"
            "• **पैसे प्राप्त करने के लिए कभी भी UPI PIN डालने की आवश्यकता नहीं होती!**\n"
            "• यूपीआई पिन डालने या क्यूआर कोड स्कैन करने से आपके खाते से पैसे कटते हैं, आते नहीं।\n\n"
            "**यदि धोखाधड़ी से पैसे कट गए हैं:**\n"
            "1. अपने यूपीआई ऐप (GPay/PhonePe/Paytm) में जाकर उस लेनदेन पर 'Report Fraud' करें।\n"
            "2. यूटीआर (UTR) नंबर के साथ तुरंत 1930 पर कॉल करें।\n"
            "3. अपने बैंक को कॉल करके फ्रॉड खाते की सूचना दें।"
        ),
        "suggestions": ["How to find UTR number?", "Report UPI fraud on 1930", "How to block UPI?"]
    },
    {
        "keywords": ["electricity", "power", "bijli", "bill", "cut", "disconnect", "बिजली"],
        "reply_en": (
            "⚡ **Electricity Disconnection SMS Scam Alert:**\n\n"
            "• Genuine electricity distribution boards (BESCOM, MSEB, TNEB, Tata Power, etc.) **NEVER** send power cut warnings from personal 10-digit mobile numbers.\n"
            "• Scammers tell you to call an 'officer' and install **AnyDesk** or **QuickSupport** to steal your netbanking credentials.\n\n"
            "**Action Steps:**\n"
            "1. Check your real bill status ONLY on the official DISCOM portal or electricity bill.\n"
            "2. Never call personal mobile numbers given in SMS.\n"
            "3. Never install remote screen sharing software."
        ),
        "reply_hi": (
            "⚡ **बिजली बिल डिस्कनेक्शन एसएमएस फ्रॉड:**\n\n"
            "• सरकारी बिजली विभाग कभी भी किसी व्यक्तिगत 10-अंकों वाले मोबाइल नंबर से बिजली काटने की धमकी नहीं भेजता।\n"
            "• ठग आपको किसी 'अधिकारी' को कॉल करने और AnyDesk या TeamViewer ऐप डाउनलोड करने को कहते हैं ताकि आपका बैंक खाता खाली कर सकें।\n\n"
            "**सुरक्षा उपाय:**\n"
            "1. अपने बिजली बिल की वास्तविक स्थिति केवल आधिकारिक बिजली कंपनी के ऐप पर देखें।\n"
            "2. एसएमएस में दिए गए किसी भी मोबाइल नंबर पर कॉल न करें।"
        ),
        "suggestions": ["What is AnyDesk scam?", "Verify electricity bill", "Report smishing SMS"]
    },
    {
        "keywords": ["apk", "malware", "virus", "download", "trojan", "app", "एपीके"],
        "reply_en": (
            "📱 **Malicious APK File Hazard:**\n\n"
            "• Any `.apk` file received via WhatsApp, Telegram, or SMS is extremely dangerous.\n"
            "• Fraudulent APKs request 'SMS' and 'Accessibility' permissions to secretly intercept your bank OTPs.\n\n"
            "**If you accidentally installed a malicious APK:**\n"
            "1. Turn on **Airplane Mode** immediately to cut off internet access.\n"
            "2. Back up important photos/contacts to an external drive or cloud.\n"
            "3. Perform a **Factory Data Reset** on your phone to completely purge the trojan."
        ),
        "reply_hi": (
            "📱 **खतरनाक .APK फाइल चेतावनी:**\n\n"
            "• व्हाट्सएप या एसएमएस पर भेजी गई किसी भी अज्ञात `.apk` फाइल को कभी इंस्टॉल न करें।\n"
            "• ये फर्जी ऐप्स आपके फोन से एसएमएस और ओटीपी (OTP) चुरा लेते हैं।\n\n"
            "**यदि आपने गलती से कोई APK इंस्टॉल कर लिया है:**\n"
            "1. तुरंत फोन को **एरोप्लेन मोड (Airplane Mode)** में डाल दें।\n"
            "2. अपने फोन का **फ़ैक्टरी डेटा रीसेट (Factory Reset)** करें ताकि वायरस पूरी तरह हट जाए।"
        ),
        "suggestions": ["How to reset phone?", "Did malware steal my bank password?", "Block unknown apps"]
    }
]


@router.post("/chat", response_model=ChatbotResponse)
async def chat_with_bot(req: ChatbotRequest):
    """
    Interactive bilingual AI cybersecurity assistant providing immediate guidance on
    scam recovery, helpline 1930 procedures, and threat identification.
    """
    user_query = req.message.lower().strip()
    is_hindi = req.language == "hi" or any(h_char in req.message for h_char in ["है", "क्या", "करें", "पैसे", "फ्रॉड", "मदद"])

    # Attempt LLM completion if GEMINI_API_KEY is available
    gemini_key = os.getenv("GEMINI_API_KEY", "").strip()
    if gemini_key:
        try:
            sys_prompt = (
                "You are TrustShield AI Assistant, an expert Indian cybersecurity and anti-fraud advisor. "
                "Provide concise, compassionate, and actionable safety advice. "
                "Always emphasize the National Cyber Helpline 1930 and cybercrime.gov.in. "
                "Remind users that legal authorities never arrest via video calls and UPI PIN is never required to receive money. "
                f"Respond in {'Hindi' if is_hindi else 'English'}."
            )
            async with httpx.AsyncClient(timeout=6.0) as client:
                url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-1.5-flash:generateContent?key={gemini_key}"
                payload = {
                    "contents": [
                        {"role": "user", "parts": [{"text": f"{sys_prompt}\n\nUser Question: {req.message}"}]}
                    ]
                }
                resp = await client.post(url, json=payload)
                if resp.status_code == 200:
                    data = resp.json()
                    ai_text = data.get("candidates", [{}])[0].get("content", {}).get("parts", [{}])[0].get("text", "")
                    if ai_text:
                        return ChatbotResponse(
                            reply=ai_text.strip(),
                            suggested_actions=["Call Helpline 1930", "File Complaint at cybercrime.gov.in", "Scan a suspicious message"]
                        )
        except Exception:
            pass

    # Heuristic knowledge base match
    for entry in KB_RESPONSES:
        if any(kw in user_query for kw in entry["keywords"]):
            return ChatbotResponse(
                reply=entry["reply_hi"] if is_hindi else entry["reply_en"],
                reply_hi=entry["reply_hi"],
                suggested_actions=entry["suggestions"]
            )

    # General fallback guidance
    default_en = (
        "I am your TrustShield Cyber Defense Assistant. I can help you identify scams, recover from fraud, and verify suspicious links.\n\n"
        "• **Financial Fraud Emergency?** Call **1930** immediately.\n"
        "• **Scam Message or URL?** Use our instant scanners on the Home dashboard.\n"
        "• **Golden Rule:** Never share your OTP, UPI PIN, or bank passwords with anyone."
    )
    default_hi = (
        "नमस्ते! मैं ट्रस्टशील्ड साइबर रक्षा सहायक हूँ। मैं साइबर फ्रॉड पहचानने और सुरक्षा सलाह देने में आपकी सहायता कर सकता हूँ।\n\n"
        "• **वित्तीय धोखाधड़ी होने पर:** तुरंत राष्ट्रीय हेल्पलाइन **1930** पर कॉल करें।\n"
        "• **संदिग्ध लिंक या मैसेज:** होम पेज पर हमारे स्कैनर का उपयोग करें।\n"
        "• **याद रखें:** अपना ओटीपी, यूपीआई पिन या बैंक पासवर्ड किसी को न बताएं।"
    )

    return ChatbotResponse(
        reply=default_hi if is_hindi else default_en,
        reply_hi=default_hi,
        suggested_actions=[
            "How to report cyber fraud?",
            "What is Digital Arrest?",
            "UPI QR Code Scam",
            "Electricity Bill SMS Scam"
        ]
    )


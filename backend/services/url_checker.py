import os
import re
from urllib.parse import urlparse
from typing import Dict, Any, List
import httpx

SUSPICIOUS_TLDS = {
    ".xyz", ".top", ".club", ".work", ".icu", ".loan", ".click",
    ".gq", ".cf", ".tk", ".ml", ".ga", ".link", ".stream", ".bid",
    ".download", ".racing", ".win", ".men", ".party", ".vip", ".casa",
    ".surf", ".space", ".monster", ".bar", ".rest", ".cc", ".su"
}

POPULAR_BRANDS = [
    "sbi", "onlinesbi", "hdfc", "hdfcbank", "icici", "icicibank",
    "axis", "axisbank", "paytm", "phonepe", "gpay", "googlepay",
    "bhim", "uidai", "aadhaar", "incometax", "parivahan", "epfindia",
    "amazon", "flipkart", "paypal", "netflix", "apple", "microsoft",
    "whatsapp", "instagram", "facebook", "telegram", "chase", "wellsfargo"
]

SUSPICIOUS_KEYWORDS = [
    "login", "verify", "verification", "update", "secure", "banking",
    "kyc", "pan", "aadhaar", "wallet", "claim", "bonus", "reward",
    "lottery", "cashback", "refund", "recharge", "free-recharge",
    "support", "helpline", "account", "confirm", "unblock", "suspended"
]


async def query_google_safe_browsing(url: str, api_key: str) -> Dict[str, Any]:
    """Queries Google Safe Browsing API v4 for threat matches."""
    endpoint = f"https://safebrowsing.googleapis.com/v4/threatMatches:find?key={api_key}"
    payload = {
        "client": {
            "clientId": "trustshield-ai",
            "clientVersion": "1.0.0"
        },
        "threatInfo": {
            "threatTypes": [
                "MALWARE", "SOCIAL_ENGINEERING", "UNWANTED_SOFTWARE", "POTENTIALLY_HARMFUL_APPLICATION"
            ],
            "platformTypes": ["ANY_PLATFORM"],
            "threatEntryTypes": ["URL"],
            "threatEntries": [{"url": url}]
        }
    }
    try:
        async with httpx.AsyncClient(timeout=4.0) as client:
            resp = await client.post(endpoint, json=payload)
            if resp.status_code == 200:
                data = resp.json()
                matches = data.get("matches", [])
                if matches:
                    return {
                        "status": "threat_found",
                        "matches": [m.get("threatType") for m in matches]
                    }
                return {"status": "no_matches", "matches": []}
            return {"status": "api_error", "error": f"HTTP {resp.status_code}"}
    except Exception as e:
        return {"status": "api_error", "error": str(e)}


async def check_url_safety(url_input: str) -> Dict[str, Any]:
    """
    Performs comprehensive structural and external heuristic analysis on a target URL.
    Identifies typosquatting, deceptive subdomains, suspicious TLDs, and queries Google Safe Browsing if configured.
    """
    target = url_input.strip()
    if not (target.startswith("http://") or target.startswith("https://")):
        target = "http://" + target

    parsed = urlparse(target)
    hostname = (parsed.hostname or "").lower()
    path = parsed.path.lower()
    query = parsed.query.lower()

    flags_en: List[str] = []
    flags_hi: List[str] = []
    score = 0

    # 1. Check Protocol
    if parsed.scheme == "http":
        score += 15
        flags_en.append("Insecure plain HTTP connection (No SSL encryption).")
        flags_hi.append("असुरक्षित सादा HTTP कनेक्शन (कोई SSL एन्क्रिप्शन नहीं)।")

    # 2. Basic Auth in URL
    if parsed.username or parsed.password:
        score += 35
        flags_en.append("URL contains embedded credentials/basic authentication (High phishing indicator).")
        flags_hi.append("URL में उपयोगकर्ता नाम/पासवर्ड शामिल है (फ़िशिंग का बड़ा संकेत)।")

    # 3. IP address as host
    ip_pattern = r"^(?:[0-9]{1,3}\.){3}[0-9]{1,3}$"
    if re.match(ip_pattern, hostname):
        score += 40
        flags_en.append(f"Host uses raw numeric IP address ({hostname}) instead of a registered domain name.")
        flags_hi.append(f"होस्ट किसी पंजीकृत डोमेन नाम के बजाय सीधे संख्यात्मक IP पते ({hostname}) का उपयोग कर रहा है।")

    # 4. Punycode / IDN Homograph
    if "xn--" in hostname:
        score += 35
        flags_en.append("Uses Punycode (IDN homograph attack) to visually spoof familiar Latin characters.")
        flags_hi.append("पुनीकोड (Punycode) का उपयोग करके किसी प्रसिद्ध डोमेन का रूप धारण किया गया है।")

    # 5. Suspicious TLD check
    tld_matched = None
    for tld in SUSPICIOUS_TLDS:
        if hostname.endswith(tld):
            tld_matched = tld
            break

    if tld_matched:
        score += 25
        flags_en.append(f"Registered on high-abuse top-level domain ({tld_matched}).")
        flags_hi.append(f"उच्च जोखिम वाले टॉप-लेवल डोमेन ({tld_matched}) पर पंजीकृत है।")

    # 6. Excessive Subdomains (e.g. sbi.verify.update.xyz.com)
    domain_parts = hostname.split(".")
    if len(domain_parts) > 3 and not re.match(ip_pattern, hostname):
        score += 20
        flags_en.append(f"Deep subdomain chaining detected ({len(domain_parts)} parts), commonly used to disguise malicious roots.")
        flags_hi.append(f"अत्यधिक सबडोमेन ({len(domain_parts)} स्तर) मिले हैं, जो अक्सर असली वेबसाइट को छिपाने के लिए उपयोग किए जाते हैं।")

    # 7. Brand Spoofing / Typosquatting
    matched_brands = []
    for brand in POPULAR_BRANDS:
        # Check if brand appears in subdomain or domain part, but is not the legitimate domain
        if brand in hostname:
            # Check if it's the official brand domain
            is_legit = False
            if brand in ["sbi", "onlinesbi"] and hostname.endswith(("sbi.co.in", "onlinesbi.sbi", "onlinesbi.com")):
                is_legit = True
            elif brand in ["hdfc", "hdfcbank"] and hostname.endswith("hdfcbank.com"):
                is_legit = True
            elif brand in ["icici", "icicibank"] and hostname.endswith("icicibank.com"):
                is_legit = True
            elif brand == "paytm" and hostname.endswith("paytm.com"):
                is_legit = True
            elif brand == "phonepe" and hostname.endswith("phonepe.com"):
                is_legit = True
            elif brand == "amazon" and hostname.endswith(("amazon.in", "amazon.com")):
                is_legit = True
            elif brand == "google" and hostname.endswith(("google.com", "google.co.in")):
                is_legit = True
            elif brand == "uidai" and hostname.endswith("uidai.gov.in"):
                is_legit = True

            if not is_legit:
                matched_brands.append(brand)

    if matched_brands:
        score += 35
        flags_en.append(f"Brand impersonation detected: deceptive use of brand name(s) '{', '.join(matched_brands)}' in an unofficial domain.")
        flags_hi.append(f"ब्रांड नकल का पता चला: अनधिकृत डोमेन में '{', '.join(matched_brands)}' नाम का भ्रामक उपयोग।")

    # 8. Deceptive Suspicious Keywords in Path / Subdomain
    matched_keywords = [kw for kw in SUSPICIOUS_KEYWORDS if kw in hostname or kw in path or kw in query]
    if len(matched_keywords) >= 2:
        score += 20
        flags_en.append(f"Suspicious intent keywords detected in URL structure: {', '.join(matched_keywords[:4])}.")
        flags_hi.append(f"यूआरएल में फ़िशिंग से जुड़े संदिग्ध शब्द पाए गए: {', '.join(matched_keywords[:4])}।")

    # 9. Query Google Safe Browsing v4 if API key is configured
    gsb_key = os.getenv("GOOGLE_SAFE_BROWSING_API_KEY", "").strip()
    safe_browsing_status = "not_configured"

    if gsb_key:
        gsb_result = await query_google_safe_browsing(target, gsb_key)
        safe_browsing_status = gsb_result.get("status", "api_error")
        if safe_browsing_status == "threat_found":
            score = 100
            threats = gsb_result.get("matches", ["MALICIOUS_RESOURCE"])
            flags_en.insert(0, f"Google Safe Browsing CONFIRMED THREAT: {', '.join(threats)}.")
            flags_hi.insert(0, f"गूगल सेफ ब्राउज़िंग द्वारा इस यूआरएल को पुष्ट खतरा ({', '.join(threats)}) घोषित किया गया है।")
        elif safe_browsing_status == "api_error":
            flags_en.append("Google Safe Browsing check encountered a temporary API issue.")

    # Clamp risk score
    risk_score = min(max(score, 0), 100)

    if risk_score >= 70:
        risk_level = "high"
        explanation_en = (
            f"This link poses an extreme security hazard. It exhibits strong traits of a phishing portal "
            "or malicious server designed to steal netbanking passwords, credit card info, or personal credentials."
        )
        explanation_hi = (
            "यह लिंक अत्यधिक खतरनाक है! इसमें फ़िशिंग और बैंक धोखाधड़ी के स्पष्ट लक्षण हैं। "
            "इस वेबपेज पर अपनी कोई भी गोपनीय जानकारी दर्ज न करें।"
        )
        recs_en = [
            "DO NOT open this link or input passwords/card numbers.",
            "If already visited, immediately change your bank/email passwords from another secure device.",
            "Check your bank balance and alert your bank if you authorized any prompt.",
            "Report the phishing link on the National Cyber Crime Reporting Portal (1930)."
        ]
        recs_hi = [
            "इस लिंक को बिल्कुल न खोलें और न ही कोई पासवर्ड या कार्ड नंबर डालें।",
            "यदि आपने इसे पहले ही खोल लिया है, तो तुरंत अपने बैंक खाते का पासवर्ड बदलें।",
            "राष्ट्रीय साइबर क्राइम पोर्टल या 1930 पर लिंक की शिकायत करें।"
        ]
    elif risk_score >= 36:
        risk_level = "medium"
        explanation_en = (
            "Caution is required. This URL features unusual structural patterns, an atypical TLD, or unverified certificates. "
            "Ensure you verify the organization's canonical website before interacting."
        )
        explanation_hi = (
            "सावधानी बरतें। इस लिंक का ढांचा या डोमेन सामान्य आधिकारिक वेबसाइटों जैसा नहीं है। "
            "ब्राउज़ करने से पहले सुनिश्चित करें कि यह असली कंपनी की आधिकारिक वेबसाइट है।"
        )
        recs_en = [
            "Check that the domain spelling strictly matches the official company name.",
            "Look for a valid padlock SSL certificate in your browser address bar.",
            "Avoid downloading any software or submitting payment forms on this domain."
        ]
        recs_hi = [
            "डोमेन की स्पेलिंग ध्यान से जांचें कि कहीं कोई गलत अक्षर तो नहीं है।",
            "ब्राउज़र में पैडलॉक (SSL ताला) चिन्ह की जांच करें।",
            "इस वेबसाइट से कोई भी फाइल डाउनलोड न करें।"
        ]
    else:
        risk_level = "low"
        explanation_en = (
            "No aggressive phishing or malicious structural signatures were identified on this domain. "
            "Standard web safety principles still apply."
        )
        explanation_hi = (
            "इस डोमेन में फ़िशिंग या मैलवेयर के कोई स्पष्ट संरचनात्मक संकेत नहीं मिले हैं। "
            "यह एक सामान्य और कम जोखिम वाली वेबसाइट प्रतीत होती है।"
        )
        recs_en = [
            "Always inspect the address bar to ensure you are on the intended page.",
            "Never reuse master passwords across multiple websites."
        ]
        recs_hi = [
            "हमेशा ब्राउज़र के एड्रेस बार पर नज़र रखें।",
            "एक ही पासवर्ड का उपयोग अलग-अलग वेबसाइटों पर न करें।"
        ]

    confidence = 0.95 if risk_level == "high" else (0.88 if risk_level == "low" else 0.82)

    return {
        "url": target,
        "domain": hostname,
        "risk_score": risk_score,
        "risk_level": risk_level,
        "flags": flags_en if flags_en else ["No structural anomalies detected."],
        "flags_hi": flags_hi if flags_hi else ["कोई असामान्यता नहीं पाई गई।"],
        "safe_browsing_status": safe_browsing_status,
        "explanation": explanation_en,
        "explanation_hi": explanation_hi,
        "recommendations": recs_en,
        "recommendations_hi": recs_hi,
        "confidence_score": confidence,
        "disclaimer": "TrustShield AI provides probabilistic risk indicators based on threat patterns. Never rely on 100% guarantees. In case of financial fraud, immediately call 1930 or visit cybercrime.gov.in."
    }


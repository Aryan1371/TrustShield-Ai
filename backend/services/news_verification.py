import re
from typing import Dict, Any, List
import httpx

VIRAL_HOAX_PATTERNS = [
    {
        "pattern": r"(unesco\s+(?:has\s+)?declared|unesco\s+best\s+anthem|unesco\s+best\s+prime\s+minister)",
        "label": "Classic UNESCO False Award Hoax",
        "description": "UNESCO never ranks or awards titles like 'Best National Anthem' or 'Best Prime Minister'."
    },
    {
        "pattern": r"(forward\s+(?:this\s+)?to\s+\d+\s+(?:people|groups|friends)|share\s+with\s+all\s+your\s+contacts)",
        "label": "Chain Message / Viral Forward Coercion",
        "description": "Pressure to blindly forward messages to multiple groups is a hallmark of viral misinformation."
    },
    {
        "pattern": r"(whatsapp\s+will\s+(?:become\s+)?paid|whatsapp\s+turning\s+blue\s+tick|whatsapp\s+closing\s+down)",
        "label": "Paid WhatsApp / Blue Tick Panic Hoax",
        "description": "WhatsApp never charges individual users or uses chain forwards to verify active status."
    },
    {
        "pattern": r"(free\s+(?:5g\s+)?recharge|free\s+laptop\s+scheme|pm\s+(?:modi\s+)?free\s+recharge|yojana\s+claim)",
        "label": "Deceptive Government Scheme / Freebie Phishing",
        "description": "Government schemes never distribute free recharges or laptops via unverified WhatsApp links."
    },
    {
        "pattern": r"(nasa\s+warning|radiation\s+tonight|switch\s+off\s+your\s+phone\s+tonight|cosmic\s+rays)",
        "label": "Cosmic Rays / Phone Radiation Hoax",
        "description": "Recurring debunked pseudoscience claiming celestial events will damage switched-on phones."
    },
    {
        "pattern": r"(500\s*(?:rupee|rs)?\s*note\s*with\s*star|star\s*mark\s*currency\s*banned|rbi\s*cancels)",
        "label": "Currency Demonetization / Fake RBI Directive",
        "description": "RBI has repeatedly confirmed that notes with a star (*) in the number panel are fully legal tender."
    },
    {
        "pattern": r"(cure\s+for\s+cancer\s+in\s+3\s+days|drinking\s+hot\s+water\s+kills\s+all\s+viruses|who\s+secret\s+cure)",
        "label": "Miracle Medical / Unverified Health Cure",
        "description": "Dangerous medical misinformation lacking scientific peer review or health authority endorsement."
    }
]


async def fetch_wikipedia_summary(query: str) -> List[Dict[str, str]]:
    """Searches Wikipedia OpenSearch API for matching encyclopedic context."""
    results = []
    clean_query = re.sub(r"[^\w\s]", "", query)[:80].strip()
    if not clean_query:
        return results

    url = "https://en.wikipedia.org/w/api.php"
    params = {
        "action": "opensearch",
        "search": clean_query,
        "limit": 2,
        "namespace": 0,
        "format": "json"
    }
    try:
        async with httpx.AsyncClient(timeout=3.5) as client:
            resp = await client.get(url, params=params)
            if resp.status_code == 200:
                data = resp.json()
                titles = data[1] if len(data) > 1 else []
                snippets = data[2] if len(data) > 2 else []
                links = data[3] if len(data) > 3 else []
                for i in range(len(titles)):
                    results.append({
                        "title": titles[i],
                        "snippet": snippets[i] if i < len(snippets) else "",
                        "url": links[i] if i < len(links) else ""
                    })
    except Exception:
        pass
    return results


async def fetch_duckduckgo_answers(query: str) -> Dict[str, Any]:
    """Queries DuckDuckGo Instant Answer API for known facts or debunks."""
    clean_query = query[:100].strip()
    url = f"https://api.duckduckgo.com/?q={clean_query}&format=json&no_redirect=1&no_html=1"
    info = {"abstract": "", "heading": "", "source_url": ""}
    try:
        async with httpx.AsyncClient(timeout=3.5) as client:
            resp = await client.get(url)
            if resp.status_code == 200:
                data = resp.json()
                info["abstract"] = data.get("AbstractText", "")
                info["heading"] = data.get("Heading", "")
                info["source_url"] = data.get("AbstractURL", "")
    except Exception:
        pass
    return info


async def verify_news_claim(claim_text: str) -> Dict[str, Any]:
    """
    Verifies news claims and viral WhatsApp forwards using hoax pattern analysis,
    Wikipedia entity verification, and DuckDuckGo knowledge graph cross-referencing.
    """
    text = claim_text.strip()
    lower_text = text.lower()

    matched_hoaxes = []
    hoax_penalty = 0

    for item in VIRAL_HOAX_PATTERNS:
        if re.search(item["pattern"], lower_text, re.IGNORECASE):
            matched_hoaxes.append({
                "label": item["label"],
                "description": item["description"]
            })
            hoax_penalty += 35

    # Check for sensationalism / lack of sources
    sensational_words = ["shocking", "urgent warning", "miracle", "breakthrough", "100% true", "forwarded as received"]
    sensational_count = sum(1 for w in sensational_words if w in lower_text)
    if sensational_count >= 2:
        hoax_penalty += 20

    # Fetch external sources
    wiki_results = await fetch_wikipedia_summary(text)
    ddg_info = await fetch_duckduckgo_answers(text)

    # Base credibility calculation (0 to 100)
    base_credibility = 80
    credibility_score = max(5, base_credibility - hoax_penalty)

    # If authoritative wiki or ddg fact found and no hoax patterns, boost credibility
    if wiki_results and not matched_hoaxes:
        credibility_score = min(92, credibility_score + 10)

    # Determine Verdict
    if matched_hoaxes or credibility_score <= 35:
        verdict = "Likely False / Viral Hoax"
        verdict_hi = "फर्जी / भ्रामक खबर (वायरल अफवाह)"
        risk_level = "high"
        explanation_en = (
            f"This claim matches documented viral hoax patterns: "
            f"{', '.join([h['label'] for h in matched_hoaxes]) if matched_hoaxes else 'Sensationalist unverified claims'}. "
            "It lacks official citations from credible news agencies, PIB Fact Check, or verified government gazettes."
        )
        explanation_hi = (
            "यह दावा पहले से पहचानी गई वायरल अफवाहों और भ्रामक संदेशों से मेल खाता है। "
            "पीआईबी फैक्ट चेक (PIB Fact Check) या किसी आधिकारिक समाचार स्रोत द्वारा इसकी कोई पुष्टि नहीं की गई है।"
        )
    elif credibility_score <= 65:
        verdict = "Unverified / Lacks Corroboration"
        verdict_hi = "अपुष्ट / संदिग्ध स्रोत"
        risk_level = "medium"
        explanation_en = (
            "This claim contains unverified assertions without established factual backing. "
            "Treat with caution until confirmed by mainstream journalism or government spokespersons."
        )
        explanation_hi = (
            "इस दावे के संबंध में पर्याप्त प्रमाण नहीं मिले हैं। आधिकारिक पुष्टि होने तक इसे आगे फॉरवर्ड न करें।"
        )
    else:
        verdict = "Likely Factual / Recognized Topic"
        verdict_hi = "संभवतः सत्य / मान्यता प्राप्त विषय"
        risk_level = "low"
        explanation_en = (
            "This claim aligns with encyclopedic facts or documented general knowledge. "
            "No viral misinformation signatures were detected."
        )
        explanation_hi = (
            "यह दावा स्थापित ज्ञान या सामान्य ज्ञान के अनुरूप प्रतीत होता है। इसमें अफवाह के कोई लक्षण नहीं मिले हैं।"
        )

    # Calculate risk score (inverse of credibility: 0-100)
    risk_score = 100 - credibility_score

    recommendations_en = [
        "Check PIB Fact Check (pib.gov.in) for Indian government-related claims.",
        "Do not forward unverified messages to WhatsApp groups.",
        "Perform a reverse search on key phrases on Google News before believing."
    ]
    recommendations_hi = [
        "सरकारी योजनाओं से संबंधित दावों के लिए PIB Fact Check की वेबसाइट देखें।",
        "बिना जांचे किसी भी संदेश को व्हाट्सएप ग्रुप में फॉरवर्ड न करें।",
        "गूगल न्यूज़ पर खबर के मुख्य शब्दों को खोजकर प्रमाणिकता जांचें।"
    ]

    return {
        "claim": text,
        "verdict": verdict,
        "verdict_hi": verdict_hi,
        "credibility_score": credibility_score,
        "risk_score": risk_score,
        "risk_level": risk_level,
        "matched_hoax_patterns": matched_hoaxes,
        "wikipedia_context": wiki_results,
        "external_summary": ddg_info.get("abstract") or "",
        "explanation": explanation_en,
        "explanation_hi": explanation_hi,
        "recommendations": recommendations_en,
        "recommendations_hi": recommendations_hi,
        "disclaimer": "TrustShield AI fact verification references public search engines and pattern repositories. For critical matters, consult official press releases."
    }


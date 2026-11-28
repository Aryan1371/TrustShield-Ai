from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field


class MessageAnalysisRequest(BaseModel):
    content: str = Field(..., min_length=1, max_length=10000, description="SMS, WhatsApp, or email text to scan")
    language: Optional[str] = Field("en", description="Preferred output language: 'en' or 'hi'")


class MessageAnalysisResponse(BaseModel):
    risk_score: int
    risk_level: str
    threat_category: str
    detected_threats: List[str]
    detected_threats_hi: List[str]
    highlighted_phrases: List[str]
    explanation: str
    explanation_hi: str
    recommendations: List[str]
    recommendations_hi: List[str]
    confidence_score: float
    disclaimer: str
    ai_synthesized_insight: Optional[str] = None
    scan_id: Optional[int] = None


class URLAnalysisRequest(BaseModel):
    url: str = Field(..., min_length=1, max_length=2000, description="Web URL or domain link to inspect")


class URLAnalysisResponse(BaseModel):
    url: str
    domain: str
    risk_score: int
    risk_level: str
    flags: List[str]
    flags_hi: List[str]
    safe_browsing_status: str
    explanation: str
    explanation_hi: str
    recommendations: List[str]
    recommendations_hi: List[str]
    confidence_score: float
    disclaimer: str
    scan_id: Optional[int] = None


class NewsVerificationRequest(BaseModel):
    claim: str = Field(..., min_length=3, max_length=5000, description="Claim, headline, or viral forward message to verify")


class NewsVerificationResponse(BaseModel):
    claim: str
    verdict: str
    verdict_hi: str
    credibility_score: int
    risk_score: int
    risk_level: str
    matched_hoax_patterns: List[Dict[str, Any]]
    wikipedia_context: List[Dict[str, str]]
    external_summary: Optional[str] = ""
    explanation: str
    explanation_hi: str
    recommendations: List[str]
    recommendations_hi: List[str]
    disclaimer: str
    scan_id: Optional[int] = None


class PDFReportRequest(BaseModel):
    scan_id: Optional[str] = "TSA-TEMP"
    scan_type: str = "security_scan"
    submitted_content: str
    analysis_result: Dict[str, Any]


class ChatbotRequest(BaseModel):
    message: str = Field(..., min_length=1, max_length=2000)
    language: Optional[str] = "en"  # "en" or "hi"
    context: Optional[List[Dict[str, str]]] = None


class ChatbotResponse(BaseModel):
    reply: str
    reply_hi: Optional[str] = None
    suggested_actions: List[str]
    helpline: str = "1930"
    portal: str = "https://cybercrime.gov.in"


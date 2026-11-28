import json
from typing import Optional
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from database import User, ScanRecord, get_db
from schemas.analysis import MessageAnalysisRequest, MessageAnalysisResponse
from services.auth_service import get_optional_user
from services.ai_detection import analyze_message_content

router = APIRouter(tags=["Message Analysis"])


@router.post("/analyze-message", response_model=MessageAnalysisResponse)
async def analyze_message(
    req: MessageAnalysisRequest,
    current_user: Optional[User] = Depends(get_optional_user),
    db: Session = Depends(get_db)
):
    """
    Analyzes SMS, WhatsApp, or Telegram message content for cyber fraud patterns,
    urgency tactics, and financial scam indicators in English and Hindi.
    """
    analysis = await analyze_message_content(req.content)

    # Persist scan record
    record = ScanRecord(
        user_id=current_user.id if current_user else None,
        scan_type="message",
        submitted_content=req.content,
        risk_score=analysis["risk_score"],
        risk_level=analysis["risk_level"],
        analysis_result=json.dumps(analysis)
    )
    db.add(record)
    db.commit()
    db.refresh(record)

    analysis["scan_id"] = record.id
    return analysis


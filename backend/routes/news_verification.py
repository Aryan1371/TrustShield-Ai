import json
from typing import Optional
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from database import User, ScanRecord, get_db
from schemas.analysis import NewsVerificationRequest, NewsVerificationResponse
from services.auth_service import get_optional_user
from services.news_verification import verify_news_claim

router = APIRouter(tags=["News & Fact Verification"])


@router.post("/verify-news", response_model=NewsVerificationResponse)
async def verify_news(
    req: NewsVerificationRequest,
    current_user: Optional[User] = Depends(get_optional_user),
    db: Session = Depends(get_db)
):
    """
    Verifies viral claims, WhatsApp forwards, and sensational headlines
    using automated hoax signature analysis and open knowledge engines.
    """
    analysis = await verify_news_claim(req.claim)

    record = ScanRecord(
        user_id=current_user.id if current_user else None,
        scan_type="news",
        submitted_content=req.claim,
        risk_score=analysis["risk_score"],
        risk_level=analysis["risk_level"],
        analysis_result=json.dumps(analysis)
    )
    db.add(record)
    db.commit()
    db.refresh(record)

    analysis["scan_id"] = record.id
    return analysis


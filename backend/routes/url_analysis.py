import json
from typing import Optional
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from database import User, ScanRecord, get_db
from schemas.analysis import URLAnalysisRequest, URLAnalysisResponse
from services.auth_service import get_optional_user
from services.url_checker import check_url_safety

router = APIRouter(tags=["URL Analysis"])


@router.post("/analyze-url", response_model=URLAnalysisResponse)
async def analyze_url(
    req: URLAnalysisRequest,
    current_user: Optional[User] = Depends(get_optional_user),
    db: Session = Depends(get_db)
):
    """
    Evaluates web URLs for phishing, brand typosquatting, abusive TLDs,
    and checks Google Safe Browsing threat databases.
    """
    analysis = await check_url_safety(req.url)

    # Persist scan record
    record = ScanRecord(
        user_id=current_user.id if current_user else None,
        scan_type="url",
        submitted_content=req.url,
        risk_score=analysis["risk_score"],
        risk_level=analysis["risk_level"],
        analysis_result=json.dumps(analysis)
    )
    db.add(record)
    db.commit()
    db.refresh(record)

    analysis["scan_id"] = record.id
    return analysis


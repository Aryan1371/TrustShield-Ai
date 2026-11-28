import json
from typing import Optional
from fastapi import APIRouter, Depends, UploadFile, File
from sqlalchemy.orm import Session

from database import User, ScanRecord, get_db
from services.auth_service import get_optional_user
from services.ocr_service import extract_and_analyze_screenshot

router = APIRouter(tags=["Screenshot Analysis"])


@router.post("/analyze-screenshot")
async def analyze_screenshot(
    file: UploadFile = File(...),
    current_user: Optional[User] = Depends(get_optional_user),
    db: Session = Depends(get_db)
):
    """
    Extracts text from uploaded payment receipts, WhatsApp chats, or suspicious dialogs
    using OCR and analyzes it for fraud, fake payment indicators, and cyber risks.
    """
    analysis = await extract_and_analyze_screenshot(file)

    # Persist scan record
    submitted_preview = f"[Image File: {file.filename}] Text: {analysis.get('extracted_text', '')[:300]}"
    record = ScanRecord(
        user_id=current_user.id if current_user else None,
        scan_type="screenshot",
        submitted_content=submitted_preview,
        risk_score=analysis["risk_score"],
        risk_level=analysis["risk_level"],
        analysis_result=json.dumps(analysis)
    )
    db.add(record)
    db.commit()
    db.refresh(record)

    analysis["scan_id"] = record.id
    return analysis


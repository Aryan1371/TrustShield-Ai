import json
from typing import Optional, List
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session

from database import User, ScanRecord, get_db
from services.auth_service import get_current_user

router = APIRouter(prefix="/history", tags=["Scan History"])


@router.get("/scans")
def list_scans(
    scan_type: Optional[str] = Query(None, description="Filter by scan type: message, url, screenshot, news"),
    risk_level: Optional[str] = Query(None, description="Filter by risk level: low, medium, high"),
    limit: int = Query(50, ge=1, le=200),
    offset: int = Query(0, ge=0),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Retrieves the authenticated user's scan history with optional filtering."""
    query = db.query(ScanRecord).filter(ScanRecord.user_id == current_user.id)

    if scan_type and scan_type.lower() != "all":
        query = query.filter(ScanRecord.scan_type == scan_type.lower())

    if risk_level and risk_level.lower() != "all":
        query = query.filter(ScanRecord.risk_level == risk_level.lower())

    total = query.count()
    records = query.order_by(ScanRecord.created_at.desc()).offset(offset).limit(limit).all()

    items = []
    for r in records:
        try:
            parsed_result = json.loads(r.analysis_result)
        except Exception:
            parsed_result = {}

        items.append({
            "id": r.id,
            "scan_type": r.scan_type,
            "submitted_content": r.submitted_content,
            "risk_score": r.risk_score,
            "risk_level": r.risk_level,
            "analysis_result": parsed_result,
            "created_at": r.created_at.isoformat()
        })

    return {
        "total": total,
        "limit": limit,
        "offset": offset,
        "items": items
    }


@router.get("/scans/{scan_id}")
def get_scan_detail(
    scan_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Retrieves details of a specific scan belonging to the authenticated user."""
    record = db.query(ScanRecord).filter(
        ScanRecord.id == scan_id,
        ScanRecord.user_id == current_user.id
    ).first()

    if not record:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Scan record not found.")

    try:
        parsed_result = json.loads(record.analysis_result)
    except Exception:
        parsed_result = {}

    return {
        "id": record.id,
        "scan_type": record.scan_type,
        "submitted_content": record.submitted_content,
        "risk_score": record.risk_score,
        "risk_level": record.risk_level,
        "analysis_result": parsed_result,
        "created_at": record.created_at.isoformat()
    }


@router.delete("/scans/{scan_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_scan(
    scan_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Deletes a scan record from the user's personal history."""
    record = db.query(ScanRecord).filter(
        ScanRecord.id == scan_id,
        ScanRecord.user_id == current_user.id
    ).first()

    if not record:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Scan record not found.")

    db.delete(record)
    db.commit()
    return None


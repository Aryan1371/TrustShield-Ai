from typing import Optional, List, Dict, Any
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session

from database import get_db
from services.alerts_service import get_all_alerts, get_alert_by_id

router = APIRouter(prefix="/alerts", tags=["Scam Advisories"])


@router.get("")
def list_alerts(
    category: Optional[str] = Query(None, description="Category filter"),
    risk_level: Optional[str] = Query(None, description="Risk level filter: high, medium, low"),
    search: Optional[str] = Query(None, description="Keyword search query"),
    db: Session = Depends(get_db)
):
    """Retrieves all official and verified scam advisories."""
    alerts = get_all_alerts(db, category=category, risk_level=risk_level, search=search)
    return {"alerts": alerts, "total": len(alerts)}


@router.get("/{alert_id}")
def get_alert(alert_id: int, db: Session = Depends(get_db)):
    """Retrieves detailed intelligence for a specific scam advisory."""
    alert = get_alert_by_id(db, alert_id)
    if not alert:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Scam advisory not found.")
    return alert


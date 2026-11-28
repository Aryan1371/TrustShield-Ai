import json
from typing import List, Dict, Any, Optional
from sqlalchemy.orm import Session
from sqlalchemy import or_
from database import ScamAlert


def serialize_alert(alert: ScamAlert) -> Dict[str, Any]:
    """Helper to convert ScamAlert SQLAlchemy model into a clean dict with parsed JSON arrays."""
    try:
        warnings = json.loads(alert.warning_signs) if alert.warning_signs else []
    except Exception:
        warnings = [alert.warning_signs] if alert.warning_signs else []

    try:
        prevention = json.loads(alert.prevention_tips) if alert.prevention_tips else []
    except Exception:
        prevention = [alert.prevention_tips] if alert.prevention_tips else []

    return {
        "id": alert.id,
        "title": alert.title,
        "category": alert.category,
        "risk_level": alert.risk_level,
        "description": alert.description,
        "how_it_works": alert.how_it_works,
        "warning_signs": warnings,
        "prevention_tips": prevention,
        "source_name": alert.source_name,
        "source_url": alert.source_url,
        "is_published": alert.is_published,
        "created_at": alert.created_at.isoformat() if alert.created_at else None
    }


def get_all_alerts(
    db: Session,
    category: Optional[str] = None,
    risk_level: Optional[str] = None,
    search: Optional[str] = None,
    published_only: bool = True
) -> List[Dict[str, Any]]:
    """Retrieves verified scam alerts with optional category, risk, and keyword search filters."""
    query = db.query(ScamAlert)
    if published_only:
        query = query.filter(ScamAlert.is_published == True)

    if category and category.lower() != "all":
        query = query.filter(ScamAlert.category == category)

    if risk_level and risk_level.lower() != "all":
        query = query.filter(ScamAlert.risk_level == risk_level.lower())

    if search:
        search_filter = f"%{search.strip()}%"
        query = query.filter(
            or_(
                ScamAlert.title.ilike(search_filter),
                ScamAlert.description.ilike(search_filter),
                ScamAlert.category.ilike(search_filter)
            )
        )

    alerts = query.order_by(ScamAlert.created_at.desc()).all()
    return [serialize_alert(a) for a in alerts]


def get_alert_by_id(db: Session, alert_id: int) -> Optional[Dict[str, Any]]:
    """Retrieves a single scam alert by primary ID."""
    alert = db.query(ScamAlert).filter(ScamAlert.id == alert_id).first()
    if not alert:
        return None
    return serialize_alert(alert)


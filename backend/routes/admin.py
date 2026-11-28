import json
from datetime import datetime, timedelta
from typing import Optional, List, Dict, Any
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from sqlalchemy import func

from database import User, ScanRecord, CommunityReport, AdminAuditLog, get_db
from schemas.admin import (
    AdminStatsResponse, UserListItem, UserRoleUpdateRequest, AuditLogResponse
)
from schemas.community import CommunityReportResponse, CommunityReportStatusUpdate
from services.auth_service import require_admin

router = APIRouter(prefix="/admin", tags=["Admin Command Center"])


@router.get("/stats", response_model=AdminStatsResponse)
def get_admin_stats(
    current_admin: User = Depends(require_admin),
    db: Session = Depends(get_db)
):
    """
    Computes system-wide cybersecurity statistics, 7-day velocity metrics,
    and categorical threat distributions for the admin dashboard.
    """
    total_scans = db.query(ScanRecord).count()
    high_risk_scans = db.query(ScanRecord).filter(ScanRecord.risk_level == "high").count()

    total_reports = db.query(CommunityReport).count()
    pending_reports = db.query(CommunityReport).filter(
        CommunityReport.status.in_(["Submitted", "Under Review"])
    ).count()
    verified_reports = db.query(CommunityReport).filter(
        CommunityReport.status == "Verified"
    ).count()

    total_users = db.query(User).count()

    # Calculate 7-Day Activity Trend
    activity_7_days = []
    today = datetime.utcnow().date()
    for i in range(6, -1, -1):
        day = today - timedelta(days=i)
        day_start = datetime.combine(day, datetime.min.time())
        day_end = datetime.combine(day, datetime.max.time())

        scans_count = db.query(ScanRecord).filter(
            ScanRecord.created_at >= day_start,
            ScanRecord.created_at <= day_end
        ).count()

        reports_count = db.query(CommunityReport).filter(
            CommunityReport.created_at >= day_start,
            CommunityReport.created_at <= day_end
        ).count()

        activity_7_days.append({
            "date": day.strftime("%b %d"),
            "scans": scans_count,
            "reports": reports_count
        })

    # Scan types distribution
    scan_types = ["message", "url", "screenshot", "news"]
    scan_types_distribution = []
    for st in scan_types:
        count = db.query(ScanRecord).filter(ScanRecord.scan_type == st).count()
        scan_types_distribution.append({"name": st.capitalize(), "count": count})

    # Risk level distribution
    risk_levels = ["low", "medium", "high"]
    risk_levels_distribution = []
    for rl in risk_levels:
        count = db.query(ScanRecord).filter(ScanRecord.risk_level == rl).count()
        color = "#10b981" if rl == "low" else ("#f59e0b" if rl == "medium" else "#f43f5e")
        risk_levels_distribution.append({"name": rl.capitalize(), "count": count, "color": color})

    return {
        "total_scans": total_scans,
        "high_risk_scans": high_risk_scans,
        "total_reports": total_reports,
        "pending_reports": pending_reports,
        "verified_reports": verified_reports,
        "total_users": total_users,
        "activity_7_days": activity_7_days,
        "scan_types_distribution": scan_types_distribution,
        "risk_levels_distribution": risk_levels_distribution
    }


@router.get("/reports", response_model=List[CommunityReportResponse])
def get_all_reports(
    status: Optional[str] = Query(None, description="Filter by status: Submitted, Under Review, Verified, Dismissed"),
    limit: int = Query(50, ge=1, le=200),
    offset: int = Query(0, ge=0),
    current_admin: User = Depends(require_admin),
    db: Session = Depends(get_db)
):
    """Retrieves all community incident reports for administrative moderation."""
    query = db.query(CommunityReport)
    if status and status.lower() != "all":
        query = query.filter(CommunityReport.status == status)

    reports = query.order_by(CommunityReport.created_at.desc()).offset(offset).limit(limit).all()
    return reports


@router.patch("/reports/{report_id}/status", response_model=CommunityReportResponse)
def update_report_status(
    report_id: int,
    req: CommunityReportStatusUpdate,
    current_admin: User = Depends(require_admin),
    db: Session = Depends(get_db)
):
    """Updates the moderation status and notes for a community incident report."""
    valid_statuses = {"Submitted", "Under Review", "Verified", "Dismissed"}
    if req.status not in valid_statuses:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid status '{req.status}'. Must be one of: {', '.join(valid_statuses)}"
        )

    report = db.query(CommunityReport).filter(CommunityReport.id == report_id).first()
    if not report:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Report not found.")

    old_status = report.status
    report.status = req.status
    if req.moderation_notes is not None:
        report.moderation_notes = req.moderation_notes

    # Create audit log
    audit = AdminAuditLog(
        user_id=current_admin.id,
        action="UPDATE_REPORT_STATUS",
        target_type="CommunityReport",
        target_id=str(report.id),
        details=f"Status changed from '{old_status}' to '{req.status}'. Notes: {req.moderation_notes or 'None'}"
    )
    db.add(audit)
    db.commit()
    db.refresh(report)

    return report


@router.get("/users", response_model=List[UserListItem])
def list_users(
    limit: int = Query(50, ge=1, le=200),
    offset: int = Query(0, ge=0),
    current_admin: User = Depends(require_admin),
    db: Session = Depends(get_db)
):
    """Lists all registered users along with their scan volume."""
    users = db.query(User).order_by(User.created_at.desc()).offset(offset).limit(limit).all()
    result = []
    for u in users:
        scans_count = db.query(ScanRecord).filter(ScanRecord.user_id == u.id).count()
        result.append(UserListItem(
            id=u.id,
            email=u.email,
            full_name=u.full_name,
            is_admin=u.is_admin,
            created_at=u.created_at,
            scan_count=scans_count
        ))
    return result


@router.patch("/users/{user_id}/role", response_model=UserListItem)
def update_user_role(
    user_id: int,
    req: UserRoleUpdateRequest,
    current_admin: User = Depends(require_admin),
    db: Session = Depends(get_db)
):
    """Promotes or demotes a user's administrative role."""
    target_user = db.query(User).filter(User.id == user_id).first()
    if not target_user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found.")

    if target_user.id == current_admin.id and not req.is_admin:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot revoke your own administrative privileges."
        )

    target_user.is_admin = req.is_admin

    audit = AdminAuditLog(
        user_id=current_admin.id,
        action="UPDATE_USER_ROLE",
        target_type="User",
        target_id=str(target_user.id),
        details=f"User {target_user.email} admin privileges set to {req.is_admin}."
    )
    db.add(audit)
    db.commit()
    db.refresh(target_user)

    scans_count = db.query(ScanRecord).filter(ScanRecord.user_id == target_user.id).count()
    return UserListItem(
        id=target_user.id,
        email=target_user.email,
        full_name=target_user.full_name,
        is_admin=target_user.is_admin,
        created_at=target_user.created_at,
        scan_count=scans_count
    )


@router.get("/audit-logs", response_model=List[AuditLogResponse])
def get_audit_logs(
    limit: int = Query(50, ge=1, le=200),
    offset: int = Query(0, ge=0),
    current_admin: User = Depends(require_admin),
    db: Session = Depends(get_db)
):
    """Retrieves immutable security audit logs for administrative oversight."""
    logs = db.query(AdminAuditLog).order_by(
        AdminAuditLog.timestamp.desc()
    ).offset(offset).limit(limit).all()
    return logs


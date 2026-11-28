import secrets
from typing import Optional, List
from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File, Form
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from database import User, CommunityReport, get_db
from schemas.community import CommunityReportResponse
from services.auth_service import get_current_user, get_optional_user
from services.storage_service import (
    save_community_attachment, get_attachment_path, delete_attachment
)

router = APIRouter(prefix="/community", tags=["Community Reporting"])


@router.post("/reports", response_model=CommunityReportResponse, status_code=status.HTTP_201_CREATED)
async def create_community_report(
    category: str = Form(...),
    description: str = Form(...),
    suspicious_url: Optional[str] = Form(None),
    phone_number: Optional[str] = Form(None),
    message: Optional[str] = Form(None),
    incident_date: Optional[str] = Form(None),
    screenshot: Optional[UploadFile] = File(None),
    current_user: Optional[User] = Depends(get_optional_user),
    db: Session = Depends(get_db)
):
    """
    Submits a new citizen cyber incident report with optional screenshot evidence.
    Generates a unique tracking reference (TSA-REP-XXXXXXXX).
    """
    screenshot_filename = None
    if screenshot and screenshot.filename:
        screenshot_filename = await save_community_attachment(screenshot)

    ref_id = f"TSA-REP-{secrets.token_hex(4).upper()}"

    report = CommunityReport(
        reference_id=ref_id,
        user_id=current_user.id if current_user else None,
        category=category.strip(),
        description=description.strip(),
        suspicious_url=suspicious_url.strip() if suspicious_url else None,
        phone_number=phone_number.strip() if phone_number else None,
        message=message.strip() if message else None,
        incident_date=incident_date.strip() if incident_date else None,
        screenshot_filename=screenshot_filename,
        status="Submitted",
        moderation_notes=None
    )
    db.add(report)
    db.commit()
    db.refresh(report)

    return report


@router.get("/reports", response_model=List[CommunityReportResponse])
def get_user_reports(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Retrieves all community incident reports submitted by the authenticated user."""
    reports = db.query(CommunityReport).filter(
        CommunityReport.user_id == current_user.id
    ).order_by(CommunityReport.created_at.desc()).all()
    return reports


@router.get("/reports/{report_id}", response_model=CommunityReportResponse)
def get_report_by_id(
    report_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Retrieves a single incident report. Restricted to the author or an administrator."""
    report = db.query(CommunityReport).filter(CommunityReport.id == report_id).first()
    if not report:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Report not found.")

    if not current_user.is_admin and report.user_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Access denied.")

    return report


@router.get("/reports/{report_id}/attachment")
def get_report_attachment(
    report_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Streams the private screenshot attachment for a report.
    Access strictly restricted to the report owner or an administrator.
    Guarded against path traversal.
    """
    report = db.query(CommunityReport).filter(CommunityReport.id == report_id).first()
    if not report or not report.screenshot_filename:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Attachment not found.")

    if not current_user.is_admin and report.user_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Access denied.")

    file_path = get_attachment_path(report.screenshot_filename)
    return FileResponse(path=file_path, filename=report.screenshot_filename)


@router.delete("/reports/{report_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_report(
    report_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Deletes an incident report and safely removes any attached screenshot from disk."""
    report = db.query(CommunityReport).filter(CommunityReport.id == report_id).first()
    if not report:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Report not found.")

    if not current_user.is_admin and report.user_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Access denied.")

    # Delete screenshot if present
    if report.screenshot_filename:
        delete_attachment(report.screenshot_filename)

    db.delete(report)
    db.commit()
    return None


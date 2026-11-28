from typing import Optional
from datetime import datetime
from pydantic import BaseModel, Field


class CommunityReportResponse(BaseModel):
    id: int
    reference_id: str
    user_id: Optional[int] = None
    category: str
    description: str
    suspicious_url: Optional[str] = None
    phone_number: Optional[str] = None
    message: Optional[str] = None
    incident_date: Optional[str] = None
    screenshot_filename: Optional[str] = None
    status: str
    moderation_notes: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True


class CommunityReportStatusUpdate(BaseModel):
    status: str = Field(..., description="'Submitted', 'Under Review', 'Verified', or 'Dismissed'")
    moderation_notes: Optional[str] = Field(None, max_length=2000)


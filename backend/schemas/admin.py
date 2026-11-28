from typing import Optional, List, Dict, Any
from datetime import datetime
from pydantic import BaseModel, Field


class AdminStatsResponse(BaseModel):
    total_scans: int
    high_risk_scans: int
    total_reports: int
    pending_reports: int
    verified_reports: int
    total_users: int
    activity_7_days: List[Dict[str, Any]]
    scan_types_distribution: List[Dict[str, Any]]
    risk_levels_distribution: List[Dict[str, Any]]


class UserListItem(BaseModel):
    id: int
    email: str
    full_name: str
    is_admin: bool
    created_at: datetime
    scan_count: int

    class Config:
        from_attributes = True


class UserRoleUpdateRequest(BaseModel):
    is_admin: bool = Field(..., description="Set True to promote to admin, False to demote")


class AuditLogResponse(BaseModel):
    id: int
    user_id: Optional[int]
    action: str
    target_type: Optional[str]
    target_id: Optional[str]
    details: Optional[str]
    timestamp: datetime

    class Config:
        from_attributes = True


import json
from datetime import datetime, timedelta
from typing import Optional
from pydantic import BaseModel, EmailStr, Field
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from database import User, PasswordResetToken, AdminAuditLog, get_db
from services.auth_service import (
    hash_password, verify_password, create_access_token,
    get_current_user, generate_password_reset_token, hash_token,
    RESET_TOKEN_EXPIRE_MINUTES
)
from services.mail_service import send_password_reset_email

router = APIRouter(prefix="/auth", tags=["Authentication"])


class RegisterRequest(BaseModel):
    email: EmailStr
    password: str = Field(..., min_length=8, description="Minimum 8 characters")
    full_name: str = Field(..., min_length=2, max_length=100)


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class ForgotPasswordRequest(BaseModel):
    email: EmailStr


class ResetPasswordRequest(BaseModel):
    token: str
    new_password: str = Field(..., min_length=8)


class AuthResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: dict


@router.post("/register", response_model=AuthResponse, status_code=status.HTTP_201_CREATED)
def register(req: RegisterRequest, db: Session = Depends(get_db)):
    """Registers a new user and issues a JWT session token."""
    existing = db.query(User).filter(User.email == req.email.lower().strip()).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="An account with this email already exists."
        )

    # First registered user becomes admin if no users exist
    is_first = db.query(User).count() == 0

    new_user = User(
        email=req.email.lower().strip(),
        hashed_password=hash_password(req.password),
        full_name=req.full_name.strip(),
        is_admin=is_first,
        token_version=1
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    token = create_access_token(new_user)
    return {
        "access_token": token,
        "token_type": "bearer",
        "user": {
            "id": new_user.id,
            "email": new_user.email,
            "full_name": new_user.full_name,
            "is_admin": new_user.is_admin
        }
    }


@router.post("/login", response_model=AuthResponse)
def login(req: LoginRequest, db: Session = Depends(get_db)):
    """Authenticates user credentials and returns a signed JWT access token."""
    user = db.query(User).filter(User.email == req.email.lower().strip()).first()
    if not user or not verify_password(req.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password."
        )

    token = create_access_token(user)
    return {
        "access_token": token,
        "token_type": "bearer",
        "user": {
            "id": user.id,
            "email": user.email,
            "full_name": user.full_name,
            "is_admin": user.is_admin
        }
    }


@router.get("/me")
def get_profile(current_user: User = Depends(get_current_user)):
    """Returns profile information for the authenticated user."""
    return {
        "id": current_user.id,
        "email": current_user.email,
        "full_name": current_user.full_name,
        "is_admin": current_user.is_admin,
        "created_at": current_user.created_at.isoformat()
    }


@router.post("/forgot-password")
def forgot_password(req: ForgotPasswordRequest, db: Session = Depends(get_db)):
    """
    Initiates two-step password reset.
    Returns a generic message regardless of user existence to prevent account enumeration.
    Dispatches email via SMTP or writes to .dev_mailbox.json.
    """
    user = db.query(User).filter(User.email == req.email.lower().strip()).first()
    if user:
        raw_token = generate_password_reset_token()
        hashed = hash_token(raw_token)
        expires = datetime.utcnow() + timedelta(minutes=RESET_TOKEN_EXPIRE_MINUTES)

        reset_entry = PasswordResetToken(
            user_id=user.id,
            token_hash=hashed,
            expires_at=expires,
            is_used=False
        )
        db.add(reset_entry)
        db.commit()

        # Send email (or write to dev mailbox)
        send_password_reset_email(user.email, raw_token)

    return {
        "message": "If an account exists with this email, password reset instructions have been dispatched."
    }


@router.post("/reset-password")
def reset_password(req: ResetPasswordRequest, db: Session = Depends(get_db)):
    """
    Consumes password reset token, updates password, increments user.token_version
    to invalidate existing sessions across all devices, and rejects expired or reused tokens.
    """
    hashed = hash_token(req.token.strip())
    token_record = db.query(PasswordResetToken).filter(
        PasswordResetToken.token_hash == hashed
    ).first()

    if not token_record or token_record.is_used:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid or already used password reset token."
        )

    if datetime.utcnow() > token_record.expires_at:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Password reset token has expired. Please request a new one."
        )

    user = db.query(User).filter(User.id == token_record.user_id).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="User associated with token not found."
        )

    # Update password and increment token_version for global session revocation
    user.hashed_password = hash_password(req.new_password)
    user.token_version += 1
    token_record.is_used = True

    # Audit log
    audit = AdminAuditLog(
        user_id=user.id,
        action="PASSWORD_RESET_SUCCESS",
        target_type="User",
        target_id=str(user.id),
        details="User successfully reset password and invalidated older active sessions."
    )
    db.add(audit)
    db.commit()

    return {
        "message": "Password successfully updated. All active sessions have been invalidated. Please log in with your new password."
    }


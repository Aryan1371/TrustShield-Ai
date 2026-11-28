#!/usr/bin/env python3
"""
TrustShield AI - First-Admin Bootstrap CLI Tool
Allows promoting or creating an initial system administrator ONLY when zero admins currently exist.
"""

import sys
import argparse
from datetime import datetime
from dotenv import load_dotenv

# Load local environment variables before database initialization
load_dotenv()

from database import SessionLocal, User, AdminAuditLog, init_db
from services.auth_service import hash_password


def bootstrap_admin():
    parser = argparse.ArgumentParser(description="Bootstrap the initial TrustShield AI administrator.")
    parser.add_argument("--email", help="Administrator email address")
    parser.add_argument("--password", help="Administrator password (min 8 chars)")
    parser.add_argument("--name", help="Administrator full name")

    args = parser.parse_args()

    # Initialize tables if not already present
    init_db()

    db = SessionLocal()
    try:
        # Check if an admin already exists in the system
        existing_admin = db.query(User).filter(User.is_admin == True).first()
        if existing_admin:
            print("\n❌ SECURITY LOCK: An administrator already exists in the system:")
            print(f"   Admin Email: {existing_admin.email} (ID: {existing_admin.id})")
            print("   For security reasons, bootstrap_admin CLI cannot run when an admin is already active.")
            print("   To manage admin roles, use the Admin Command Center inside the application.\n")
            sys.exit(1)

        email = args.email
        password = args.password
        name = args.name

        if not email:
            email = input("Enter Initial Admin Email: ").strip()
        if not name:
            name = input("Enter Initial Admin Full Name: ").strip()
        if not password:
            import getpass
            password = getpass.getpass("Enter Initial Admin Password (min 8 chars): ").strip()

        if not email or "@" not in email:
            print("❌ Error: Invalid email address provided.")
            sys.exit(1)

        if not password or len(password) < 8:
            print("❌ Error: Password must be at least 8 characters long.")
            sys.exit(1)

        if not name:
            name = "System Administrator"

        # Check if user with this email already exists
        existing_user = db.query(User).filter(User.email == email.lower().strip()).first()
        if existing_user:
            existing_user.is_admin = True
            existing_user.hashed_password = hash_password(password)
            user_id = existing_user.id
            action_desc = "Promoted existing user to first administrator via CLI"
        else:
            new_user = User(
                email=email.lower().strip(),
                hashed_password=hash_password(password),
                full_name=name.strip(),
                is_admin=True,
                token_version=1
            )
            db.add(new_user)
            db.flush()
            user_id = new_user.id
            action_desc = "Created new first administrator account via CLI"

        # Record audit log
        audit = AdminAuditLog(
            user_id=user_id,
            action="BOOTSTRAP_FIRST_ADMIN",
            target_type="User",
            target_id=str(user_id),
            details=action_desc
        )
        db.add(audit)
        db.commit()

        print("\n✅ SUCCESS: Initial administrator successfully configured!")
        print(f"   Email: {email}")
        print(f"   Name: {name}")
        print("   Role: Administrator (is_admin = True)")
        print("   Audit record created.\n")

    finally:
        db.close()


if __name__ == "__main__":
    bootstrap_admin()


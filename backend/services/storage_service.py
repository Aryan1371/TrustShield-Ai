import os
import uuid
from pathlib import Path
from typing import Optional, Tuple
from fastapi import HTTPException, UploadFile, status
from PIL import Image

STREAM_CHUNK_SIZE = 64 * 1024  # 64 KB chunks
MAX_COMMUNITY_ATTACHMENT_SIZE_MB = int(os.getenv("MAX_COMMUNITY_ATTACHMENT_SIZE_MB", "5"))
MAX_BYTES = MAX_COMMUNITY_ATTACHMENT_SIZE_MB * 1024 * 1024

ALLOWED_IMAGE_FORMATS = {"PNG", "JPEG", "WEBP"}
ALLOWED_EXTENSIONS = {
    "png": ".png",
    "jpg": ".jpg",
    "jpeg": ".jpeg",
    "webp": ".webp"
}

BASE_DIR = Path("/tmp") if os.getenv("VERCEL") else Path(__file__).resolve().parent.parent
UPLOAD_DIR = BASE_DIR / os.getenv("COMMUNITY_UPLOAD_DIR", "uploads/reports")


def ensure_upload_dir():
    """Ensures the private storage directory exists."""
    UPLOAD_DIR.mkdir(parents=True, exist_ok=True)


async def save_community_attachment(file: UploadFile) -> str:
    """
    Streams an uploaded screenshot with bounded memory chunks up to MAX_COMMUNITY_ATTACHMENT_SIZE_MB.
    Validates true image structure via Pillow.
    Saves file under a random opaque UUID name to prevent collision and path traversal.
    Returns the sanitized opaque filename.
    """
    ensure_upload_dir()

    # Step 1: Stream bytes with bounded memory
    total_size = 0
    temp_filename = f"temp_upload_{uuid.uuid4().hex}"
    temp_path = UPLOAD_DIR / temp_filename

    try:
        with open(temp_path, "wb") as f_out:
            while True:
                chunk = await file.read(STREAM_CHUNK_SIZE)
                if not chunk:
                    break
                total_size += len(chunk)
                if total_size > MAX_BYTES:
                    raise HTTPException(
                        status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
                        detail=f"Attachment exceeds maximum allowed size of {MAX_COMMUNITY_ATTACHMENT_SIZE_MB}MB."
                    )
                f_out.write(chunk)

        if total_size == 0:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Empty file uploaded."
            )

        # Step 2: Validate image content with Pillow
        try:
            with Image.open(temp_path) as img:
                img_format = img.format.upper() if img.format else ""
                if img_format not in ALLOWED_IMAGE_FORMATS:
                    raise HTTPException(
                        status_code=status.HTTP_415_UNSUPPORTED_MEDIA_TYPE,
                        detail=f"Unsupported image format: {img_format}. Allowed: PNG, JPEG, WEBP."
                    )
                # Verify image integrity
                img.verify()
        except HTTPException:
            raise
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Corrupted or invalid image file: {str(e)}"
            )

        # Step 3: Determine extension and rename to opaque UUID
        ext = ".png" if img_format == "PNG" else (".webp" if img_format == "WEBP" else ".jpg")
        final_filename = f"report_att_{uuid.uuid4().hex}{ext}"
        final_path = UPLOAD_DIR / final_filename

        os.rename(temp_path, final_path)
        return final_filename

    except Exception:
        if temp_path.exists():
            try:
                os.remove(temp_path)
            except OSError:
                pass
        raise


def get_attachment_path(filename: str) -> Path:
    """
    Validates that the requested filename is strictly inside UPLOAD_DIR and protects against path traversal.
    """
    ensure_upload_dir()
    # Reject path components
    if "/" in filename or "\\" in filename or ".." in filename:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid attachment identifier.")

    target_path = (UPLOAD_DIR / filename).resolve()
    upload_dir_resolved = UPLOAD_DIR.resolve()

    # Path traversal guard
    try:
        common = os.path.commonpath([str(target_path), str(upload_dir_resolved)])
        if common != str(upload_dir_resolved):
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Access denied.")
    except Exception:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Access denied.")

    if not target_path.exists() or not target_path.is_file():
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Attachment not found.")

    return target_path


def delete_attachment(filename: Optional[str]) -> bool:
    """Safely deletes an attachment file from disk."""
    if not filename:
        return False
    try:
        path = get_attachment_path(filename)
        if path.exists():
            os.remove(path)
            return True
    except Exception:
        pass
    return False


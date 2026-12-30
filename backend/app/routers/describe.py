
import logging
import uuid
from typing import Literal

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from sqlalchemy.orm import Session

from ..config import UPLOAD_DIR
from ..database import get_db
from ..deps import get_current_user
from ..describer import DescriberError, describe_image
from ..models import ImageDescription, User
from ..responses import ok
from .records import record_out

router = APIRouter(prefix="/describe", tags=["describe"])

MAX_BYTES = 8 * 1024 * 1024  # 8 MB


def sniff(data: bytes):
    """File ke asli bytes dekh kar type batata hai."""
    if data.startswith(b"\xff\xd8\xff"):
        return "image/jpeg", ".jpg"
    if data.startswith(b"\x89PNG\r\n\x1a\n"):
        return "image/png", ".png"
    if data[:4] == b"RIFF" and data[8:12] == b"WEBP":
        return "image/webp", ".webp"
    return None


@router.post("", status_code=201)
def describe(
    image: UploadFile = File(...),
    prompt: str = Form(..., min_length=1, max_length=1000),
    detail: Literal["short", "detailed"] = Form("short"),
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    data = image.file.read(MAX_BYTES + 1)
    if len(data) > MAX_BYTES:
        raise HTTPException(400, "Image too large (max 8 MB)")
    kind = sniff(data)
    if kind is None:
        raise HTTPException(400, "Unsupported image. Use JPEG, PNG or WEBP.")
    mime, ext = kind

    try:
        answer = describe_image(data, mime, prompt, detail)
    except DescriberError as e:
        logging.getLogger("uvicorn.error").warning("Describer failed: %s", e)
        raise HTTPException(
            503,
            "The AI model is not available right now. Please try again.",
        )

    filename = f"{uuid.uuid4().hex}{ext}"
    path = UPLOAD_DIR / filename
    path.write_bytes(data)
    try:
        rec = ImageDescription(
            user_id=user.id,
            title=(image.filename or "image")[:200],
            category=detail,
            description=answer,
            prompt=prompt,
            image_filename=filename,
            mime_type=mime,
        )
        db.add(rec)
        db.commit()
        db.refresh(rec)
    except Exception:
        path.unlink(missing_ok=True)
        raise
    return ok(record_out(rec), "Described")

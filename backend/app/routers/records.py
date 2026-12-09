from cryptography.fernet import InvalidToken
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..database import get_db
from ..deps import get_current_user
from ..models import ImageDescription, User
from ..responses import ok
from ..schemas import RecordIn
from ..security import decrypt_text, encrypt_text

router = APIRouter(prefix="/records", tags=["records"])


def record_out(r: ImageDescription) -> dict:
    phone = None
    if r.contact_phone_encrypted:
        try:
            phone = decrypt_text(r.contact_phone_encrypted)
        except InvalidToken:
            phone = None  # key badal gayi ho to crash nahi
    return {
        "id": r.id,
        "title": r.title,
        "category": r.category,
        "description": r.description,
        "contact_phone": phone,
        "created_at": r.created_at.isoformat(),
    }


def get_allowed(db: Session, record_id: int, user: User) -> ImageDescription:
    rec = db.get(ImageDescription, record_id)
    if rec is None:
        raise HTTPException(404, "Record not found")
    if rec.user_id != user.id and user.role != "admin":
        raise HTTPException(403, "Not allowed")
    return rec


def enc(phone: str | None) -> str | None:
    return encrypt_text(phone) if phone else None


@router.post("", status_code=201)
def create_record(body: RecordIn, user: User = Depends(get_current_user),
                  db: Session = Depends(get_db)):
    rec = ImageDescription(
        user_id=user.id, title=body.title, category=body.category,
        description=body.description, contact_phone_encrypted=enc(body.contact_phone),
        image_filename="",
    )
    db.add(rec)
    db.commit()
    db.refresh(rec)
    return ok(record_out(rec), "Record created")


@router.get("")
def list_records(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    q = select(ImageDescription).order_by(ImageDescription.id.desc())
    if user.role != "admin":
        q = q.where(ImageDescription.user_id == user.id)
    return ok([record_out(r) for r in db.scalars(q).all()])


@router.get("/{record_id}")
def read_record(record_id: int, user: User = Depends(get_current_user),
                db: Session = Depends(get_db)):
    return ok(record_out(get_allowed(db, record_id, user)))


@router.put("/{record_id}")
def update_record(record_id: int, body: RecordIn, user: User = Depends(get_current_user),
                  db: Session = Depends(get_db)):
    rec = get_allowed(db, record_id, user)
    rec.title, rec.category, rec.description = body.title, body.category, body.description
    rec.contact_phone_encrypted = enc(body.contact_phone)
    db.commit()
    return ok(record_out(rec), "Record updated")


@router.delete("/{record_id}")
def delete_record(record_id: int, user: User = Depends(get_current_user),
                  db: Session = Depends(get_db)):
    db.delete(get_allowed(db, record_id, user))
    db.commit()
    return ok(None, "Record deleted")
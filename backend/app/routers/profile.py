from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from ..database import get_db
from ..deps import get_current_user
from ..models import User
from ..responses import ok
from ..schemas import ProfileIn
from ..security import decrypt_text, encrypt_text
from .auth import user_out

router = APIRouter(prefix="/profile", tags=["profile"])


@router.get("")
def get_profile(user: User = Depends(get_current_user)):
    phone = decrypt_text(user.phone_encrypted) if user.phone_encrypted else None
    return ok({**user_out(user), "phone": phone})


@router.put("")
def update_profile(
    body: ProfileIn,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    user.phone_encrypted = encrypt_text(body.phone)
    db.commit()
    return ok(None, "Profile updated")

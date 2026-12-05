from fastapi import APIRouter, Depends, HTTPException, Response
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..config import COOKIE_SECURE, JWT_EXPIRE_MINUTES
from ..database import get_db
from ..deps import get_current_user
from ..models import User
from ..responses import ok
from ..schemas import ChangePasswordIn, LoginIn, RegisterIn
from ..security import create_token, encrypt_text, hash_password, verify_password

router = APIRouter(prefix="/auth", tags=["auth"])


def user_out(user: User) -> dict:
    return {"id": user.id, "email": user.email, "role": user.role}


@router.post("/register", status_code=201)
def register(body: RegisterIn, db: Session = Depends(get_db)):
    email = body.email.lower()
    if db.scalar(select(User).where(User.email == email)):
        raise HTTPException(400, "Email already registered")
    user = User(
        email=email,
        password_hash=hash_password(body.password),
        role="user",  # admin kabhi register se nahi banta
        phone_encrypted=encrypt_text(body.phone) if body.phone else None,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return ok(user_out(user), "Registered")


@router.post("/login")
def login(body: LoginIn, response: Response, db: Session = Depends(get_db)):
    user = db.scalar(select(User).where(User.email == body.email.lower()))
    if not user or not verify_password(body.password, user.password_hash):
        raise HTTPException(401, "Invalid email or password")  # dono cases ek jaisa message
    response.set_cookie(
        "token",
        create_token(user.id, user.role),
        httponly=True,
        secure=COOKIE_SECURE,
        samesite="strict",
        max_age=JWT_EXPIRE_MINUTES * 60,
        path="/",
    )
    return ok(user_out(user), "Logged in")


@router.post("/logout")
def logout(response: Response):
    response.delete_cookie("token", path="/")
    return ok(None, "Logged out")


@router.get("/me")
def me(user: User = Depends(get_current_user)):
    return ok(user_out(user))


@router.post("/change-password")
def change_password(
    body: ChangePasswordIn,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if not verify_password(body.old_password, user.password_hash):
        raise HTTPException(400, "Old password is incorrect")
    user.password_hash = hash_password(body.new_password)
    db.commit()
    return ok(None, "Password changed")

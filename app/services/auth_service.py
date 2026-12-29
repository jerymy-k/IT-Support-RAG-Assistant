from sqlalchemy import select
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from app.models.user import User
from app.schemas.auth import RegisterRequest
from app.core.security import hash_password
from app.core.exceptions import AppException

from app.schemas.auth import LoginRequest
from app.core.security import verify_password, create_access_token


def register_user(db: Session, data: RegisterRequest) -> User:
    email = data.email.lower()

    existing_user = db.scalar(
        select(User).where(User.email == email)
    )

    if existing_user:
        raise AppException("Email already registered", 409)

    user = User(
        email=email,
        hashedpassword=hash_password(data.password)
    )

    db.add(user)

    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        if getattr(exc.orig, "sqlstate", None) == "23505":
            raise AppException("Email already registered", 409) from exc
        raise

    db.refresh(user)

    return user

def login_user(db: Session, data: LoginRequest) -> dict:
    user = db.scalar(
        select(User).where(User.email == data.email.lower())
    )

    if user is None or not verify_password(
        data.password, user.hashedpassword
    ):
        raise AppException("Invalid credentials", 401)

    if not user.isactive:
        raise AppException("Account disabled", 403)

    return {
        "access_token": create_access_token(user.id),
        "token_type": "bearer"
    }




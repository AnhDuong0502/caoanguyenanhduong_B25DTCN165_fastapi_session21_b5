import secrets
from datetime import datetime, timedelta

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from models.device import Device
from models.refresh_token import RefreshToken
from models.user import User
from schemas.auth import LoginRequest, RegisterRequest
from service.security import create_security_log
from utils.generateJWT import generate_access_token
from utils.hashpassword import hash_password
from utils.verify_password import verify_password


def register_user(data: RegisterRequest, db: Session):
    existing_user = db.query(User).filter(User.email == data.email).first()
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email đã tồn tại",
        )

    user = User(
        email=str(data.email),
        password_hash=hash_password(data.password),
        role="student",
        is_active=True,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


def login_user(data: LoginRequest, db: Session, ip_address: str, user_agent: str):
    user = db.query(User).filter(User.email == str(data.email)).first()

    if not user or not verify_password(data.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Email hoặc mật khẩu không đúng",
        )

    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Tài khoản đã bị khóa",
        )

    user.failed_attempts = 0
    db.commit()

    payload = {
        "sub": user.email,
        "user_id": user.id,
        "role": user.role,
    }
    access_token = generate_access_token(payload, timedelta(minutes=15))

    refresh_token_value = secrets.token_urlsafe(64)
    refresh_token = RefreshToken(
        user_id=user.id,
        token=refresh_token_value,
        expires_at=datetime.now() + timedelta(days=7),
        revoked=False,
    )
    db.add(refresh_token)

    device = Device(
        user_id=user.id,
        device_name=user_agent,
        ip_address=ip_address,
        user_agent=user_agent,
        last_login=datetime.now(),
    )
    db.add(device)

    create_security_log(db, user.id, "LOGIN_SUCCESS", ip_address)
    db.commit()

    return {
        "accessToken": access_token,
        "refreshToken": refresh_token_value,
        "tokenType": "bearer",
    }

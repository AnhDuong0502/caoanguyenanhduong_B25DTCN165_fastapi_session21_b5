from datetime import datetime, timedelta

import secrets
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from database import get_db
from models.device import Device
from models.refresh_token import RefreshToken
from utils.generateJWT import generate_access_token

router = APIRouter(prefix="/security", tags=["Security"])


@router.post("/refresh")
def refresh_access_token(refresh_token: str, db: Session = Depends(get_db)):
    token = db.query(RefreshToken).filter(RefreshToken.token == refresh_token).first()

    if not token:
        raise HTTPException(
            status_code=401,
            detail="Refresh Token không hợp lệ",
        )
    if token.revoked:
        raise HTTPException(
            status_code=401,
            detail="Refresh Token đã bị thu hồi",
        )
    if datetime.now() > token.expires_at:
        raise HTTPException(
            status_code=401,
            detail="Refresh Token đã hết hạn",
        )

    token.revoked = True

    new_refresh_token = secrets.token_urlsafe(64)
    new_token = RefreshToken(
        user_id=token.user_id,
        token=new_refresh_token,
        expires_at=datetime.now() + timedelta(days=7),
        revoked=False,
    )
    db.add(new_token)

    access_token = generate_access_token(
        {"user_id": token.user_id}, timedelta(minutes=15)
    )
    db.commit()
    return {
        "accessToken": access_token,
        "refreshToken": new_refresh_token,
        "tokenType": "bearer",
    }


@router.post("/revoke")
def revoke_refresh_token(refresh_token: str, db: Session = Depends(get_db)):
    token = db.query(RefreshToken).filter(RefreshToken.token == refresh_token).first()
    if not token:
        raise HTTPException(
            status_code=404,
            detail="Token không tồn tại",
        )

    token.revoked = True
    db.commit()
    return {"message": "Token đã bị thu hồi"}


@router.get("/devices")
def get_devices(user_id: int, db: Session = Depends(get_db)):
    devices = db.query(Device).filter(Device.user_id == user_id).all()
    return devices

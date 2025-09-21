from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from datetime import datetime, timedelta
from jose import jwt
from app.db import get_db
from app import models, schemas
from app.routers.auth import hash_password
from app.config import SECRET_KEY

router = APIRouter(prefix="/auth", tags=["auth"])

def create_reset_token(email: str) -> str:
    payload = {
        "sub": email,
        "purpose": "password_reset",
        "exp": datetime.utcnow() + timedelta(minutes=15)
    }
    return jwt.encode(payload, SECRET_KEY, algorithm="HS256")

def decode_reset_token(token: str) -> str:
    try:
        data = jwt.decode(token, SECRET_KEY, algorithms=["HS256"])
        if data.get("purpose") != "password_reset":
            raise HTTPException(status_code=400, detail="Invalid reset token")
        return data["sub"]
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=400, detail="Reset token expired")
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid reset token")

@router.post("/password/reset-request", status_code=201)
def password_reset_request(body: schemas.PasswordResetRequest, db: Session = Depends(get_db)):
    user = db.query(models.User).filter(models.User.email == body.email).first()
    if not user:
        return {"detail": "If the email exists, reset instructions have been sent"}

    token = create_reset_token(user.email)
    return {"reset_token": token}

@router.post("/password/reset", status_code=201)
def password_reset_set(body: schemas.PasswordResetSet, db: Session = Depends(get_db)):
    email = decode_reset_token(body.token)
    user = db.query(models.User).filter(models.User.email == email).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    user.hashed_password = hash_password(body.new_password)
    db.add(user)
    db.commit()
    return {"detail": "Password updated"}

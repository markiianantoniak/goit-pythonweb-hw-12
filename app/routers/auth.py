from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from app import models, schemas
from app.db import get_db
from app.schemas import Token
from app.access import hash_password, verify_password, create_access_token, decode_token
from app.email_verification import send_verification_email
from jose import jwt, JWTError
from datetime import datetime, timedelta
from app.config import SECRET_KEY
router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/register", status_code=201, response_model=Token)
def register(user_in: schemas.UserRegister, db: Session = Depends(get_db)):
    """
    Реєструє нового користувача.

    - Перевіряє, чи email вже існує.
    - Хешує пароль.
    - Зберігає користувача у базі.

    :param user: Дані для реєстрації (username, email, password).
    :param db: Сесія SQLAlchemy.
    :return: Створений користувач без пароля.
    """             
    exists = db.query(models.User)  .filter(models.User.email == user_in.email).first()
    if exists:
        raise HTTPException(status_code=409, detail="User already exists")
    user = models.User(
        email=user_in.email,
        username=user_in.username,
        hashed_password=hash_password(user_in.password)
    )
    db.add(user)
    db.commit()
    db.refresh(user)

    send_verification_email(user.email)
    token = create_access_token({"sub": user.email})
    return {"access_token": token, "token_type": "bearer"}


@router.post("/login", response_model=schemas.Token)
def login(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    """
    Аутентифікація користувача.

    - Перевіряє email і пароль.
    - Повертає JWT access_token.

    :param payload: Дані для входу (email, password).
    :param db: Сесія SQLAlchemy.
    :return: JWT токен доступу.
    """
    user = db.query(models.User).filter(models.User.email == form_data.username).first()
    if not user or not verify_password(form_data.password, user.hashed_password):
        raise HTTPException(status_code=401, detail="Invalid credentials")

    token = create_access_token({"sub": user.email})
    return {"access_token": token, "token_type": "bearer"}


@router.get("/verify")
def verify_email(token: str, db: Session = Depends(get_db)):
    """
    Підтверджує email користувача за допомогою токена.

    - Декодує токен і отримує email.
    - Шукає користувача у базі даних за email.
    - Якщо користувач знайдений і ще не верифікований — встановлює `verified=True`.
    - Якщо користувач уже верифікований — повертає відповідне повідомлення.

    :param token: JWT токен, отриманий користувачем для підтвердження email.
    :param db: Сесія SQLAlchemy для доступу до бази даних.
    :raises HTTPException 400: Якщо токен недійсний.
    :raises HTTPException 404: Якщо користувача з таким email не знайдено.
    :return: JSON-відповідь з повідомленням про статус верифікації.
    """
    try:
        payload = decode_token(token)
        email = payload.get("sub")
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid token")

    user = db.query(models.User).filter(models.User.email == email).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    if user.verified:
        return {"message": "Already verified"}

    user.verified = True
    db.add(user)
    db.commit()
    return {"message": "Email verified"}
def create_reset_token(email: str) -> str:
    """
    Генерує короткоживучий токен для скидання пароля.
    """
    payload = {
        "sub": email,
        "purpose": "password_reset",
        "exp": datetime.utcnow() + timedelta(minutes=15)
    }
    return jwt.encode(payload, SECRET_KEY, algorithm="HS256")

def decode_reset_token(token: str) -> str:
    """
    Декодує токен для скидання пароля і повертає email.
    """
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
    """
    Запит на скидання пароля.
    Якщо email існує — генерує reset-токен (у продакшн надсилається на пошту).
    """
    user = db.query(models.User).filter(models.User.email == body.email).first()
    if not user:
        return {"detail": "If the email exists, reset instructions have been sent"}

    token = create_reset_token(user.email)
    return {"reset_token": token}


@router.post("/password/reset", status_code=201)
def password_reset_set(body: schemas.PasswordResetSet, db: Session = Depends(get_db)):
    """
    Встановлює новий пароль користувачу після перевірки reset-токена.
    """
    email = decode_reset_token(body.token)
    user = db.query(models.User).filter(models.User.email == email).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    user.hashed_password = hash_password(body.new_password)
    db.add(user)
    db.commit()
    return {"detail": "Password updated"}
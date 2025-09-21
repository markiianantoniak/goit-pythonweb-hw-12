import pytest
from fastapi import HTTPException
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app import models
from app.access import (
    hash_password,
    verify_password,
    create_access_token,
    decode_token,
    get_current_user,
)


# ---- Тестова БД ----
SQLALCHEMY_DATABASE_URL = "sqlite:///:memory:"
engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


@pytest.fixture(scope="function")
def db_session():
    models.Base.metadata.create_all(bind=engine)
    session = TestingSessionLocal()
    try:
        yield session
    finally:
        session.close()
        models.Base.metadata.drop_all(bind=engine)


@pytest.fixture
def test_user(db_session):
    """Створюємо користувача в тестовій БД"""
    hashed = hash_password("secret123")
    user = models.User(username="tester", email="tester@example.com", hashed_password=hashed)
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)
    return user


# ---- Тести ----

def test_hash_and_verify_password():
    plain = "mysecret"
    hashed = hash_password(plain)
    assert hashed != plain
    assert verify_password(plain, hashed)
    assert not verify_password("wrongpass", hashed)


def test_create_and_decode_token():
    data = {"sub": "tester@example.com"}
    token = create_access_token(data, expires_minutes=5)
    decoded = decode_token(token)
    assert decoded["sub"] == "tester@example.com"
    assert "exp" in decoded


def test_expired_token():
    data = {"sub": "expired@example.com"}
    token = create_access_token(data, expires_minutes=-1)  # прострочений
    with pytest.raises(Exception):
        decode_token(token)


def test_get_current_user_success(db_session, test_user):
    token = create_access_token({"sub": test_user.email})
    user = get_current_user(token=token, db=db_session)
    assert user.email == test_user.email
    assert user.username == test_user.username


def test_get_current_user_invalid_token(db_session):
    with pytest.raises(HTTPException) as exc:
        get_current_user(token="not_a_token", db=db_session)
    assert exc.value.status_code == 401


def test_get_current_user_nonexistent_user(db_session):
    token = create_access_token({"sub": "nouser@example.com"})
    with pytest.raises(HTTPException) as exc:
        get_current_user(token=token, db=db_session)
    assert exc.value.status_code == 401


def test_get_current_user_missing_sub(db_session):
    token = create_access_token({})
    with pytest.raises(HTTPException) as exc:
        get_current_user(token=token, db=db_session)
    assert exc.value.status_code == 401

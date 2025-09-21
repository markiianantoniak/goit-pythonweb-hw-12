import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.main import app
from app.db import get_db
from app.models import Base


def test_register_user(client, monkeypatch):
    monkeypatch.setattr("app.email_verification.send_verification_email", lambda x: None)
    response = client.post("/auth/register", json={
        "username": "testuser",
        "email": "test@example.com",
        "password": "secret123"
    })
    assert response.status_code == 201
    data = response.json()
    assert "access_token" in data
    assert data["token_type"] == "bearer"


def test_register_existing_user(client, monkeypatch):
    monkeypatch.setattr("app.email_verification.send_verification_email", lambda x: None)
    client.post("/auth/register", json={
        "username": "testuser",
        "email": "test@example.com",
        "password": "secret123"
    })
    response = client.post("/auth/register", json={
        "username": "testuser",
        "email": "test@example.com",
        "password": "secret123"
    })
    assert response.status_code == 409


def test_login_success(client, monkeypatch):
    monkeypatch.setattr("app.email_verification.send_verification_email", lambda x: None)
    client.post("/auth/register", json={
        "username": "testuser",
        "email": "login@example.com",
        "password": "secret123"
    })
    response = client.post("/auth/login", data={
        "username": "login@example.com",
        "password": "secret123"
    })
    assert response.status_code == 200
    assert "access_token" in response.json()


def test_login_invalid_password(client, monkeypatch):
    monkeypatch.setattr("app.email_verification.send_verification_email", lambda x: None)
    client.post("/auth/register", json={
        "username": "testuser",
        "email": "wrongpass@example.com",
        "password": "secret123"
    })
    response = client.post("/auth/login", data={
        "username": "wrongpass@example.com",
        "password": "badpass"
    })
    assert response.status_code == 401


def test_verify_email(client, monkeypatch):
    monkeypatch.setattr("app.email_verification.send_verification_email", lambda x: None)
    register_resp = client.post("/auth/register", json={
        "username": "testuser",
        "email": "verify@example.com",
        "password": "secret123"
    })
    token = register_resp.json()["access_token"]
    response = client.get(f"/auth/verify?token={token}")
    assert response.status_code == 200
    assert response.json()["message"] in ["Email verified", "Already verified"]


def test_password_reset_request_and_set(client, monkeypatch):
    monkeypatch.setattr("app.email_verification.send_verification_email", lambda x: None)
    client.post("/auth/register", json={
        "username": "resetuser",
        "email": "reset@example.com",
        "password": "oldpass"
    })
    resp = client.post("/auth/password/reset-request", json={"email": "reset@example.com"})
    assert resp.status_code == 201
    reset_token = resp.json()["reset_token"]
    resp2 = client.post("/auth/password/reset", json={
        "token": reset_token,
        "new_password": "newpass123"
    })
    assert resp2.status_code == 201
    assert resp2.json()["detail"] == "Password updated"
    login_resp = client.post("/auth/login", data={
        "username": "reset@example.com",
        "password": "newpass123"
    })
    assert login_resp.status_code == 200
    assert "access_token" in login_resp.json()

import pytest
from datetime import date
from pydantic import ValidationError

from app import schemas


def test_user_register_valid():
    data = {"email": "test@example.com", "username": "tester", "password": "secret123"}
    user = schemas.UserRegister(**data)
    assert user.email == "test@example.com"
    assert user.username == "tester"
    assert user.password == "secret123"


def test_user_register_invalid_email():
    data = {"email": "not-an-email", "username": "tester", "password": "secret123"}
    with pytest.raises(ValidationError):
        schemas.UserRegister(**data)


def test_token_schema():
    token = schemas.Token(access_token="abc123", token_type="bearer")
    assert token.access_token == "abc123"
    assert token.token_type == "bearer"


def test_contact_create_valid():
    data = {
        "first_name": "John",
        "last_name": "Doe",
        "email": "john@example.com",
        "birthday": date(2000, 1, 1),
    }
    contact = schemas.ContactCreate(**data)
    assert contact.first_name == "John"
    assert contact.birthday == date(2000, 1, 1)


def test_contact_update_partial():
    contact = schemas.ContactUpdate(first_name="Jane")
    assert contact.first_name == "Jane"
    assert contact.last_name is None


def test_contact_out_with_orm_mode():
    class DummyContact:
        def __init__(self, id, first_name, last_name, email, birthday):
            self.id = id
            self.first_name = first_name
            self.last_name = last_name
            self.email = email
            self.birthday = birthday

    dummy = DummyContact(1, "John", "Doe", "john@example.com", date(2000, 1, 1))
    contact_out = schemas.ContactOut.from_orm(dummy)
    assert contact_out.id == 1
    assert contact_out.email == "john@example.com"


def test_user_out_with_orm_mode():
    class DummyUser:
        def __init__(self, id, username, email, verified):
            self.id = id
            self.username = username
            self.email = email
            self.verified = verified

    dummy = DummyUser(1, "tester", "tester@example.com", True)
    user_out = schemas.UserOut.from_orm(dummy)
    assert user_out.id == 1
    assert user_out.verified is True


def test_password_reset_request_valid():
    req = schemas.PasswordResetRequest(email="reset@example.com")
    assert req.email == "reset@example.com"


def test_password_reset_request_invalid_email():
    with pytest.raises(ValidationError):
        schemas.PasswordResetRequest(email="invalid")


def test_password_reset_set_valid():
    reset = schemas.PasswordResetSet(token="sometoken", new_password="newpass123")
    assert reset.token == "sometoken"
    assert reset.new_password == "newpass123"


def test_password_reset_set_short_password():
    with pytest.raises(ValidationError):
        schemas.PasswordResetSet(token="sometoken", new_password="short")

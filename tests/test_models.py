import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from datetime import date

from app.models import Base, User, Contact


SQLALCHEMY_DATABASE_URL = "sqlite:///:memory:"
engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


@pytest.fixture(scope="function")
def db_session():
    Base.metadata.create_all(bind=engine)
    session = TestingSessionLocal()
    try:
        yield session
    finally:
        session.close()
        Base.metadata.drop_all(bind=engine)


def test_create_user(db_session):
    user = User(
        username="testuser",
        email="test@example.com",
        hashed_password="hashed123",
        verified=True,
        confirmed=True,
    )
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)

    assert user.id is not None
    assert user.username == "testuser"
    assert user.email == "test@example.com"
    assert user.verified is True
    assert user.confirmed is True


def test_create_contact(db_session):
    contact = Contact(
        first_name="John",
        last_name="Doe",
        email="johndoe@example.com",
        birthday=date(2000, 1, 1),
    )
    db_session.add(contact)
    db_session.commit()
    db_session.refresh(contact)

    assert contact.id is not None
    assert contact.first_name == "John"
    assert contact.last_name == "Doe"
    assert contact.email == "johndoe@example.com"
    assert str(contact.birthday) == "2000-01-01"


def test_unique_constraints(db_session):
    user1 = User(username="uniqueuser", email="unique@example.com", hashed_password="pass1")
    user2 = User(username="uniqueuser", email="unique@example.com", hashed_password="pass2")

    db_session.add(user1)
    db_session.commit()

    db_session.add(user2)
    with pytest.raises(Exception): 
        db_session.commit()

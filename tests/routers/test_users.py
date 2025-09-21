import io


import pytest

def test_read_me(client, db_session):
    from app.models import User
    from app.routers import auth

    user = User(
        username="meuser",
        email="me@example.com",
        hashed_password=auth.hash_password("secret123"),
    )
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)

    from app import access
    def override_get_current_user():
        return user
    client.app.dependency_overrides[access.get_current_user] = override_get_current_user

    response = client.get("/users/me")
    assert response.status_code == 200
    data = response.json()
    assert data["email"] == "me@example.com"
    assert data["username"] == "meuser"



def test_update_avatar(client, db_session):
    from app.models import User
    from app.routers import auth
    from app import access

    user = User(
        username="avataruser",
        email="avatar@example.com",
        hashed_password=auth.hash_password("secret123"),
    )
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)

    def override_get_current_user():
        return user
    client.app.dependency_overrides[access.get_current_user] = override_get_current_user

    file_content = b"fake image data"
    files = {"file": ("avatar.png", io.BytesIO(file_content), "image/png")}

    response = client.post("/users/avatar", files=files)
    assert response.status_code == 200
    data = response.json()
    assert data["email"] == "avatar@example.com"
    assert data["avatar_url"] == "http://fake.cdn/avatar.png"

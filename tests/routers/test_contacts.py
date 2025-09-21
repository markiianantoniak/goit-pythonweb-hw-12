import datetime

def test_create_contact(client):
    payload = {
        "first_name": "John",
        "last_name": "Doe",
        "email": "john@example.com",
        "birthday": "1990-01-01"
    }
    response = client.post("/contacts", json=payload)
    assert response.status_code == 201
    data = response.json()
    assert data["first_name"] == "John"
    assert data["last_name"] == "Doe"
    assert data["email"] == "john@example.com"
    assert "id" in data


def test_list_contacts(client):
    payload = {
        "first_name": "Test",
        "last_name": "User",
        "email": "test@example.com",
        "birthday": "1990-01-01"
    }
    client.post("/contacts", json=payload)

    response = client.get("/contacts")
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    assert any(c["email"] == "test@example.com" for c in data)



def test_get_contact(client):

    payload = {
        "first_name": "Alice",
        "last_name": "Smith",
        "email": "alice@example.com",
        "birthday": "1995-05-05"
    }
    create_resp = client.post("/contacts", json=payload)
    contact_id = create_resp.json()["id"]


    response = client.get(f"/contacts/{contact_id}")
    assert response.status_code == 200
    data = response.json()
    assert data["first_name"] == "Alice"
    assert data["email"] == "alice@example.com"


def test_update_contact(client):

    payload = {
        "first_name": "Bob",
        "last_name": "Marley",
        "email": "bob@example.com",
        "birthday": "1980-12-12"
    }
    create_resp = client.post("/contacts", json=payload)
    contact_id = create_resp.json()["id"]


    update_payload = {
        "first_name": "Bobby",
        "last_name": "Marley",
        "email": "bob@example.com",
        "birthday": "1980-12-12"
    }
    response = client.put(f"/contacts/{contact_id}", json=update_payload)
    assert response.status_code == 200
    data = response.json()
    assert data["first_name"] == "Bobby"


def test_delete_contact(client):
    payload = {
        "first_name": "Charlie",
        "last_name": "Brown",
        "email": "charlie@example.com",
        "birthday": "2000-07-07"
    }
    create_resp = client.post("/contacts", json=payload)
    contact_id = create_resp.json()["id"]

    response = client.delete(f"/contacts/{contact_id}")
    assert response.status_code == 204


    response = client.get(f"/contacts/{contact_id}")
    assert response.status_code == 404


def test_upcoming_birthdays(client):
    today = datetime.date.today()
    upcoming_birthday = today + datetime.timedelta(days=3)

    payload = {
        "first_name": "Birthday",
        "last_name": "Soon",
        "email": "soon@example.com",
        "birthday": upcoming_birthday.isoformat()
    }
    client.post("/contacts", json=payload)

    response = client.get("/contacts/upcoming/birthdays")
    assert response.status_code == 200
    data = response.json()
    assert any(c["email"] == "soon@example.com" for c in data)

import re
from uuid import uuid4

from app import create_app


def csrf(client):
    page = client.get("/akun/daftar").get_data(as_text=True)
    return re.search(r'name="csrf_token" value="([^"]+)"', page).group(1)


def test_guest_can_use_app_and_account_can_save_history(client):
    response = client.get("/")
    assert response.status_code == 200
    assert b"Login untuk menyimpan riwayat" in response.data

    token = csrf(client)
    email = "history-" + uuid4().hex + "@example.com"
    registered = client.post("/akun/daftar", data={
        "csrf_token": token,
        "email": email,
        "password": "password-aman-123",
    }, follow_redirects=True)
    assert registered.status_code == 200
    assert email.encode() in registered.data

    token = re.search(r'name="csrf_token" value="([^"]+)"', registered.get_data(as_text=True)).group(1)
    response = client.post("/api/chat", json={"message": "saya demam dan batuk"},
                           headers={"X-CSRF-Token": token})
    assert response.status_code == 200

    history = client.get("/api/history")
    assert history.status_code == 200
    items = history.get_json()["items"]
    assert len(items) == 1
    assert "demam" in items[0]["title"].lower()

    opened = client.post("/api/history/" + items[0]["id"],
                         headers={"X-CSRF-Token": token})
    assert opened.status_code == 200
    assert opened.get_json()["messages"][-1]["role"] == "assistant"


def test_guest_cannot_read_or_delete_account_history(client):
    response = client.get("/api/history")
    assert response.status_code == 401

import re
from uuid import uuid4

from app import create_app


def csrf(client, path="/akun/daftar"):
    page = client.get(path).get_data(as_text=True)
    return re.search(r'name="csrf_token" value="([^"]+)"', page).group(1)


def test_guest_can_use_app_and_account_can_save_history(client):
    response = client.get("/")
    assert response.status_code == 200
    assert b"Login untuk menyimpan riwayat" in response.data

    token = csrf(client)
    email = "history-" + uuid4().hex + "@example.com"
    registered = client.post("/akun/daftar", data={
        "csrf_token": token,
        "display_name": "Pengguna Uji",
        "email": email,
        "password": "password-aman-123",
    }, follow_redirects=True)
    assert registered.status_code == 200
    assert b"Pengguna Uji" in registered.data

    token = re.search(r'name="csrf_token" value="([^"]+)"', registered.get_data(as_text=True)).group(1)
    response = client.post("/api/chat", json={"message": "saya demam dan batuk"},
                           headers={"X-CSRF-Token": token})
    assert response.status_code == 200

    history = client.get("/api/history")
    items = history.get_json()["items"]
    assert len(items) == 1
    assert "demam" in items[0]["title"].lower()

    opened = client.post("/api/history/" + items[0]["id"],
                         headers={"X-CSRF-Token": token})
    assert opened.status_code == 200
    assert opened.get_json()["messages"][-1]["role"] == "bot"


def test_profile_can_be_edited(client):
    email = "profile-" + uuid4().hex + "@example.com"
    client.post("/akun/daftar", data={
        "csrf_token": csrf(client),
        "display_name": "Nama Lama",
        "email": email,
        "password": "password-aman-123",
    })
    page = client.get("/akun/profil")
    assert page.status_code == 200
    token = re.search(r'name="csrf_token" value="([^"]+)"', page.get_data(as_text=True)).group(1)
    response = client.post("/akun/profil", data={
        "csrf_token": token,
        "display_name": "Nama Baru",
        "email": email,
        "bio": "Pengguna CekSehat",
    }, follow_redirects=True)
    assert response.status_code == 200
    assert b"Nama Baru" in response.data
    assert b"Nama Lama" not in response.data


def test_guest_cannot_read_history_or_profile(client):
    assert client.get("/api/history").status_code == 401
    response = client.get("/akun/profil")
    assert response.status_code == 302
    assert "/akun/login" in response.headers["Location"]

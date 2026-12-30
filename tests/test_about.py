def test_about_page_is_available_to_guests(client):
    response = client.get("/tentang")
    assert response.status_code == 200
    assert "Tentang CekSehat".encode() in response.data
    assert "Bagaimana CekSehat bekerja?".encode() in response.data
    assert "Teknologi yang digunakan".encode() in response.data
    assert "bukan alat diagnosis medis".encode() in response.data


def test_home_sidebar_links_to_about_page(client):
    response = client.get("/")
    assert response.status_code == 200
    assert 'href="/tentang"'.encode() in response.data
    assert ">Tentang<".encode() in response.data

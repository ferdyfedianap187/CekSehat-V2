import os

from app import create_app

app = create_app()


if __name__ == "__main__":
    # Mode debug Flask mengizinkan eksekusi kode dari browser; aktifkan hanya saat pengembangan.
    app.run(debug=os.environ.get("CEKSEHAT_DEBUG") == "1")

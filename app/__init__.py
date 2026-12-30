import os
import secrets

from flask import Flask, render_template

MAX_COMPLAINT_CHARS = 1000


def create_app(test_config=None):
    app = Flask(__name__)
    app.config.update(
        SECRET_KEY=os.environ.get("CEKSEHAT_SECRET_KEY") or secrets.token_hex(32),
        SESSION_COOKIE_HTTPONLY=True,
        SESSION_COOKIE_SAMESITE="Lax",
        SESSION_COOKIE_SECURE=os.environ.get("CEKSEHAT_HTTPS") == "1",
        MAX_CONTENT_LENGTH=3 * 1024 * 1024,
    )
    app.config.update(test_config or {})

    from . import history_store
    history_store.init_db()

    from .predict import load_model
    load_model()  # gagal saat start, bukan di tengah percakapan

    from .routes import main
    app.register_blueprint(main)

    @app.after_request
    def security_headers(response):
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["Referrer-Policy"] = "no-referrer"
        response.headers["Content-Security-Policy"] = (
            "default-src 'self'; base-uri 'none'; form-action 'self'; frame-ancestors 'none'")
        if response.mimetype == "text/html":
            response.headers["Cache-Control"] = "no-store"
        return response

    messages = {
        400: "Permintaan tidak valid atau sesi formulir sudah berakhir. Silakan mulai lagi.",
        404: "Halaman tidak ditemukan.",
        405: "Cara mengakses halaman ini tidak didukung.",
        413: "Teks yang dikirim terlalu panjang.",
        500: "Terjadi kesalahan di server. Bila keluhanmu berat, jangan menunggu aplikasi: segera cari pertolongan medis.",
    }
    for code, text in messages.items():
        app.register_error_handler(code, lambda error, code=code, text=text: (
            render_template("error.html", pesan=text), code))
    return app

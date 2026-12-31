import os
import secrets
from datetime import timedelta
from pathlib import Path

from flask import Flask, render_template

MAX_COMPLAINT_CHARS = 1000


def create_app(test_config=None):
    app = Flask(__name__)
    app.config.update(
        SESSION_COOKIE_HTTPONLY=True,
        SESSION_COOKIE_SAMESITE="Lax",
        SESSION_COOKIE_SECURE=os.environ.get("CEKSEHAT_HTTPS") == "1",
        MAX_CONTENT_LENGTH=3 * 1024 * 1024,
    )
    app.config.update(test_config or {})

    # Keep the signing key stable across development-server reloads.
    if not app.config.get("SECRET_KEY"):
        configured_key = os.environ.get("CEKSEHAT_SECRET_KEY")
        if configured_key:
            app.config["SECRET_KEY"] = configured_key
        else:
            secret_path = Path(app.instance_path) / "secret_key"
            secret_path.parent.mkdir(parents=True, exist_ok=True)
            if secret_path.exists():
                app.config["SECRET_KEY"] = secret_path.read_text(encoding="utf-8").strip()
            else:
                generated_key = secrets.token_hex(32)
                try:
                    secret_path.write_text(generated_key, encoding="utf-8")
                except OSError:
                    pass
                app.config["SECRET_KEY"] = generated_key

    app.config.setdefault("PERMANENT_SESSION_LIFETIME", timedelta(days=30))
    app.config.setdefault("SESSION_REFRESH_EACH_REQUEST", True)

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

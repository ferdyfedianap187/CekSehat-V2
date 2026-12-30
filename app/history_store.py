"""SQLite-backed accounts and saved screening conversations."""
import json
import os
import sqlite3
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4

from werkzeug.security import check_password_hash, generate_password_hash


def _connect():
    path = os.environ.get("CEKSEHAT_DATABASE") or os.path.join(
        os.environ.get("CEKSEHAT_INSTANCE", "instance"), "ceksehat.sqlite3"
    )
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(path, timeout=10)
    db.row_factory = sqlite3.Row
    db.execute("PRAGMA foreign_keys = ON")
    return db


@contextmanager
def _database():
    db = _connect()
    try:
        yield db
        db.commit()
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()


def init_db():
    with _database() as db:
        db.executescript("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                email TEXT NOT NULL UNIQUE COLLATE NOCASE,
                password_hash TEXT NOT NULL,
                display_name TEXT NOT NULL DEFAULT '',
                bio TEXT NOT NULL DEFAULT '',
                avatar_filename TEXT,
                created_at TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS conversations (
                id TEXT PRIMARY KEY,
                user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
                title TEXT NOT NULL,
                state_json TEXT NOT NULL,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            );
            CREATE INDEX IF NOT EXISTS idx_conversations_user_updated
            ON conversations(user_id, updated_at DESC);
        """)
        columns = {row["name"] for row in db.execute("PRAGMA table_info(users)").fetchall()}
        for name, definition in (
            ("display_name", "TEXT NOT NULL DEFAULT ''"),
            ("bio", "TEXT NOT NULL DEFAULT ''"),
            ("avatar_filename", "TEXT"),
        ):
            if name not in columns:
                db.execute(f"ALTER TABLE users ADD COLUMN {name} {definition}")


def create_user(email, password, display_name=""):
    email = email.strip().lower()
    if len(email) > 254 or "@" not in email or email.startswith("@") or email.endswith("@"):
        raise ValueError("Alamat email tidak valid.")
    if len(password) < 8:
        raise ValueError("Password minimal 8 karakter.")
    now = datetime.now(timezone.utc).isoformat()
    try:
        with _database() as db:
            cur = db.execute(
                "INSERT INTO users(email,password_hash,display_name,created_at) VALUES(?,?,?,?)",
                (email, generate_password_hash(password), display_name.strip()[:80] or email.split("@")[0], now),
            )
            return cur.lastrowid
    except sqlite3.IntegrityError as exc:
        raise ValueError("Email sudah terdaftar.") from exc


def authenticate(email, password):
    with _database() as db:
        row = db.execute("SELECT id,password_hash FROM users WHERE email=?", (email.strip().lower(),)).fetchone()
    if row and check_password_hash(row["password_hash"], password):
        return row["id"]
    return None


def email_for(user_id):
    with _database() as db:
        row = db.execute("SELECT email FROM users WHERE id=?", (user_id,)).fetchone()
    return row["email"] if row else None


def save_conversation(user_id, conversation_id, state):
    if not user_id or not state or not state.get("chat_messages"):
        return None
    messages = state["chat_messages"]
    first = next((m.get("text", "") for m in messages if m.get("role") == "user"), "")
    title = (first.strip()[:72] or "Skrining baru")
    if len(first.strip()) > 72:
        title += "…"
    now = datetime.now(timezone.utc).isoformat()
    conversation_id = conversation_id or str(uuid4())
    payload = json.dumps(state, ensure_ascii=False)
    with _database() as db:
        db.execute("""
            INSERT INTO conversations(id,user_id,title,state_json,created_at,updated_at)
            VALUES(?,?,?,?,?,?)
            ON CONFLICT(id) DO UPDATE SET
              title=excluded.title,state_json=excluded.state_json,updated_at=excluded.updated_at
            WHERE conversations.user_id=excluded.user_id
        """, (conversation_id, user_id, title, payload, now, now))
    return conversation_id


def list_conversations(user_id):
    with _database() as db:
        rows = db.execute(
            "SELECT id,title,updated_at FROM conversations WHERE user_id=? ORDER BY updated_at DESC LIMIT 100",
            (user_id,),
        ).fetchall()
    return [dict(row) for row in rows]


def get_conversation(user_id, conversation_id):
    with _database() as db:
        row = db.execute(
            "SELECT state_json FROM conversations WHERE id=? AND user_id=?",
            (conversation_id, user_id),
        ).fetchone()
    return json.loads(row["state_json"]) if row else None


def delete_conversation(user_id, conversation_id):
    with _database() as db:
        cur = db.execute(
            "DELETE FROM conversations WHERE id=? AND user_id=?", (conversation_id, user_id)
        )
        return cur.rowcount > 0


def get_user(user_id):
    with _database() as db:
        row = db.execute(
            "SELECT id,email,display_name,bio,avatar_filename,created_at FROM users WHERE id=?",
            (user_id,),
        ).fetchone()
    if not row:
        return None
    result = dict(row)
    if not result["display_name"]:
        result["display_name"] = result["email"].split("@")[0]
    return result


def update_profile(user_id, email, display_name, bio, avatar_filename=None):
    email = email.strip().lower()
    if len(email) > 254 or "@" not in email or email.startswith("@") or email.endswith("@"):
        raise ValueError("Alamat email tidak valid.")
    if not display_name.strip() or len(display_name.strip()) > 80:
        raise ValueError("Nama harus diisi dan maksimal 80 karakter.")
    if len(bio) > 240:
        raise ValueError("Tentang saya maksimal 240 karakter.")
    try:
        with _database() as db:
            if avatar_filename is None:
                db.execute(
                    "UPDATE users SET email=?,display_name=?,bio=? WHERE id=?",
                    (email, display_name.strip(), bio.strip(), user_id),
                )
            else:
                db.execute(
                    "UPDATE users SET email=?,display_name=?,bio=?,avatar_filename=? WHERE id=?",
                    (email, display_name.strip(), bio.strip(), avatar_filename, user_id),
                )
    except sqlite3.IntegrityError as exc:
        raise ValueError("Email sudah digunakan akun lain.") from exc

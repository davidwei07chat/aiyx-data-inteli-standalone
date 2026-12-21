from __future__ import annotations

import hashlib
import re
import secrets
import sqlite3
from datetime import datetime, timedelta, timezone
from pathlib import Path


PASSWORD_ITERATIONS = 600_000
SESSION_HOURS = 12
USERNAME_PATTERN = re.compile(r"^[A-Za-z0-9_.-]{3,64}$")
EMAIL_PATTERN = re.compile(r"^[^\s@]+@[^\s@]+\.[^\s@]+$")


class AuthError(ValueError):
    pass


class AuthStore:
    def __init__(self, database_path: str | Path):
        self.database_path = Path(database_path)
        self.database_path.parent.mkdir(parents=True, exist_ok=True)
        with self._connect() as connection:
            connection.executescript(
                """
                CREATE TABLE IF NOT EXISTS admins (
                    id INTEGER PRIMARY KEY CHECK (id = 1),
                    username TEXT NOT NULL UNIQUE COLLATE NOCASE,
                    email TEXT NOT NULL UNIQUE COLLATE NOCASE,
                    password_hash TEXT NOT NULL,
                    password_salt TEXT NOT NULL,
                    created_at TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS auth_sessions (
                    token_hash TEXT PRIMARY KEY,
                    admin_id INTEGER NOT NULL REFERENCES admins(id) ON DELETE CASCADE,
                    expires_at TEXT NOT NULL
                );
                """
            )

    def _connect(self) -> sqlite3.Connection:
        connection = sqlite3.connect(self.database_path, timeout=30)
        connection.row_factory = sqlite3.Row
        connection.execute("PRAGMA foreign_keys = ON")
        return connection

    def setup_required(self) -> bool:
        with self._connect() as connection:
            return connection.execute("SELECT 1 FROM admins WHERE id = 1").fetchone() is None

    def create_admin(self, username: str, email: str, password: str) -> dict[str, str]:
        username = username.strip()
        email = email.strip().lower()
        if not USERNAME_PATTERN.fullmatch(username):
            raise AuthError("管理员账号需为3-64位字母、数字、点、下划线或连字符。")
        if len(email) > 254 or not EMAIL_PATTERN.fullmatch(email):
            raise AuthError("请输入有效邮箱地址。")
        validate_password(password)
        salt = secrets.token_bytes(16)
        password_hash = hash_password(password, salt)
        created_at = datetime.now(timezone.utc).isoformat()
        try:
            with self._connect() as connection:
                connection.execute("BEGIN IMMEDIATE")
                if connection.execute("SELECT 1 FROM admins WHERE id = 1").fetchone():
                    raise AuthError("管理员已初始化，请使用管理员账号登录。")
                connection.execute(
                    "INSERT INTO admins (id, username, email, password_hash, password_salt, created_at) VALUES (1, ?, ?, ?, ?, ?)",
                    (username, email, password_hash, salt.hex(), created_at),
                )
                connection.commit()
        except sqlite3.IntegrityError as error:
            raise AuthError("该管理员账号或邮箱已存在。") from error
        return {"username": username, "email": email}

    def authenticate(self, username: str, password: str) -> tuple[str, dict[str, str]] | None:
        with self._connect() as connection:
            admin = connection.execute(
                "SELECT id, username, email, password_hash, password_salt FROM admins WHERE username = ? COLLATE NOCASE",
                (username.strip(),),
            ).fetchone()
        if admin is None:
            return None
        candidate = hash_password(password, bytes.fromhex(admin["password_salt"]))
        if not secrets.compare_digest(candidate, admin["password_hash"]):
            return None
        token = secrets.token_urlsafe(32)
        expires_at = (datetime.now(timezone.utc) + timedelta(hours=SESSION_HOURS)).isoformat()
        token_hash = hashlib.sha256(token.encode("utf-8")).hexdigest()
        with self._connect() as connection:
            connection.execute(
                "INSERT INTO auth_sessions (token_hash, admin_id, expires_at) VALUES (?, ?, ?)",
                (token_hash, admin["id"], expires_at),
            )
            connection.execute("DELETE FROM auth_sessions WHERE expires_at <= ?", (datetime.now(timezone.utc).isoformat(),))
        return token, {"username": admin["username"], "email": admin["email"]}

    def get_admin(self, token: str | None) -> dict[str, str] | None:
        if not token:
            return None
        token_hash = hashlib.sha256(token.encode("utf-8")).hexdigest()
        now = datetime.now(timezone.utc).isoformat()
        with self._connect() as connection:
            admin = connection.execute(
                """SELECT admins.username, admins.email
                   FROM auth_sessions
                   JOIN admins ON admins.id = auth_sessions.admin_id
                   WHERE auth_sessions.token_hash = ? AND auth_sessions.expires_at > ?""",
                (token_hash, now),
            ).fetchone()
            if admin is None:
                connection.execute("DELETE FROM auth_sessions WHERE token_hash = ?", (token_hash,))
                return None
        return {"username": admin["username"], "email": admin["email"]}

    def revoke(self, token: str | None) -> None:
        if not token:
            return
        token_hash = hashlib.sha256(token.encode("utf-8")).hexdigest()
        with self._connect() as connection:
            connection.execute("DELETE FROM auth_sessions WHERE token_hash = ?", (token_hash,))


def validate_password(password: str) -> None:
    if len(password) < 10:
        raise AuthError("密码至少需要10位。")
    if not re.search(r"[A-Za-z]", password) or not re.search(r"\d", password):
        raise AuthError("密码必须同时包含英文字母和数字。")


def hash_password(password: str, salt: bytes) -> str:
    return hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, PASSWORD_ITERATIONS).hex()

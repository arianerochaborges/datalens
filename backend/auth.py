"""Optional same-origin account API with opaque, revocable sessions."""

import hashlib
import os
import secrets
import uuid
from datetime import UTC, datetime, timedelta
from urllib.parse import urlsplit

import sqlalchemy as sa
from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError
from fastapi import APIRouter, FastAPI, HTTPException, Request, Response
from pydantic import BaseModel, ConfigDict, EmailStr, Field, SecretStr, field_validator
from sqlalchemy.dialects.postgresql import insert

from .database import connect, credentials, sessions, users
from .history import install_history
from .limits import Window, client_key


class Body(BaseModel):
    model_config = ConfigDict(extra="forbid")


class Login(Body):
    email: EmailStr = Field(max_length=254)
    password: SecretStr = Field(min_length=12, max_length=128)


class Profile(Body):
    name: str = Field(min_length=1, max_length=80)

    @field_validator("name")
    @classmethod
    def validate_name(cls, value: str) -> str:
        if not value.strip() or not value.isprintable():
            raise ValueError("name")
        return value.strip()


class Registration(Login, Profile):
    pass


class Confirmation(Body):
    password: SecretStr = Field(min_length=12, max_length=128)


class PasswordChange(Confirmation):
    replacement: SecretStr = Field(min_length=12, max_length=128)


def digest(value: str) -> bytes:
    return hashlib.sha256(value.encode()).digest()


def install(app: FastAPI, url: str | None, origin: str | None) -> sa.Engine | None:
    api = APIRouter(prefix="/api/v1/auth")
    if not url and not origin:

        @api.get("/session")
        def disabled() -> dict:
            return {"enabled": False}

        app.include_router(api)
        return None
    if not url or not origin:
        raise ValueError("Set both DATALENS_DATABASE_URL and DATALENS_ORIGIN")
    parsed = urlsplit(origin)
    secure = parsed.scheme == "https"
    if (
        not parsed.hostname
        or parsed.username is not None
        or origin != f"{parsed.scheme}://{parsed.netloc}"
        or not (
            secure
            or (
                parsed.scheme == "http"
                and parsed.hostname in {"localhost", "127.0.0.1"}
            )
        )
    ):
        raise ValueError("Use an HTTPS origin or loopback HTTP")
    cookie = "__Host-datalens" if secure else "dl-local"
    db = connect(url)
    hasher = PasswordHasher()
    dummy = hasher.hash(secrets.token_urlsafe(32))
    idle = timedelta(minutes=int(os.getenv("SESSION_IDLE_MINUTES", "30")))
    lifetime = timedelta(minutes=int(os.getenv("SESSION_MAX_MINUTES", "720")))
    if not timedelta(0) < idle <= lifetime:
        raise ValueError("Invalid session lifetime")
    attempts = Window(36, 12, 10)
    salt = secrets.token_bytes(32)

    def verify_origin(request: Request) -> None:
        if (
            request.headers.get("origin") != origin
            or request.headers.get("x-datalens") != "1"
        ):
            raise HTTPException(403, "origin")

    def throttle(request: Request, account: str) -> None:
        key = hashlib.sha256(salt + account.lower().encode()).digest()
        if not attempts.admit(client_key(request), key):
            raise HTTPException(429, "busy")

    def verify(encoded: str, password: SecretStr) -> None:
        try:
            hasher.verify(encoded, password.get_secret_value())
        except VerifyMismatchError:
            raise HTTPException(401, "credentials") from None

    def issue(
        conn: sa.Connection, request: Request, response: Response, user_id: uuid.UUID
    ) -> dict:
        now = datetime.now(UTC)
        raw = secrets.token_urlsafe(32)
        old = request.cookies.get(cookie)
        if old:
            conn.execute(
                sessions.update()
                .where(sessions.c.digest == digest(old))
                .values(revoked_at=now)
            )
        conn.execute(
            sessions.insert().values(
                user_id=user_id,
                digest=digest(raw),
                csrf=secrets.token_urlsafe(32),
                created_at=now,
                last_seen=now,
                expires_at=now + lifetime,
            )
        )
        response.set_cookie(
            cookie, raw, httponly=True, secure=secure, samesite="lax", path="/"
        )
        return {"ok": True}

    def current(conn: sa.Connection, request: Request) -> sa.RowMapping | None:
        raw = request.cookies.get(cookie)
        if not raw:
            return None
        now = datetime.now(UTC)
        row = (
            conn.execute(
                sa.select(
                    users.c.id,
                    users.c.name,
                    users.c.email,
                    sessions.c.csrf,
                    sessions.c.digest,
                    sessions.c.expires_at,
                    sessions.c.last_seen,
                )
                .join(sessions)
                .where(
                    sessions.c.digest == digest(raw),
                    users.c.active,
                    sessions.c.revoked_at.is_(None),
                    sessions.c.expires_at > now,
                    sessions.c.last_seen > now - idle,
                )
                .with_for_update()
            )
            .mappings()
            .first()
        )
        if row:
            if request.method != "GET" and not secrets.compare_digest(
                request.headers.get("x-csrf", "").encode(), row["csrf"].encode()
            ):
                raise HTTPException(403, "csrf")
            if request.method != "GET":
                conn.execute(
                    sessions.update()
                    .where(sessions.c.digest == row["digest"])
                    .values(last_seen=now)
                )
        return row

    def require(conn: sa.Connection, request: Request) -> sa.RowMapping:
        verify_origin(request)
        row = current(conn, request)
        if not row:
            raise HTTPException(401, "session")
        return row

    @api.get("/session")
    def session(request: Request) -> dict:
        if not request.cookies.get(cookie):
            return {"enabled": True}
        with db.begin() as conn:
            row = current(conn, request)
            if not row:
                return {"enabled": True}
            return {
                "enabled": True,
                "name": row["name"],
                "email": row["email"],
                "csrf": row["csrf"],
                "remaining": max(
                    0,
                    (
                        min(row["expires_at"], row["last_seen"] + idle)
                        - datetime.now(UTC)
                    ).total_seconds(),
                ),
            }

    @api.post("/register")
    def register(body: Registration, request: Request, response: Response) -> dict:
        verify_origin(request)
        throttle(request, body.email)
        encoded = hasher.hash(body.password.get_secret_value())
        with db.begin() as conn:
            uid = conn.scalar(
                insert(users)
                .values(id=uuid.uuid4(), email=body.email.lower(), name=body.name)
                .on_conflict_do_nothing()
                .returning(users.c.id)
            )
            if not uid:
                raise HTTPException(409, "registration")
            conn.execute(
                credentials.insert().values(user_id=uid, password_hash=encoded)
            )
            return issue(conn, request, response, uid)

    @api.post("/login")
    def login(body: Login, request: Request, response: Response) -> dict:
        verify_origin(request)
        throttle(request, body.email)
        with db.begin() as conn:
            row = conn.execute(
                sa.select(users.c.id, credentials.c.password_hash)
                .join(credentials)
                .where(users.c.email == body.email.lower(), users.c.active)
                .with_for_update()
            ).first()
            verify(row.password_hash if row else dummy, body.password)
            if not row:
                raise HTTPException(401, "credentials")
            return issue(conn, request, response, row.id)

    @api.post("/profile")
    def profile(body: Profile, request: Request) -> dict:
        with db.begin() as conn:
            row = require(conn, request)
            conn.execute(
                users.update().where(users.c.id == row["id"]).values(name=body.name)
            )
        return {"ok": True}

    def clear(response: Response) -> dict:
        response.delete_cookie(
            cookie, path="/", secure=secure, httponly=True, samesite="lax"
        )
        return {"ok": True}

    @api.post("/logout")
    def logout(request: Request, response: Response) -> dict:
        with db.begin() as conn:
            row = require(conn, request)
            conn.execute(
                sessions.update()
                .where(sessions.c.digest == row["digest"])
                .values(revoked_at=datetime.now(UTC))
            )
        return clear(response)

    def confirm(conn: sa.Connection, request: Request, body: Confirmation) -> uuid.UUID:
        row = require(conn, request)
        uid = row["id"]
        throttle(request, row["email"])
        verify(
            conn.execute(
                sa.select(credentials.c.password_hash).where(
                    credentials.c.user_id == uid
                )
            ).scalar_one(),
            body.password,
        )
        return uid

    @api.post("/password")
    def password(body: PasswordChange, request: Request, response: Response) -> dict:
        with db.begin() as conn:
            uid = confirm(conn, request, body)
            conn.execute(
                credentials.update()
                .where(credentials.c.user_id == uid)
                .values(password_hash=hasher.hash(body.replacement.get_secret_value()))
            )
            conn.execute(
                sessions.update()
                .where(sessions.c.user_id == uid)
                .values(revoked_at=datetime.now(UTC))
            )
        return clear(response)

    @api.post("/delete")
    def delete(body: Confirmation, request: Request, response: Response) -> dict:
        with db.begin() as conn:
            uid = confirm(conn, request, body)
            conn.execute(users.delete().where(users.c.id == uid))
        return clear(response)

    app.include_router(api)
    install_history(app, db, require)
    return db

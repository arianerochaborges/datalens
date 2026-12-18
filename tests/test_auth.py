"""Integration tests restricted to a fresh random schema in a test PostgreSQL database."""

import os
import uuid
from concurrent.futures import ThreadPoolExecutor
from datetime import timedelta

import pytest
import sqlalchemy as sa
from alembic import command
from alembic.config import Config
from fastapi import FastAPI
from fastapi.testclient import TestClient

from backend.auth import digest, install
from backend.database import connect, credentials, sessions, users
from backend.purge_sessions import purge

origin = "https://testserver"
headers = {"origin": origin, "x-datalens": "1"}
prefix = "/api/v1/auth/"
password = "test-only-random-long"
registration = {"name": "Alice", "email": "Alice@example.org", "password": password}


@pytest.fixture
def database(monkeypatch):
    url = os.getenv("DATALENS_TEST_DATABASE_URL")
    if not url:
        pytest.skip("Requires DATALENS_TEST_DATABASE_URL")
    schema = "test_" + uuid.uuid4().hex
    admin = connect(url)
    with admin.begin() as conn:
        conn.execute(sa.schema.CreateSchema(schema))
    scoped = admin.url.update_query_dict(
        {"options": f"-csearch_path={schema}"}
    ).render_as_string(hide_password=False)
    db = connect(scoped)
    monkeypatch.setenv("DATALENS_DATABASE_URL", scoped)
    config = Config("backend/alembic.ini")
    try:
        command.upgrade(config, "head")
        command.check(config)
        app = FastAPI()
        install(app, scoped, origin)
        yield db, app
        command.downgrade(config, "base")
        assert not set(sa.inspect(db).get_table_names()) & {
            "users",
            "credentials",
            "sessions",
        }
    finally:
        db.dispose()
        with admin.begin() as conn:
            conn.execute(sa.schema.DropSchema(schema, cascade=True))
        admin.dispose()


def client(app):
    return TestClient(app, base_url=origin + prefix, headers=headers)


def token(c):
    return c.get("session").json()["csrf"]


def test_disabled_and_bad_config():
    app = FastAPI()
    install(app, None, None)
    assert client(app).get("session").json() == {"enabled": False}
    with pytest.raises(ValueError):
        install(app, "postgresql+psycopg:///x", "http://example.org")


def test_isolation_and_revocation(database):
    db, app = database
    a, b = client(app), client(app)
    assert (
        a.post(
            "register", json=registration, headers={"origin": "https://wrong.example"}
        ).status_code
        == 403
    )
    response = a.post("register", json=registration)
    assert response.status_code == 200
    assert all(
        v in response.headers["set-cookie"]
        for v in ("Secure", "HttpOnly", "SameSite=lax", "Path=/")
    )
    raw = a.cookies["__Host-datalens"]
    assert b.post(
        "register", json={**registration, "email": "b@example.org", "name": "Bob"}
    ).is_success
    with db.connect() as conn:
        assert conn.scalar(sa.select(credentials.c.password_hash)).startswith(
            "$argon2id$"
        )
        assert conn.scalar(
            sa.select(sessions.c.digest).where(sessions.c.digest == digest(raw))
        ) == digest(raw)
        bob = conn.scalar(sa.select(users.c.id).where(users.c.name == "Bob"))
    assert a.post("profile", json={"name": "X"}).status_code == 403
    a.headers["x-csrf"] = token(b)
    assert a.post("profile", json={"name": "X"}).status_code == 403
    a.headers["x-csrf"] = token(a)
    assert a.post("profile", json={"name": "X", "id": str(bob)}).status_code == 422
    assert a.post("profile", json={"name": "Updated"}).is_success
    assert a.get("session").json()["name"] == "Updated"
    assert b.get("session").json()["name"] == "Bob"
    login = {"email": registration["email"].lower(), "password": password}
    assert a.post("login", json=login).is_success
    assert a.cookies["__Host-datalens"] != raw
    stolen = client(app)
    stolen.cookies.set("__Host-datalens", raw)
    assert "email" not in stolen.get("session").json()
    other = client(app)
    assert other.post("login", json=login).is_success
    a.headers["x-csrf"] = token(a)
    assert a.post(
        "password", json={"password": password, "replacement": password + "!"}
    ).is_success
    assert "csrf" not in other.get("session").json()
    assert a.post("login", json=login).status_code == 401
    assert a.post("login", json={**login, "password": password + "!"}).is_success
    a.headers["x-csrf"] = token(a)
    assert a.post("delete", json={"password": password}).status_code == 401
    assert a.post("delete", json={"password": password + "!"}).is_success
    with db.connect() as conn:
        for table in [users, sessions, credentials]:
            assert conn.scalar(sa.select(sa.func.count()).select_from(table)) == 1
    assert b.get("session").json()["name"] == "Bob"
    b.headers["x-csrf"] = token(b)
    assert b.post("logout", json={}).is_success
    assert purge(db) == 1
    assert b.post("profile", json={"name": "X"}).status_code == 401


def test_race_expiry_and_throttle(database):
    db, app = database

    def attempt(email):
        return (
            client(app)
            .post("register", json={**registration, "email": email})
            .status_code
        )

    with ThreadPoolExecutor(2) as pool:
        assert sorted(pool.map(attempt, ["A@example.org", "a@example.org"])) == [
            200,
            409,
        ]
    c = client(app)
    for minutes in [31, 721]:
        assert c.post(
            "login", json={"email": "a@example.org", "password": password}
        ).is_success
        shift = timedelta(minutes=minutes)
        with db.begin() as conn:
            conn.execute(
                sessions.update().values(
                    created_at=sessions.c.created_at - shift,
                    expires_at=sessions.c.expires_at - shift,
                    last_seen=sessions.c.last_seen
                    - (shift if minutes == 31 else timedelta()),
                )
            )
        assert "csrf" not in c.get("session").json()
    for _ in range(8):
        assert (
            c.post(
                "login", json={"email": "unknown@example.org", "password": password}
            ).status_code
            == 401
        )
    assert attempt("third@example.org") == 429
    assert purge(db) == 3
    assert purge(db) == 0


def test_passive_reads_preserve_expiration(database):
    db, app = database
    c = client(app)
    assert c.post("register", json=registration).is_success
    with db.begin() as conn:
        conn.execute(
            sessions.update().values(
                last_seen=sessions.c.last_seen - timedelta(minutes=25)
            )
        )
        seen = conn.scalar(sa.select(sessions.c.last_seen))
    info = c.get("session").json()
    assert 290 < info["remaining"] <= 300
    with db.connect() as conn:
        assert conn.scalar(sa.select(sessions.c.last_seen)) == seen
    assert c.post(
        "profile", json={"name": "Alice"}, headers={"x-csrf": info["csrf"]}
    ).is_success
    assert c.get("session").json()["remaining"] > 1700


def test_private_summaries(database):
    from base64 import b64encode

    from backend.database import summaries

    db, app = database
    a, b = client(app), client(app)
    save = origin + "/api/v1/history/save"
    data = b64encode(b"SecretColumn,b\nsensitive,5\nsensitive,5\nunique,\n").decode()
    job = {
        "data": data,
        "ext": "csv",
        "steps": [{"op": "dedupe"}],
        "days": 7,
        "consent": True,
    }
    assert a.post(save, json=job).status_code == 401
    for c, email in [(a, "a@example.org"), (b, "b@example.org")]:
        assert c.post("register", json={**registration, "email": email}).is_success
        assert c.post(save, json=job).status_code == 403
        c.headers["x-csrf"] = token(c)
    for invalid in [
        {"consent": False},
        {"consent": 1},
        {"days": 90},
        {"score": 98},
        {"preview": True},
    ]:
        assert a.post(save, json={**job, **invalid}).status_code == 422
    assert a.post("history", json={}).json() == []
    record = a.post(save, json=job).json()
    assert (
        record["row_count"] == 2
        and record["missing"] == 1
        and record["duplicates"] == 0
    )
    assert record["operations"] == ["dedupe"] and "owner" not in record
    assert a.post("history", json={}).json() == [record]
    assert b.post("history", json={}).json() == []
    with db.connect() as conn:
        row = conn.execute(sa.select(summaries)).one()
        assert row.expires_at - row.created_at == timedelta(days=7)
        assert all(
            value not in str(row) for value in ["SecretColumn", "sensitive", data]
        )
    ref = {"id": record["id"]}
    assert b.post("history/delete", json=ref).status_code == 404
    assert a.post("history/delete", json=ref).is_success
    assert a.post("history/delete", json=ref).status_code == 404
    assert a.post(save, json=job).is_success
    with db.begin() as conn:
        shift = timedelta(days=8)
        conn.execute(
            summaries.update().values(
                created_at=summaries.c.created_at - shift,
                expires_at=summaries.c.expires_at - shift,
            )
        )
    assert a.post("history", json={}).json() == []
    purge(db)
    with db.connect() as conn:
        assert conn.scalar(sa.select(sa.func.count()).select_from(summaries)) == 0
    assert a.post(save, json=job).is_success
    assert a.post("delete", json={"password": password}).is_success
    with db.connect() as conn:
        assert conn.scalar(sa.select(sa.func.count()).select_from(summaries)) == 0


def test_readiness_checks_account_schema(database):
    from backend.readiness import install_readiness

    db, app = database
    install_readiness(app, db)
    test = TestClient(app)
    assert test.get("/api/v1/ready").json() == {"status": "ok"}
    config = Config("backend/alembic.ini")
    command.downgrade(config, "0001")
    try:
        response = test.get("/api/v1/ready")
        assert response.status_code == 503
        assert response.json() == {"status": "unavailable"}
    finally:
        command.upgrade(config, "head")
    assert test.get("/api/v1/ready").json() == {"status": "ok"}


def test_readiness_without_accounts_or_database_connection(tmp_path):
    from backend.readiness import install_readiness

    standalone = FastAPI()
    install_readiness(standalone, None)
    assert TestClient(standalone).get("/api/v1/ready").json() == {"status": "ok"}
    failed = FastAPI()
    engine = connect(f"postgresql+psycopg:///postgres?host={tmp_path}")
    try:
        install_readiness(failed, engine)
        response = TestClient(failed).get("/api/v1/ready")
        assert response.status_code == 503
        assert response.json() == {"status": "unavailable"}
    finally:
        engine.dispose()

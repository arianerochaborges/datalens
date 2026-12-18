"""Run an isolated recovery drill without touching any configured database."""

import os
import secrets
import subprocess
import tempfile
from pathlib import Path

import sqlalchemy as sa
from alembic import command
from alembic.config import Config
from fastapi import FastAPI
from fastapi.testclient import TestClient

from backend.account_backup import run
from backend.auth import install
from backend.database import connect, credentials, sessions, summaries, users


def drill(folder: Path) -> None:
    origin = "https://testserver"
    key = folder / "passphrase"
    key.touch(mode=0o600)
    key.write_text(secrets.token_urlsafe(48))
    os.environ.update(PGDATABASE="postgres", DATALENS_BACKUP_KEY_FILE=str(key))
    base = f"postgresql+psycopg:///postgres?host={folder}"
    os.environ["DATALENS_DATABASE_URL"] = base
    config = Config("backend/alembic.ini")
    command.upgrade(config, "head")
    app = FastAPI()
    install(app, base, origin)
    account = {
        "name": "Example",
        "email": "example@example.org",
        "password": secrets.token_urlsafe(24),
    }
    headers = {"origin": origin, "x-datalens": "1"}
    source = TestClient(app, base_url=origin, headers=headers)
    assert source.post("/api/v1/auth/register", json=account).is_success
    csrf = source.get("/api/v1/auth/session").json()["csrf"]
    assert source.post(
        "/api/v1/history/save",
        headers={"x-csrf": csrf},
        json={"data": "YSxiCjEsMgo=", "ext": "csv", "days": 1, "consent": True},
    ).is_success
    src = connect(base)
    with src.connect() as conn:
        identity = conn.scalar(sa.select(users.c.id))
        assert conn.scalar(sa.select(sa.func.count()).select_from(sessions)) == 1
    src.dispose()
    archive = folder / "backup.gpg"
    run("backup", archive)
    assert archive.stat().st_mode & 0o077 == 0
    assert account["email"].encode() not in archive.read_bytes()
    try:
        run("restore", archive)
    except ValueError as error:
        assert "empty" in str(error)
    else:
        raise AssertionError("Restored into a populated database")
    subprocess.run(["createdb", "recovered"], check=True)
    os.environ["PGDATABASE"] = "recovered"
    recovered = base.replace("/postgres?", "/recovered?")
    os.environ["DATALENS_DATABASE_URL"] = recovered
    damaged = folder / "damaged.gpg"
    damaged.write_bytes(archive.read_bytes()[:-16])
    try:
        run("restore", damaged)
    except subprocess.CalledProcessError as error:
        assert error.cmd[0] == "gpg"
    else:
        raise AssertionError("Accepted a truncated backup")
    dest = connect(recovered)
    assert sa.inspect(dest).get_table_names() == []
    run("restore", archive)
    command.check(config)
    with dest.connect() as conn:
        assert conn.scalar(sa.select(users.c.id)) == identity
        assert conn.scalar(sa.select(credentials.c.user_id)) == identity
        assert conn.scalar(sa.select(sa.func.count()).select_from(sessions)) == 0
        assert conn.scalar(sa.select(sa.func.count()).select_from(summaries)) == 0
    app = FastAPI()
    install(app, recovered, origin)
    after = TestClient(app, base_url=origin, headers=headers)
    after.cookies.update(source.cookies)
    assert "csrf" not in after.get("/api/v1/auth/session").json()
    account.pop("name")
    assert after.post("/api/v1/auth/login", json=account).is_success
    assert after.get("/api/v1/auth/session").json()["name"] == "Example"
    dest.dispose()
    print(
        "Encrypted backup restored. Schema, identity, login, corruption rejection and session invalidation passed."
    )


if __name__ == "__main__":
    for name in list(os.environ):
        if name.startswith("PG"):
            del os.environ[name]
    with tempfile.TemporaryDirectory(prefix="dl-recovery-", dir="/tmp") as temp:
        folder = Path(temp)
        os.environ.update(PGHOST=temp, PGDATA=str(folder / "cluster"), PGUSER="drill")
        subprocess.run(
            [
                "initdb",
                "--username=drill",
                "--locale=C",
                "-E",
                "UTF8",
                "-A",
                "trust",
                "--no-sync",
            ],
            check=True,
            stdout=subprocess.DEVNULL,
        )
        subprocess.run(
            [
                "pg_ctl",
                "-l",
                str(folder / "log"),
                "-o",
                f"-k {temp} -h '' -c log_min_error_statement=panic",
                "start",
            ],
            check=True,
        )
        try:
            drill(folder)
        finally:
            subprocess.run(["pg_ctl", "stop"], check=True)

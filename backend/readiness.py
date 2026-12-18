"""Check whether the running release can serve its configured mode."""

from pathlib import Path

import sqlalchemy as sa
from alembic.config import Config
from alembic.runtime.migration import MigrationContext
from alembic.script import ScriptDirectory
from fastapi import FastAPI
from fastapi.responses import JSONResponse

from .database import metadata


def install_readiness(app: FastAPI, database: sa.Engine | None) -> None:
    expected_heads: set[str] = set()
    if database is not None:
        config = Config(str(Path(__file__).with_name("alembic.ini")))
        expected_heads = set(ScriptDirectory.from_config(config).get_heads())

    @app.get("/api/v1/ready")
    def ready() -> JSONResponse:
        if database is not None:
            try:
                with database.connect() as conn:
                    conn.execute(sa.text("SET LOCAL statement_timeout = '1500ms'"))
                    installed_heads = set(
                        MigrationContext.configure(conn).get_current_heads()
                    )
                    if installed_heads != expected_heads:
                        return JSONResponse({"status": "unavailable"}, status_code=503)
                    for table in metadata.sorted_tables:
                        conn.execute(sa.select(table).limit(0))
            except sa.exc.SQLAlchemyError:
                return JSONResponse({"status": "unavailable"}, status_code=503)
        return JSONResponse({"status": "ok"})

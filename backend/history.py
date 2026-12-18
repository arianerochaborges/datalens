"""Private, explicitly requested audit summaries. Only allowlisted metrics persist."""

import json
import uuid
from collections.abc import Callable
from datetime import UTC, datetime, timedelta
from typing import Literal

import sqlalchemy as sa
from fastapi import FastAPI, HTTPException, Request
from pydantic import BaseModel, ConfigDict, StrictBool, model_validator

from .database import summaries
from .jobs import Job, execute


class Save(Job):
    model_config = ConfigDict(extra="forbid")
    consent: StrictBool
    days: Literal[1, 7, 30]

    @model_validator(mode="after")
    def only_audit(self):
        if (
            not self.consent
            or self.page
            or self.preview
            or self.export
            or self.exploration
            or self.detection
        ):
            raise ValueError("Explicit consent and an audit are required")
        return self


class Remove(BaseModel):
    model_config = ConfigDict(extra="forbid")
    id: uuid.UUID


def install_history(
    app: FastAPI,
    db: sa.Engine,
    require: Callable[[sa.Connection, Request], sa.RowMapping],
) -> None:
    t = summaries.c
    fields = [col for col in summaries.columns if col.name != "owner"]

    @app.post("/api/v1/auth/history")
    def history(request: Request) -> list[dict]:
        with db.begin() as conn:
            uid = require(conn, request)["id"]
            rows = conn.execute(
                sa.select(*fields)
                .where(t.owner == uid, t.expires_at > sa.func.now())
                .order_by(t.created_at.desc())
                .limit(100)
            )
            return [dict(r) for r in rows.mappings()]

    @app.post("/api/v1/history/save", response_model=dict)
    def save(body: Save, request: Request):
        with db.begin() as conn:
            uid = require(conn, request)["id"]
        # Recompute in the bounded worker without holding a database connection.
        result = execute(
            Job.model_validate(
                body.model_dump(exclude={"consent", "days"}) | {"compact": True}
            )
        )
        if result.status_code != 200:
            return result
        audit = json.loads(bytes(result.body))
        with db.begin() as conn:
            # require locks the owner, serializing the per-account quota check.
            if require(conn, request)["id"] != uid:
                raise HTTPException(401, "session")
            now = datetime.now(UTC)
            conn.execute(summaries.delete().where(t.owner == uid, t.expires_at <= now))
            if (
                conn.scalar(
                    sa.select(sa.func.count())
                    .select_from(summaries)
                    .where(t.owner == uid)
                )
                >= 100
            ):
                raise HTTPException(409, "quota")
            row = (
                conn.execute(
                    summaries.insert()
                    .values(
                        id=uuid.uuid4(),
                        owner=uid,
                        created_at=now,
                        expires_at=now + timedelta(days=body.days),
                        score_version=1,
                        score=audit["score"],
                        row_count=audit["total"],
                        column_count=len(audit["columns"]),
                        duplicates=len(audit["duplicates"]),
                        missing=audit["totals"]["missing"],
                        invalid=audit["totals"]["invalid"],
                        spaces=audit["totals"]["spaces"],
                        operations=[step.op for step in body.steps],
                    )
                    .returning(*fields)
                )
                .mappings()
                .one()
            )
            return dict(row)

    @app.post("/api/v1/auth/history/delete")
    def remove(body: Remove, request: Request) -> dict:
        with db.begin() as conn:
            uid = require(conn, request)["id"]
            removed = conn.execute(
                summaries.delete().where(
                    t.id == body.id, t.owner == uid, t.expires_at > sa.func.now()
                )
            )
            if not removed.rowcount:
                raise HTTPException(404, "summary")
        return {"ok": True}

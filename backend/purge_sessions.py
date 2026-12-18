"""Remove expired summaries and revoked or expired sessions. Run with the service's idle timeout."""

import os
from datetime import UTC, datetime, timedelta

import sqlalchemy as sa

from .database import connect, sessions, summaries


def purge(db: sa.Engine) -> int:
    idle = timedelta(minutes=int(os.getenv("SESSION_IDLE_MINUTES", "30")))
    if idle <= timedelta(0):
        raise ValueError("Invalid idle timeout")
    now = datetime.now(UTC)
    with db.begin() as conn:
        conn.execute(summaries.delete().where(summaries.c.expires_at <= now))
        return conn.execute(
            sessions.delete().where(
                sa.or_(
                    sessions.c.revoked_at.is_not(None),
                    sessions.c.last_seen <= now - idle,
                    sessions.c.expires_at <= now,
                )
            )
        ).rowcount


if __name__ == "__main__":
    engine = connect(os.environ["DATALENS_DATABASE_URL"])
    print("Sessions removed", purge(engine))
    engine.dispose()

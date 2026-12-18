import os

from alembic import context

from backend.database import connect, metadata

engine = connect(os.environ["DATALENS_DATABASE_URL"])
with engine.connect() as connection:
    context.configure(connection=connection, target_metadata=metadata)
    with context.begin_transaction():
        context.run_migrations()
engine.dispose()

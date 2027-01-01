"""Alembic environment. The database URL comes from SAFEBUY_DATABASE_URL, never from a file."""

import os

from alembic import context
from sqlalchemy import create_engine

from safebuy_api.models import Base

url = os.environ.get("SAFEBUY_DATABASE_URL", "postgresql+psycopg://")

if context.is_offline_mode():
    context.configure(url=url, target_metadata=Base.metadata, literal_binds=True)
    with context.begin_transaction():
        context.run_migrations()
else:
    if "SAFEBUY_DATABASE_URL" not in os.environ:
        raise SystemExit("Set SAFEBUY_DATABASE_URL before running migrations.")
    engine = create_engine(url)
    with engine.connect() as connection:
        context.configure(connection=connection, target_metadata=Base.metadata, compare_type=True)
        with context.begin_transaction():
            context.run_migrations()

import os
import tempfile

import pytest

# Use a throwaway database for every test run.
_tmp = tempfile.mkdtemp()
os.environ["DATABASE_URL"] = f"sqlite:///{_tmp}/test.db"


@pytest.fixture()
def db():
    from app.catalog import seed_catalog
    from sqlalchemy import text

    from app import models  # noqa: F401
    from app.db import Base, SessionLocal, engine, init_db

    Base.metadata.drop_all(engine)
    with engine.begin() as conn:
        conn.execute(text("DROP TABLE IF EXISTS alembic_version"))
    init_db()  # build the schema with the real migrations, as production does
    with SessionLocal() as s:
        seed_catalog(s)
        yield s

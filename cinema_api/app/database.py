from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker

from app.config import settings

engine = create_engine(settings.database_url)
SessionLocal = sessionmaker(bind=engine, autoflush=False)


class Base(DeclarativeBase):
    # parent of all models, alembic reads base.metadata
    pass


def get_db():
    # one db session per request
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, scoped_session
from app.utils.config import settings

engine = create_engine(settings.DB_URL, pool_pre_ping=True, future=True)
SessionLocal = scoped_session(sessionmaker(bind=engine, autoflush=False, autocommit=False, future=True))

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

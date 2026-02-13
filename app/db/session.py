from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.core.config import get_settings

settings = get_settings()

engine = create_engine(settings.database_url, pool_pre_ping=True)
SessionLocal = sessionmaker(bind=engine, autocommit=False, autoflush=False)


def get_db():
    """
    Dependency для FastAPI: выдаёт сессию SQLAlchemy на один запрос.

    Использование:
        В роуте можно написать:
            db: Session = Depends(get_db)

    Yields:
        Session: Сессия базы данных, которая будет закрыта после обработки запроса.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

from sqlalchemy.orm import DeclarativeBase


class Base(DeclarativeBase):
    """
    Базовый класс для всех ORM-моделей SQLAlchemy.

    От него наследуются модели (User, Bus, Ticket и т.д.),
    а метаданные Base.metadata используются Alembic для миграций.
    """

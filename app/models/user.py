import enum
from datetime import datetime

from sqlalchemy import DateTime, Enum, Integer, String, func
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class UserRole(str, enum.Enum):
    """
    Роли пользователей в системе сервис-деска.

    Примечание:
        Значения совпадают с PostgreSQL ENUM userrole: ADMIN/DISPATCHER/MECHANIC.
    """

    ADMIN = "ADMIN"
    DISPATCHER = "DISPATCHER"
    MECHANIC = "MECHANIC"


class User(Base):
    """
    Пользователь системы.
    """

    __tablename__ = "users"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True)
    hashed_password: Mapped[str] = mapped_column(String(255))
    role: Mapped[UserRole] = mapped_column(Enum(UserRole), default=UserRole.DISPATCHER)

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

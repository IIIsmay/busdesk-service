from datetime import datetime

from sqlalchemy import DateTime, Integer, String, func
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class Bus(Base):
    """
    Автобус (объект обслуживания / asset).

    Примечание:
        number — уникальный номер автобуса в рамках парка.
    """

    __tablename__ = "buses"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    number: Mapped[str] = mapped_column(String(32), unique=True, index=True)
    model: Mapped[str | None] = mapped_column(String(100), default=None)
    depot: Mapped[str | None] = mapped_column(String(100), default=None)

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

import enum
from datetime import datetime

from sqlalchemy import DateTime, Enum, ForeignKey, Integer, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class TicketStatus(str, enum.Enum):
    """
    Статусы жизненного цикла заявки.
    """

    NEW = "NEW"
    IN_PROGRESS = "IN_PROGRESS"
    DONE = "DONE"
    CANCELED = "CANCELED"


class TicketPriority(str, enum.Enum):
    """
    Приоритет заявки (SLA).
    """

    RED = "RED"         # 3 часа
    YELLOW = "YELLOW"   # 12 часов
    GREEN = "GREEN"     # 72 часа
    WHITE = "WHITE"     # 168 часов


class TicketCategory(str, enum.Enum):
    """
    Категории телематического оборудования (из твоего старого решения).
    """

    VIDEO = "video"
    OPLATA = "oplata"
    PASSPOTOK = "passpotok"
    NAVIGACIA = "navigacia"
    TABLO = "tablo"
    RUTINA = "rutina"
    OBSHEE = "obshee"


class Ticket(Base):
    """
    Заявка в сервис-деске по телематике/ремонту.

    SLA:
        sla_deadline_at — момент времени, до которого заявка должна быть взята/обработана по SLA.
    """

    __tablename__ = "tickets"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)

    bus_id: Mapped[int] = mapped_column(ForeignKey("buses.id"), index=True)
    created_by_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)

    title: Mapped[str] = mapped_column(String(200))
    description: Mapped[str | None] = mapped_column(Text, default=None)

    category: Mapped[TicketCategory] = mapped_column(Enum(TicketCategory), index=True)
    priority: Mapped[TicketPriority] = mapped_column(Enum(TicketPriority), index=True)
    status: Mapped[TicketStatus] = mapped_column(Enum(TicketStatus), index=True, default=TicketStatus.NEW)

    sla_deadline_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), index=True)

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
    )

    # удобные связи (позже пригодятся в деталях тикета)
    bus = relationship("Bus")
    created_by = relationship("User")

from datetime import datetime, timezone

from sqlalchemy import and_, select
from sqlalchemy.orm import Session

from app.models.ticket import Ticket, TicketCategory, TicketPriority, TicketStatus


class TicketRepository:
    """
    Репозиторий для работы с заявками (tickets) в базе данных.
    """

    def __init__(self, db: Session) -> None:
        """
        Аргументы:
            db: SQLAlchemy-сессия.
        """
        self.db = db

    def create(self, ticket: Ticket) -> Ticket:
        """
        Создаёт заявку в БД.

        Аргументы:
            ticket: ORM-объект Ticket.

        Возвращает:
            Ticket: Сохранённая заявка.
        """
        self.db.add(ticket)
        self.db.commit()
        self.db.refresh(ticket)
        return ticket

    def get_by_id(self, ticket_id: int) -> Ticket | None:
        """
        Возвращает заявку по ID.

        Аргументы:
            ticket_id: ID заявки.

        Возвращает:
            Ticket | None: Заявка или None.
        """
        stmt = select(Ticket).where(Ticket.id == ticket_id)
        return self.db.execute(stmt).scalar_one_or_none()

    def list(
        self,
        status: TicketStatus | None = None,
        priority: TicketPriority | None = None,
        category: TicketCategory | None = None,
        bus_id: int | None = None,
        overdue: bool | None = None,
        limit: int = 50,
        offset: int = 0,
    ) -> list[Ticket]:
        """
        Возвращает список заявок с фильтрами и пагинацией.

        Аргументы:
            status: Фильтр по статусу.
            priority: Фильтр по приоритету.
            category: Фильтр по категории телематики.
            bus_id: Фильтр по автобусу.
            overdue: True — только просроченные заявки.
            limit: Лимит записей.
            offset: Смещение.

        Возвращает:
            list[Ticket]: Список заявок.
        """
        conditions = []

        if status is not None:
            conditions.append(Ticket.status == status)
        if priority is not None:
            conditions.append(Ticket.priority == priority)
        if category is not None:
            conditions.append(Ticket.category == category)
        if bus_id is not None:
            conditions.append(Ticket.bus_id == bus_id)

        if overdue is True:
            now = datetime.now(timezone.utc)
            conditions.append(Ticket.sla_deadline_at < now)
            conditions.append(Ticket.status.notin_([TicketStatus.DONE, TicketStatus.CANCELED]))

        stmt = select(Ticket).order_by(Ticket.created_at.desc()).limit(limit).offset(offset)
        if conditions:
            stmt = stmt.where(and_(*conditions))

        return list(self.db.execute(stmt).scalars().all())
    def update_status(self, ticket: Ticket, new_status: TicketStatus) -> Ticket:
        """
        Обновляет статус заявки и сохраняет изменения.

        Аргументы:
            ticket: Заявка из БД.
            new_status: Новый статус.

        Возвращает:
            Ticket: Обновлённая заявка.
        """
        ticket.status = new_status
        self.db.commit()
        self.db.refresh(ticket)
        return ticket

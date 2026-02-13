from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.ticket_event import TicketEvent


class TicketEventRepository:
    """
    Репозиторий аудита по заявкам.
    """

    def __init__(self, db: Session) -> None:
        self.db = db

    def create(self, event: TicketEvent) -> TicketEvent:
        """
        Сохраняет событие в БД.
        """
        self.db.add(event)
        self.db.commit()
        self.db.refresh(event)
        return event

    def list_by_ticket(self, ticket_id: int, limit: int = 100, offset: int = 0) -> list[TicketEvent]:
        """
        Возвращает список событий по заявке.
        """
        stmt = (
            select(TicketEvent)
            .where(TicketEvent.ticket_id == ticket_id)
            .order_by(TicketEvent.created_at.desc())
            .limit(limit)
            .offset(offset)
        )
        return list(self.db.execute(stmt).scalars().all())

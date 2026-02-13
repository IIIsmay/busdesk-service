from sqlalchemy.orm import Session

from app.models.ticket import Ticket, TicketStatus
from app.repositories.tickets import TicketRepository
from app.schemas.ticket import TicketCreate
from app.services.sla import calc_sla_deadline
from app.models.ticket_event import TicketEvent, TicketEventType
from app.repositories.ticket_events import TicketEventRepository
from app.models.user import UserRole


class TicketService:
    """
    Сервис бизнес-логики по заявкам.
    """

    def __init__(self, db: Session) -> None:
        """
        Аргументы:
            db: SQLAlchemy-сессия.
        """
        self.repo = TicketRepository(db)
        self.events = TicketEventRepository(db)

    def create_ticket(self, data: TicketCreate, created_by_id: int) -> Ticket:
        """
        Создаёт заявку от имени текущего пользователя (created_by_id).
        """
        ticket = Ticket(
            bus_id=data.bus_id,
            created_by_id=created_by_id,
            title=data.title,
            description=data.description,
            category=data.category,
            priority=data.priority,
            status=TicketStatus.NEW,
            sla_deadline_at=calc_sla_deadline(data.priority),
        )
        return self.repo.create(ticket)

    def get_ticket(self, ticket_id: int) -> Ticket | None:
        """
        Возвращает заявку по ID.

        Аргументы:
            ticket_id: ID заявки.

        Возвращает:
            Ticket | None: Заявка или None.
        """
        return self.repo.get_by_id(ticket_id)

    def change_status(self, ticket_id: int, new_status: TicketStatus, actor_id: int, actor_role: UserRole) -> Ticket:
        """
        Меняет статус заявки с учётом прав и пишет событие аудита.

        Правила:
            DISPATCHER: менять статус нельзя (только создавать).
            MECHANIC: может ставить IN_PROGRESS и DONE.
            ADMIN: может ставить любой статус.

        Аргументы:
            ticket_id: ID заявки.
            new_status: Новый статус.
            actor_id: ID пользователя, который делает действие.
            actor_role: Роль пользователя.

        Возвращает:
            Ticket: Обновлённая заявка.

        Исключения:
            ValueError: если заявка не найдена или недостаточно прав.
        """
        ticket = self.repo.get_by_id(ticket_id)
        if ticket is None:
            raise ValueError("Заявка не найдена")

        if actor_role == UserRole.DISPATCHER:
            raise ValueError("Недостаточно прав: диспетчер не может менять статус")

        if actor_role == UserRole.MECHANIC and new_status not in (TicketStatus.IN_PROGRESS, TicketStatus.DONE):
            raise ValueError("Недостаточно прав: механик может ставить только IN_PROGRESS или DONE")

        old = ticket.status.value
        updated = self.repo.update_status(ticket, new_status)

        event = TicketEvent(
            ticket_id=updated.id,
            user_id=actor_id,
            event_type=TicketEventType.STATUS_CHANGED,
            old_value=old,
            new_value=new_status.value,
        )
        self.events.create(event)

        return updated


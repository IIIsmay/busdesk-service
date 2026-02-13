from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models.ticket import TicketCategory, TicketPriority, TicketStatus
from app.schemas.ticket import TicketCreate, TicketRead
from app.services.tickets import TicketService
from app.api.deps import get_current_user
from app.models.user import User
from app.schemas.ticket_workflow import TicketStatusUpdate
from app.schemas.ticket_event import TicketEventRead


router = APIRouter()


@router.post("", response_model=TicketRead, status_code=201)
def create_ticket_endpoint(
    payload: TicketCreate,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> TicketRead:
    service = TicketService(db)
    ticket = service.create_ticket(payload, created_by_id=user.id)
    return TicketRead.model_validate(ticket)


@router.get("", response_model=list[TicketRead])
def list_tickets_endpoint(
        db: Session = Depends(get_db),
        status: TicketStatus | None = Query(default=None),
        priority: TicketPriority | None = Query(default=None),
        category: TicketCategory | None = Query(default=None),
        bus_id: int | None = Query(default=None, ge=1),
        overdue: bool | None = Query(default=None),
        limit: int = Query(default=50, ge=1, le=200),
        offset: int = Query(default=0, ge=0),
) -> list[TicketRead]:
    """
    Возвращает список заявок с фильтрами и пагинацией.
    """
    service = TicketService(db)
    tickets = service.repo.list(
        status=status,
        priority=priority,
        category=category,
        bus_id=bus_id,
        overdue=overdue,
        limit=limit,
        offset=offset,
    )
    return [TicketRead.model_validate(t) for t in tickets]


@router.get("/{ticket_id}", response_model=TicketRead)
def get_ticket_endpoint(ticket_id: int, db: Session = Depends(get_db)) -> TicketRead:
    """
    Возвращает заявку по ID.
    """
    service = TicketService(db)
    ticket = service.get_ticket(ticket_id)
    if ticket is None:
        raise HTTPException(status_code=404, detail="Заявка не найдена")
    return TicketRead.model_validate(ticket)


@router.post("", response_model=TicketRead, status_code=201)
def create_ticket(
        payload: TicketCreate,
        db: Session = Depends(get_db),
        user: User = Depends(get_current_user),
) -> TicketRead:
    service = TicketService(db)
    ticket = service.create_ticket(payload, created_by_id=user.id)
    return TicketRead.model_validate(ticket)


@router.patch("/{ticket_id}/status", response_model=TicketRead)
def update_ticket_status(
    ticket_id: int,
    payload: TicketStatusUpdate,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> TicketRead:
    """
    Меняет статус заявки с учётом прав (роль пользователя) и пишет аудит.
    """
    service = TicketService(db)
    try:
        ticket = service.change_status(
            ticket_id=ticket_id,
            new_status=payload.status,
            actor_id=user.id,
            actor_role=user.role,
        )
    except ValueError as exc:
        msg = str(exc)
        if msg == "Заявка не найдена":
            raise HTTPException(status_code=404, detail=msg)
        if msg.startswith("Недостаточно прав"):
            raise HTTPException(status_code=403, detail=msg)
        raise HTTPException(status_code=400, detail=msg)

    return TicketRead.model_validate(ticket)


@router.get("/{ticket_id}/events", response_model=list[TicketEventRead])
def list_ticket_events(
    ticket_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
    limit: int = Query(default=100, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
) -> list[TicketEventRead]:
    """
    Возвращает аудит-события по заявке.

    Примечание:
        Сейчас доступно любому авторизованному пользователю.
        Позже можно ужесточить права.
    """
    service = TicketService(db)

    # Проверим, что заявка существует
    if service.get_ticket(ticket_id) is None:
        raise HTTPException(status_code=404, detail="Заявка не найдена")

    events = service.events.list_by_ticket(ticket_id=ticket_id, limit=limit, offset=offset)
    return [TicketEventRead.model_validate(e) for e in events]

@router.patch("/{ticket_id}/status", response_model=TicketRead)
def update_ticket_status_endpoint(
    ticket_id: int,
    payload: TicketStatusUpdate,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> TicketRead:
    """
    Меняет статус заявки (workflow) и пишет событие аудита.
    """
    service = TicketService(db)
    try:
        ticket = service.change_status(
            ticket_id=ticket_id,
            new_status=payload.status,
            actor_id=user.id,
            actor_role=user.role,
        )
    except ValueError as exc:
        msg = str(exc)
        if msg == "Заявка не найдена":
            raise HTTPException(status_code=404, detail=msg)
        if msg.startswith("Недостаточно прав"):
            raise HTTPException(status_code=403, detail=msg)
        raise HTTPException(status_code=400, detail=msg)

    return TicketRead.model_validate(ticket)

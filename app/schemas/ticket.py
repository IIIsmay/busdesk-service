from datetime import datetime
from pydantic import BaseModel, Field

from app.models.ticket import TicketCategory, TicketPriority, TicketStatus


class TicketCreate(BaseModel):
    """
    Данные для создания заявки.

    created_by определяется по JWT токену.
    """
    bus_id: int = Field(..., ge=1)
    title: str = Field(..., min_length=3, max_length=200)
    description: str | None = Field(default=None, max_length=10_000)
    category: TicketCategory
    priority: TicketPriority



class TicketRead(BaseModel):
    """
    Данные заявки для ответа API.
    """

    id: int
    bus_id: int
    created_by_id: int

    title: str
    description: str | None

    category: TicketCategory
    priority: TicketPriority
    status: TicketStatus

    sla_deadline_at: datetime
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}

from datetime import datetime
from pydantic import BaseModel

from app.models.ticket_event import TicketEventType


class TicketEventRead(BaseModel):
    """
    Событие по заявке для ответа API.
    """

    id: int
    ticket_id: int
    user_id: int
    event_type: TicketEventType
    old_value: str | None
    new_value: str | None
    created_at: datetime

    model_config = {"from_attributes": True}

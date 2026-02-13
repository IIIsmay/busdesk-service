from pydantic import BaseModel, Field

from app.models.ticket import TicketStatus


class TicketStatusUpdate(BaseModel):
    """
    Запрос на смену статуса заявки.
    """

    status: TicketStatus = Field(...)

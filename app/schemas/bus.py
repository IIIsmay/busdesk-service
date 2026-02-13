from datetime import datetime
from pydantic import BaseModel, Field


class BusCreate(BaseModel):
    """
    Данные для создания автобуса.
    """

    number: str = Field(..., min_length=1, max_length=32)
    model: str | None = Field(default=None, max_length=100)
    depot: str | None = Field(default=None, max_length=100)


class BusRead(BaseModel):
    """
    Данные автобуса для ответа API.
    """

    id: int
    number: str
    model: str | None
    depot: str | None
    created_at: datetime

    model_config = {"from_attributes": True}

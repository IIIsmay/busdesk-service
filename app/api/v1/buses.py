from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.schemas.bus import BusCreate, BusRead
from app.services.buses import BusService

router = APIRouter()


@router.post("", response_model=BusRead, status_code=201)
def create_bus(payload: BusCreate, db: Session = Depends(get_db)) -> BusRead:
    """
    Создаёт автобус.

    Возвращает:
        BusRead: Созданный автобус.
    """
    service = BusService(db)
    try:
        bus = service.create_bus(payload)
    except ValueError as exc:
        raise HTTPException(status_code=409, detail=str(exc))
    return BusRead.model_validate(bus)


@router.get("", response_model=list[BusRead])
def list_buses(
    db: Session = Depends(get_db),
    limit: int = Query(default=50, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
) -> list[BusRead]:
    """
    Возвращает список автобусов.

    Возвращает:
        list[BusRead]: Список автобусов.
    """
    service = BusService(db)
    buses = service.list_buses(limit=limit, offset=offset)
    return [BusRead.model_validate(b) for b in buses]

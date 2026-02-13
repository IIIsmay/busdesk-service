from sqlalchemy.orm import Session

from app.models.bus import Bus
from app.repositories.buses import BusRepository
from app.schemas.bus import BusCreate


class BusService:
    """
    Сервис бизнес-логики для автобусов.
    """

    def __init__(self, db: Session) -> None:
        """
        Аргументы:
            db: SQLAlchemy-сессия.
        """
        self.repo = BusRepository(db)

    def create_bus(self, data: BusCreate) -> Bus:
        """
        Создаёт автобус, проверяя уникальность номера.

        Аргументы:
            data: Данные автобуса.

        Возвращает:
            Bus: Созданный автобус.

        Исключения:
            ValueError: Если автобус с таким номером уже существует.
        """
        existing = self.repo.get_by_number(data.number)
        if existing is not None:
            raise ValueError("Автобус с таким номером уже существует")

        bus = Bus(number=data.number, model=data.model, depot=data.depot)
        return self.repo.create(bus)

    def list_buses(self, limit: int = 50, offset: int = 0) -> list[Bus]:
        """
        Возвращает список автобусов.

        Аргументы:
            limit: Лимит записей.
            offset: Смещение.

        Возвращает:
            list[Bus]: Список автобусов.
        """
        return self.repo.list(limit=limit, offset=offset)

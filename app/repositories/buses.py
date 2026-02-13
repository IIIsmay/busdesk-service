from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.bus import Bus


class BusRepository:
    """
    Репозиторий для работы с автобусами в базе данных.
    """

    def __init__(self, db: Session) -> None:
        """
        Аргументы:
            db: SQLAlchemy-сессия.
        """
        self.db = db

    def create(self, bus: Bus) -> Bus:
        """
        Создаёт автобус в БД.

        Аргументы:
            bus: ORM-объект Bus.

        Возвращает:
            Bus: Сохранённый автобус.
        """
        self.db.add(bus)
        self.db.commit()
        self.db.refresh(bus)
        return bus

    def get_by_id(self, bus_id: int) -> Bus | None:
        """
        Возвращает автобус по ID.

        Аргументы:
            bus_id: ID автобуса.

        Возвращает:
            Bus | None: Найденный автобус или None.
        """
        stmt = select(Bus).where(Bus.id == bus_id)
        return self.db.execute(stmt).scalar_one_or_none()

    def get_by_number(self, number: str) -> Bus | None:
        """
        Возвращает автобус по номеру.

        Аргументы:
            number: Уникальный номер автобуса.

        Возвращает:
            Bus | None: Найденный автобус или None.
        """
        stmt = select(Bus).where(Bus.number == number)
        return self.db.execute(stmt).scalar_one_or_none()

    def list(self, limit: int = 50, offset: int = 0) -> list[Bus]:
        """
        Возвращает список автобусов с пагинацией.

        Аргументы:
            limit: Лимит записей.
            offset: Смещение.

        Возвращает:
            list[Bus]: Список автобусов.
        """
        stmt = select(Bus).order_by(Bus.number.asc()).limit(limit).offset(offset)
        return list(self.db.execute(stmt).scalars().all())

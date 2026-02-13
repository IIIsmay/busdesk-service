from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.user import User


class UserRepository:
    """
    Репозиторий для работы с пользователями.
    """

    def __init__(self, db: Session) -> None:
        """
        Аргументы:
            db: SQLAlchemy-сессия.
        """
        self.db = db

    def get_by_email(self, email: str) -> User | None:
        """
        Возвращает пользователя по email.

        Аргументы:
            email: Email пользователя.

        Возвращает:
            User | None: Пользователь или None.
        """
        stmt = select(User).where(User.email == email)
        return self.db.execute(stmt).scalar_one_or_none()

    def get_by_id(self, user_id: int) -> User | None:
        """
        Возвращает пользователя по ID.
        """
        stmt = select(User).where(User.id == user_id)
        return self.db.execute(stmt).scalar_one_or_none()

    def create(self, user: User) -> User:
        """
        Создаёт пользователя в БД.
        """
        self.db.add(user)
        self.db.commit()
        self.db.refresh(user)
        return user

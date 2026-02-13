from jose import JWTError, jwt
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.security import (
    create_access_token,
    create_refresh_token,
    hash_password,
    verify_password,
)
from app.models.user import User, UserRole
from app.repositories.users import UserRepository


class AuthService:
    """
    Сервис регистрации/логина/обновления токенов.
    """

    def __init__(self, db: Session) -> None:
        self.repo = UserRepository(db)

    def register(self, email: str, password: str, role: str) -> User:
        """
        Регистрирует пользователя.

        Исключения:
            ValueError: если email уже занят или роль некорректная.
        """
        if self.repo.get_by_email(email) is not None:
            raise ValueError("Пользователь с таким email уже существует")

        try:
            role_enum = UserRole(role)
        except ValueError as exc:
            raise ValueError("Некорректная роль") from exc

        pw_bytes = len(password.encode("utf-8"))
        print(f"[DEBUG] password repr={password!r} bytes={pw_bytes}")

        if pw_bytes > 72:
            raise ValueError(f"Пароль слишком длинный: {pw_bytes} байт (bcrypt максимум 72)")

        user = User(
            email=email,
            hashed_password=hash_password(password),
            role=role_enum,
        )
        return self.repo.create(user)

    def login(self, email: str, password: str) -> tuple[str, str]:
        """
        Проверяет логин/пароль и возвращает (access_token, refresh_token).

        Исключения:
            ValueError: если неверные учётные данные.
        """
        user = self.repo.get_by_email(email)
        if user is None or not verify_password(password, user.hashed_password):
            raise ValueError("Неверный email или пароль")

        access = create_access_token(subject=str(user.id), role=user.role.value)
        refresh = create_refresh_token(subject=str(user.id))
        return access, refresh

    def refresh(self, refresh_token: str) -> tuple[str, str]:
        """
        Обновляет пару токенов по refresh токену.

        Исключения:
            ValueError: если токен невалидный/не refresh.
        """
        settings = get_settings()
        try:
            payload = jwt.decode(refresh_token, settings.jwt_secret_key, algorithms=["HS256"])
        except JWTError as exc:
            raise ValueError("Невалидный refresh token") from exc

        if payload.get("type") != "refresh":
            raise ValueError("Передан не refresh token")

        user_id = payload.get("sub")
        if not user_id:
            raise ValueError("Refresh token без sub")

        user = self.repo.get_by_id(int(user_id))
        if user is None:
            raise ValueError("Пользователь не найден")

        access = create_access_token(subject=str(user.id), role=user.role.value)
        refresh = create_refresh_token(subject=str(user.id))
        return access, refresh

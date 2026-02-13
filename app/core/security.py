from datetime import datetime, timedelta, timezone
from typing import Any

from jose import jwt
from passlib.context import CryptContext

from app.core.config import get_settings

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def hash_password(password: str) -> str:
    """
    Хэширует пароль.

    Аргументы:
        password: Пароль в открытом виде.

    Возвращает:
        str: Хэш пароля.
    """
    return pwd_context.hash(password)


def verify_password(password: str, hashed_password: str) -> bool:
    """
    Проверяет пароль по хэшу.

    Аргументы:
        password: Пароль в открытом виде.
        hashed_password: Хэш пароля из базы.

    Возвращает:
        bool: True если пароль подходит, иначе False.
    """
    return pwd_context.verify(password, hashed_password)


def create_access_token(subject: str, role: str) -> str:
    """
    Создаёт access JWT токен.

    Аргументы:
        subject: Обычно ID пользователя в виде строки.
        role: Роль пользователя (ADMIN/DISPATCHER/MECHANIC).

    Возвращает:
        str: JWT access token.
    """
    settings = get_settings()
    expire = datetime.now(timezone.utc) + timedelta(minutes=settings.jwt_access_token_expire_minutes)

    payload: dict[str, Any] = {
        "type": "access",
        "sub": subject,
        "role": role,
        "exp": expire,
        "iat": datetime.now(timezone.utc),
    }
    return jwt.encode(payload, settings.jwt_secret_key, algorithm="HS256")


def create_refresh_token(subject: str) -> str:
    """
    Создаёт refresh JWT токен.

    Аргументы:
        subject: Обычно ID пользователя в виде строки.

    Возвращает:
        str: JWT refresh token.
    """
    settings = get_settings()
    expire = datetime.now(timezone.utc) + timedelta(days=settings.jwt_refresh_token_expire_days)

    payload: dict[str, Any] = {
        "type": "refresh",
        "sub": subject,
        "exp": expire,
        "iat": datetime.now(timezone.utc),
    }
    return jwt.encode(payload, settings.jwt_secret_key, algorithm="HS256")

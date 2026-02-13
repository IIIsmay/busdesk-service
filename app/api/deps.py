from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from jose import JWTError, jwt
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.db.session import get_db
from app.models.user import User, UserRole
from app.repositories.users import UserRepository

bearer_scheme = HTTPBearer(auto_error=False)


def get_current_user(
    creds: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
    db: Session = Depends(get_db),
) -> User:
    """
    Возвращает текущего пользователя по access JWT токену.

    Исключения:
        HTTPException(401): если токен отсутствует или невалидный.
    """
    if creds is None:
        raise HTTPException(status_code=401, detail="Не авторизован")

    settings = get_settings()
    token = creds.credentials

    try:
        payload = jwt.decode(token, settings.jwt_secret_key, algorithms=["HS256"])
    except JWTError:
        raise HTTPException(status_code=401, detail="Невалидный токен")

    if payload.get("type") != "access":
        raise HTTPException(status_code=401, detail="Нужен access token")

    user_id = payload.get("sub")
    if not user_id:
        raise HTTPException(status_code=401, detail="Токен без sub")

    repo = UserRepository(db)
    user = repo.get_by_id(int(user_id))
    if user is None:
        raise HTTPException(status_code=401, detail="Пользователь не найден")

    return user


def require_roles(*roles: UserRole):
    """
    Dependency-фабрика: ограничивает доступ по ролям.

    Пример:
        Depends(require_roles(UserRole.ADMIN))
    """

    def _checker(user: User = Depends(get_current_user)) -> User:
        if user.role not in roles:
            raise HTTPException(status_code=403, detail="Недостаточно прав")
        return user

    return _checker

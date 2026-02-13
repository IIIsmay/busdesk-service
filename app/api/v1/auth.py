from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.api.deps import get_current_user, require_roles
from app.db.session import get_db
from app.models.user import User, UserRole
from app.schemas.auth import LoginRequest, RefreshRequest, RegisterRequest, TokenPair
from app.services.auth import AuthService

router = APIRouter()


@router.post("/register", response_model=dict, status_code=201)
def register(payload: RegisterRequest, db: Session = Depends(get_db)) -> dict:
    """
    Регистрация пользователя.

    Возвращает:
        dict: ID, email, role.
    """
    service = AuthService(db)
    try:
        user = service.register(email=str(payload.email), password=payload.password, role=payload.role)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))

    return {"id": user.id, "email": user.email, "role": user.role.value}


@router.post("/login", response_model=TokenPair)
def login(payload: LoginRequest, db: Session = Depends(get_db)) -> TokenPair:
    """
    Логин пользователя и выдача пары токенов.
    """
    service = AuthService(db)
    try:
        access, refresh = service.login(email=str(payload.email), password=payload.password)
    except ValueError as exc:
        raise HTTPException(status_code=401, detail=str(exc))

    return TokenPair(access_token=access, refresh_token=refresh)


@router.post("/refresh", response_model=TokenPair)
def refresh(payload: RefreshRequest, db: Session = Depends(get_db)) -> TokenPair:
    """
    Обновление пары токенов по refresh токену.
    """
    service = AuthService(db)
    try:
        access, refresh_token = service.refresh(payload.refresh_token)
    except ValueError as exc:
        raise HTTPException(status_code=401, detail=str(exc))

    return TokenPair(access_token=access, refresh_token=refresh_token)


@router.get("/me", response_model=dict)
def me(user: User = Depends(get_current_user)) -> dict:
    """
    Возвращает текущего пользователя.
    """
    return {"id": user.id, "email": user.email, "role": user.role.value}


@router.get("/admin-only", response_model=dict)
def admin_only(_: User = Depends(require_roles(UserRole.ADMIN))) -> dict:
    """
    Пример эндпоинта только для ADMIN.
    """
    return {"status": "ok"}

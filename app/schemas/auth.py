from pydantic import BaseModel, EmailStr, Field


class RegisterRequest(BaseModel):
    """
    Запрос на регистрацию пользователя.
    """

    email: EmailStr
    password: str = Field(..., min_length=6, max_length=64)
    role: str = Field(default="DISPATCHER", pattern="^(ADMIN|DISPATCHER|MECHANIC)$")


class LoginRequest(BaseModel):
    """
    Запрос на логин.
    """

    email: EmailStr
    password: str = Field(..., min_length=6, max_length=64)


class TokenPair(BaseModel):
    """
    Пара токенов (access + refresh).
    """

    access_token: str
    refresh_token: str
    token_type: str = "bearer"


class RefreshRequest(BaseModel):
    """
    Запрос на обновление токенов.
    """

    refresh_token: str

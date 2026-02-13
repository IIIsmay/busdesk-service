from fastapi import FastAPI

from app.api.v1.router import api_router
from app.core.config import get_settings
from app.core.logging import setup_logging


def create_app() -> FastAPI:
    """
    Создаёт и настраивает FastAPI-приложение.

    Подключает:
    - логирование
    - роуты API версии v1
    - служебный эндпоинт /health

    Возвращает:
        FastAPI: Настроенный экземпляр приложения.
    """
    setup_logging()
    settings = get_settings()

    app = FastAPI(
        title=settings.app_name,
        version=settings.app_version,
        description="Service Desk API для телематического оборудования и ремонта автобусов.",
    )

    app.include_router(api_router, prefix="/api/v1")

    @app.get("/health")
    def health_check() -> dict[str, str]:
        """
        Эндпоинт проверки состояния сервиса.

        Возвращает:
            dict[str, str]: Статус и название окружения.
        """
        return {"status": "ok", "env": settings.environment}

    return app


app = create_app()

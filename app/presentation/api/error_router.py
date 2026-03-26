import logging

from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse

from app.application.exceptions import AppError
from app.domain.exceptions import DomainError
from app.infra.exceptions import InfraError


logger = logging.getLogger(__name__)


def setup_error_handlers(app: FastAPI):

    @app.exception_handler(DomainError)
    async def domain_error_handler(request: Request, exc: DomainError):
        """Доменные ошибки"""
        logger.info("Ошибка домена error=%s", exc.message)

        return JSONResponse(
            content={"error": exc.message},
            status_code=status.HTTP_400_BAD_REQUEST,
        )

    @app.exception_handler(InfraError)
    async def infra_error_handler(request: Request, exc: InfraError):
        """Ошибки инфраструктурного слоя"""
        logger.exception("Ошибка инфраструктуры error=%s", exc.message)

        return JSONResponse(
            content={"error": exc.message},
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        )

    @app.exception_handler(AppError)
    async def app_error_handler(request: Request, exc: AppError):
        """Ошибки Application слоя"""
        logger.exception("Ошибка приложения error=%s", exc.message)

        return JSONResponse(
            content={"error": exc.message},
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        )

    @app.exception_handler(Exception)
    async def exception_handler(request: Request, exc: Exception):
        """Необработанные ошибки"""
        logger.exception("Необработанная ошибка error=%s", str(exc))

        return JSONResponse(
            content={"error": "Неожиданная ошибка. Попробуйте позже."},
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        )

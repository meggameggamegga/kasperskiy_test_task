from contextlib import asynccontextmanager

from dishka import AsyncContainer, make_async_container
from dishka.integrations.fastapi import setup_dishka
from dishka.integrations.faststream import setup_dishka as setup_dishka_fs
from fastapi import FastAPI
from faststream.redis import RedisBroker


from app.application.storage import BaseStorage
from app.infra.config import Config, get_config
from app.infra.di import AppProvider
from app.presentation.api.error_router import setup_error_handlers
from app.presentation.api.router import router
from app.infra.consumer import router as consumer_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    container: AsyncContainer = app.state["dishka_container"]

    broker = await container.get(RedisBroker)
    s3 = await container.get(BaseStorage)

    await s3.check()
    await broker.start()

    yield

    await broker.stop()
    await container.close()


def create_app() -> FastAPI:
    """Создание Backend процесса"""
    config = get_config()
    broker = RedisBroker(url=config.redis_url)
    container = make_async_container(AppProvider(), context={Config: config, RedisBroker: broker})
    app = FastAPI(lifespan=lifespan)

    app.include_router(router, prefix="/public")

    setup_dishka(container, app)
    setup_dishka_fs(container, broker=broker, auto_inject=True)
    setup_error_handlers(app)

    broker.include_router(consumer_router)
    return app
